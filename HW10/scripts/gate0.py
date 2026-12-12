"""Gate 0 of the T10 protocol: model drift on dev, real Kimi price, and the Intervention smoke test (PROTOCOL.md, sec. 2).

  python -I scripts/gate0.py --prepare   -> data/gate0_dev_sample.json (100 dev records, seed 2026)
                                            data/gate0_smoke.json (CD011140, CD012342, CD012120: 50 random candidates
                                            each + every TA-eligible record)
  python -I scripts/gate0.py --balance   -> appends both API balances, with a timestamp, to outputs/gate0_balances.txt
  python -I scripts/gate0.py --report    -> outputs/gate0_report.md

Screening itself is scripts/screen.py: --units gate0 with agents first_gate0 / c2_gate0 (own cache folders, so the
T9 cache is never overwritten), and --units smoke with agents first / c2_second.
"""
import json
import os
import random
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import OK, decisions  # noqa: E402

SEED, N_DEV, RANDOM_N = 2026, 100, 50
SMOKE = ["CD011140", "CD012342", "CD012120"]
ENV = os.path.join(os.path.dirname(ROOT), "HW2", ".env")


def prepare():
    dev = load_reviews("dev")
    allrec = sorted((d["topic"], p) for d in dev for p in d["records"])
    pick = {}
    for t, p in random.Random(SEED).sample(allrec, N_DEV):
        pick.setdefault(t, []).append(p)
    json.dump(pick, open(os.path.join(ROOT, "data", "gate0_dev_sample.json"), "w"), indent=1)
    bank = {r["topic"]: r for r in json.load(open(os.path.join(ROOT, "data", "bank_t10.json")))}
    smoke = []
    for t in SMOKE:
        r = bank[t]
        rand = sorted(random.Random(f"{SEED}-{t}").sample(r["candidates"], min(RANDOM_N, len(r["candidates"]))))
        smoke.append({"topic": t, "type": r["type"], "eligible": r["eligible"], "random_sample": rand,
                      "records": sorted(set(rand) | set(r["eligible"]))})
    json.dump(smoke, open(os.path.join(ROOT, "data", "gate0_smoke.json"), "w"), indent=1)
    print("dev sample:", {t: len(v) for t, v in pick.items()}, "| smoke records:", {s["topic"]: len(s["records"]) for s in smoke})


def balance():
    env = dict(os.environ)
    for line in (open(ENV) if os.path.exists(ENV) else []):
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.strip().split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    out = {}
    for name, url, key in [("kimi", "https://api.moonshot.ai/v1/users/me/balance", "MOONSHOT_API_KEY"),
                           ("deepseek", "https://api.deepseek.com/user/balance", "DEEPSEEK_API_KEY")]:
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + env[key]})
        out[name] = json.loads(urllib.request.urlopen(req, timeout=30).read())
    line = json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), **out})
    open(os.path.join(OUT, "gate0_balances.txt"), "a").write(line + "\n")
    print(line)


def report():
    L = ["# Gate 0 report (PROTOCOL.md, section 2)", ""]
    # drift: rerun vs T9 cache
    L += ["## Drift on 100 dev records", "", "| Agent | rerun ok | agree with T9 cache | changed records |", "|---|---|---|---|"]
    verdict = {}
    for new, old, need in (("first_gate0", "first", 95), ("c2_gate0", "c2_second", 85)):
        agree = n = 0
        changed = []
        for d in load_reviews("gate0"):
            a, b = decisions(new, d["topic"], d["records"]), decisions(old, d["topic"], d["records"])
            for p in d["records"]:
                if a[p] in OK and b[p] in OK:
                    n += 1
                    agree += a[p] == b[p]
                    if a[p] != b[p]:
                        changed.append(f"{d['topic']}/{p}: {b[p]}->{a[p]}")
        verdict[new] = (agree, n, need)
        L.append(f"| {new} | {n}/100 | {agree}/{n} (threshold {need}) | {'; '.join(changed) or '-'} |")
    L += ["", "## Intervention smoke test", "",
          "| Review | agent | parse ok | include rate, random candidates | include rate, TA-eligible |", "|---|---|---|---|---|"]
    parse_ok = parse_n = 0
    reasons = []
    for d in load_reviews("smoke"):
        for agent in ("first", "c2_second"):
            dec = decisions(agent, d["topic"], d["records"])
            ok = [p for p in d["records"] if dec[p] in OK]
            parse_ok += len(ok)
            parse_n += len(d["records"])
            rnd = [p for p in d["random_sample"] if dec[p] in OK]
            el = [p for p in d["eligible"] if dec[p] in OK]
            L.append(f"| {d['topic']} | {agent} | {len(ok)}/{len(d['records'])} | "
                     f"{sum(dec[p] == 'include' for p in rnd)}/{len(rnd)} | {sum(dec[p] == 'include' for p in el)}/{len(el)} |")
            for p in d["records"]:
                f = os.path.join(ROOT, "cache", agent, f"{d['topic']}_{p}.json")
                if os.path.exists(f):
                    o = json.load(open(f))
                    if o.get("status") == "ok":
                        reasons.append((d["topic"], agent, p, o["decision"], o["reason"]))
    L += ["", f"Parse success: {parse_ok}/{parse_n} = {100 * parse_ok / parse_n:.1f}% (threshold 98%)", "",
          "## Ten stated reasons (seed 2026)", ""]
    for t, agent, p, dec, why in random.Random(SEED).sample(reasons, min(10, len(reasons))):
        L.append(f"- {t} / {agent} / PMID {p}: **{dec}**. {why}")
    L += ["", "## Verdict", ""]
    for k, (agree, n, need) in verdict.items():
        L.append(f"- {k}: {'PASS' if agree >= need else 'FAIL'} ({agree}/{n})")
    L.append(f"- smoke parse: {'PASS' if parse_ok >= 0.98 * parse_n else 'FAIL'}")
    open(os.path.join(OUT, "gate0_report.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"--prepare": prepare, "--balance": balance, "--report": report}[sys.argv[1]]()
