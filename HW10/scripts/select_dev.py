"""Group overlapping reviews, pick the 10 dev reviews, and draw each review's record samples (T9).

Groups: connected components over pairs with candidate-set Jaccard >= 0.5 or >= 10 shared eligible records; a group
is the exchangeable unit for later splits. Dev reviews come only from singleton groups so no dev review shares studies
with a review that will later be tested. Per dev review we screen
  - every eligible record (all that the escape rate needs),
  - WORKLOAD_N random ineligible records (to estimate workload by reweighting),
  - GUARD_N random candidates regardless of label (an unbiased sample for label-free guard statistics).

Usage: python -I scripts/select_dev.py   -> data/groups.json, data/dev.json
"""
import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HW9  # noqa: E402

SEED = 2026
N_DEV = 10
MIN_ELIG, MAX_ELIG = 10, 150  # MAX_ELIG caps dev cost only; the T10 bank keeps larger reviews
WORKLOAD_N, GUARD_N = 100, 50


def groups(bank):
    parent = {r["topic"]: r["topic"] for r in bank}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for row in csv.DictReader(open(os.path.join(HW9, "data", "overlap.csv"))):
        if float(row["jaccard"]) >= 0.5 or int(row["shared_eligible"]) >= 10:
            parent[find(row["topic_a"])] = find(row["topic_b"])
    out = {}
    for t in parent:
        out.setdefault(find(t), []).append(t)
    return sorted(sorted(g) for g in out.values())


def main():
    bank = json.load(open(os.path.join(HW9, "data", "bank.json")))
    by = {r["topic"]: r for r in bank}
    gs = groups(bank)
    json.dump(gs, open(os.path.join(HW9, "data", "groups.json"), "w"), indent=1)
    print("groups:", len(gs), "| multi-review groups:", [g for g in gs if len(g) > 1])

    pool = sorted(g[0] for g in gs if len(g) == 1 and by[g[0]]["criteria"]
                  and MIN_ELIG <= len(by[g[0]]["eligible"]) <= MAX_ELIG)
    rng = random.Random(SEED)
    dev_ids = sorted(rng.sample(pool, N_DEV))
    print("eligible pool:", len(pool), "| dev:", dev_ids)

    dev = []
    for t in dev_ids:
        r = by[t]
        elig = set(r["eligible"])
        inel = sorted(set(r["candidates"]) - elig)
        rr = random.Random(f"{SEED}-{t}")
        workload = sorted(rr.sample(inel, min(WORKLOAD_N, len(inel))))
        guard = sorted(rr.sample(sorted(r["candidates"]), min(GUARD_N, len(r["candidates"]))))
        records = sorted(elig | set(workload) | set(guard))
        dev.append({"topic": t, "split": r["split"], "title": r["title"], "criteria": r["criteria"],
                    "n_candidates": len(r["candidates"]), "n_eligible": len(elig), "n_ineligible": len(inel),
                    "eligible": sorted(elig), "workload_sample": workload, "guard_sample": guard,
                    "records": records})
        print(f"  {t} cand={len(r['candidates'])} elig={len(elig)} records_to_screen={len(records)}")
    print("total records to screen:", sum(len(d["records"]) for d in dev))
    json.dump(dev, open(os.path.join(HW9, "data", "dev.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
