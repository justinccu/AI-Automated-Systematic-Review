"""Semantic Scholar bulk search for the T7 review (query families Q-A and Q-B, protocol §5).

Usage:  python3 scripts/s2_search.py <search_id> <QA|QB> [--pilot]
Output: raw_exports/[pilot/]S2_<search_id>_<date>.json  (unmodified API results + request metadata)
        --pilot fetches only the first page and prints the reported total, to size a query before freezing it.

Re-running produces a NEW snapshot: the index changes over time.
"""
import datetime, json, sys, time, urllib.parse, urllib.request

LLM = '(LLM | LLMs | "large language model" | "large language models" | "language model" | "language models")'
ROLE = '(judge | judges | evaluator | evaluators | verifier | verifiers | annotator | annotators | "LLM-as-a-judge")'
TRUST = ('("human agreement" | "agreement with human" | "agreement with humans" | "expert agreement" | "inter-rater"'
         ' | "correlated errors" | "error correlation" | calibration | calibrated | conformal | "selective prediction"'
         ' | abstention | abstain | "risk control" | "statistical guarantee" | "meta-evaluation" | "prediction-powered")')
SR = ('("systematic review" | "systematic reviews" | "evidence synthesis" | "abstract screening" | "citation screening"'
      ' | "data extraction" | "risk of bias" | "meta-analysis")')
LLM_SR = '(LLM | LLMs | "large language model" | "large language models" | GPT | ChatGPT)'
CHECK = ('(agreement | kappa | sensitivity | specificity | recall | accuracy | reliability | validation'
         ' | "second reviewer" | "error rate" | "human reviewers")')

QUERIES = {"QA": LLM + " + " + ROLE + " + " + TRUST,   # "+" = AND, "|" = OR (bulk-search syntax)
           "QB": SR + " + " + LLM_SR + " + " + CHECK}
DATES = "2022-01-01:"                                   # protocol IC3; open-ended
FIELDS = "title,abstract,authors,externalIds,year,publicationDate,venue,citationCount,publicationTypes,fieldsOfStudy"
API = "https://api.semanticscholar.org/graph/v1/paper/search/bulk"


def fetch(url):
    for attempt in range(12):            # the free API rate-limits (HTTP 429); back off and retry
        try:
            return json.load(urllib.request.urlopen(url, timeout=90))
        except Exception as e:
            print("  retry:", e, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("giving up on " + url)


def run(search_id, family, pilot):
    params = {"query": QUERIES[family], "publicationDateOrYear": DATES, "fields": FIELDS}
    base = API + "?" + urllib.parse.urlencode(params)
    started = datetime.datetime.now().isoformat(timespec="seconds")
    data, token = [], None
    while True:                          # bulk search returns ≤1000 per page plus a continuation token
        page = fetch(base + ("&token=" + urllib.parse.quote(token) if token else ""))
        data += page["data"]
        token = page.get("token")
        if pilot or not token:
            break
        time.sleep(3)
    meta = {"search_id": search_id, "family": family, "retrieved_at": started, "endpoint": API,
            "params": params, "total_reported": page.get("total"), "n_retrieved": len(data), "pilot": pilot}
    out = f"raw_exports/{'pilot/' if pilot else ''}S2_{search_id}_{started[:10]}.json"
    json.dump({"meta": meta, "data": data}, open(out, "w"))
    print(f"{search_id} {family}: total_reported={page.get('total')} retrieved={len(data)} -> {out}", flush=True)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], "--pilot" in sys.argv)
