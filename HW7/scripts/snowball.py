"""Forward snowballing (protocol §5): all papers citing the mandatory seeds, as returned on the search date.

Usage:  python3 scripts/snowball.py <search_id> <corpusId> [<corpusId> ...]
Output: raw_exports/S2_<search_id>_<date>.json  (one record per citing paper, with 'cites' = seed corpusIds)
"""
import datetime, json, sys, time, urllib.parse, urllib.request

FIELDS = "title,abstract,authors,externalIds,year,publicationDate,venue,citationCount,publicationTypes,fieldsOfStudy"
API = "https://api.semanticscholar.org/graph/v1/paper/CorpusId:{}/citations"


def fetch(url):
    for attempt in range(12):            # the free API rate-limits (HTTP 429); back off and retry
        try:
            return json.load(urllib.request.urlopen(url, timeout=90))
        except Exception as e:
            print("  retry:", e, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("giving up on " + url)


search_id, seeds = sys.argv[1], sys.argv[2:]
started = datetime.datetime.now().isoformat(timespec="seconds")
by_id = {}
for cid in seeds:
    offset = 0
    while True:
        page = fetch(API.format(cid) + "?" + urllib.parse.urlencode({"fields": FIELDS, "offset": offset, "limit": 1000}))
        for row in page["data"]:
            p = row["citingPaper"]
            key = (p.get("externalIds") or {}).get("CorpusId") or p.get("paperId")
            by_id.setdefault(key, dict(p, cites=[]))["cites"].append(cid)
        print(f"  seed {cid}: offset {offset}, got {len(page['data'])}", flush=True)
        if "next" not in page:
            break
        offset = page["next"]
        time.sleep(3)
    time.sleep(5)
data = list(by_id.values())
meta = {"search_id": search_id, "retrieved_at": started, "endpoint": API, "seeds": seeds, "n_retrieved": len(data)}
out = f"raw_exports/S2_{search_id}_{started[:10]}.json"
json.dump({"meta": meta, "data": data}, open(out, "w"))
print(f"{search_id} snowball from {seeds}: {len(data)} unique citing papers -> {out}", flush=True)
