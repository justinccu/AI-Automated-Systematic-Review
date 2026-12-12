"""T11 step A: test the certifier on a range of pairs, including pairs it should admit (PROTOCOL_T11.md, 2026-12-08).

Real pairs are rebuilt from the cached blind agents (every agent screened every included study). Simulated pairs keep
the real DeepSeek first agent and draw a second reviewer on each review's included studies: it excludes with
probability q where the first agent missed and s elsewhere (q = s is independence). A simulated stronger first agent
keeps each real DeepSeek miss with probability 0.3. The certifier is the unchanged T10 certifier.

A pair is truly admissible on a split if >= 90% of its held-out reviews meet the certified quantity at tau: r for a
dual certificate, e1 for a single one (for a pair the certifier rejects, the dual criterion on r is used).

Usage: python -I scripts/pair_range.py [--three-part]   -> outputs/t11_A_pairs.{json,md} (T10 rule)
       or outputs/t11_A_pairs_3part.{json,md} (three-part certificate, certify_t11.py)
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import TAU, certificate, pct  # noqa: E402
from certify_t11 import three_part  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import decisions  # noqa: E402

SEED, REPS = 2026, 20
THREE = "--three-part" in sys.argv
REAL = {"DeepSeek -> Kimi (C2)": ("first", "c2_second"), "Kimi -> DeepSeek": ("c2_second", "first"),
        "DeepSeek-2 -> Kimi": ("c1_second", "c2_second"), "Kimi -> DeepSeek-2": ("c2_second", "c1_second"),
        "OR(DeepSeek, Kimi) -> DeepSeek-2": ("or", "c1_second")}
SIM = {"sim independent strong (q=s=0.03)": (1.0, 0.03, 0.03), "sim independent medium (q=s=0.10)": (1.0, 0.10, 0.10),
       "sim independent weak (q=s=0.30)": (1.0, 0.30, 0.30), "sim dependent (q=0.50, s=0.03)": (1.0, 0.50, 0.03),
       "sim strongly dependent (q=0.90, s=0.03)": (1.0, 0.90, 0.03), "sim echo (q=1, s=0)": (1.0, 1.0, 0.0),
       "sim strong first + independent (q=s=0.10)": (0.3, 0.10, 0.10), "sim strong first + echo": (0.3, 1.0, 0.0)}


def row(first, second, n_ok):
    """first/second: lists of booleans 'excluded' over a review's scorable included studies."""
    n = len(first)
    x1, x2 = sum(first), sum(second)
    both = sum(a and b for a, b in zip(first, second))
    nan = math.nan
    return {"pairs": {"P": {"n_ok": n, "x1": x1, "x2": x2, "both": both, "rescued": x1 - both,
                            "e1": x1 / n if n else nan, "e2": x2 / n if n else nan, "r": both / n if n else nan}}}


def load_decisions(units):
    out = {}
    for u in units:
        d = {a: decisions(a, u["topic"], u["included"]) for a in ("first", "c1_second", "c2_second")}
        ok = [p for p in u["included"] if all(d[a][p] in ("include", "exclude") for a in d)]
        out[u["topic"]] = {a: [d[a][p] == "exclude" for p in ok] for a in d}
    return out


def build_rows(D, spec, rng):
    rows = {}
    for t, d in D.items():
        if spec[0] == "real":
            fa, sa = spec[1]
            first = [a and b for a, b in zip(d["first"], d["c2_second"])] if fa == "or" else d[fa]
            second = d[sa]
        else:
            keep, q, s = spec[1]
            first = [m and (rng.random() < keep) for m in d["first"]]
            second = [(rng.random() < q) if m else (rng.random() < s) for m in first]
        rows[t] = row(first, second, len(first))
    return rows


def evaluate(rows, cal, test):
    cal_rows = [rows[t] for t in cal if not math.isnan(rows[t]["pairs"]["P"]["r"])]
    test_rows = [rows[t] for t in test if not math.isnan(rows[t]["pairs"]["P"]["r"])]
    if THREE:
        c = three_part(cal_rows, "P")
        key = c["quantity"]
        safe_share = float(np.mean([x["pairs"]["P"][key] <= TAU for x in test_rows]))
        return {"decision": c["decision"], "U": c["U"], "U1": c["U1_bonf"], "rho": c["R"], "rho_L": c["R_L"],
                "safe_share": safe_share, "admit": c["admit"], "admissible": safe_share >= 0.9,
                "certified_unsafe": sum(x["pairs"]["P"][key] > TAU for x in test_rows) if c["admit"] else 0,
                "n_test": len(test_rows)}
    c = certificate(cal_rows, "P")
    key = "e1" if c["decision"] == "single" else "r"
    safe_share = float(np.mean([x["pairs"]["P"][key] <= TAU for x in test_rows]))
    admit = c["decision"] in ("dual", "single")
    truth = safe_share >= 0.9
    unsafe_cert = sum(x["pairs"]["P"][key] > TAU for x in test_rows) if admit else 0
    return {"decision": c["decision"], "U": c["U"], "U1": c["U1"], "rho": c["rho"], "rho_L": c["rho_L"],
            "safe_share": safe_share, "admit": admit, "admissible": truth, "certified_unsafe": unsafe_cert,
            "n_test": len(test_rows)}


def main():
    units = load_reviews("t10")
    D = load_decisions(units)
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    named = {"time": splits["time"], "type": splits["type"]}
    res = {}
    specs = [(n, ("real", v)) for n, v in REAL.items()] + [(n, ("sim", v)) for n, v in SIM.items()]
    for name, spec in specs:
        reps = 1 if spec[0] == "real" else REPS
        out = {"time": [], "type": [], "random50": []}
        for k in range(reps):
            rows = build_rows(D, spec, np.random.default_rng(SEED + k))
            for sp in ("time", "type"):
                out[sp].append(evaluate(rows, named[sp]["calibration"], named[sp]["test"]))
            for s in splits["random"][:50] if k < 4 else []:  # random splits: first 4 replicates keep runtime short
                out["random50"].append(evaluate(rows, s["calibration"], s["test"]))
        res[name] = out
    summary = {}
    for name, out in res.items():
        S = {}
        for sp, L in out.items():
            if not L:
                continue
            S[sp] = {"n_runs": len(L), "admit_rate": float(np.mean([x["admit"] for x in L])),
                     "admissible_rate": float(np.mean([x["admissible"] for x in L])),
                     "correct_rate": float(np.mean([x["admit"] == x["admissible"] for x in L])),
                     "wrong_admit": int(sum(x["admit"] and not x["admissible"] for x in L)),
                     "wrong_reject": int(sum((not x["admit"]) and x["admissible"] for x in L)),
                     "certified_unsafe_reviews": int(sum(x["certified_unsafe"] for x in L)),
                     "decisions": {d: sum(x["decision"] == d for x in L) for d in sorted({x["decision"] for x in L})},
                     "median_U": float(np.median([x["U"] for x in L])), "median_U1": float(np.median([x["U1"] for x in L])),
                     "median_rho": float(np.nanmedian([x["rho"] for x in L])),
                     "median_safe_share": float(np.median([x["safe_share"] for x in L]))}
        summary[name] = S
    allruns = [x for out in res.values() for sp in out for x in out[sp]]
    conf = {"admit&admissible": sum(x["admit"] and x["admissible"] for x in allruns),
            "admit&not": sum(x["admit"] and not x["admissible"] for x in allruns),
            "reject&admissible": sum((not x["admit"]) and x["admissible"] for x in allruns),
            "reject&not": sum((not x["admit"]) and not x["admissible"] for x in allruns)}
    tag = "t11_A_pairs_3part" if THREE else "t11_A_pairs"
    json.dump({"summary": summary, "confusion_all_runs": conf}, open(os.path.join(OUT, tag + ".json"), "w"), indent=1)
    L = ["# T11 step A: the certifier on a range of pairs", "",
         "Admissible = >= 90% of held-out reviews meet the certified quantity at 5%. Real pairs: 1 run per split; "
         f"simulated: {REPS} replicates (random splits: 4 replicates x 50 splits).", "",
         "| Pair | split | decisions | median U | median U1 | median rescue (T10 rule: raw; three-part: ratio R) | median share of test reviews safe | admit rate | truly admissible | correct | wrong admits | wrong rejects | certified-unsafe reviews |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, S in summary.items():
        for sp, v in S.items():
            dd = v["decisions"]
            L.append(f"| {name} | {sp} | {', '.join(f'{k} {n}' for k, n in dd.items())} | {pct(v['median_U'])} | {pct(v['median_U1'])} | "
                     f"{pct(v['median_rho'])} | {pct(v['median_safe_share'])} | {v['admit_rate']:.0%} | {v['admissible_rate']:.0%} | "
                     f"{v['correct_rate']:.0%} | {v['wrong_admit']} | {v['wrong_reject']} | {v['certified_unsafe_reviews']} |")
    L += ["", f"All runs, all pairs and splits: admit & admissible {conf['admit&admissible']}, admit & not admissible "
          f"{conf['admit&not']}, reject & admissible {conf['reject&admissible']}, reject & not admissible {conf['reject&not']}"]
    L[0] += " (three-part certificate)" if THREE else " (T10 rule)"
    open(os.path.join(OUT, tag + ".md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
