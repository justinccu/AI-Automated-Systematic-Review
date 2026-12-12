"""Stratified quota sampling of the analytic sample from qualified records (protocol §8, v1.3).

Usage:  python3 scripts/sample_papers.py
Pool:   records screened I or M (screening_ai.csv).
Design: all pool records are put in a random order (seed 2026); records are accepted in that order
        while their period quota and topic-group quota are not yet full. Mandatory papers go first.
Output: sampling_order.csv (full random order with accept/skip flags), analysis_sample.csv (accepted)
"""
import csv, random, re

csv.field_size_limit(10**8)
SEED, TOTAL = 2026, 32
MANDATORY = ["R0073", "R0220"]          # Jung et al. 2025 (task example), Kim et al. 2025 (task citation)


def period(y):
    return "2022-24" if y in ("2022", "2023", "2024") else ("2025" if y == "2025" else "2026")


def topic(r):
    """Coarse keyword group used only for stratification; final coding happens at extraction."""
    t = (r["title"] + " " + r["abstract"]).lower()
    if re.search(r"systematic review|scoping review|meta-analys|risk of bias|risk-of-bias|abstract screening|"
                 r"citation screening|literature screening|data extraction|evidence synthesis", t):
        return "SR"
    if re.search(r"correlated error|error correlation|monoculture|co-failure|effective number|homogeni|"
                 r"shared (error|blind|mistake|failure)|error dependence|correlated failure", t):
        return "RQ2"
    if re.search(r"conformal|guarantee|risk control|prediction-powered|selective prediction|abstain|abstention|"
                 r"calibrat|confidence interval", t):
        return "RQ3"
    return "RQ1"


recs = {r["record_id"]: r for r in csv.DictReader(open("records_dedup.csv"))}
pool = [r["record_id"] for r in csv.DictReader(open("screening_ai.csv")) if r["decision"] in "IM"]
P = {rid: period(recs[rid]["year"]) for rid in pool}
T = {rid: topic(recs[rid]) for rid in pool}


def quotas(labels, minimum):
    """Proportional allocation of TOTAL with per-label minimums (largest remainder)."""
    n = {k: sum(1 for v in labels.values() if v == k) for k in sorted(set(labels.values()))}
    q = {k: max(minimum.get(k, 0), int(TOTAL * c / len(labels))) for k, c in n.items()}
    rem = sorted(n, key=lambda k: TOTAL * n[k] / len(labels) - int(TOTAL * n[k] / len(labels)), reverse=True)
    i = 0
    while sum(q.values()) < TOTAL:
        q[rem[i % len(rem)]] += 1; i += 1
    while sum(q.values()) > TOTAL:                       # trim the largest stratum if minimums overshoot
        k = max(q, key=lambda k: q[k] - minimum.get(k, 0)); q[k] -= 1
    return n, q


nP, qP = quotas(P, {"2022-24": 6})
nT, qT = quotas(T, {"SR": 5, "RQ1": 5, "RQ2": 5, "RQ3": 5})
order = [r for r in pool if r not in MANDATORY]
random.Random(SEED).shuffle(order)
order = MANDATORY + order
cP = {k: 0 for k in qP}; cT = {k: 0 for k in qT}
rows, sample = [], []
for i, rid in enumerate(order, 1):
    ok = len(sample) < TOTAL and cP[P[rid]] < qP[P[rid]] and cT[T[rid]] < qT[T[rid]]
    if ok:
        sample.append(rid); cP[P[rid]] += 1; cT[T[rid]] += 1
    rows.append([i, rid, P[rid], T[rid], "mandatory" if rid in MANDATORY else ("sampled" if ok else "")])
# Fallback pass: if the joint quotas leave slots unfilled (a period's remaining topics are exhausted),
# fill them in the same random order with the period quota kept and the topic quota relaxed.
for row in rows:
    if len(sample) >= TOTAL:
        break
    rid = row[1]
    if rid not in sample and cP[P[rid]] < qP[P[rid]]:
        sample.append(rid); cP[P[rid]] += 1; cT[T[rid]] += 1; row[4] = "sampled (topic quota relaxed)"
with open("sampling_order.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["order", "record_id", "period", "topic_group", "status"]); w.writerows(rows)
with open("analysis_sample.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["paper_id", "record_id", "period", "topic_group", "year", "title", "found_in_sources", "corpus_id", "arxiv_id"])
    for j, rid in enumerate(sample, 1):
        r = recs[rid]
        w.writerow([f"P{j:02d}", rid, P[rid], T[rid], r["year"], r["title"], r["found_in_sources"], r["corpus_id"], r["arxiv_id"]])
print("pool by period", nP, "quota", qP, "got", cP)
print("pool by topic", nT, "quota", qT, "got", cT)
print("sampled", len(sample))
