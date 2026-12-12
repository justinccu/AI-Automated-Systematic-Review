"""Check every extraction quote appears verbatim (whitespace- and hyphenation-normalized) in its full text.

Usage:  python3 scripts/check_quotes.py
Output: quote_checks.csv; prints a summary and any failures.
"""
import csv, json, re


def norm(s):
    s = s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl")
    s = re.sub(r"-\s+", "", s)            # line-break hyphenation
    return re.sub(r"\s+", " ", s).strip().lower()


rows, ok = [], 0
for line in open("extraction.jsonl"):
    r = json.loads(line)
    try:
        text = norm(open(f"fulltext_txt/{r['record_id']}.txt", errors="ignore").read())
    except FileNotFoundError:
        text = ""
    for q in r["quotes"]:
        hit = norm(q) in text
        ok += hit
        rows.append([r["paper_id"], r["record_id"], hit, q])
with open("quote_checks.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["paper_id", "record_id", "verbatim_found", "quote"]); w.writerows(rows)
print(f"{ok}/{len(rows)} quotes found verbatim")
for r in rows:
    if not r[2]:
        print("NOT FOUND", r[0], r[3][:100])
