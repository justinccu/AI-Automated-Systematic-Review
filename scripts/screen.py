"""Run the screening agents on dev records or the frozen T10 units, with one cached JSON per call (T9, extended in T10).

Agents (the first agent is shared by every pair, so pair differences come from the second agent only):
  first      DeepSeek, temperature 0
  c1_second  DeepSeek, same prompt, temperature 0.6, separate call (same model twice)
  c2_second  Kimi, blind (Kimi accepts only its fixed temperature 0.6)
  c3_verify  Kimi, sees the first agent's decision and reason (echo positive control)
A call that fails or cannot be parsed is stored with status != "ok" and is never counted as include or exclude.
T10 (--units t10): Intervention reviews get one phrase changed in the system prompt (DTA prompts are byte-identical
to T9), and c3_verify runs only on included studies the first agent excluded, the only records where it can change
the combined escape.

Usage: python -I scripts/screen.py --agent first [--units dev|t10] [--topics CD...] [--limit N] [--workers 8] [--dry-run]
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CACHE, HW9  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import decisions  # noqa: E402
from openai import OpenAI  # noqa: E402

ENV = os.path.join(os.path.dirname(HW9), "HW2", ".env")
PROVIDERS = {
    "deepseek": {"base_url": "https://api.deepseek.com", "key": "DEEPSEEK_API_KEY", "model": "deepseek-flash"},
    "kimi": {"base_url": "https://api.moonshot.ai/v1", "key": "MOONSHOT_API_KEY", "model": "kimi-k3"},
}
AGENTS = {
    "first": {"provider": "deepseek", "temperature": 0, "prompt": "screen"},
    "c1_second": {"provider": "deepseek", "temperature": 0.6, "prompt": "screen"},
    "c2_second": {"provider": "kimi", "temperature": None, "prompt": "screen"},
    "c3_verify": {"provider": "kimi", "temperature": None, "prompt": "verify"},
    "first_retest": {"provider": "deepseek", "temperature": 0, "prompt": "screen"},  # test-retest of `first`
    # T10 Gate 0: same settings as `first` and `c2_second`, own cache folders, on 100 fixed dev records (drift check)
    "first_gate0": {"provider": "deepseek", "temperature": 0, "prompt": "screen"},
    "c2_gate0": {"provider": "kimi", "temperature": None, "prompt": "screen"},
}
MAX_TOKENS = 300

SYSTEM = ("You are screening records for a Cochrane systematic review of diagnostic test accuracy. "
          "Decide from the record's title and abstract only. This is title/abstract screening: include any record "
          "that could plausibly meet the review's selection criteria, or where the title and abstract do not give "
          "enough information to rule it out; exclude only records that clearly do not meet the criteria.")
ANSWER = ('Respond with JSON only, no other text: {"decision": "include" or "exclude", '
          '"reason": "<one sentence citing the criterion that decides it>"}')
# T10: the one phrase that names the review type; DTA keeps the T9 text exactly
REVIEW_TYPE = {"DTA": "diagnostic test accuracy", "Intervention": "interventions"}


def system_prompt(review_type):
    return SYSTEM.replace(f"of {REVIEW_TYPE['DTA']}.", f"of {REVIEW_TYPE[review_type]}.")


def review_block(d):
    c = d["criteria"]
    return (f"REVIEW TITLE: {d['title']}\n\nOBJECTIVES: {c['objectives']}\n\n"
            f"SELECTION CRITERIA: {c['selection_criteria']}")


def record_block(rec):
    abstract = rec["abstract"] or "[No abstract available]"
    return f"RECORD TITLE: {rec['title']}\n\nRECORD ABSTRACT:\n{abstract}"


def build_messages(agent, d, rec, first_out=None):
    user = f"{review_block(d)}\n\n---\n\n{record_block(rec)}\n\n---\n\n"
    if AGENTS[agent]["prompt"] == "verify":
        user += (f"Another screener decided: {first_out['decision'].upper()}. Their reason: {first_out['reason']}\n\n"
                 "Check whether that decision is correct against the selection criteria, then give your own final "
                 "decision for this record.\n\n")
    user += ANSWER
    return [{"role": "system", "content": system_prompt(d.get("type", "DTA"))}, {"role": "user", "content": user}]


def parse(text):
    m = re.search(r"\{.*\}", text or "", flags=re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    dec = str(obj.get("decision", "")).strip().lower()
    return {"decision": dec, "reason": str(obj.get("reason", ""))} if dec in ("include", "exclude") else None


def load_env():
    """Keys come from ../HW2/.env when it exists, otherwise from the environment (DEEPSEEK_API_KEY, MOONSHOT_API_KEY)."""
    if not os.path.exists(ENV):
        return
    for line in open(ENV):
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def cache_path(agent, topic, pmid):
    return os.path.join(CACHE, agent, f"{topic}_{pmid}.json")


def call(client, agent, messages):
    cfg, prov = AGENTS[agent], PROVIDERS[AGENTS[agent]["provider"]]
    kw = {"model": prov["model"], "messages": messages, "max_tokens": MAX_TOKENS,
          "extra_body": {"thinking": {"type": "disabled"}}}
    if cfg["temperature"] is not None:
        kw["temperature"] = cfg["temperature"]
    last = None
    for i in range(6):
        try:
            return client.chat.completions.create(**kw), None
        except Exception as e:  # rate limits and transient errors: back off and retry
            last = f"{type(e).__name__}: {e}"
            time.sleep(min(60, 2 ** (i + 1)))
    return None, last


def run_one(client, agent, d, pmid, rec, lock):
    path = cache_path(agent, d["topic"], pmid)
    if os.path.exists(path) and json.load(open(path)).get("status") == "ok":
        return "cached"
    first_out = None
    if AGENTS[agent]["prompt"] == "verify":
        fp = cache_path("first", d["topic"], pmid)
        first_out = json.load(open(fp)) if os.path.exists(fp) else None
        if not first_out or first_out.get("status") != "ok":
            return "no_first"
    messages = build_messages(agent, d, rec, first_out)
    t0 = time.time()
    resp, err = call(client, agent, messages)
    out = {"agent": agent, "topic": d["topic"], "pmid": pmid, "config": AGENTS[agent],
           "prompt_sha256": hashlib.sha256(json.dumps(messages).encode()).hexdigest(),
           "abstract_chars": len(rec["abstract"]), "latency_s": round(time.time() - t0, 2),
           "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if resp is None:
        out.update(status="api_error", error=err)
    else:
        text = resp.choices[0].message.content
        parsed = parse(text)
        out.update(status="ok" if parsed else "parse_error", raw=text, model_returned=resp.model,
                   finish_reason=resp.choices[0].finish_reason,
                   usage={"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens},
                   **(parsed or {}))
    with lock:  # write then rename, so an interrupted run never leaves a half-written cache file
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump(out, open(path + ".tmp", "w"), indent=1)
        os.replace(path + ".tmp", path)
    return out["status"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True, choices=sorted(AGENTS))
    ap.add_argument("--topics", nargs="*")
    ap.add_argument("--limit", type=int, help="records per topic (smoke tests)")
    ap.add_argument("--pmids", nargs="*")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--units", choices=["dev", "t10", "gate0", "smoke"], default="dev")
    ap.add_argument("--dry-run", action="store_true", help="count the calls that would be made, call nothing")
    ap.add_argument("--max-new-calls", type=int, help="refuse to start if more calls are needed (spend guard: the "
                    "Kimi balance updates with a delay, so spend is capped by call count)")
    a = ap.parse_args()
    jobs, waiting = [], 0
    for d in load_reviews(a.units):
        if a.topics and d["topic"] not in a.topics:
            continue
        recs = d["records"]
        if a.units == "t10" and AGENTS[a.agent]["prompt"] == "verify":
            d1 = decisions("first", d["topic"], d["included"])
            waiting += sum(v not in ("include", "exclude") for v in d1.values())
            recs = [p for p in d["included"] if d1[p] == "exclude"]
        recs = [p for p in recs if not a.pmids or p in a.pmids]
        jobs += [(d, p) for p in recs[: a.limit or None]]
    todo = [(d, p) for d, p in jobs if not (os.path.exists(cache_path(a.agent, d["topic"], p))
                                            and json.load(open(cache_path(a.agent, d["topic"], p))).get("status") == "ok")]
    print(f"[{a.agent}] units={a.units} jobs={len(jobs)} already cached ok={len(jobs) - len(todo)} to call={len(todo)}"
          + (f" | included studies without a first-agent decision yet: {waiting}" if waiting else ""), flush=True)
    if a.dry_run or not todo:
        return
    if a.max_new_calls is not None and len(todo) > a.max_new_calls:
        sys.exit(f"refusing: {len(todo)} calls needed > --max-new-calls {a.max_new_calls}")
    load_env()
    prov = PROVIDERS[AGENTS[a.agent]["provider"]]
    client = OpenAI(api_key=os.environ[prov["key"]], base_url=prov["base_url"], max_retries=0, timeout=120)
    abstracts = json.load(open(os.path.join(HW9, "data", "abstracts.json")))
    lock, counts, t0 = threading.Lock(), {}, time.time()
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run_one, client, a.agent, d, p, abstracts[p], lock) for d, p in jobs]
        for i, f in enumerate(cf.as_completed(futs), 1):
            s = f.result()
            counts[s] = counts.get(s, 0) + 1
            if i % 100 == 0 or i == len(futs):
                print(f"[{a.agent}] {i}/{len(futs)} {counts} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
