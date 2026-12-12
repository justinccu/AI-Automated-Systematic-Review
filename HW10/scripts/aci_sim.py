"""T11: adaptive conformal inference on time-ordered reviews (PROTOCOL_T11.md, 2026-12-10, exploratory).

Gibbs and Candes (NeurIPS 2021): alpha_{t+1} = alpha_t + gamma * (alpha - err_t). U_t is the conformal bound at alpha_t
from all earlier reviews (or a sliding window). Reviews arrive in date_pmid order (label-free); random orders give the
exchangeable reference.

Usage: python -I scripts/aci_sim.py   -> outputs/t11_aci.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, ROOT  # noqa: E402

ALPHA, GAMMAS, SEED, ORDERS, WINDOW = 0.1, (0.01, 0.05, 0.1), 2026, 1000, 30


def bound(scores, a):
    s = np.sort(scores)
    k = len(s)
    if a <= 1.0 / (k + 1):
        return 1.0, True
    if a >= 1.0:
        return 0.0, False
    j = math.ceil((k + 1) * (1 - a))
    return float(s[min(max(j, 1), k) - 1]), False


def run(r, burn, method, gamma=None):
    a, err, U, triv = ALPHA, [], [], []
    for t in range(burn, len(r)):
        bank = r[:t] if method != "window" else r[max(0, t - WINDOW):t]
        u, tr = bound(bank, a if method == "aci" else ALPHA)
        e = float(r[t] > u)
        err.append(e); U.append(u); triv.append(tr)
        if method == "aci":
            a = a + gamma * (ALPHA - e)
    return np.array(err), np.array(U), np.array(triv)


def summarise(r, burn, methods):
    out = {}
    for name, (m, g) in methods.items():
        e, U, tr = run(r, burn, m, g)
        out[name] = {"miscoverage": float(e.mean()), "median_U": float(np.median(U)), "trivial_share": float(tr.mean()),
                     "miscoverage_second_half": float(e[len(e) // 2:].mean())}
    return out


def main():
    bank = {b["topic"]: b for b in json.load(open(os.path.join(ROOT, "data", "bank_t10.json")))}
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    units = json.load(open(os.path.join(ROOT, "data", "units_t10.json")))["units"]
    methods = {"fixed, growing bank": ("fixed", None), "fixed, last 30 reviews": ("window", None),
               **{f"ACI gamma {g}": ("aci", g) for g in GAMMAS}}
    streams = {"all 80 (burn-in 20)": ([u["topic"] for u in units], 20, methods),
               "Intervention 35 (burn-in 10)": ([u["topic"] for u in units if u["type"] == "Intervention"], 10,
                                                {k: v for k, v in methods.items() if v[0] != "window"})}
    res, L = {}, ["# T11: adaptive conformal inference on time-ordered reviews (C2, target miscoverage 10%)", ""]
    for sname, (ts, burn, meth) in streams.items():
        ts = sorted(ts, key=lambda t: bank[t]["date_pmid"])
        r = np.array([rows[t]["pairs"]["C2"]["r"] for t in ts])
        T = len(r) - burn
        timed = summarise(r, burn, meth)
        rng = np.random.default_rng(SEED)
        rand = {k: {"miscoverage": [], "median_U": [], "trivial_share": []} for k in meth}
        for _ in range(ORDERS):
            rp = rng.permutation(r)
            for k, v in summarise(rp, burn, meth).items():
                for q in rand[k]:
                    rand[k][q].append(v[q])
        res[sname] = {"T": T, "time_order": timed,
                      "random_orders": {k: {q: float(np.mean(v)) for q, v in d.items()} for k, d in rand.items()},
                      "aci_bound": {str(g): (max(ALPHA, 1 - ALPHA) + g) / (g * T) for g in GAMMAS}}
        L += [f"## {sname}: {T} test reviews", "",
              "| Method | time order: miscoverage | second half | median U | trivial U | random orders: miscoverage | median U | trivial U |",
              "|---|---|---|---|---|---|---|---|"]
        for k in meth:
            a, b = timed[k], res[sname]["random_orders"][k]
            L.append(f"| {k} | {a['miscoverage']:.1%} | {a['miscoverage_second_half']:.1%} | {100*a['median_U']:.1f}% | {a['trivial_share']:.0%} | "
                     f"{b['miscoverage']:.1%} | {100*b['median_U']:.1f}% | {b['trivial_share']:.0%} |")
        L += ["", "ACI guarantee: abs(miscoverage - 10%) <= " + ", ".join(f"{v:.2f} (gamma {g})" for g, v in res[sname]["aci_bound"].items()), ""]
    json.dump(res, open(os.path.join(OUT, "t11_aci.json"), "w"), indent=1)
    open(os.path.join(OUT, "t11_aci.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
