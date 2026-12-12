"""T11 step C: direct tests of exchangeability (PROTOCOL_T11.md, 2026-12-08; T10 feedback point 4).

For each split and pair, the bank's and the test reviews' combined escapes r are compared with a two-sample KS test
and a rank-sum (Mann-Whitney) test; p-values come from 10,000 permutations of the bank/test labels, because scipy does
not load in this environment and r has many ties at 0. A classifier two-sample test asks whether label-free profiles
(the 14 round-1 features) tell bank from test reviews: ridge-logistic regression, leave-one-out AUC, permutation p
(1,000). For the within-Intervention time split, the time-ordered coverage (19/25) is compared with coverage over
random 10/25 splits of the same 35 Intervention reviews.

Usage: python -I scripts/exchangeability.py   -> outputs/t11_C_exchangeability.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import conformal_upper, pct  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from profile_bank import zscore  # noqa: E402

SEED, PERMS, CPERMS = 2026, 10000, 1000
SPLITS = ["time", "type", "time_dta", "time_intervention"]


def ks(a, b):
    grid = np.unique(np.concatenate([a, b]))
    fa = np.searchsorted(np.sort(a), grid, side="right") / len(a)
    fb = np.searchsorted(np.sort(b), grid, side="right") / len(b)
    return float(np.max(np.abs(fa - fb)))


def ranksum(a, b):
    x = np.concatenate([a, b])
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x))
    ranks[order] = np.arange(1, len(x) + 1)
    for v in np.unique(x):  # mid-ranks for ties
        m = x == v
        ranks[m] = ranks[m].mean()
    u = ranks[:len(a)].sum() - len(a) * (len(a) + 1) / 2
    return float(u / (len(a) * len(b)))  # probability-scale: P(bank r > test r) + 0.5 P(tie)


def perm_p(a, b, stat, rng, two_sided_center=None):
    obs = stat(a, b)
    x = np.concatenate([a, b])
    n = len(a)
    null = []
    for _ in range(PERMS):
        p = rng.permutation(x)
        null.append(stat(p[:n], p[n:]))
    null = np.array(null)
    if two_sided_center is None:
        return obs, float((1 + np.sum(null >= obs)) / (PERMS + 1))
    return obs, float((1 + np.sum(np.abs(null - two_sided_center) >= abs(obs - two_sided_center))) / (PERMS + 1))


def logit_auc(X, y, lam=1.0):
    """Leave-one-out AUC of ridge-logistic regression (Newton steps)."""
    n = len(y)
    scores = np.zeros(n)
    for i in range(n):
        tr = np.arange(n) != i
        A = np.column_stack([np.ones(tr.sum()), X[tr]])
        w = np.zeros(A.shape[1])
        for _ in range(25):
            p = 1 / (1 + np.exp(-A @ w))
            g = A.T @ (p - y[tr]) + lam * np.r_[0, w[1:]]
            H = A.T @ (A * (p * (1 - p))[:, None]) + lam * np.diag(np.r_[0, np.ones(len(w) - 1)])
            w -= np.linalg.solve(H, g)
        scores[i] = np.r_[1, X[i]] @ w
    pos, neg = scores[y == 1], scores[y == 0]
    return float(np.mean([(p > q) + 0.5 * (p == q) for p in pos for q in neg]))


def main():
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    P = json.load(open(os.path.join(OUT, "t11_profiles.json")))["profiles"]
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    res = {"distribution": {}, "classifier": {}, "intervention": {}}
    for pair in ("C2", "C1", "C3"):
        res["distribution"][pair] = {}
        for name in SPLITS:
            a = np.array([rows[t]["pairs"][pair]["r"] for t in splits[name]["calibration"]])
            b = np.array([rows[t]["pairs"][pair]["r"] for t in splits[name]["test"]])
            ksv, ksp = perm_p(a, b, ks, np.random.default_rng(SEED))
            rs, rsp = perm_p(a, b, ranksum, np.random.default_rng(SEED), two_sided_center=0.5)
            res["distribution"][pair][name] = {
                "n_bank": len(a), "n_test": len(b), "mean_r_bank": float(a.mean()), "mean_r_test": float(b.mean()),
                "share_unsafe_bank": float((a > 0.05).mean()), "share_unsafe_test": float((b > 0.05).mean()),
                "share_zero_bank": float((a == 0).mean()), "share_zero_test": float((b == 0).mean()),
                "KS": ksv, "KS_p": ksp, "P(bank>test)": rs, "ranksum_p": rsp}
    for name in SPLITS:
        cal, test = splits[name]["calibration"], splits[name]["test"]
        ts = cal + test
        Z = zscore(P, ts)  # standardise over the union: the classifier asks whether the two sides differ
        X = np.array([Z[t] for t in ts])
        y = np.array([0] * len(cal) + [1] * len(test))
        auc = logit_auc(X, y)
        rng = np.random.default_rng(SEED)
        null = [logit_auc(X, rng.permutation(y)) for _ in range(CPERMS if len(ts) <= 50 else 200)]
        res["classifier"][name] = {"auc_loo": auc, "perm_p": float((1 + np.sum(np.array(null) >= auc)) / (len(null) + 1)),
                                   "n_perm": len(null)}
    # within-Intervention: time-ordered 10 -> 25 against random 10 -> 25 splits of the same reviews
    iv = splits["time_intervention"]
    pool = iv["calibration"] + iv["test"]
    rng = np.random.default_rng(SEED)
    for pair in ("C2", "C1", "C3"):
        r = {t: rows[t]["pairs"][pair]["r"] for t in pool}
        U = conformal_upper([r[t] for t in iv["calibration"]])
        obs = np.mean([r[t] <= U for t in iv["test"]])
        sims = []
        for _ in range(10000):
            p = list(rng.permutation(pool))
            Ur = conformal_upper([r[t] for t in p[:10]])
            sims.append(np.mean([r[t] <= Ur for t in p[10:]]))
        sims = np.array(sims)
        early = np.array([r[t] for t in iv["calibration"]])
        late = np.array([r[t] for t in iv["test"]])
        res["intervention"][pair] = {
            "time_ordered_coverage": float(obs), "U_time_ordered": U, "random_split_mean_coverage": float(sims.mean()),
            "share_random_le_observed": float((sims <= obs + 1e-12).mean()),
            "early_r": sorted(float(x) for x in early), "late_r_nonzero": sorted(float(x) for x in late if x > 0),
            "late_n": len(late), "mean_r_early": float(early.mean()), "mean_r_late": float(late.mean()),
            "share_unsafe_early": float((early > 0.05).mean()), "share_unsafe_late": float((late > 0.05).mean())}
    json.dump(res, open(os.path.join(OUT, "t11_C_exchangeability.json"), "w"), indent=1)
    L = ["# T11 step C: direct tests of exchangeability", "",
         "## 1. Escape distributions, bank against test (permutation p, 10,000)", "",
         "| Pair | Split | n bank / test | mean r bank / test | share r > 5% bank / test | share r = 0 bank / test | KS (p) | P(bank r > test r) (p) |",
         "|---|---|---|---|---|---|---|---|"]
    for pair, D in res["distribution"].items():
        for name, v in D.items():
            L.append(f"| {pair} | {name} | {v['n_bank']} / {v['n_test']} | {pct(v['mean_r_bank'])} / {pct(v['mean_r_test'])} | "
                     f"{pct(v['share_unsafe_bank'])} / {pct(v['share_unsafe_test'])} | {pct(v['share_zero_bank'])} / {pct(v['share_zero_test'])} | "
                     f"{v['KS']:.2f} ({v['KS_p']:.3f}) | {v['P(bank>test)']:.2f} ({v['ranksum_p']:.3f}) |")
    L += ["", "## 2. Can label-free profiles tell bank from test reviews? (leave-one-out AUC, permutation p)", "",
          "| Split | AUC | p |", "|---|---|---|"]
    L += [f"| {k} | {v['auc_loo']:.2f} | {v['perm_p']:.3f} (n perm {v['n_perm']}) |" for k, v in res["classifier"].items()]
    L += ["", "## 3. Within Intervention: earlier (<= 2015, 10) certify later (>= 2016, 25)", "",
          "| Pair | time-ordered coverage (U) | random 10/25 splits: mean coverage | share of random splits with coverage <= observed | mean r early / late | share r > 5% early / late |",
          "|---|---|---|---|---|---|"]
    for pair, v in res["intervention"].items():
        L.append(f"| {pair} | {v['time_ordered_coverage']:.0%} ({pct(v['U_time_ordered'])}) | {v['random_split_mean_coverage']:.1%} | "
                 f"{v['share_random_le_observed']:.3f} | {pct(v['mean_r_early'])} / {pct(v['mean_r_late'])} | "
                 f"{pct(v['share_unsafe_early'])} / {pct(v['share_unsafe_late'])} |")
    v = res["intervention"]["C2"]
    L += ["", f"C2 early r: {', '.join(pct(x) for x in v['early_r'])}",
          f"C2 late r > 0 ({len(v['late_r_nonzero'])} of {v['late_n']}): {', '.join(pct(x) for x in v['late_r_nonzero'])}"]
    open(os.path.join(OUT, "t11_C_exchangeability.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
