"""T11 step B: independence reported as a degree, the rescue ratio (PROTOCOL_T11.md, 2026-12-08; T10 feedback point 3).

Rescue ratio R = observed rescues / rescues expected if the second agent's errors were independent of the first's
within each review:
    R = sum_k (x1_k - both_k) / sum_k x1_k * (1 - e2_k),    e2_k = x2_k / n_k (the second agent's miss rate in review k)
The expectation is taken within each review, so a review that is hard for both agents raises its own expected overlap
instead of looking like dependence. R = 1 means the second agent rescues as much as an independent agent with the same
per-review accuracy would; R = 0 means it rescues nothing. The raw rescue share (x1 - both) / x1, which T10 reported,
also depends on the second agent's accuracy. Bounds come from a review bootstrap (2,000); the shuffled control
reassigns the second agent's exclusions within each review (hypergeometric), so its expected R is 1.

For C3 (the verifier never screened alone), e2_k is taken from blind Kimi, the same model screening blind.

Usage: python -I scripts/rescue_ratio.py   -> outputs/t11_B_rescue.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import pct  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from pair_range import REAL, SIM, build_rows, load_decisions  # noqa: E402
from reviews import load_reviews  # noqa: E402

SEED, BOOT, SHUFFLES = 2026, 2000, 1000


def arrays(rows, key="P", e2_from=None):
    q = [r["pairs"][key] for r in rows]
    x1 = np.array([x["x1"] for x in q], float)
    both = np.array([x["both"] for x in q], float)
    n = np.array([x["n_ok"] for x in q], float)
    x2 = np.array([x["x2"] for x in (e2_from or q)], float)
    e2 = np.where(n > 0, x2 / np.where(n > 0, n, 1), 0.0)
    return x1, both, e2, n, x2


def ratio(x1, both, e2):
    exp = (x1 * (1 - e2)).sum()
    return (x1 - both).sum() / exp if exp > 0 else math.nan


def bounds(x1, both, e2, rng):
    k = len(x1)
    idx = rng.integers(0, k, (BOOT, k))
    exp = (x1[idx] * (1 - e2[idx])).sum(1)
    ok = exp > 0
    R = (x1[idx] - both[idx]).sum(1)[ok] / exp[ok]
    raw_x1 = x1[idx].sum(1)
    raw = ((x1[idx] - both[idx]).sum(1)[raw_x1 > 0] / raw_x1[raw_x1 > 0])
    return {"R_lower95_one_sided": float(np.percentile(R, 5)), "R_ci95": [float(np.percentile(R, 2.5)), float(np.percentile(R, 97.5))],
            "raw_ci95": [float(np.percentile(raw, 2.5)), float(np.percentile(raw, 97.5))]}


def describe(x1, both, e2, n, x2, rng):
    R = ratio(x1, both, e2)
    raw = (x1 - both).sum() / x1.sum() if x1.sum() else math.nan
    exp_raw = (x1 * (1 - e2)).sum() / x1.sum() if x1.sum() else math.nan
    out = {"first_misses": int(x1.sum()), "rescued": int((x1 - both).sum()), "raw_rescue": raw,
           "expected_raw_if_independent": exp_raw, "rescue_ratio": R}
    out.update(bounds(x1, both, e2, rng))
    # shuffled control on the ratio: within-review hypergeometric reassignment of the second agent's exclusions
    srng = np.random.default_rng(SEED + 1)
    m = n > 0
    sh = []
    for _ in range(SHUFFLES):
        b = np.zeros_like(x1)
        b[m] = srng.hypergeometric(x2[m].astype(int), (n[m] - x2[m]).astype(int), x1[m].astype(int))
        sh.append(ratio(x1, b, e2))
    out["shuffled_R_mean"] = float(np.nanmean(sh))
    out["shuffled_R_p5_p95"] = [float(np.nanpercentile(sh, 5)), float(np.nanpercentile(sh, 95))]
    return out


def main():
    units = load_reviews("t10")
    D = load_decisions(units)
    sc = json.load(open(os.path.join(OUT, "scores_t10.json")))
    cal37 = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))["time"]["calibration"]
    res = {"all80": {}, "time_bank37": {}}
    # T10 pairs from the scored rows (C3 uses blind Kimi's per-review e2)
    for scope, topics in (("all80", sorted(sc)), ("time_bank37", cal37)):
        rows = [sc[t] for t in topics]
        for pair in ("C1", "C2", "C3"):
            ref = [r["pairs"]["C2"] for r in rows] if pair == "C3" else None
            x1, both, e2, n, x2 = arrays(rows, pair, ref)
            res[scope][f"T10 {pair}"] = describe(x1, both, e2, n, x2, np.random.default_rng(SEED))
    # step-A pairs: real re-pairings and simulated pairs (one replicate, seed 2026), all 80 reviews
    specs = [(k, ("real", v)) for k, v in REAL.items()] + [(k, ("sim", v)) for k, v in SIM.items()]
    for name, spec in specs:
        rows = build_rows(D, spec, np.random.default_rng(SEED))
        rr = [rows[t] for t in sorted(rows) if rows[t]["pairs"]["P"]["n_ok"] > 0]
        x1, both, e2, n, x2 = arrays(rr)
        res["all80"][name] = describe(x1, both, e2, n, x2, np.random.default_rng(SEED))
    json.dump(res, open(os.path.join(OUT, "t11_B_rescue.json"), "w"), indent=1)
    L = ["# T11 step B: independence as a degree (rescue ratio)", "",
         "R = observed rescues / rescues expected under within-review independence. R = 1: as good as an independent "
         "second agent of the same accuracy; R = 0: rescues nothing. Raw rescue = share of the first agent's misses "
         "rescued (what T10 reported). Shuffled control = within-review reassignment, expected R = 1.", ""]
    for scope, title in (("all80", "All 80 reviews"), ("time_bank37", "Time-split bank (37 reviews, <= 2014)")):
        L += [f"## {title}", "",
              "| Pair | first-agent misses | rescued | raw rescue [95% CI] | raw expected if independent | **rescue ratio R** [95% CI] | **R one-sided 95% lower bound** | shuffled control R (5-95%) |",
              "|---|---|---|---|---|---|---|---|"]
        for name, v in res[scope].items():
            L.append(f"| {name} | {v['first_misses']} | {v['rescued']} | {pct(v['raw_rescue'])} [{pct(v['raw_ci95'][0])}, {pct(v['raw_ci95'][1])}] | "
                     f"{pct(v['expected_raw_if_independent'])} | **{v['rescue_ratio']:.2f}** [{v['R_ci95'][0]:.2f}, {v['R_ci95'][1]:.2f}] | "
                     f"**{v['R_lower95_one_sided']:.2f}** | {v['shuffled_R_mean']:.2f} ({v['shuffled_R_p5_p95'][0]:.2f}-{v['shuffled_R_p5_p95'][1]:.2f}) |")
        L.append("")
    open(os.path.join(OUT, "t11_B_rescue.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
