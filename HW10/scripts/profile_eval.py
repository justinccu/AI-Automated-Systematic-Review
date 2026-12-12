"""T11 ticket 03: held-out evaluation of the frozen round-1 profile bank (PROTOCOL_T11.md, sections 3.6, 5, 6).

For every held-out review, the profile bank is its 19 profile-nearest calibration reviews (z-scores from the
calibration units). Its four-part certificate is computed exactly as in T10 (certify_t10.certificate). Compared with
the T10 banks on the same test reviews: all reviews, same type and embedding-nearest-19. Sensitivity: profile-nearest
29, and a distance-weighted profile bank. Guard: abstain if the mean distance to the 19 neighbours exceeds the 95th
percentile of the same leave-one-out quantity over calibration units. Blind-spot analysis on all 80 units.

Usage: python -I scripts/profile_eval.py   (after profile_bank.py --s1) -> outputs/t11_round1_heldout.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank_study import bound as t10_bound, embeddings, weighted_upper  # noqa: E402
from certify_t10 import TAU, certificate, conformal_upper, cp_interval, pct  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from profile_bank import FEATURES, nearest, ranks, zscore  # noqa: E402
from reviews import load_reviews  # noqa: E402

PAIRS = ("C2", "C1", "C3")
SPLITS = ["time", "type", "time_dta", "time_intervention"]
BANKS = ["profile19", "profile29", "profile_weighted", "profile19_guard", "all", "type", "embed19"]


def guard_threshold(cal, Z):
    loo = [np.mean([d for d, _ in nearest(c, cal, Z)]) for c in cal]
    return float(np.percentile(loo, 95))


def unit_result(bank_name, t, cal, rows, Z, E, pair, thr):
    """Returns (U or None if abstain, decision, certified-quantity value) for one held-out review."""
    rate = lambda ts: [rows[c]["pairs"][pair]["r"] for c in ts]  # noqa: E731
    if bank_name in ("all", "type", "embed19"):
        U = t10_bound({"embed19": "near"}.get(bank_name, bank_name), t, cal, rows, E, pair)
        if U is None:
            return None, "abstain", None
        bank = cal if bank_name == "all" else [c for c in cal if rows[c]["type"] == rows[t]["type"]]
        if bank_name == "embed19":
            bank = sorted(cal, key=lambda c: -float(E[t] @ E[c]))[:19]
        c = certificate([rows[x] for x in bank], pair)
        return c["U"], c["decision"], c
    nb = nearest(t, cal, Z, 29 if bank_name == "profile29" else 19)
    if bank_name == "profile19_guard" and np.mean([d for d, _ in nb]) > thr:
        return None, "abstain", None
    if bank_name == "profile_weighted":
        d = np.array([float(np.linalg.norm(Z[t] - Z[x])) for x in cal])
        pd = [float(np.linalg.norm(Z[a] - Z[b])) for i, a in enumerate(cal) for b in cal[i + 1:]]
        w = np.exp(-d / float(np.median(pd)))
        return weighted_upper(np.array(rate(cal)), w), "n/a", None
    c = certificate([rows[x] for _, x in nb], pair)
    return c["U"], c["decision"], c


def summarize(recs, tau=TAU):
    """recs: list of (U or None, decision, r, e1)."""
    issued = [x for x in recs if x[0] is not None]
    cov = sum(r <= U for U, _, r, _ in issued)
    cert = [(d, r, e1) for U, d, r, e1 in issued if d in ("dual", "single")]
    unsafe = sum((r if d == "dual" else e1) > tau for d, r, e1 in cert)
    return {"n": len(recs), "abstained": len(recs) - len(issued), "covered": cov,
            "coverage": cov / len(issued) if issued else math.nan,
            "ci95": cp_interval(cov, len(issued)) if issued else None,
            "median_U": float(np.median([U for U, *_ in issued])) if issued else math.nan,
            "certified": len(cert), "certified_unsafe": unsafe,
            "failures": [t for t in []]}


def main():
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    P = json.load(open(os.path.join(OUT, "t11_profiles.json")))["profiles"]
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    E = embeddings(load_reviews("t10"))
    res = {"fixed": {}, "random50": {}}
    for pair in PAIRS:
        res["fixed"][pair] = {}
        for name in SPLITS:
            cal = [t for t in splits[name]["calibration"] if not math.isnan(rows[t]["pairs"][pair]["r"])]
            test = [t for t in splits[name]["test"] if not math.isnan(rows[t]["pairs"][pair]["r"])]
            Z = zscore(P, cal)
            thr = guard_threshold(cal, Z)
            res["fixed"][pair][name] = {}
            for b in BANKS:
                recs, fails = [], []
                for t in test:
                    U, d, _ = unit_result(b, t, cal, rows, Z, E, pair, thr)
                    r, e1 = rows[t]["pairs"][pair]["r"], rows[t]["pairs"][pair]["e1"]
                    recs.append((U, d, r, e1))
                    if U is not None and r > U:
                        fails.append(t)
                s = summarize(recs)
                s["failures"] = fails
                if b == "profile19_guard":
                    ab = [t for t in test if unit_result(b, t, cal, rows, Z, E, pair, thr)[0] is None]
                    allfail = [t for t in test if rows[t]["pairs"][pair]["r"] > conformal_upper(
                        [rows[c]["pairs"][pair]["r"] for _, c in nearest(t, cal, Z)])]
                    s["guard"] = {"abstained": ab, "profile19_failures": allfail,
                                  "failures_among_abstained": sorted(set(ab) & set(allfail))}
                res["fixed"][pair][name][b] = s
        acc = {b: [] for b in ("profile19", "all", "embed19")}
        wid = {b: [] for b in acc}
        for sp in splits["random"][:50]:
            cal = [t for t in sp["calibration"] if not math.isnan(rows[t]["pairs"][pair]["r"])]
            test = [t for t in sp["test"] if not math.isnan(rows[t]["pairs"][pair]["r"])]
            Z = zscore(P, cal)
            for b in acc:
                recs = []
                for t in test:
                    U, d, _ = unit_result(b, t, cal, rows, Z, E, pair, math.inf)
                    recs.append((U, d, rows[t]["pairs"][pair]["r"], rows[t]["pairs"][pair]["e1"]))
                s = summarize(recs)
                acc[b].append(s["coverage"])
                wid[b].append(s["median_U"])
        res["random50"][pair] = {b: {"mean_coverage": float(np.mean(acc[b])), "p2.5": float(np.percentile(acc[b], 2.5)),
                                     "p97.5": float(np.percentile(acc[b], 97.5)), "median_U": float(np.median(wid[b]))}
                                 for b in acc}
    # blind-spot analysis: probe-set unanimity against r, all 80 units (C2)
    ts = sorted(rows)
    r = np.array([rows[t]["pairs"]["C2"]["r"] for t in ts])
    unan = np.array([1 - P[t][FEATURES.index("P6 not unanimous (3 agents)")] for t in ts])
    dis = np.array([P[t][FEATURES.index("P4 disagree first-c2")] for t in ts])
    hard = r > TAU
    res["blind_spot"] = {"spearman_unanimity_r": float(np.corrcoef(ranks(unan), ranks(r))[0, 1]),
                         "spearman_disagreement_r": float(np.corrcoef(ranks(dis), ranks(r))[0, 1]),
                         "mean_unanimity_hard": float(unan[hard].mean()), "mean_unanimity_safe": float(unan[~hard].mean()),
                         "n_hard": int(hard.sum()), "n_safe": int((~hard).sum())}
    s2 = res["fixed"]["C2"]["time"]["profile19"]
    res["criteria"] = {"S2_coverage_ge_90": bool(s2["coverage"] >= 0.9),
                       "S3_median_U_below_all": bool(s2["median_U"] < res["fixed"]["C2"]["time"]["all"]["median_U"]),
                       "S3_any_certificate_none_unsafe": bool(s2["certified"] > 0 and s2["certified_unsafe"] == 0)}
    json.dump(res, open(os.path.join(OUT, "t11_round1_heldout.json"), "w"), indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))
    write_md(res)


def write_md(res):
    L = ["# T11 round 1, held-out evaluation of the frozen profile bank (S2-S4)", "",
         f"Covered = r <= U; certified = decision dual/single at tau {TAU:.0%}. Bank sizes: profile19 = 19 "
         "profile-nearest calibration reviews; embed19 = T10 embedding-nearest 19.", ""]

    def cell(s):
        if math.isnan(s["coverage"]):
            return f"abstain all ({s['n']})"
        return (f"{s['covered']}/{s['n'] - s['abstained']} = {s['coverage']:.0%} [{s['ci95'][0]:.0%}, {s['ci95'][1]:.0%}]; "
                f"U {pct(s['median_U'])}; abst {s['abstained']}; cert {s['certified']} ({s['certified_unsafe']} unsafe)"
                + (f"; fails {', '.join(s['failures'])}" if s["failures"] else ""))
    for pair in PAIRS:
        L += [f"## {pair}", "", "| Bank | " + " | ".join(SPLITS) + " |", "|---|" + "---|" * len(SPLITS)]
        for b in BANKS:
            L.append(f"| {b} | " + " | ".join(cell(res["fixed"][pair][s][b]) for s in SPLITS) + " |")
        R = res["random50"][pair]
        L += ["", "Random splits (first 50): " + "; ".join(
            f"{b} {R[b]['mean_coverage']:.1%} [{R[b]['p2.5']:.0%}, {R[b]['p97.5']:.0%}], U {pct(R[b]['median_U'])}" for b in R), ""]
    g = res["fixed"]["C2"]["time"]["profile19_guard"]["guard"]
    L += ["## Guard (C2, time split)", "",
          f"Abstained: {', '.join(g['abstained']) or 'none'}; profile19 failures: {', '.join(g['profile19_failures']) or 'none'}; "
          f"failures among abstained: {', '.join(g['failures_among_abstained']) or 'none'}", ""]
    B = res["blind_spot"]
    L += ["## Blind-spot analysis (all 80 units, C2)", "",
          f"Spearman(probe-set unanimity of 3 agents, r) = {B['spearman_unanimity_r']:+.2f}; "
          f"Spearman(first-vs-Kimi disagreement, r) = {B['spearman_disagreement_r']:+.2f}",
          f"Mean unanimity: reviews with r > 5% ({B['n_hard']}) {B['mean_unanimity_hard']:.1%} vs r <= 5% ({B['n_safe']}) "
          f"{B['mean_unanimity_safe']:.1%}", "", "## Criteria (C2, time split)", ""]
    L += [f"- {k}: {'MET' if v else 'NOT met'}" for k, v in res["criteria"].items()]
    open(os.path.join(OUT, "t11_round1_heldout.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
