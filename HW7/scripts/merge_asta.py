"""Merge an Asta export into records_dedup.csv without renumbering existing records (protocol §4).

Usage:  python3 scripts/merge_asta.py asta/A1.json A1
Matching: S2 CorpusId first, then normalized title. Matches get the source tag appended;
new records get the next free record_id. Asta records are not passed through the strict filter.
"""
import csv, json, re, sys

csv.field_size_limit(10**8)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


path, tag = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open("records_dedup.csv")))
fields = list(rows[0].keys())
by_cid = {r["corpus_id"]: r for r in rows if r["corpus_id"]}
by_title = {norm(r["title"]): r for r in rows}
next_id = max(int(r["record_id"][1:]) for r in rows) + 1
papers = json.load(open(path))["papers"]
matched = new = 0
seen = set()
for p in papers:
    cid, t = str(p.get("corpusId") or ""), p.get("title") or ""
    key = cid or norm(t)
    if key in seen:
        continue
    seen.add(key)
    r = by_cid.get(cid) or by_title.get(norm(t))
    if r:
        srcs = set(r["found_in_sources"].split(";"))
        srcs.add(tag)
        r["found_in_sources"] = ";".join(sorted(srcs))
        matched += 1
    else:
        rows.append({"record_id": f"R{next_id:04d}", "found_in_sources": tag, "corpus_id": cid, "arxiv_id": "", "doi": "",
                     "title": t.strip(), "year": p.get("year") or "", "publication_date": "", "venue": p.get("venue") or "",
                     "citation_count": "", "abstract": (p.get("abstract") or "").replace("\n", " ")})
        next_id += 1
        new += 1
with open("records_dedup.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(f"{tag}: {len(papers)} returned, {len(seen)} unique, {matched} already in records, {new} new -> {len(rows)} records")
