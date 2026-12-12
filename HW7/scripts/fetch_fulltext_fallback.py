"""Second-chance full-text retrieval for records the S2/arXiv route missed (fulltext_fetch_log.csv).

Usage:  python3 scripts/fetch_fulltext_fallback.py <record_id> ...
Routes: OpenAlex by DOI (best open-access PDF), then arXiv title search. Appends to fulltext_fetch_log.csv.
"""
import csv, json, re, subprocess, sys, time, urllib.parse, urllib.request

csv.field_size_limit(10**8)
recs = {r["record_id"]: r for r in csv.DictReader(open("records_dedup.csv"))}
UA = {"User-Agent": "course-literature-review-script (python urllib)"}


def get(url, raw=False):
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
    return data if raw else json.loads(data)


def candidates(r):
    urls = []
    if r["doi"]:
        try:
            w = get("https://api.openalex.org/works/doi:" + urllib.parse.quote(r["doi"]))
            for loc in [w.get("best_oa_location") or {}] + (w.get("locations") or []):
                if loc and loc.get("pdf_url"):
                    urls.append(loc["pdf_url"])
        except Exception as e:
            print("  openalex:", e, flush=True)
    try:
        q = urllib.parse.quote(f'ti:"{r["title"][:120]}"')
        xml = get(f"http://export.arxiv.org/api/query?search_query={q}&max_results=3", raw=True).decode()
        for m in re.finditer(r"<entry>.*?<id>http://arxiv.org/abs/([^<]+)</id>.*?<title>(.*?)</title>", xml, re.S):
            if re.sub(r"\W", "", m.group(2).lower())[:40] == re.sub(r"\W", "", r["title"].lower())[:40]:
                urls.append("https://arxiv.org/pdf/" + m.group(1))
    except Exception as e:
        print("  arxiv:", e, flush=True)
    return list(dict.fromkeys(urls))


w = csv.writer(open("fulltext_fetch_log.csv", "a", newline=""))
for rid in sys.argv[1:]:
    status, used = "no_fulltext_source (fallback)", ""
    for u in candidates(recs[rid]):
        try:
            data = get(u, raw=True)
            if data[:4] != b"%PDF":
                status = "not_pdf (fallback)"; continue
            open(f"papers/{rid}.pdf", "wb").write(data)
            subprocess.run(["pdftotext", f"papers/{rid}.pdf", f"fulltext_txt/{rid}.txt"], check=True)
            status, used = "ok (fallback)", u
            break
        except Exception as e:
            status = f"error (fallback): {e}"
    w.writerow([rid, status, used, time.strftime("%Y-%m-%dT%H:%M:%S")])
    print(rid, status, used, flush=True)
    time.sleep(3)
