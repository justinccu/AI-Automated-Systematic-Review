"""T11 step E: how much is lost, not only how often U is exceeded (PROTOCOL_T11.md, 2026-12-08; T10 feedback 6-7).

1. Severity: on reviews that exceed U, the excess r - U and the number of studies lost beyond U.
2. Expected escape via conformal risk control (Angelopoulos, Bates, Fisch, Lei and Schuster, "Conformal Risk
   Control", ICLR 2024, arXiv:2208.02814, Sec. 1.1 eq. 4 and Sec. 2.1 Theorem 1). With losses r_k in [0, B = 1]
   exchangeable across reviews, (n/(n+1)) R_n + B/(n+1) = (sum_k r_k + 1)/(K + 1) bounds the expected escape of a new
   review: E[r_new] <= E[(sum_k r_k + 1)/(K + 1)]. It is a marginal (in expectation) guarantee, like split conformal.
3. Study-level escape: pooled over reviews and weighted by included studies; a naive Clopper-Pearson bound over studies
   against a review-cluster bootstrap bound (95% one-sided), checked on held-out reviews.
4. Two targets side by side: all included studies (primary) and the abstract-answerable subset (secondary; C2 only,
   from the AI-assisted judgments of T10, so post hoc and approximate).

Usage: python -I scripts/loss_size.py   -> outputs/t11_E_loss.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify import cp_upper  # noqa: E402
from certify_t10 import conformal_upper, pct  # noqa: E402
from common import OUT, ROOT  # noqa: E402

SEED, BOOT = 2026, 2000
SPLITS = ["time", "type", "time_dta", "time_intervention"]
ABS_OK = {"genuine agent error", "no abstract"}


def crc(r):
    return (float(np.sum(r)) + 1.0) / (len(r) + 1)


def pooled_bounds(both, n, rng):
    naive = cp_upper(int(both.sum()), int(n.sum()))
    idx = rng.integers(0, len(n), (BOOT, len(n)))
    est = both[idx].sum(1) / np.maximum(n[idx].sum(1), 1)
    return float(both.sum() / n.sum()), naive, float(np.percentile(est, 95))


def main():
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    rev = json.load(open(os.path.join(ROOT, "data", "error_codes_reviewed.json")))
    # abstract-answerable target for C2: count only losses judged genuine error or no abstract
    r_abs = {}
    for t, x in rows.items():
        q = x["pairs"]["C2"]
        k = sum(1 for key, v in rev.items() if key.startswith(t + "_") and v["judgment"] in ABS_OK)
        r_abs[t] = k / q["n_ok"] if q["n_ok"] else math.nan
    targets = {"C2 all included (primary)": ("C2", None), "C2 abstract-answerable (secondary, post hoc)": ("C2", r_abs),
               "C1 all included": ("C1", None), "C3 all included": ("C3", None)}
    res = {"fixed": {}, "random50": {}}
    for tname, (pair, override) in targets.items():
        get_r = (lambda t: override[t]) if override else (lambda t: rows[t]["pairs"][pair]["r"])
        res["fixed"][tname] = {}
        for name in SPLITS:
            cal, test = splits[name]["calibration"], splits[name]["test"]
            rc = np.array([get_r(t) for t in cal])
            rt = np.array([get_r(t) for t in test])
            U = conformal_upper(list(rc))
            fails = [(t, get_r(t), get_r(t) - U, (get_r(t) - U) * rows[t]["pairs"][pair]["n_ok"]) for t in test if get_r(t) > U]
            nb = np.array([rows[t]["pairs"][pair]["n_ok"] for t in cal], float)
            nt = np.array([rows[t]["pairs"][pair]["n_ok"] for t in test], float)
            bb, bt = rc * nb, rt * nt
            pe, naive, clus = pooled_bounds(bb, nb, np.random.default_rng(SEED))
            res["fixed"][tname][name] = {
                "U": U, "coverage": float(np.mean(rt <= U)), "n_fail": len(fails),
                "fails": [{"review": f[0], "r": f[1], "excess": f[2], "studies_beyond_U": f[3]} for f in fails],
                "mean_excess": float(np.mean([f[2] for f in fails])) if fails else 0.0,
                "max_excess": float(max(f[2] for f in fails)) if fails else 0.0,
                "CRC_bound": crc(rc), "mean_r_test": float(rt.mean()), "CRC_holds": bool(rt.mean() <= crc(rc)),
                "pooled_bank": pe, "pooled_naive_CP": naive, "pooled_cluster_boot": clus,
                "pooled_test": float(bt.sum() / nt.sum()),
                "naive_holds": bool(bt.sum() / nt.sum() <= naive), "cluster_holds": bool(bt.sum() / nt.sum() <= clus)}
        acc = {"CRC_holds": [], "CRC_bound": [], "mean_r_test": [], "naive_holds": [], "cluster_holds": [], "mean_excess": [], "coverage": []}
        for k, sp in enumerate(splits["random"]):
            rc = np.array([get_r(t) for t in sp["calibration"]])
            rt = np.array([get_r(t) for t in sp["test"]])
            U = conformal_upper(list(rc))
            ex = [get_r(t) - U for t in sp["test"] if get_r(t) > U]
            nb = np.array([rows[t]["pairs"][pair]["n_ok"] for t in sp["calibration"]], float)
            nt = np.array([rows[t]["pairs"][pair]["n_ok"] for t in sp["test"]], float)
            _, naive, clus = pooled_bounds(rc * nb, nb, np.random.default_rng(SEED + k))
            pt = float((rt * nt).sum() / nt.sum())
            acc["CRC_holds"].append(rt.mean() <= crc(rc)); acc["CRC_bound"].append(crc(rc)); acc["mean_r_test"].append(rt.mean())
            acc["naive_holds"].append(pt <= naive); acc["cluster_holds"].append(pt <= clus)
            acc["mean_excess"].append(np.mean(ex) if ex else 0.0); acc["coverage"].append(np.mean(rt <= U))
        res["random50"][tname] = {k: float(np.mean(v)) for k, v in acc.items()}
    json.dump(res, open(os.path.join(OUT, "t11_E_loss.json"), "w"), indent=1)
    L = ["# T11 step E: how much is lost", "",
         "U = split-conformal bound (alpha 0.1) from the split's bank. CRC = conformal risk control bound on expected "
         "escape, (sum r + 1)/(K + 1). Pooled = study-level escape weighted by included studies.", ""]
    for tname, F in res["fixed"].items():
        L += [f"## {tname}", "",
              "| Split | U | coverage | failures: review (r, excess over U, studies lost beyond U) | CRC bound on E[r] | mean r of test | pooled escape: bank / naive CP / cluster bootstrap / test |",
              "|---|---|---|---|---|---|---|"]
        for name, v in F.items():
            fl = "; ".join(f"{f['review']} ({pct(f['r'])}, +{pct(f['excess'])}, {f['studies_beyond_U']:.1f})" for f in v["fails"]) or "none"
            L.append(f"| {name} | {pct(v['U'])} | {v['coverage']:.0%} | {fl} | {pct(v['CRC_bound'])} | {pct(v['mean_r_test'])} "
                     f"{'(holds)' if v['CRC_holds'] else '(EXCEEDED)'} | {pct(v['pooled_bank'])} / {pct(v['pooled_naive_CP'])} / "
                     f"{pct(v['pooled_cluster_boot'])} / {pct(v['pooled_test'])} |")
        R = res["random50"][tname]
        L += ["", f"200 random splits: U coverage {R['coverage']:.1%}; mean excess on failures {pct(R['mean_excess'])}; "
              f"CRC bound mean {pct(R['CRC_bound'])} vs test mean r {pct(R['mean_r_test'])}, held in {R['CRC_holds']:.0%} of splits; "
              f"pooled bound held: naive CP {R['naive_holds']:.0%}, cluster bootstrap {R['cluster_holds']:.0%}", ""]
    open(os.path.join(OUT, "t11_E_loss.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
