"""Print one screening batch in random order: python3 scripts/show_batch.py <start> <n>  (1-based order)."""
import csv, sys
csv.field_size_limit(10**8)
recs = {r["record_id"]: r for r in csv.DictReader(open("records_dedup.csv"))}
order = [r["record_id"] for r in csv.DictReader(open("screening_order.csv"))]
s, n = int(sys.argv[1]), int(sys.argv[2])
for rid in order[s - 1:s - 1 + n]:
    r = recs[rid]
    print(f'{rid}|{r["year"]}|{r["title"]}|{r["abstract"][:700]}')
