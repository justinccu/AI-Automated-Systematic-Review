"""Download full texts for the analytic sample (analysis_sample.csv) or given record ids.

Usage:  python3 scripts/fetch_fulltext.py [record_id ...]
Source priority: arXiv PDF (arXiv ID from records or S2 externalIds) -> S2 openAccessPdf.
Saves papers/<record_id>.pdf and fulltext_txt/<record_id>.txt; appends to fulltext_fetch_log.csv.
A record with no retrievable full text is excluded at full text (code E7) and replaced.
"""
import csv, json, os, subprocess, sys, time, urllib.request

csv.field_size_limit(10**8)
recs = {r["record_id"]: r for r in csv.DictReader(open("records_dedup.csv"))}
ids = sys.argv[1:] or [r["record_id"] for r in csv.DictReader(open("analysis_sample.csv"))]
need = [recs[i]["corpus_id"] for i in ids if recs[i]["corpus_id"]]
s2 = {}
req = urllib.request.Request(
    "https://api.semanticscholar.org/graph/v1/paper/batch?fields=externalIds,openAccessPdf",
    data=json.dumps({"ids": [f"CorpusId:{c}" for c in need]}).encode(), headers={"Content-Type": "application/json"})
for a in range(10):
    try:
        for c, p in zip(need, json.load(urllib.request.urlopen(req, timeout=90))):
            s2[c] = p or {}
        break
    except Exception as e:
        print("S2 retry", e, flush=True); time.sleep(15 * (a + 1))
new_log = not os.path.exists("fulltext_fetch_log.csv")
log = open("fulltext_fetch_log.csv", "a", newline="")
w = csv.writer(log)
if new_log:
    w.writerow(["record_id", "status", "source_url", "fetched_at"])
for rid in ids:
    r = recs[rid]
    info = s2.get(r["corpus_id"], {})
    ax = r["arxiv_id"] or ((info.get("externalIds") or {}).get("ArXiv") or "")
    urls = ([f"https://arxiv.org/pdf/{ax}"] if ax else []) + ([info["openAccessPdf"]["url"]] if (info.get("openAccessPdf") or {}).get("url") else [])
    status, used = "no_fulltext_source", ""
    for u in urls:
        try:
            data = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "course-literature-review-script (python urllib)"}), timeout=90).read()
            if data[:4] != b"%PDF":
                status = "not_pdf"; continue
            open(f"papers/{rid}.pdf", "wb").write(data)
            subprocess.run(["pdftotext", f"papers/{rid}.pdf", f"fulltext_txt/{rid}.txt"], check=True)
            status, used = "ok", u
            break
        except Exception as e:
            status = f"error: {e}"
        time.sleep(2)
    w.writerow([rid, status, used, time.strftime("%Y-%m-%dT%H:%M:%S")]); log.flush()
    print(rid, status, used, flush=True)
    time.sleep(1)
