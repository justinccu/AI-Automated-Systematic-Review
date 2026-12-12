"""Ticket 06: the four-part certificate on the frozen splits, with coverage, decisions and independence controls.

PROTOCOL.md sections 3, 4, 7 and 9 (S1, S4, S5). Bank = all calibration units of a split (B-all); the property-based
banks are ticket 08 and the baselines ticket 07.

  Independence verdict per pair: from all 80 units (the headline, a property of the pair), plus each split's bank.
  Fixed splits (time, type, within-type time): one certificate, coverage x/n with a two-sided Clopper-Pearson 95% CI.
  Random splits (200 x 50/50): coverage per split; mean and 2.5-97.5 percentile range over splits.
  Decision table: the certified quantity is r for a dual certificate and e1 for a single one; "safe" = it is <= tau.

Usage: python -I scripts/main_results.py   -> outputs/scores_t10.json, outputs/results_t10_main.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import RHO_STAR, TAU, certificate, cp_interval, decide, pct, shuffled_power  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import PAIRS, unit_stats  # noqa: E402

FIXED = ["time", "type", "time_dta", "time_intervention"]
PARTS = [("U1", "e1"), ("U2", "e2"), ("U", "r")]


def load_scores():
    ab = json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    rows = {u["topic"]: unit_stats(u, ab) for u in load_reviews("t10")}
    json.dump(rows, open(os.path.join(OUT, "scores_t10.json"), "w"), indent=1)
    return rows


def usable(rows, topics, pair):
    return [rows[t] for t in topics if not math.isnan(rows[t]["pairs"][pair]["r"])]


def coverage(cert, tests, pair):
    out = {}
    for bound, rate in PARTS:
        u = cert.get(bound)
        if u is None:
            continue
        vals = [t["pairs"][pair][rate] for t in tests if not math.isnan(t["pairs"][pair][rate])]
        x = sum(v <= u for v in vals)
        out[bound] = {"covered": x, "n": len(vals), "rate": x / len(vals) if vals else math.nan,
                      "ci95": cp_interval(x, len(vals)) if vals else None}
    if cert.get("U_pac") is not None:
        vals = [t["pairs"][pair]["r"] for t in tests]
        x = sum(v <= cert["U_pac"] for v in vals)
        out["U_pac"] = {"covered": x, "n": len(vals), "rate": x / len(vals), "ci95": cp_interval(x, len(vals))}
    return out


def decision_table(cert, tests, pair, tau=TAU):
    d = cert["decision"]
    key = "r" if d == "dual" else "e1"
    safe = [t["pairs"][pair][key] <= tau for t in tests]
    issued = d != "none"
    return {"decision": d, "certified_safe": sum(safe) if issued else 0,
            "certified_unsafe": sum(not s for s in safe) if issued else 0,
            "withheld_safe": 0 if issued else sum(t["pairs"][pair]["r"] <= tau for t in tests),
            "withheld_unsafe": 0 if issued else sum(t["pairs"][pair]["r"] > tau for t in tests)}


def main():
    rows = load_scores()
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    every = sorted(rows)
    res = {"n_units": len(rows), "pairs": {}}
    for pair in PAIRS:
        allu = usable(rows, every, pair)
        full = certificate(allu, pair)
        P = {"all80": full, "unusable_units": len(rows) - len(allu),
             "shuffled_control": shuffled_power(allu, pair) if pair != "C3" else None,
             "sensitivity": {f"rho*={rs},tau={tau}": decide(full, rs, tau)
                             for rs in (0.3, 0.5, 0.7) for tau in (0.05, 0.10)},
             "fixed": {}, "random": {}}
        for name in FIXED:
            cal, test = usable(rows, splits[name]["calibration"], pair), usable(rows, splits[name]["test"], pair)
            c = certificate(cal, pair)
            P["fixed"][name] = {"certificate": c, "coverage": coverage(c, test, pair),
                                "decisions": decision_table(c, test, pair), "n_test": len(test)}
        cov = {b: [] for b, _ in PARTS}
        widths, decs, indep = [], {}, {"pass": 0, "fail": 0}
        for sp in splits["random"]:
            cal, test = usable(rows, sp["calibration"], pair), usable(rows, sp["test"], pair)
            c = certificate(cal, pair)
            for b, v in coverage(c, test, pair).items():
                if b in cov:
                    cov[b].append(v["rate"])
            widths.append(c["U"])
            decs[c["decision"]] = decs.get(c["decision"], 0) + 1
            indep[c["independence"]] += 1
        P["random"] = {"coverage": {b: {"mean": float(np.mean(v)), "p2.5": float(np.percentile(v, 2.5)),
                                        "p97.5": float(np.percentile(v, 97.5)),
                                        "share_of_splits_ge_90": float(np.mean(np.array(v) >= 0.9))}
                                    for b, v in cov.items() if v},
                       "U_median": float(np.median(widths)), "U_range": [float(min(widths)), float(max(widths))],
                       "decisions": decs, "independence": indep}
        res["pairs"][pair] = P
    json.dump(res, open(os.path.join(OUT, "results_t10_main.json"), "w"), indent=1)
    write_md(res, rows)


def write_md(res, rows):
    L = ["# T10 main results (ticket 06): four-part certificate, bank = all calibration units", "",
         f"{res['n_units']} units, included-level escape, alpha = 0.1, rho* = {RHO_STAR}, tau = {TAU:.0%}.", "",
         "## Independence (pair property, all 80 units)", "",
         "| Pair | first-agent misses | rescue rho [rho_L] | lift [95% CI] | verdict | shuffled control: pass rate (mean rho; expected if independent) |",
         "|---|---|---|---|---|---|"]
    for pair, P in res["pairs"].items():
        c, sc = P["all80"], P["shuffled_control"]
        ci = c["lift_ci95"]
        L.append(f"| {pair} | {c['first_agent_misses']} | {pct(c['rho'])} [{pct(c['rho_L'])}] | "
                 + (f"{c['lift']:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]" if ci else "n/a") + f" | {c['independence']} | "
                 + (f"{sc['pass_rate']:.1%} ({pct(sc['mean_rho'])}; {pct(sc['expected_rho_if_independent'])})" if sc else "n/a (verifier)") + " |")
    L += ["", "## Certificate from all 80 units", "", "| Pair | U1 | U2 | U | U_pac | decision |", "|---|---|---|---|---|---|"]
    for pair, P in res["pairs"].items():
        c = P["all80"]
        L.append(f"| {pair} | {pct(c['U1'])} | {pct(c['U2'])} | {pct(c['U'])} | {pct(c['U_pac'])} | {c['decision']} |")
    L += ["", "## Fixed splits: coverage on held-out units (two-sided 95% CI)", "",
          "| Split | Pair | K | U1 | U2 | U | U_pac | coverage U1 | coverage U2 | coverage U | coverage U_pac | rho_L | decision | cert-safe / cert-unsafe / withheld-safe / withheld-unsafe |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def cv(x):
        return f"{x['covered']}/{x['n']} = {x['rate']:.0%} [{x['ci95'][0]:.0%}, {x['ci95'][1]:.0%}]" if x else "n/a"
    for name in FIXED:
        for pair, P in res["pairs"].items():
            f = P["fixed"][name]
            c, cov, d = f["certificate"], f["coverage"], f["decisions"]
            L.append(f"| {name} | {pair} | {c['K']} | {pct(c['U1'])} | {pct(c['U2'])} | {pct(c['U'])} | {pct(c['U_pac'])} | "
                     f"{cv(cov.get('U1'))} | {cv(cov.get('U2'))} | {cv(cov.get('U'))} | {cv(cov.get('U_pac'))} | "
                     f"{pct(c['rho_L'])} | {c['decision']} | {d['certified_safe']} / {d['certified_unsafe']} / "
                     f"{d['withheld_safe']} / {d['withheld_unsafe']} |")
    L += ["", "## Random splits (200 x 50/50)", "",
          "| Pair | coverage U1 mean [2.5-97.5%] | coverage U2 | coverage U | splits with U coverage >= 90% | U median [range] | decisions | independence pass/fail |",
          "|---|---|---|---|---|---|---|---|"]
    for pair, P in res["pairs"].items():
        R = P["random"]
        f = lambda b: (f"{R['coverage'][b]['mean']:.1%} [{R['coverage'][b]['p2.5']:.0%}, {R['coverage'][b]['p97.5']:.0%}]"  # noqa: E731
                       if b in R["coverage"] else "n/a")
        L.append(f"| {pair} | {f('U1')} | {f('U2')} | {f('U')} | {R['coverage']['U']['share_of_splits_ge_90']:.0%} | "
                 f"{pct(R['U_median'])} [{pct(R['U_range'][0])}, {pct(R['U_range'][1])}] | {R['decisions']} | "
                 f"{R['independence']['pass']}/{R['independence']['fail']} |")
    L += ["", "## Threshold sensitivity (all 80 units; primary = rho* 0.5, tau 5%)", "",
          "| Pair | " + " | ".join(res["pairs"]["C1"]["sensitivity"]) + " |", "|---|" + "---|" * 6]
    for pair, P in res["pairs"].items():
        L.append(f"| {pair} | " + " | ".join(P["sensitivity"].values()) + " |")
    r = [rows[t]["pairs"]["C2"]["r"] for t in rows if not math.isnan(rows[t]["pairs"]["C2"]["r"])]
    L += ["", "## Spread of the combined escape r across units (C2)", "",
          f"min {pct(min(r))}, median {pct(float(np.median(r)))}, 90th pct {pct(float(np.percentile(r, 90)))}, "
          f"max {pct(max(r))}; units with r = 0: {sum(x == 0 for x in r)} of {len(r)}; units with r <= 5%: "
          f"{sum(x <= 0.05 for x in r)}"]
    open(os.path.join(OUT, "results_t10_main.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
