"""T10 certifier: the four-part certificate, its decision rule, and the coverage harness (PROTOCOL.md, sections 3, 6, 7).

A bank is a list of scored units (score.unit_stats). For one pair, the certificate is
  U1, U2  split-conformal upper bounds on e1 and e2 (the ceil((K+1)(1-alpha))-th smallest score; 1.0 if K is too small)
  rho     pooled rescue rate 1 - sum(both) / sum(x1), with rho_L its one-sided 95% lower bound (unit bootstrap)
  U       the same conformal bound on the combined escape r
and the decision is "dual" if rho_L >= rho* and U <= tau, else "single" if U1 <= tau, else "none".
Units whose rate is undefined (no scorable included study) leave that score's list.

Usage: python -I scripts/certify_t10.py --tracer   -> outputs/tracer_report.{md,json}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify import binom_cdf, conformal_index, cp_upper, pac_index  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import PAIRS, decisions, included_sets, unit_stats  # noqa: E402

ALPHA, DELTA, RHO_STAR, TAU, BOOT, SEED = 0.1, 0.05, 0.5, 0.05, 2000, 2026


def _finite(xs):
    return [x for x in xs if x is not None and not math.isnan(x)]


def conformal_upper(scores, alpha=ALPHA):
    s = sorted(_finite(scores))
    j = conformal_index(len(s), alpha)
    return s[j - 1] if j else 1.0


def pac_upper(scores, alpha=ALPHA, delta=DELTA):
    s = sorted(_finite(scores))
    j = pac_index(len(s), alpha, delta)
    return s[j - 1] if j else None


def _arrays(rows, pair):
    q = [r["pairs"][pair] for r in rows]
    return (np.array([x["x1"] for x in q], float), np.array([x["both"] for x in q], float),
            np.array([x["x2"] or 0 for x in q], float), np.array([x["n_ok"] for x in q], float))


def boot_index(k, seed=SEED, boot=BOOT):
    return np.random.default_rng(seed).integers(0, k, (boot, k))


def rescue_lower(x1, both, idx):
    """Pooled rescue rate and its one-sided 95% lower bound over unit-bootstrap resamples idx (boot x K)."""
    rho = 1 - both.sum() / x1.sum() if x1.sum() else math.nan
    sx1 = x1[idx].sum(1)
    ok = sx1 > 0
    rb = 1 - both[idx].sum(1)[ok] / sx1[ok]
    return rho, (float(np.percentile(rb, 5)) if ok.any() else math.nan)


def certificate(bank, pair, alpha=ALPHA, rho_star=RHO_STAR, tau=TAU, seed=SEED):
    q = [r["pairs"][pair] for r in bank]
    x1, both, x2, n = _arrays(bank, pair)
    idx = boot_index(len(bank), seed)
    rho, rho_l = rescue_lower(x1, both, idx)
    lift, ci = math.nan, None
    if pair != "C3" and x1.sum() and x2.sum():
        lift = (both.sum() / x1.sum()) / (x2.sum() / n.sum())
        bx1, bx2, bn = x1[idx].sum(1), x2[idx].sum(1), n[idx].sum(1)
        ok = (bx1 > 0) & (bx2 > 0)
        bl = (both[idx].sum(1)[ok] / bx1[ok]) / (bx2[ok] / bn[ok])
        ci = [float(np.percentile(bl, 2.5)), float(np.percentile(bl, 97.5))]
    c = {"pair": pair, "K": len(bank), "first_agent_misses": int(x1.sum()),
         "U1": conformal_upper([x["e1"] for x in q], alpha),
         "U2": conformal_upper([x["e2"] for x in q], alpha) if pair != "C3" else None,
         "U": conformal_upper([x["r"] for x in q], alpha),
         "U_pac": pac_upper([x["r"] for x in q], alpha),
         "rho": rho, "rho_L": rho_l, "lift": lift, "lift_ci95": ci}
    c["independence"] = "pass" if c["rho_L"] >= rho_star else "fail"
    c["decision"] = decide(c, rho_star, tau)
    return c


def decide(c, rho_star=RHO_STAR, tau=TAU):
    if c["rho_L"] >= rho_star and c["U"] <= tau:
        return "dual"
    return "single" if c["U1"] <= tau else "none"


def shuffled_power(bank, pair, rho_star=RHO_STAR, n_shuffle=1000, seed=SEED):
    """Negative control: within each unit, the second agent's exclusions are reassigned at random among the unit's
    scorable included studies, so its e2 per unit is kept but its errors no longer track the first agent's. The overlap
    'both' is then hypergeometric(n_ok, x1, x2), sampled directly. Returns the pass rate of the rho_L >= rho* test."""
    x1, _, x2, n = _arrays(bank, pair)
    rng = np.random.default_rng(seed + 1)
    idx = boot_index(len(bank), seed)
    m = n > 0
    passes, rhos = 0, []
    for _ in range(n_shuffle):
        both = np.zeros_like(x1)
        both[m] = rng.hypergeometric(x2[m].astype(int), (n[m] - x2[m]).astype(int), x1[m].astype(int))
        rho, rho_l = rescue_lower(x1, both, idx)
        rhos.append(rho)
        passes += rho_l >= rho_star
    return {"pass_rate": passes / n_shuffle, "mean_rho": float(np.nanmean(rhos)),
            "expected_rho_if_independent": float(1 - (x1 * x2 / np.where(n > 0, n, 1)).sum() / x1.sum())
            if x1.sum() else math.nan, "first_agent_misses": int(x1.sum())}


def cp_interval(x, n, conf=0.95):
    """Two-sided Clopper-Pearson interval for x successes in n."""
    a = (1 - conf) / 2

    def solve(f, lo, hi):
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    low = 0.0 if x == 0 else solve(lambda p: 1 - binom_cdf(x - 1, n, p) < a, 0.0, x / n)
    high = 1.0 if x == n else solve(lambda p: binom_cdf(x, n, p) > a, x / n, 1.0)
    return low, high


def independence_bound(bank, pair):
    """Baseline B1: CP95 upper(pooled e1) x CP95 upper(pooled e2); undefined for the verifier pair."""
    if pair == "C3":
        return None
    p = [r["pairs"][pair] for r in bank]
    n = sum(q["n_ok"] for q in p)
    return cp_upper(sum(q["x1"] for q in p), n) * cp_upper(sum(q["x2"] for q in p), n)


def dev_rows():
    """The 10 T9 dev reviews scored as T10 units at the included level (random sample = T9 guard sample)."""
    inc, ab = included_sets(), json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    rows = []
    for d in load_reviews("dev"):
        u = dict(d, included=sorted(inc.get(d["topic"], set()) & set(d["eligible"])),
                 random_sample=d["guard_sample"], date_year=None)
        rows.append(unit_stats(u, ab))
    return rows


def pct(x):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}%"


def tracer():
    ab = json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    pick = json.load(open(os.path.join(ROOT, "data", "tracer_units.json")))["units"]
    units = {u["topic"]: u for u in load_reviews("t10")}
    tests = [unit_stats(units[t], ab) for t in pick.values()]
    bank = dev_rows()
    L = ["# Ticket 04 tracer: three T10 units end to end", "",
         "Bank = the 10 T9 dev reviews (stand-in; K = 10 forces U to the largest r_k), included level. Pipeline check, "
         "not a result.", "", "## Per test unit", "",
         "| Stratum | Unit | included | first failed | e1 | C1 e2 / r | C2 e2 / r | C3 r | first misses | rescued C1 / C2 / C3 | workload C2 |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (stratum, t), row in zip(pick.items(), tests):
        p = row["pairs"]
        L.append(f"| {stratum} | {t} | {row['n_included']} | {row['first_failed']} | {pct(p['C1']['e1'])} | "
                 f"{pct(p['C1']['e2'])} / {pct(p['C1']['r'])} | {pct(p['C2']['e2'])} / {pct(p['C2']['r'])} | "
                 f"{pct(p['C3']['r'])} | {p['C1']['x1']} | {p['C1']['rescued']} / {p['C2']['rescued']} / "
                 f"{p['C3']['rescued']} | {pct(p['C2']['workload'])} |")
    L += ["", "## Four-part certificate from the dev bank, and coverage of the three units", "",
          "| Pair | K | U1 | U2 | rho [rho_L] | U | lift [95% CI] | independence | decision | B1 e1*e2 bound | covered by U | covered by B1 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    certs = {}
    for pair in PAIRS:
        c = certificate(bank, pair)
        b1 = independence_bound(bank, pair)
        certs[pair] = dict(c, B1=b1)
        rs = [row["pairs"][pair]["r"] for row in tests]
        ci = c["lift_ci95"]
        L.append(f"| {pair} | {c['K']} | {pct(c['U1'])} | {pct(c['U2'])} | {pct(c['rho'])} [{pct(c['rho_L'])}] | "
                 f"{pct(c['U'])} | {c['lift']:.2f} [{ci[0]:.2f}, {ci[1]:.2f}] | {c['independence']} | {c['decision']} | "
                 f"{pct(b1)} | {sum(r <= c['U'] for r in rs)}/3 | "
                 f"{'n/a' if b1 is None else str(sum(r <= b1 for r in rs)) + '/3'} |" if ci else
                 f"| {pair} | {c['K']} | {pct(c['U1'])} | {pct(c['U2'])} | {pct(c['rho'])} [{pct(c['rho_L'])}] | "
                 f"{pct(c['U'])} | n/a | {c['independence']} | {c['decision']} | {pct(b1)} | "
                 f"{sum(r <= c['U'] for r in rs)}/3 | {'n/a' if b1 is None else str(sum(r <= b1 for r in rs)) + '/3'} |")
    L += ["", "## Spot check: every included study the first agent excluded, with each agent's raw decision", ""]
    for t in pick.values():
        u = units[t]
        d = {a: decisions(a, t, u["included"]) for a in ("first", "c1_second", "c2_second", "c3_verify")}
        for p in u["included"]:
            if d["first"][p] == "exclude":
                L.append(f"- {t} / PMID {p}: " + ", ".join(f"{a}={d[a][p]}" for a in d) + f" | {ab[p]['title'][:90]}")
    open(os.path.join(OUT, "tracer_report.md"), "w").write("\n".join(L) + "\n")
    json.dump({"tests": tests, "bank": bank, "certificates": certs}, open(os.path.join(OUT, "tracer_report.json"), "w"),
              indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    if "--tracer" in sys.argv:
        tracer()
