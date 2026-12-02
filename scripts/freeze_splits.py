"""Freeze the T10 units, record samples and splits before any T10 screening call (see PROTOCOL.md).

Uses only the bank (criteria, types, dates, candidate lists, included-study labels for the >= 1 rule), never an agent
decision. Steps:
  1. Exclusions, in order: T9 dev review; type not DTA/Intervention; no selection criteria; criteria taken from a
     review version newer than its CLEF year; no included study.
  2. Groups of overlapping reviews over all 120 reviews (same rule as T9: Jaccard >= 0.5 or >= 10 shared eligible);
     one representative per group, drawn with seed 2026 among the members that survive step 1. A group that contains
     a dev review is dropped whole, so no test unit shares studies with dev.
  3. Records per unit: every included study + RANDOM_N random candidates (workload and label-free features).
  4. Splits: 200 random 50/50 calibration/test splits; one time split (search year <= 2014 certifies 2015-2018);
     one type split (DTA certifies Intervention); two within-type time splits (DTA <= 2014 -> later;
     Intervention <= 2015 -> later), secondary.

Usage: python -I scripts/freeze_splits.py   -> data/units_t10.json, data/splits_t10.json
"""
import csv
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT  # noqa: E402

SEED, RANDOM_N, N_SPLITS, TIME_CUT = 2026, 50, 200, 2014
CLEF_YEAR = {"clef2017": 2017, "clef2018": 2018, "clef2019": 2019}


def groups(bank):
    parent = {r["topic"]: r["topic"] for r in bank}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for row in csv.DictReader(open(os.path.join(ROOT, "data", "overlap_t10.csv"))):
        if float(row["jaccard"]) >= 0.5 or int(row["shared_eligible"]) >= 10:
            parent[find(row["topic_a"])] = find(row["topic_b"])
    out = {}
    for t in parent:
        out.setdefault(find(t), []).append(t)
    return sorted(sorted(g) for g in out.values())


def exclusion(r, dev):
    if r["topic"] in dev:
        return "dev"
    if r["type"] not in ("DTA", "Intervention"):
        return "type_" + r["type"].lower()
    if not r["criteria"]:
        return "no_criteria"
    if r["criteria"]["year"] > CLEF_YEAR[r["split"]]:
        return "criteria_newer_than_clef"
    if not r["included"]:
        return "no_included"
    return None


def main():
    bank = json.load(open(os.path.join(ROOT, "data", "bank_t10.json")))
    dev = {d["topic"] for d in json.load(open(os.path.join(ROOT, "data", "dev.json")))}
    by = {r["topic"]: r for r in bank}
    why = {r["topic"]: exclusion(r, dev) for r in bank}
    flow = {"reviews": len(bank)}
    for reason in ("dev", "type_prognosis", "type_qualitative", "no_criteria", "criteria_newer_than_clef", "no_included"):
        flow[reason] = sum(v == reason for v in why.values())

    rng = random.Random(SEED)
    units, dropped_members, dev_groups = [], [], 0
    for g in groups(bank):
        if any(t in dev for t in g):
            dev_groups += 1
            continue
        ok = [t for t in g if why[t] is None]
        if not ok:
            continue
        rep = rng.choice(ok)
        dropped_members += [t for t in ok if t != rep]
        r = by[rep]
        rr = random.Random(f"{SEED}-{rep}")
        rand = sorted(rr.sample(r["candidates"], min(RANDOM_N, len(r["candidates"]))))
        units.append({"topic": rep, "group": g, "type": r["type"], "split": r["split"], "date_year": r["date_year"],
                      "n_candidates": len(r["candidates"]), "n_eligible": len(r["eligible"]),
                      "n_included": len(r["included"]), "included": r["included"], "random_sample": rand,
                      "records": sorted(set(r["included"]) | set(rand))})
    flow.update(eligible_reviews=sum(v is None for v in why.values()), groups_with_dev=dev_groups,
                non_representative_members=len(dropped_members), units=len(units),
                units_dta=sum(u["type"] == "DTA" for u in units),
                units_intervention=sum(u["type"] == "Intervention" for u in units),
                records_to_screen=sum(len(u["records"]) for u in units),
                included_studies=sum(u["n_included"] for u in units))

    topics = sorted(u["topic"] for u in units)
    rnd = []
    for i in range(N_SPLITS):
        t = topics[:]
        random.Random(SEED + i).shuffle(t)
        rnd.append({"calibration": sorted(t[: len(t) // 2]), "test": sorted(t[len(t) // 2:])})
    ub = {u["topic"]: u for u in units}
    splits = {
        "random": rnd,
        "time": {"rule": f"date_year <= {TIME_CUT} certifies date_year > {TIME_CUT}",
                 "calibration": [t for t in topics if ub[t]["date_year"] <= TIME_CUT],
                 "test": [t for t in topics if ub[t]["date_year"] > TIME_CUT]},
        "type": {"rule": "DTA certifies Intervention",
                 "calibration": [t for t in topics if ub[t]["type"] == "DTA"],
                 "test": [t for t in topics if ub[t]["type"] == "Intervention"]},
    }
    # within-type time splits separate the effect of time from the effect of review type (secondary results)
    for k, typ, cut in (("time_dta", "DTA", TIME_CUT), ("time_intervention", "Intervention", 2015)):
        own = [t for t in topics if ub[t]["type"] == typ]
        splits[k] = {"rule": f"{typ} only: date_year <= {cut} certifies date_year > {cut}",
                     "calibration": [t for t in own if ub[t]["date_year"] <= cut],
                     "test": [t for t in own if ub[t]["date_year"] > cut]}
    for k in ("time", "type", "time_dta", "time_intervention"):
        s = splits[k]
        s["counts"] = {side: {typ: sum(ub[t]["type"] == typ for t in s[side]) for typ in ("DTA", "Intervention")}
                       for side in ("calibration", "test")}
    json.dump({"flow": flow, "excluded": {t: v for t, v in why.items() if v},
               "non_representative_members": sorted(dropped_members), "units": units},
              open(os.path.join(ROOT, "data", "units_t10.json"), "w"), indent=1)
    json.dump(splits, open(os.path.join(ROOT, "data", "splits_t10.json"), "w"), indent=1)
    digest = hashlib.sha256(open(os.path.join(ROOT, "data", "splits_t10.json"), "rb").read()).hexdigest()
    print(json.dumps(flow, indent=1))
    for k in ("time", "type", "time_dta", "time_intervention"):
        print(k, splits[k]["counts"])
    print("splits_t10.json sha256:", digest)


if __name__ == "__main__":
    main()
