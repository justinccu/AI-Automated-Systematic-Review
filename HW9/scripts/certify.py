"""Certifier and baselines on the dev reviews (T9).

For each agent pair (first agent + one second agent) and each review k:
  e1 = share of eligible records the first agent excludes, e2 = same for the second agent,
  r_k = share of eligible records BOTH exclude (combined escape = 1 - recall of the pair) = e1 * P(e2 | e1),
  workload = estimated share of all candidates the pair sends to full text (ineligible part reweighted from the
  random ineligible sample), guard statistics from the random candidate sample.
Across reviews: pooled dependence lift P(e2|e1)/P(e2) with a review-cluster bootstrap CI, leave-one-review-out split
conformal bound U, its PAC (training-conditional) version, and three baselines. Failed or unparsable calls are left
out of every rate and counted separately.

Label level (--level): "ta" counts escapes among TA-eligible records (CLEF abstract qrels = the review's included
plus excluded references); "included" counts escapes among the studies the review finally included (content qrels).
The dev run showed the TA-level set holds many records whose abstracts plainly fail the criteria, so both are reported.

Usage: python -I scripts/certify.py --level {ta,included}   -> outputs/results_<level>.{json,md}, outputs/examples_<level>.md
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CACHE, HW9, OUT  # noqa: E402

PAIRS = {"C1": "c1_second", "C2": "c2_second", "C3": "c3_verify"}
ALPHA, DELTA, BOOT, SEED = 0.1, 0.05, 2000, 2026
CONTENT_QRELS = ["2018-TAR/Task2/Training/qrels/full.train.content.2018.qrels",
                 "2018-TAR/Task2/Testing/qrels/full.test.content.2018.qrels"]


def included_sets():
    inc = {}
    for rel in CONTENT_QRELS:
        for line in open(os.path.join(HW9, "data", "raw", "clef-tar", rel)):
            p = line.split()
            if len(p) >= 4 and int(p[3]) > 0:
                inc.setdefault(p[0], set()).add(p[2])
    return inc


def decisions(agent, topic, pmids):
    out = {}
    for p in pmids:
        f = os.path.join(CACHE, agent, f"{topic}_{p}.json")
        if os.path.exists(f):
            o = json.load(open(f))
            out[p] = o.get("decision") if o.get("status") == "ok" else None
        else:
            out[p] = "missing"
    return out


def binom_cdf(x, n, p):
    # scipy.stats fails to load in this environment (a broken compiled extension), so the two exact tools are inline
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, x + 1))


def conformal_index(k, alpha):
    """1-based order statistic for a marginal split-conformal upper bound; None if k is too small."""
    j = math.ceil((k + 1) * (1 - alpha))
    return j if j <= k else None


def pac_index(k, alpha, delta):
    """Smallest j with P(coverage >= 1-alpha) >= 1-delta: Binom(k, 1-alpha).cdf(j-1) >= 1-delta."""
    for j in range(1, k + 1):
        if binom_cdf(j - 1, k, 1 - alpha) >= 1 - delta:
            return j
    return None


def cp_upper(x, n, conf=0.95):
    """One-sided Clopper-Pearson upper bound: the p at which P(Binom(n, p) <= x) = 1 - conf, by bisection."""
    if x >= n:
        return 1.0
    lo, hi = x / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if binom_cdf(x, n, mid) > 1 - conf else (lo, mid)
    return hi


def kappa(a, b):
    pairs = [(x, y) for x, y in zip(a, b) if x in ("include", "exclude") and y in ("include", "exclude")]
    if not pairs:
        return float("nan")
    po = sum(x == y for x, y in pairs) / len(pairs)
    pa = sum(x == "include" for x, _ in pairs) / len(pairs)
    pb = sum(y == "include" for _, y in pairs) / len(pairs)
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def review_stats(d, abstracts):
    t, elig = d["topic"], d["eligible"]
    d1 = decisions("first", t, d["records"])
    row = {"topic": t, "n_eligible": len(elig), "n_candidates": d["n_candidates"],
           "first_failed": sum(d1[p] not in ("include", "exclude") for p in d["records"]),
           "eligible_no_abstract": sum(not abstracts[p]["abstract"] for p in elig), "pairs": {}}
    for name, agent in PAIRS.items():
        d2 = decisions(agent, t, d["records"])
        ok = [p for p in elig if d1[p] in ("include", "exclude") and d2[p] in ("include", "exclude")]
        n = len(ok)
        x1 = sum(d1[p] == "exclude" for p in ok)
        x2 = sum(d2[p] == "exclude" for p in ok)
        both = sum(d1[p] == "exclude" and d2[p] == "exclude" for p in ok)
        # workload does not depend on the label level: TA-eligible records sent on + reweighted ineligible sample
        ta = [p for p in d.get("ta_eligible", elig) if d1[p] in ("include", "exclude") and d2[p] in ("include", "exclude")]
        ta_sent = sum(d1[p] == "include" or d2[p] == "include" for p in ta) / len(ta) if ta else float("nan")
        inel = [p for p in d["workload_sample"] if d1[p] in ("include", "exclude") and d2[p] in ("include", "exclude")]
        inc_rate = sum(d1[p] == "include" or d2[p] == "include" for p in inel) / len(inel) if inel else float("nan")
        workload = (ta_sent * len(d.get("ta_eligible", elig)) + inc_rate * d["n_ineligible"]) / d["n_candidates"]
        g = [p for p in d["guard_sample"] if d1[p] in ("include", "exclude") and d2[p] in ("include", "exclude")]
        nan = float("nan")
        row["pairs"][name] = {
            "n_ok": n, "failed": len(elig) - n, "x1": x1, "x2": x2, "both": both,
            "e1": x1 / n if n else nan, "e2": x2 / n if n else nan, "r": both / n if n else nan,
            "p_e2_given_e1": both / x1 if x1 else nan,
            "workload": workload,
            "guard_first_exclusion_rate": sum(d1[p] == "exclude" for p in g) / len(g) if g else float("nan"),
            "guard_disagreement_rate": sum(d1[p] != d2[p] for p in g) / len(g) if g else float("nan"),
            "kappa_guard": kappa([d1[p] for p in g], [d2[p] for p in g]),
        }
    return row


def pooled_lift(rows, name, idx):
    x1 = sum(rows[i]["pairs"][name]["x1"] for i in idx)
    both = sum(rows[i]["pairs"][name]["both"] for i in idx)
    x2 = sum(rows[i]["pairs"][name]["x2"] for i in idx)
    n = sum(rows[i]["pairs"][name]["n_ok"] for i in idx)
    if not n:
        return float("nan"), float("nan"), float("nan")
    if not x1 or not x2:
        return float("nan"), both / x1 if x1 else float("nan"), x2 / n
    return (both / x1) / (x2 / n), both / x1, x2 / n


def main():
    level = sys.argv[sys.argv.index("--level") + 1] if "--level" in sys.argv else "ta"
    dev = json.load(open(os.path.join(HW9, "data", "dev.json")))
    abstracts = json.load(open(os.path.join(HW9, "data", "abstracts.json")))
    if level == "included":  # every included study is TA-eligible in CLEF (checked on the dev reviews)
        inc = included_sets()
        dev = [dict(d, ta_eligible=d["eligible"], eligible=sorted(inc.get(d["topic"], set()) & set(d["eligible"])))
               for d in dev]
    rows = [review_stats(d, abstracts) for d in dev]
    K = len(rows)
    rng = np.random.default_rng(SEED)
    summary = {"K": K, "alpha": ALPHA, "delta": DELTA,
               "conformal_index_full": conformal_index(K, ALPHA), "pac_index_full": pac_index(K, ALPHA, DELTA),
               "min_K_conformal": next(k for k in range(1, 500) if conformal_index(k, ALPHA)),
               "min_K_pac": next(k for k in range(1, 500) if pac_index(k, ALPHA, DELTA)), "pairs": {}}
    for name in PAIRS:
        r = np.array([row["pairs"][name]["r"] for row in rows])
        lift, pe2e1, pe2 = pooled_lift(rows, name, range(K))
        boots = [pooled_lift(rows, name, rng.integers(0, K, K))[0] for _ in range(BOOT)]
        boots = [b for b in boots if not math.isnan(b)]
        loo = []
        for k in range(K):
            others = [i for i in range(K) if i != k]
            ro = np.sort(r[others])
            j = conformal_index(K - 1, ALPHA)
            u_conf = float(ro[j - 1]) if j else float("inf")
            j_pac = pac_index(K - 1, ALPHA, DELTA)
            u_pac = float(ro[j_pac - 1]) if j_pac else float("inf")
            p = [rows[i]["pairs"][name] for i in others]
            n_all = sum(q["n_ok"] for q in p)
            u_ind = cp_upper(sum(q["x1"] for q in p), n_all) * cp_upper(sum(q["x2"] for q in p), n_all)
            u_pool = cp_upper(sum(q["both"] for q in p), n_all)
            loo.append({"topic": rows[k]["topic"], "r": float(r[k]), "U_conformal": u_conf, "U_pac": u_pac,
                        "U_independence": u_ind, "U_pooled_item_ci": u_pool})
        cover = lambda key: sum(x["r"] <= x[key] for x in loo) / K  # noqa: E731
        j = conformal_index(K, ALPHA)
        summary["pairs"][name] = {
            "mean_e1": float(np.mean([row["pairs"][name]["e1"] for row in rows])),
            "mean_e2": float(np.mean([row["pairs"][name]["e2"] for row in rows])),
            "mean_r": float(r.mean()), "max_r": float(r.max()),
            "naive_product_of_means": float(np.mean([row["pairs"][name]["e1"] for row in rows])
                                            * np.mean([row["pairs"][name]["e2"] for row in rows])),
            "pooled_P_e2_given_e1": pe2e1, "pooled_P_e2": pe2, "lift": lift,
            "lift_ci95": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))] if boots else None,
            "U_full_bank": float(np.sort(r)[j - 1]) if j else float("inf"),
            "mean_workload": float(np.nanmean([row["pairs"][name]["workload"] for row in rows])),
            "loo_coverage": {k: cover(k) for k in ("U_conformal", "U_pac", "U_independence", "U_pooled_item_ci")},
            "loo": loo,
        }
    summary["level"] = level
    json.dump({"rows": rows, "summary": summary}, open(os.path.join(OUT, f"results_{level}.json"), "w"), indent=1)
    write_markdown(rows, summary)
    write_examples(dev, abstracts, level)


def pct(x):
    return "n/a" if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))) else f"{100 * x:.1f}%"


def write_markdown(rows, s):
    L = [f"# T9 dev results (label level: {s['level']})", "",
         f"K = {s['K']} dev reviews, alpha = {s['alpha']}. Conformal index at K: {s['conformal_index_full']} "
         f"(needs K >= {s['min_K_conformal']}); PAC index (delta = {s['delta']}): {s['pac_index_full']} "
         f"(needs K >= {s['min_K_pac']}).", "", "## Per review", "",
         "| Review | Eligible | first failed | e1 | " + " | ".join(f"{n}: e2 / r / P(e2|e1)" for n in PAIRS) + " |",
         "|---|---|---|---|" + "---|" * len(PAIRS)]
    for row in rows:
        cells = [f"{pct(row['pairs'][n]['e2'])} / **{pct(row['pairs'][n]['r'])}** / {pct(row['pairs'][n]['p_e2_given_e1'])}"
                 for n in PAIRS]
        L.append(f"| {row['topic']} | {row['n_eligible']} | {row['first_failed']} | {pct(row['pairs']['C1']['e1'])} | "
                 + " | ".join(cells) + " |")
    L += ["", "## Per pair", "",
          "| Pair | mean e1 | mean e2 | mean r | max r | e1*e2 (means) | P(e2|e1) | P(e2) | lift [95% CI] | U (K=10) "
          "| LOO coverage: conformal / PAC / independence / pooled CI | mean workload |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, p in s["pairs"].items():
        ci = p["lift_ci95"] or [float("nan"), float("nan")]
        cov = p["loo_coverage"]
        L.append(f"| {n} | {pct(p['mean_e1'])} | {pct(p['mean_e2'])} | {pct(p['mean_r'])} | {pct(p['max_r'])} | "
                 f"{pct(p['naive_product_of_means'])} | {pct(p['pooled_P_e2_given_e1'])} | {pct(p['pooled_P_e2'])} | "
                 f"{p['lift']:.2f} [{ci[0]:.2f}, {ci[1]:.2f}] | {pct(p['U_full_bank'])} | "
                 f"{pct(cov['U_conformal'])} / {pct(cov['U_pac'])} / {pct(cov['U_independence'])} / "
                 f"{pct(cov['U_pooled_item_ci'])} | {pct(p['mean_workload'])} |")
    L += ["", "## Leave-one-review-out bounds", ""]
    for n, p in s["pairs"].items():
        L.append(f"**{n}**: " + "; ".join(f"{x['topic']} r={pct(x['r'])} U={pct(x['U_conformal'])} "
                                          f"ind={pct(x['U_independence'])} pool={pct(x['U_pooled_item_ci'])}"
                                          for x in p["loo"]))
        L.append("")
    L += ["## Guard statistics (random candidate sample)", "",
          "| Review | first exclusion rate | " + " | ".join(f"{n} disagreement / kappa" for n in PAIRS) + " |",
          "|---|---|" + "---|" * len(PAIRS)]
    for row in rows:
        L.append(f"| {row['topic']} | {pct(row['pairs']['C1']['guard_first_exclusion_rate'])} | " + " | ".join(
            f"{pct(row['pairs'][n]['guard_disagreement_rate'])} / {row['pairs'][n]['kappa_guard']:.2f}" for n in PAIRS) + " |")
    open(os.path.join(OUT, f"results_{s['level']}.md"), "w").write("\n".join(L) + "\n")


def write_examples(dev, abstracts, level):
    """Eligible records the pair rescued, missed together, and echo flips (blind Kimi rescues, verifier Kimi follows)."""
    cats = {"rescued_by_C2": [], "missed_by_all_pairs": [], "echo_flip_C3": [], "C3_rescue_C2_missed": []}
    for d in dev:
        t, recs = d["topic"], d["eligible"]
        a1, b1, c2, c3 = (decisions(ag, t, recs) for ag in ("first", "c1_second", "c2_second", "c3_verify"))
        for p in recs:
            if a1[p] != "exclude":
                continue
            if c2[p] == "include":
                cats["rescued_by_C2"].append((t, p))
            if b1[p] == "exclude" and c2[p] == "exclude" and c3[p] == "exclude":
                cats["missed_by_all_pairs"].append((t, p))
            if c2[p] == "include" and c3[p] == "exclude":
                cats["echo_flip_C3"].append((t, p))
            if c2[p] == "exclude" and c3[p] == "include":
                cats["C3_rescue_C2_missed"].append((t, p))
    L = ["# T9 dev examples (eligible records the first agent excluded)", ""]
    L += [f"- {k}: {len(v)}" for k, v in cats.items()]
    for k, v in cats.items():
        L += ["", f"## {k} ({len(v)})", ""]
        for t, p in v[:4]:
            rs = {}
            for ag in ("first", "c1_second", "c2_second", "c3_verify"):
                f = os.path.join(CACHE, ag, f"{t}_{p}.json")
                rs[ag] = json.load(open(f)) if os.path.exists(f) else {}
            L.append(f"### {t} / PMID {p}: {abstracts[p]['title']}")
            L.append(f"Abstract ({len(abstracts[p]['abstract'])} chars): {abstracts[p]['abstract'][:400]}...")
            for ag, o in rs.items():
                L.append(f"- **{ag}**: {o.get('decision')} — {o.get('reason')}")
            L.append("")
    open(os.path.join(OUT, f"examples_{level}.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
