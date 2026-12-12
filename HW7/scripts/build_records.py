"""Apply the strict filter, merge all sources, deduplicate, and check seed recall (protocol §5–6).

Usage:  python3 scripts/build_records.py
Inputs: raw_exports/S2_FA1_*.json (Q-A), S2_FB1_*.json (Q-B), S2_SN1_*.json (snowball),
        ../HW5/records_dedup.csv (T5 pool, supplementary), asta/*.json if present
Output: records_dedup.csv (records that enter screening), prisma_counts.json, seed recall printed
"""
import csv, glob, json, re, sys

sys.path.insert(0, "scripts")
from strict_filter import keep, keep_v3

csv.field_size_limit(10**8)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def rec(p, source):
    ids = p.get("externalIds") or {}
    return {"corpus_id": str(ids.get("CorpusId") or ""), "arxiv_id": ids.get("ArXiv") or "", "doi": ids.get("DOI") or "",
            "title": (p.get("title") or "").strip(), "year": p.get("year") or "",
            "publication_date": p.get("publicationDate") or "", "venue": p.get("venue") or "",
            "citation_count": p.get("citationCount") or 0, "abstract": (p.get("abstract") or "").replace("\n", " "),
            "sources": {source}}


counts, identified = {}, []
for family, sid in [("QA", "FA1"), ("QB", "FB1")]:
    data = json.load(open(glob.glob(f"raw_exports/S2_{sid}_*.json")[0]))["data"]
    kept = [p for p in data if keep_v3(p, family)]
    counts[sid] = {"identified": len(data), "removed_by_filter": len(data) - len(kept), "kept": len(kept)}
    identified += [(rec(p, sid), True) for p in kept] + [(rec(p, sid), False) for p in data if p not in kept]

sn = json.load(open(glob.glob("raw_exports/S2_SN1_*.json")[0]))["data"]
counts["SN1"] = {"identified": len(sn), "removed_by_filter": 0, "kept": len(sn)}   # citing papers are topical; no filter
identified += [(rec(p, "SN1"), True) for p in sn]

t5 = list(csv.DictReader(open("../HW5/records_dedup.csv")))
t5_kept = [r for r in t5 if keep_v3(r, "QA") or keep_v3(r, "QB")]
counts["T5pool"] = {"identified": len(t5), "removed_by_filter": len(t5) - len(t5_kept), "kept": len(t5_kept)}
for r in t5_kept:
    identified.append(({"corpus_id": r["corpus_id"], "arxiv_id": r["arxiv_id"], "doi": r["doi"], "title": r["title"],
                        "year": r["year"], "publication_date": r["publication_date"], "venue": "",
                        "citation_count": r["citation_count"], "abstract": r["abstract"], "sources": {"T5pool"}}, True))

for f in sorted(glob.glob("asta/*.json")):           # Asta exports, added when the reviewer provides them
    print("NOTE: Asta file present but not yet parsed:", f)

# Deduplicate kept records: corpus_id first, then normalized title
merged, key_of = {}, {}
for r, k in identified:
    if not k:
        continue
    key = ("c", r["corpus_id"]) if r["corpus_id"] else ("t", norm(r["title"]))
    tkey = ("t", norm(r["title"]))
    key = key_of.get(tkey, key)
    if key in merged:
        merged[key]["sources"] |= r["sources"]
    else:
        merged[key] = r
    key_of[tkey] = key
total_kept = sum(1 for _, k in identified if k)
counts["after_filter_total"] = total_kept
counts["duplicates_removed"] = total_kept - len(merged)
counts["records_to_screen"] = len(merged)

rows = sorted(merged.values(), key=lambda r: (r["publication_date"] or str(r["year"]), r["title"]))
with open("records_dedup.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["record_id", "found_in_sources", "corpus_id", "arxiv_id", "doi", "title", "year", "publication_date",
                "venue", "citation_count", "abstract"])
    for i, r in enumerate(rows, 1):
        w.writerow([f"R{i:04d}", ";".join(sorted(r["sources"])), r["corpus_id"], r["arxiv_id"], r["doi"], r["title"],
                    r["year"], r["publication_date"], r["venue"], r["citation_count"], r["abstract"]])
json.dump(counts, open("prisma_counts.json", "w"), indent=2)
print(json.dumps(counts, indent=2))

# Seed recall: identified (before filter) vs entering screening (after filter + dedup)
all_ids = {r["corpus_id"] for r, _ in identified}
all_titles = {norm(r["title"]) for r, _ in identified}
scr_ids = {r["corpus_id"] for r in merged.values()}
scr_titles = {norm(r["title"]) for r in merged.values()}
hit_id = hit_scr = 0
for s in csv.DictReader(open("seed_set.csv")):
    a = s["corpus_id"] in all_ids or norm(s["title"]) in all_titles
    b = s["corpus_id"] in scr_ids or norm(s["title"]) in scr_titles
    hit_id += a; hit_scr += b
    print(f'{s["seed_id"]} identified={"Y" if a else "-"} to_screen={"Y" if b else "-"}  {s["title"][:70]}')
print(f"seed recall: identified {hit_id}/9, entering screening {hit_scr}/9")
