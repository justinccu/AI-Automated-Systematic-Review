"""T11 round 2, cross-fitted matching (PROTOCOL_T11.md, 2026-12-10): the bank's scores never use its own escapes.

For each held-out review i, the other 79 are split into 5 folds; a ridge model fitted on 4 folds scores the fifth
fold and review i, so within each fold both sides are out of sample. The 6 nearest members of each fold form the
matched bank (K = 30). Measures as in round2_eval.evaluate.

Usage: python -I scripts/round2_crossfit.py   -> outputs/t11_r2_crossfit.{json,md}
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank_study import ranks  # noqa: E402
from common import OUT  # noqa: E402
from round2_eval import K, SEED, evaluate, ridge_fit  # noqa: E402

FOLDS = 5


def main():
    F = json.load(open(os.path.join(OUT, "t11_r2_features.json")))
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    ts = sorted(F["features"])
    keys = list(F["summary"])
    X = np.array([[F["features"][t][k] for k in keys] for t in ts], float)
    r = np.array([rows[t]["pairs"]["C2"]["r"] for t in ts])
    both = np.array([rows[t]["pairs"]["C2"]["both"] for t in ts], float)
    nin = np.array([rows[t]["pairs"]["C2"]["n_ok"] for t in ts], float)
    n = len(r)
    sets, score_i, insample, oof = [], np.zeros(n), [], []
    for i in range(n):
        rng = np.random.default_rng(SEED + i)
        bank = rng.permutation(np.delete(np.arange(n), i))
        folds = np.array_split(bank, FOLDS)
        chosen, si, oof_s, oof_r = [], [], [], []
        for f in range(FOLDS):
            train = np.concatenate([folds[g] for g in range(FOLDS) if g != f])
            model, _ = ridge_fit(X[train], ranks(r[train]) / len(train))
            sf, s_i = model(X[folds[f]]), model(X[i:i + 1])[0]
            si.append(s_i)
            oof_s += list(sf); oof_r += list(r[folds[f]])
            d = np.abs(sf - s_i) + rng.random(len(sf)) * 1e-9
            chosen += list(folds[f][np.argsort(d)[:K // FOLDS]])
        sets.append(np.array(chosen))
        score_i[i] = np.mean(si)
        oof.append(np.corrcoef(ranks(np.array(oof_s)), ranks(np.array(oof_r)))[0, 1])
    allr = np.ones(n, bool)
    res = {"all": evaluate(sets, r, both, nin, allr), "n_included_ge_10": evaluate(sets, r, both, nin, nin >= 10),
           "spearman_score_vs_r": float(np.corrcoef(ranks(score_i), ranks(r))[0, 1]),
           "median_out_of_fold_spearman_in_bank": float(np.median(oof))}
    U = np.array(res["all"]["U"])
    low = score_i <= np.median(score_i)
    res["halves"] = {lab: {"n": int(g.sum()), "actual_mean_r": float(r[g].mean()),
                           "matched_mean_r": float(np.mean([r[s].mean() for s, gg in zip(sets, g) if gg])),
                           "median_U": float(np.median(U[g])), "coverage": float(np.mean(r[g] <= U[g])),
                           "held": int(np.sum(r[g] <= U[g]))} for lab, g in (("low", low), ("high", ~low))}
    for b in (res["all"], res["n_included_ge_10"]):
        b.pop("U"); b.pop("mean_matched")
    json.dump(res, open(os.path.join(OUT, "t11_r2_crossfit.json"), "w"), indent=1)
    p = lambda x: f"{100 * x:.1f}%"
    L = ["# T11 round 2, cross-fitted matching (K = 30: 6 per fold x 5 folds)", "",
         f"Out-of-fold Spearman(score, r) within the bank, median over 80 banks: {res['median_out_of_fold_spearman_in_bank']:+.2f}; "
         f"held-out review score vs its r: {res['spearman_score_vs_r']:+.2f}", "",
         "| Held-out set | n | closeness | random | p | Spearman(r, matched mean) | random | p | coverage (95% CI) | median U | KS p |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab, v in (("all reviews", res["all"]), (">= 10 included", res["n_included_ge_10"])):
        L.append(f"| {lab} | {v['n']} | {p(v['closeness'])} | {p(v['closeness_random_mean'])} | {v['closeness_p']:.3f} | "
                 f"{v['rho_r_vs_matched_mean']:+.2f} | {v['rho_random_mean']:+.2f} | {v['rho_p']:.3f} | {p(v['coverage'])} "
                 f"({p(v['coverage_ci'][0])}-{p(v['coverage_ci'][1])}) | {p(v['median_U'])} | {v['ks_p']:.2f} |")
    L += ["", "| Predicted half | n | actual mean r | matched-bank mean r | median U | coverage |", "|---|---|---|---|---|---|"]
    for lab, v in res["halves"].items():
        L.append(f"| {lab} | {v['n']} | {p(v['actual_mean_r'])} | {p(v['matched_mean_r'])} | {p(v['median_U'])} | {p(v['coverage'])} ({v['held']}/{v['n']}) |")
    open(os.path.join(OUT, "t11_r2_crossfit.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
