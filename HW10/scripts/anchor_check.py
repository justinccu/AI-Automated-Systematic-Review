"""T11: simulated anchor (seed) study check (PROTOCOL_T11.md, 2026-12-10, exploratory).

k included studies of a review are treated as anchors that the team already knows. Anchor misses (both agents exclude)
flag the review as harder than the bank. Measures: detection of unsafe reviews (r on non-anchor studies > 5%) and a
Mondrian certificate that bounds escape among unflagged reviews using unflagged bank reviews.

Usage: python -I scripts/anchor_check.py   -> outputs/t11_anchor_check.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import conformal_upper  # noqa: E402
from common import OUT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import decisions  # noqa: E402

SEED, DRAWS, MDRAWS, TAU, KS = 2026, 1000, 200, 0.05, (3, 5, 10)


def miss_flags():
    """{topic: array of 0/1, one per included study: 1 = both agents exclude}."""
    out = {}
    for u in load_reviews("t10"):
        t, inc = u["topic"], list(u["included"])
        d1, d2 = decisions("first", t, inc), decisions("c2_second", t, inc)
        out[t] = np.array([int(d1[p] == "exclude" and d2[p] == "exclude") for p in inc])
    return out


def threshold(k, p0, level=0.10):
    for c in range(1, k + 1):
        tail = sum(math.comb(k, j) * p0 ** j * (1 - p0) ** (k - j) for j in range(c, k + 1))
        if tail <= level:
            return c
    return k + 1


def main():
    M = miss_flags()
    res = {}
    L = ["# T11: simulated anchor-study check (k random included studies known to the team)", "",
         f"Unsafe = escape on the non-anchor included studies > {TAU:.0%}. Rule (a): any anchor missed. Rule (b): anchor misses >= c, "
         "the smallest count with binomial tail <= 10% under the leave-one-out pooled bank escape. Detection over "
         f"{DRAWS} draws; Mondrian certificate over {MDRAWS} draws.", "",
         "| k | reviews (n >= k+1) | unsafe (mean) | rule | sensitivity | false alarm | PPV | share flagged | unflagged: coverage | unflagged: median U | all-bank median U (same reviews) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in KS:
        ts = sorted(t for t, m in M.items() if len(m) >= k + 1)
        tot_m = sum(M[t].sum() for t in ts); tot_n = sum(len(M[t]) for t in ts)
        p0 = {t: (tot_m - M[t].sum()) / (tot_n - len(M[t])) for t in ts}
        cth = {t: threshold(k, p0[t]) for t in ts}
        rng = np.random.default_rng(SEED + k)
        res[k] = {"n_reviews": len(ts), "c_threshold_median": float(np.median(list(cth.values())))}
        for rule in ("a", "b"):
            sens, fa, ppv, unsafe_n = [], [], [], []
            for _ in range(DRAWS):
                fl, un = [], []
                for t in ts:
                    m = M[t]; idx = rng.permutation(len(m)); a, rest = m[idx[:k]], m[idx[k:]]
                    fl.append(a.sum() >= (1 if rule == "a" else cth[t])); un.append(rest.mean() > TAU)
                fl, un = np.array(fl), np.array(un)
                unsafe_n.append(un.sum())
                if un.sum(): sens.append(fl[un].mean())
                if (~un).sum(): fa.append(fl[~un].mean())
                if fl.sum(): ppv.append(un[fl].mean())
            # Mondrian certificate by flag status
            cov, Uu, Ua, share = [], [], [], []
            for _ in range(MDRAWS):
                fl, rr = [], []
                for t in ts:
                    m = M[t]; idx = rng.permutation(len(m)); a, rest = m[idx[:k]], m[idx[k:]]
                    fl.append(a.sum() >= (1 if rule == "a" else cth[t])); rr.append(rest.mean())
                fl, rr = np.array(fl), np.array(rr)
                share.append(fl.mean())
                for i in np.where(~fl)[0]:
                    bank = [rr[j] for j in range(len(ts)) if j != i and not fl[j]]
                    u = conformal_upper(bank); Uu.append(u); cov.append(rr[i] <= u)
                    Ua.append(conformal_upper([rr[j] for j in range(len(ts)) if j != i]))
            v = {"unsafe_mean": float(np.mean(unsafe_n)), "sensitivity": float(np.mean(sens)), "false_alarm": float(np.mean(fa)),
                 "ppv": float(np.mean(ppv)) if ppv else math.nan, "share_flagged": float(np.mean(share)),
                 "unflagged_coverage": float(np.mean(cov)), "unflagged_median_U": float(np.median(Uu)), "allbank_median_U": float(np.median(Ua))}
            res[k][rule] = v
            lab = "(a) any miss" if rule == "a" else f"(b) >= {res[k]['c_threshold_median']:.0f} misses"
            L.append(f"| {k} | {len(ts)} | {v['unsafe_mean']:.1f} | {lab} | {v['sensitivity']:.0%} | {v['false_alarm']:.0%} | {v['ppv']:.0%} | "
                     f"{v['share_flagged']:.0%} | {v['unflagged_coverage']:.1%} | {100*v['unflagged_median_U']:.1f}% | {100*v['allbank_median_U']:.1f}% |")
    json.dump(res, open(os.path.join(OUT, "t11_anchor_check.json"), "w"), indent=1)
    open(os.path.join(OUT, "t11_anchor_check.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
