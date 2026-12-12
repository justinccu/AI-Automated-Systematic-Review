"""T11: does agreement-on-the-line (Baek et al., NeurIPS 2022) predict our agents' accuracy on new reviews?

ALine-S (their Sec. 4, eqs. 3-4): fit probit(agreement on new data) = a * probit(agreement on bank) + b over agent pairs,
then predict each agent's new-data accuracy as Phi(a * probit(bank accuracy) + b). Only the bank needs labels.
Agents: DeepSeek t=0, DeepSeek t=0.6, Kimi (3 agents, 3 pairs; the paper uses tens of models). Records: each review's 50
random candidates; label = final inclusion. Cached decisions only, no API calls.
  - pooled shifts: time split and type split (bank = calibration reviews, new = test reviews);
  - per review: leave-one-review-out (bank = the other 79 reviews, new = one review's random candidates);
  - two record sets: all candidates (overall accuracy) and, label-free by prediction, candidates the first agent
    excluded (accuracy there = 1 - false omission rate, the per-predicted-class version escape needs).
Baseline: assume no shift (new accuracy = bank accuracy). Built-in check: residual of the 3-point probit fit.

Usage: python -I scripts/agl_check.py   -> outputs/t11_agl_check.{json,md}
"""
import json
import os
import sys
from statistics import NormalDist

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank_study import ranks  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import decisions  # noqa: E402

AGENTS = ("first", "c1_second", "c2_second")
NAMES = {"first": "DeepSeek t=0", "c1_second": "DeepSeek t=0.6", "c2_second": "Kimi"}
PAIRS = [(0, 1), (0, 2), (1, 2)]
N = NormalDist()


def records(units):
    """{topic: array rows (y, d_first, d_c1, d_c2)} on the random candidates, 1 = include."""
    out = {}
    for u in units:
        t, inc = u["topic"], set(u["included"])
        d = {a: decisions(a, t, u["random_sample"]) for a in AGENTS}
        R = [[p in inc] + [d[a][p] == "include" for a in AGENTS] for p in u["random_sample"]
             if all(d[a][p] in ("include", "exclude") for a in AGENTS)]
        out[t] = np.array(R, int)
    return out


def subset(R, kind):
    return R if kind == "all" else R[R[:, 1] == 0]  # 'first excluded': chosen from predictions only


def probit(p, n):
    eps = 0.5 / max(n, 1)
    return N.inv_cdf(min(max(p, eps), 1 - eps))


def stats(R):
    acc = [float(np.mean(R[:, 1 + i] == R[:, 0])) for i in range(3)]
    agr = [float(np.mean(R[:, 1 + i] == R[:, 1 + j])) for i, j in PAIRS]
    return acc, agr, len(R)


def aline(bank, new):
    (acc_b, agr_b, nb), (acc_n, agr_n, nn) = stats(bank), stats(new)
    x = np.array([probit(v, nb) for v in agr_b])
    y = np.array([probit(v, nn) for v in agr_n])
    A = np.column_stack([x, np.ones(3)])
    (a, b), *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = float(np.sqrt(np.mean((A @ [a, b] - y) ** 2)))
    pred = [N.cdf(a * probit(v, nb) + b) for v in acc_b]
    return {"acc_bank": acc_b, "acc_new": acc_n, "pred": pred, "a": float(a), "b": float(b), "resid": resid, "n_new": nn}


def main():
    units = load_reviews("t10")
    R = records(units)
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    res = {"pooled": {}, "per_review": {}}
    L = ["# T11: agreement-on-the-line (ALine-S) on our agents", "",
         "Accuracy against final inclusion on each review's 50 random candidates. 'First excluded' = candidates the first "
         "agent excluded (chosen label-free); accuracy there = 1 - false omission rate. Error = |predicted - true| in "
         "percentage points; baseline = bank accuracy (assume no shift).", ""]
    for kind, label in (("all", "all candidates"), ("excl", "first excluded")):
        L += [f"## {label}", "", "| Shift | agent | bank acc | true new acc | ALine-S pred | baseline error | ALine error | fit residual |",
              "|---|---|---|---|---|---|---|---|"]
        for name in ("time", "type"):
            bank = subset(np.vstack([R[t] for t in splits[name]["calibration"]]), kind)
            new = subset(np.vstack([R[t] for t in splits[name]["test"]]), kind)
            o = aline(bank, new)
            res["pooled"][f"{kind}|{name}"] = o
            for i, a in enumerate(AGENTS):
                L.append(f"| {name} | {NAMES[a]} | {100 * o['acc_bank'][i]:.2f}% | {100 * o['acc_new'][i]:.2f}% | "
                         f"{100 * o['pred'][i]:.2f}% | {100 * abs(o['acc_bank'][i] - o['acc_new'][i]):.2f} | "
                         f"{100 * abs(o['pred'][i] - o['acc_new'][i]):.2f} | {o['resid']:.3f} |")
        # leave one review out
        eb, ea, rs, ae, worst = [], [], [], [], []
        for t in R:
            bank = subset(np.vstack([R[s] for s in R if s != t]), kind)
            new = subset(R[t], kind)
            if len(new) < 5:
                continue
            o = aline(bank, new)
            e_base = np.mean([abs(o["acc_bank"][i] - o["acc_new"][i]) for i in range(3)])
            e_al = np.mean([abs(o["pred"][i] - o["acc_new"][i]) for i in range(3)])
            eb.append(e_base); ea.append(e_al); rs.append(o["resid"]); ae.append(t)
        eb, ea, rs = map(np.array, (eb, ea, rs))
        top = rs >= np.percentile(rs, 80)
        res["per_review"][kind] = {"n_reviews": len(ea), "mae_baseline": float(eb.mean()), "mae_aline": float(ea.mean()),
                                   "aline_better_share": float(np.mean(ea < eb)),
                                   "spearman_resid_error": float(np.corrcoef(ranks(rs), ranks(ea))[0, 1]),
                                   "mae_aline_flagged_top20pct_resid": float(ea[top].mean()),
                                   "mae_aline_rest": float(ea[~top].mean())}
        v = res["per_review"][kind]
        L += ["", f"Leave-one-review-out ({v['n_reviews']} reviews, mean over 3 agents): mean error baseline "
              f"{100 * v['mae_baseline']:.2f} pts, ALine-S {100 * v['mae_aline']:.2f} pts; ALine better on "
              f"{v['aline_better_share']:.0%} of reviews. Built-in check: Spearman(fit residual, ALine error) = "
              f"{v['spearman_resid_error']:+.2f}; ALine error on the 20% of reviews with the largest residual "
              f"{100 * v['mae_aline_flagged_top20pct_resid']:.2f} pts vs the rest {100 * v['mae_aline_rest']:.2f} pts.", ""]
    # does per-review accuracy on 'first excluded' relate to escape? (sanity: escape is the target)
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    fo = {t: 1 - float(np.mean(subset(R[t], "excl")[:, 1] == subset(R[t], "excl")[:, 0])) for t in R if len(subset(R[t], "excl"))}
    n_fo = sum(int(np.sum(subset(R[t], "excl")[:, 0])) for t in R)
    n_ex = sum(len(subset(R[t], "excl")) for t in R)
    res["false_omissions_random"] = {"included_among_first_excluded": n_fo, "first_excluded": n_ex,
                                     "reviews_with_any": int(sum(v > 0 for v in fo.values()))}
    L += [f"On random candidates the first agent excluded {n_ex} records, of which {n_fo} were finally included "
          f"(in {res['false_omissions_random']['reviews_with_any']} of 80 reviews): the escape signal ALine would have "
          "to recover per review."]
    json.dump(res, open(os.path.join(OUT, "t11_agl_check.json"), "w"), indent=1)
    open(os.path.join(OUT, "t11_agl_check.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
