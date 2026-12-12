"""T11 round 2: label-free review features from the papers a screener must read (PROTOCOL_T11_round2.md, v3, section 3).

Each review is described by its 50 random candidates (drawn without labels) and its own metadata. Paper features
F1-F12 use only complete records (non-empty title, abstract of at least 50 words); F13-F16 are review-level. No label,
included study, agent decision or escape value is read here. The degeneracy rule (section 3.4) is applied and printed.

Usage: python -I scripts/paper_features.py   -> outputs/t11_r2_features.json (features + distribution summary)
"""
import json
import math
import os
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402

MIN_WORDS, LOW_COVERAGE, DEGENERATE = 50, 20, 8
STOP = {"HIV", "DNA", "RNA", "MRI", "CT", "PET", "COPD", "USA", "UK", "ICU", "RCT"}
ACRONYM = re.compile(r"\b[A-Z0-9-]{3,}\b")
SECONDARY = re.compile(r"secondary analys|post[- ]hoc|subgroup|sub-?study|ancillary|follow[- ]up|long[- ]term|extension|"
                       r"pooled analys|re-?analys|exploratory analys", re.I)
HEADING = re.compile(r"\b(background|objectives?|methods?|results?|conclusions?|purpose|design|setting|participants|"
                     r"interventions?|measurements)\s*:", re.I)
RESULTS = re.compile(r"\d+(\.\d+)? ?%|\bp ?[<=>] ?0?\.\d|95 ?% ?ci|confidence interval|sensitivity|specificity|odds ratio|"
                     r"hazard ratio|relative risk|risk ratio|mean difference", re.I)
DESIGN = re.compile(r"randomi[sz]ed|cohort|case[- ]control|cross[- ]sectional|prospective|retrospective|consecutive", re.I)
NONPRIMARY = ("Review", "Editorial", "Comment", "Letter", "Guideline")
TRIAL = ("Randomized Controlled Trial", "Clinical Trial")
NAMES = {
    "F1": "median title length (words)", "F2": "share of titles with a colon", "F3": "share of titles with a trial acronym",
    "F4": "share of titles signalling a secondary report", "F5": "median abstract length (words)",
    "F6": "share of structured abstracts", "F7": "share reporting results in the abstract",
    "F8": "share stating a design", "F9": "share with secondary-report wording in the abstract",
    "F10": "share of non-primary publication types", "F11": "share of trial publication types",
    "F12": "median review year - paper year", "F13": "share of probe records complete", "F14": "review year",
    "F15": "review type (DTA = 1)", "F16": "log number of candidates"}


def has_acronym(title):
    return any(sum(ch.isupper() for ch in tok) >= 3 and tok not in STOP for tok in ACRONYM.findall(title))


def review_features(u, ab):
    recs = [ab[p] for p in u["random_sample"]]
    comp = [r for r in recs if (r["title"] or "").strip() and len((r["abstract"] or "").split()) >= MIN_WORDS]
    share = lambda f: float(np.mean([f(r) for r in comp])) if comp else math.nan
    ptype = lambda r, names: any(any(n in t for n in names) for t in (r.get("pub_types") or []))
    years = [u["date_year"] - int(r["year"]) for r in comp if str(r.get("year") or "").isdigit()]
    f = {
        "F1": float(np.median([len(r["title"].split()) for r in comp])) if comp else math.nan,
        "F2": share(lambda r: ":" in r["title"]),
        "F3": share(lambda r: has_acronym(r["title"])),
        "F4": share(lambda r: bool(SECONDARY.search(r["title"]))),
        "F5": float(np.median([len(r["abstract"].split()) for r in comp])) if comp else math.nan,
        "F6": share(lambda r: len({m.lower() for m in HEADING.findall(r["abstract"])}) >= 2),
        "F7": share(lambda r: bool(RESULTS.search(r["abstract"]))),
        "F8": share(lambda r: bool(DESIGN.search(r["abstract"]))),
        "F9": share(lambda r: bool(SECONDARY.search(r["abstract"]))),
        "F10": share(lambda r: ptype(r, NONPRIMARY)),
        "F11": share(lambda r: ptype(r, TRIAL)),
        "F12": float(np.median(years)) if years else math.nan,
        "F13": len(comp) / len(recs),
        "F14": float(u["date_year"]),
        "F15": 1.0 if u["type"] == "DTA" else 0.0,
        "F16": math.log(u["n_candidates"]),
    }
    return f, len(comp)


def main():
    units = load_reviews("t10")
    ab = json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    feats, n_comp = {}, {}
    for u in units:
        feats[u["topic"]], n_comp[u["topic"]] = review_features(u, ab)
    keys = list(NAMES)
    summary, dropped = {}, []
    for k in keys:
        v = np.array([feats[t][k] for t in feats], float)
        ok = v[~np.isnan(v)]
        mode_count = Counter(np.round(ok, 6)).most_common(1)[0][1]
        differ = len(ok) - mode_count
        summary[k] = {"name": NAMES[k], "n": int(len(ok)), "min": float(ok.min()), "p25": float(np.percentile(ok, 25)),
                      "median": float(np.median(ok)), "p75": float(np.percentile(ok, 75)), "max": float(ok.max()),
                      "mean": float(ok.mean()), "sd": float(ok.std()), "n_differ_from_mode": int(differ)}
        if differ < DEGENERATE:
            dropped.append(k)
    flagged = sorted(t for t, n in n_comp.items() if n < LOW_COVERAGE)
    json.dump({"features": feats, "n_complete": n_comp, "summary": summary, "dropped_degenerate": dropped,
               "low_coverage_reviews": flagged}, open(os.path.join(OUT, "t11_r2_features.json"), "w"), indent=1)
    nc = np.array(list(n_comp.values()))
    print(f"complete records per review (of 50): median {np.median(nc):.0f}, min {nc.min()}, max {nc.max()}; "
          f"reviews with < {LOW_COVERAGE}: {len(flagged)} {flagged}")
    print(f"{'':4} {'feature':52} {'min':>7} {'p25':>7} {'median':>7} {'p75':>7} {'max':>7} {'differ':>6}")
    for k in keys:
        s = summary[k]
        print(f"{k:4} {s['name']:52} {s['min']:7.2f} {s['p25']:7.2f} {s['median']:7.2f} {s['p75']:7.2f} {s['max']:7.2f} "
              f"{s['n_differ_from_mode']:6d}")
    print("dropped by the degeneracy rule:", dropped or "none")
    V = np.array([[feats[t][k] for k in keys] for t in feats], float)
    V = np.where(np.isnan(V), np.nanmedian(V, 0), V)
    C = np.corrcoef(V.T)
    pairs = sorted(((abs(C[i, j]), keys[i], keys[j], C[i, j]) for i in range(len(keys)) for j in range(i + 1, len(keys))), reverse=True)
    print("most correlated feature pairs (label-free):", "; ".join(f"{a}-{b} {c:+.2f}" for _, a, b, c in pairs[:6]))


if __name__ == "__main__":
    main()
