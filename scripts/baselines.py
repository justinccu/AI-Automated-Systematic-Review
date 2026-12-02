"""Ticket 07: baselines B0-B4 beside the certificate on the same splits, and the cost table (PROTOCOL.md sec. 6, 7).

Every method gives an upper bound on the combined escape r of a held-out unit; a unit is covered if r <= bound, and a
method "certifies" a unit if its bound is <= tau.
  ours  conformal U from the split's calibration units (bank = all; see certify_t10)
  B0    no certifier: deploy every unit; and the common rule "trust if kappa >= 0.6" (kappa between the two agents on
        the unit's random sample, label-free; perfect agreement with undefined kappa counts as trusted)
  B1    independence product CP95(pooled e1) x CP95(pooled e2) over the calibration units
  B2    pooled item-level CP95 upper of both-exclude over all calibration included studies (MechaScreener-style)
  B3    Dawid-Skene EM over first, c1_second, c2_second on the unit's own screened records (label-free); its estimate
        (1 - sens_a)(1 - sens_b) is taken as the bound. Optimistic: the sample holds every included study
  B4    in-review audit: n random candidates labeled by experts; CP95 upper of misses among included studies drawn
        (1.0 if none drawn); exact, since every included study was screened. 200 draws per unit
Human time uses 30 s per abstract: "An experienced reviewer can screen an average of two abstracts per minute"
(Wallace et al. 2010, BMC Bioinformatics 11:55, section "On Systematic Reviews"; stated, not measured, and "abstracts
for difficult topics may take several minutes each").

Usage: python -I scripts/baselines.py   (after main_results.py) -> outputs/results_t10_baselines.{json,md}
"""
import functools
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import TAU, certificate, cp_interval, independence_bound, pct  # noqa: E402
from common import CACHE, OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import OK, decisions  # noqa: E402
from certify import cp_upper  # noqa: E402

SEED, DRAWS, AUDIT_N = 2026, 200, (60, 300, 1000, 3000)
SEC_PER_ABSTRACT = 30
PAIRS = ("C1", "C2", "C3")
SECOND = {"C1": "c1_second", "C2": "c2_second"}
FIXED = ["time", "type", "time_dta", "time_intervention"]


@functools.lru_cache(maxsize=None)
def cp95(x, n):
    return cp_upper(x, n)


def pooled_item_bound(bank, pair):
    p = [r["pairs"][pair] for r in bank]
    return cp95(sum(q["both"] for q in p), sum(q["n_ok"] for q in p))


def dawid_skene(L, iters=300):
    """Binary Dawid-Skene: L is items x annotators (1 = include). Returns per-annotator sensitivity and specificity."""
    T = L.mean(1)
    for _ in range(iters):
        pi = np.clip(T.mean(), 1e-3, 1 - 1e-3)
        sens = np.clip((T[:, None] * L).sum(0) / max(T.sum(), 1e-9), 1e-3, 1 - 1e-3)
        spec = np.clip(((1 - T)[:, None] * (1 - L)).sum(0) / max((1 - T).sum(), 1e-9), 1e-3, 1 - 1e-3)
        lp = np.log(pi) + (L * np.log(sens) + (1 - L) * np.log(1 - sens)).sum(1)
        ln = np.log(1 - pi) + ((1 - L) * np.log(spec) + L * np.log(1 - spec)).sum(1)
        T = 1 / (1 + np.exp(ln - lp))
    return sens, spec


def ds_bounds(unit):
    agents = ["first", "c1_second", "c2_second"]
    d = {a: decisions(a, unit["topic"], unit["records"]) for a in agents}
    items = [p for p in unit["records"] if all(d[a][p] in OK for a in agents)]
    if not items:
        return {"C1": None, "C2": None, "C3": None}
    L = np.array([[d[a][p] == "include" for a in agents] for p in items], float)
    sens, _ = dawid_skene(L)
    return {"C1": float((1 - sens[0]) * (1 - sens[1])), "C2": float((1 - sens[0]) * (1 - sens[2])), "C3": None}


def audit(row, pair, n, rng):
    """Simulated in-review audit of n random candidates: coverage, median bound and P(bound <= tau) for this unit."""
    q = row["pairs"][pair]
    N, K, B = row["n_candidates"], q["n_ok"], q["both"]
    n = min(n, N)
    m = rng.hypergeometric(K, N - K, n, size=DRAWS)
    bounds = []
    for mi in m:
        x = rng.hypergeometric(B, K - B, mi) if mi else 0
        bounds.append(cp95(int(x), int(mi)) if mi else 1.0)
    b = np.array(bounds)
    return {"coverage": float(np.mean(q["r"] <= b)), "median_bound": float(np.median(b)),
            "p_certify": float(np.mean(b <= TAU)), "median_included_drawn": float(np.median(m))}


def kappa_trust(row, pair):
    q = row["pairs"][pair]
    if pair == "C3":
        return None
    k = q["kappa_random"]
    return bool(k >= 0.6) if not math.isnan(k) else q["random_disagreement_rate"] == 0


def evaluate(bounds, tests, pair):
    vals = [(bounds[t["topic"]], t["pairs"][pair]["r"]) for t in tests if bounds.get(t["topic"]) is not None]
    if not vals:
        return None
    cov = sum(r <= b for b, r in vals)
    cert = [(b, r) for b, r in vals if b <= TAU]
    return {"n": len(vals), "covered": cov, "coverage": cov / len(vals), "ci95": cp_interval(cov, len(vals)),
            "median_bound": float(np.median([b for b, _ in vals])),
            "certified": len(cert), "certified_unsafe": sum(r > TAU for _, r in cert),
            "unsafe_units": sum(r > TAU for _, r in vals)}


def main():
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    units = {u["topic"]: u for u in load_reviews("t10")}
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    rng = np.random.default_rng(SEED)
    ds = {t: ds_bounds(units[t]) for t in rows}
    aud = {pair: {n: {t: audit(rows[t], pair, n, rng) for t in rows if not math.isnan(rows[t]["pairs"][pair]["r"])}
                  for n in AUDIT_N} for pair in PAIRS}
    res = {"fixed": {}, "random": {}, "audit_curve": {}, "kappa_rule": {}, "cost": cost(rows)}

    def per_split(cal_t, test_t, pair):
        cal = [rows[t] for t in cal_t if not math.isnan(rows[t]["pairs"][pair]["r"])]
        test = [rows[t] for t in test_t if not math.isnan(rows[t]["pairs"][pair]["r"])]
        c = certificate(cal, pair)
        b1, b2 = independence_bound(cal, pair), pooled_item_bound(cal, pair)
        const = lambda v: {t["topic"]: v for t in test}  # noqa: E731
        out = {"ours_U": evaluate(const(c["U"]), test, pair),
               "B0_always_deploy": {"n": len(test), "unsafe_units": sum(t["pairs"][pair]["r"] > TAU for t in test)},
               "B1_independence": evaluate(const(b1), test, pair) if b1 is not None else None,
               "B2_pooled_item_ci": evaluate(const(b2), test, pair),
               "B3_dawid_skene": evaluate({t["topic"]: ds[t["topic"]][pair] for t in test}, test, pair),
               "B4_audit_60": {"n": len(test),
                               "coverage": float(np.mean([aud[pair][60][t["topic"]]["coverage"] for t in test])),
                               "median_bound": float(np.median([aud[pair][60][t["topic"]]["median_bound"] for t in test])),
                               "p_certify": float(np.mean([aud[pair][60][t["topic"]]["p_certify"] for t in test]))}}
        trust = [t for t in test if kappa_trust(t, pair)]
        if pair != "C3":
            out["B0_kappa_rule"] = {"n": len(test), "trusted": len(trust),
                                    "trusted_unsafe": sum(t["pairs"][pair]["r"] > TAU for t in trust)}
        return out
    for pair in PAIRS:
        res["fixed"][pair] = {name: per_split(splits[name]["calibration"], splits[name]["test"], pair) for name in FIXED}
        acc = {}
        for sp in splits["random"]:
            for k, v in per_split(sp["calibration"], sp["test"], pair).items():
                if v and "coverage" in v:
                    acc.setdefault(k, []).append(v["coverage"])
        res["random"][pair] = {k: {"mean": float(np.mean(v)), "p2.5": float(np.percentile(v, 2.5)),
                                   "p97.5": float(np.percentile(v, 97.5))} for k, v in acc.items()}
        res["audit_curve"][pair] = {n: {"coverage": float(np.mean([a["coverage"] for a in aud[pair][n].values()])),
                                        "median_bound": float(np.median([a["median_bound"] for a in aud[pair][n].values()])),
                                        "p_certify": float(np.mean([a["p_certify"] for a in aud[pair][n].values()])),
                                        "median_included_drawn": float(np.median([a["median_included_drawn"] for a in aud[pair][n].values()])),
                                        "expert_hours": n * SEC_PER_ABSTRACT / 3600} for n in AUDIT_N}
    # labels for an audit bound <= 5% with zero misses: >= 59 included studies drawn -> n ~ 59 / prevalence
    need = sorted(59 * rows[t]["n_candidates"] / rows[t]["n_included"] for t in rows)
    res["labels_for_5pct_audit"] = {"median": float(np.median(need)), "p25": float(np.percentile(need, 25)),
                                    "p75": float(np.percentile(need, 75)),
                                    "median_hours": float(np.median(need)) * SEC_PER_ABSTRACT / 3600}
    json.dump(res, open(os.path.join(OUT, "results_t10_baselines.json"), "w"), indent=1)
    write_md(res)


def cost(rows):
    """Tokens and calls of one bank run per agent over the 80 units, from the cache."""
    out = {}
    units = load_reviews("t10")
    for agent in ("first", "c1_second", "c2_second", "c3_verify"):
        calls = pin = pout = 0
        for u in units:
            for p in u["records"]:
                f = os.path.join(CACHE, agent, f"{u['topic']}_{p}.json")
                if os.path.exists(f):
                    o = json.load(open(f))
                    if o.get("usage"):
                        calls += 1
                        pin += o["usage"]["prompt"]
                        pout += o["usage"]["completion"]
        out[agent] = {"calls": calls, "prompt_tokens": pin, "completion_tokens": pout}
    return out


def write_md(res):
    L = ["# T10 baselines (ticket 07): bound on the combined escape r, same held-out units as the certificate", "",
         f"Covered = r <= bound; certified = bound <= {TAU:.0%}; unsafe = r > {TAU:.0%}.", ""]

    def cell(v):
        if not v:
            return "n/a"
        if "covered" in v:
            return (f"{v['covered']}/{v['n']} = {v['coverage']:.0%} [{v['ci95'][0]:.0%}, {v['ci95'][1]:.0%}]; "
                    f"bound {pct(v['median_bound'])}; certified {v['certified']} ({v['certified_unsafe']} unsafe)")
        if "p_certify" in v:
            return f"{v['coverage']:.0%}; bound {pct(v['median_bound'])}; P(certify) {v['p_certify']:.0%}"
        if "trusted" in v:
            return f"trusted {v['trusted']}/{v['n']} ({v['trusted_unsafe']} unsafe)"
        return f"deploy all {v['n']} ({v['unsafe_units']} unsafe)"
    methods = ["ours_U", "B0_always_deploy", "B0_kappa_rule", "B1_independence", "B2_pooled_item_ci",
               "B3_dawid_skene", "B4_audit_60"]
    for name in FIXED:
        L += [f"## Split: {name}", "", "| Method | " + " | ".join(PAIRS) + " |", "|---|---|---|---|"]
        for m in methods:
            L.append(f"| {m} | " + " | ".join(cell(res["fixed"][p][name].get(m)) for p in PAIRS) + " |")
        L.append("")
    L += ["## Random splits (200 x 50/50): mean coverage [2.5-97.5%]", "", "| Method | " + " | ".join(PAIRS) + " |",
          "|---|---|---|---|"]
    for m in methods:
        L.append(f"| {m} | " + " | ".join(
            (f"{res['random'][p][m]['mean']:.1%} [{res['random'][p][m]['p2.5']:.0%}, {res['random'][p][m]['p97.5']:.0%}]"
             if m in res["random"][p] else "n/a") for p in PAIRS) + " |")
    L += ["", "## In-review audit: labels versus bound (all 80 units, 200 draws each)", "",
          "| Pair | labels n | expert hours (30 s each) | median included drawn | coverage | median bound | P(bound <= 5%) |",
          "|---|---|---|---|---|---|---|"]
    for p in PAIRS:
        for n, v in res["audit_curve"][p].items():
            L.append(f"| {p} | {n} | {v['expert_hours']:.1f} | {v['median_included_drawn']:.0f} | {v['coverage']:.0%} | "
                     f"{pct(v['median_bound'])} | {v['p_certify']:.0%} |")
    a = res["labels_for_5pct_audit"]
    L += ["", f"Labels an audit needs for a 5% bound with zero misses (59 included studies drawn): median "
          f"{a['median']:,.0f} [IQR {a['p25']:,.0f}-{a['p75']:,.0f}], i.e. {a['median_hours']:.0f} expert hours per review.",
          "", "## Cost of one bank run (80 units), from the cache", "", "| Agent | calls | prompt tokens | completion tokens |",
          "|---|---|---|---|"]
    for k, v in res["cost"].items():
        L.append(f"| {k} | {v['calls']:,} | {v['prompt_tokens']:,} | {v['completion_tokens']:,} |")
    open(os.path.join(OUT, "results_t10_baselines.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
