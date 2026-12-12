"""T11: does the Generalization Disagreement Equality (Jiang et al., ICLR 2022) hold for our agents on the bank?

GDE says that for two runs h, h' of the same stochastic algorithm, E[disagreement] = E[test error]. We check it on the
80 labeled bank reviews with cached decisions only (no API calls), against final inclusion as the label:
  - pooled over records and per review, on the 50 random candidates (overall error) and on included studies (escape);
  - the ratio D / mean error with a review-bootstrap 95% interval, against Jiang et al.'s y = (1 +/- 0.3)x band;
  - Spearman across reviews between D and mean error (GDE implies D tracks error from review to review).
Pairs: DeepSeek t=0 vs DeepSeek t=0.6 (same model and prompt; the closest to "two runs" we have), DeepSeek t=0 vs its
retest at t=0 (only where cached), and DeepSeek vs Kimi (different models; GDE is not claimed for it, shown for contrast).

Usage: python -I scripts/gde_check.py   -> outputs/t11_gde_check.{json,md}
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank_study import ranks  # noqa: E402
from common import OUT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import decisions  # noqa: E402

SEED, BOOT = 2026, 2000
PAIRS = {"DeepSeek t=0 vs DeepSeek t=0.6": ("first", "c1_second"),
         "DeepSeek t=0 vs DeepSeek t=0 retest": ("first", "first_retest"),
         "DeepSeek vs Kimi (different models)": ("first", "c2_second")}
SETS = {"random candidates (overall error)": "random_sample", "included studies (escape)": "included"}


def counts(u, a, b, key):
    t, inc, items = u["topic"], set(u["included"]), list(u[key])
    da, db = decisions(a, t, items), decisions(b, t, items)
    n = ea = eb = dis = 0
    for p in items:
        if da.get(p) not in ("include", "exclude") or db.get(p) not in ("include", "exclude"):
            continue
        y = p in inc
        n += 1
        ea += (da[p] == "include") != y
        eb += (db[p] == "include") != y
        dis += da[p] != db[p]
    return n, ea, eb, dis


def main():
    units = load_reviews("t10")
    res, L = {}, ["# T11: does GDE hold on the bank? (Jiang et al., ICLR 2022)", "",
                  "GDE: disagreement between two runs = their mean error. Label = final inclusion. Ratio = D / mean error; "
                  "Jiang et al. report GDE within y = (1 +/- 0.3)x, i.e. ratio 0.7-1.3. CI = 95% review bootstrap.", "",
                  "| Pair | Records | reviews | n | error a / b | D | ratio D / mean error (95% CI) | within 0.7-1.3? | Spearman(D, error) across reviews |",
                  "|---|---|---|---|---|---|---|---|---|"]
    for pname, (a, b) in PAIRS.items():
        for sname, key in SETS.items():
            C = [counts(u, a, b, key) for u in units]
            C = np.array([c for c in C if c[0] > 0], float)
            if len(C) == 0:
                continue
            n, ea, eb, dis = C.sum(0)
            e_mean, D = (ea + eb) / (2 * n), dis / n
            rng = np.random.default_rng(SEED)
            idx = rng.integers(0, len(C), (BOOT, len(C)))
            S = C[idx].sum(1)
            ratio_b = (S[:, 3] / S[:, 0]) / np.maximum((S[:, 1] + S[:, 2]) / (2 * S[:, 0]), 1e-12)
            lo, hi = np.percentile(ratio_b, [2.5, 97.5])
            per_e = (C[:, 1] + C[:, 2]) / (2 * C[:, 0])
            per_d = C[:, 3] / C[:, 0]
            rho = float(np.corrcoef(ranks(per_d), ranks(per_e))[0, 1]) if len(C) > 2 and per_e.std() > 0 and per_d.std() > 0 else float("nan")
            ratio = D / e_mean if e_mean > 0 else float("nan")
            res[f"{pname} | {sname}"] = {"reviews": len(C), "n": int(n), "error_a": ea / n, "error_b": eb / n, "D": D,
                                         "ratio": ratio, "ci": [float(lo), float(hi)], "spearman": rho}
            ok = "yes" if 0.7 <= lo and hi <= 1.3 else ("no" if hi < 0.7 or lo > 1.3 else "undetermined")
            L.append(f"| {pname} | {sname} | {len(C)} | {int(n)} | {100 * ea / n:.1f}% / {100 * eb / n:.1f}% | {100 * D:.1f}% | "
                     f"{ratio:.2f} ({lo:.2f}-{hi:.2f}) | {ok} | {rho:+.2f} |")
    json.dump(res, open(os.path.join(OUT, "t11_gde_check.json"), "w"), indent=1)
    open(os.path.join(OUT, "t11_gde_check.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
