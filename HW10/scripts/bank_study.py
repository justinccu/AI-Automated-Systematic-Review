"""Ticket 08: which bank makes the bound transfer to a new review, what drives escape, and ablations (PROTOCOL.md sec. 5, 8).

Banks, built per test unit from that split's calibration units (bound on the combined escape r, alpha = 0.1):
  all       every calibration unit (as in ticket 06)
  type      calibration units of the same review type; abstain if fewer than 9 (no conformal bound exists)
  near      the 19 most similar calibration units by cosine of bge-small-en-v1.5 embeddings of title + objectives +
            criteria (the T9 pilot text); U = 18th smallest r
  weighted  weighted split conformal: w_k = exp(-(1 - cos_k) / h), h = median (1 - cos) over calibration pairs, the
            new review weighted 1; U = smallest r_(i) with cumulative weight share >= 1 - alpha
Guard (any bank): abstain if the new review's maximum cosine to the bank is below the 5th percentile of the bank units'
leave-one-out maximum cosine.
Features (label-free) against r (C2) and e1 over all units: Spearman, 10,000-permutation p, Holm correction; and
leave-one-out prediction of r (5-nearest on standardised features, ridge) against predicting the mean.
Ablations on the random splits and the time split: K in {10, 20, 30, all}, alpha in {0.05, 0.1, 0.2}, min included >= 5.

Usage: python -I scripts/bank_study.py   (after main_results.py) -> outputs/results_t10_bank.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import ALPHA, TAU, conformal_upper, cp_interval, pct  # noqa: E402
from common import CACHE, OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402

MODEL, SEED, PERMS = "BAAI/bge-small-en-v1.5", 2026, 10000
PAIRS = ("C1", "C2", "C3")
SPLITS = ["time", "type", "time_dta", "time_intervention"]
BANKS = ["all", "type", "near", "weighted"]


def review_text(u):
    return f"{u['title']}\n\nObjectives: {u['criteria']['objectives']}\n\nSelection criteria: {u['criteria']['selection_criteria']}"


def embeddings(units):
    path = os.path.join(CACHE, "embeddings", "t10_review_text.json")
    if os.path.exists(path):
        E = json.load(open(path))
    else:
        from fastembed import TextEmbedding
        client = TextEmbedding(MODEL)
        vecs = [v.tolist() for v in client.embed([review_text(u) for u in units])]
        E = {u["topic"]: v for u, v in zip(units, vecs)}
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump({"model": MODEL, **E}, open(path, "w"))
    E = {k: np.array(v) for k, v in E.items() if k != "model"}
    return {k: v / np.linalg.norm(v) for k, v in E.items()}


def weighted_upper(r, w, alpha=ALPHA):
    order = np.argsort(r)
    cum = np.cumsum(w[order]) / (w.sum() + 1.0)
    hit = np.nonzero(cum >= 1 - alpha)[0]
    return float(r[order][hit[0]]) if len(hit) else 1.0


def bound(bank_name, test, cal, rows, E, pair, alpha=ALPHA):
    rate = lambda ts: np.array([rows[t]["pairs"][pair]["r"] for t in ts])  # noqa: E731
    if bank_name == "all":
        return conformal_upper(list(rate(cal)), alpha)
    if bank_name == "type":
        same = [t for t in cal if rows[t]["type"] == rows[test]["type"]]
        return conformal_upper(list(rate(same)), alpha) if len(same) >= 9 else None
    cos = np.array([E[test] @ E[t] for t in cal])
    if bank_name == "near":
        near = [cal[i] for i in np.argsort(-cos)[:19]]
        return conformal_upper(list(rate(near)), alpha)
    pair_d = [1 - E[a] @ E[b] for i, a in enumerate(cal) for b in cal[i + 1:]]
    h = float(np.median(pair_d))
    return weighted_upper(rate(cal), np.exp(-(1 - cos) / h), alpha)


def guard_abstains(test, cal, E):
    loo = [max(E[a] @ E[b] for b in cal if b != a) for a in cal]
    return max(E[test] @ E[t] for t in cal) < np.percentile(loo, 5)


def summarize(recs):
    """recs: list of (bound or None, r, abstained_by_guard)."""
    issued = [(b, r) for b, r, g in recs if b is not None and not g]
    cov = sum(r <= b for b, r in issued)
    return {"n": len(recs), "abstained": len(recs) - len(issued), "covered": cov,
            "coverage": cov / len(issued) if issued else math.nan,
            "ci95": cp_interval(cov, len(issued)) if issued else None,
            "median_U": float(np.median([b for b, _ in issued])) if issued else math.nan,
            "certified": sum(b <= TAU for b, _ in issued),
            "certified_unsafe": sum(b <= TAU and r > TAU for b, r in issued)}


def bank_comparison(rows, E, splits, pair, use_guard):
    usable = lambda ts: [t for t in ts if not math.isnan(rows[t]["pairs"][pair]["r"])]  # noqa: E731
    out = {}
    for name in SPLITS:
        cal, test = usable(splits[name]["calibration"]), usable(splits[name]["test"])
        out[name] = {}
        for b in BANKS:
            recs = []
            for t in test:
                g = use_guard and guard_abstains(t, cal, E)
                recs.append((bound(b, t, cal, rows, E, pair), rows[t]["pairs"][pair]["r"], g))
            out[name][b] = summarize(recs)
    acc = {b: [] for b in BANKS}
    widths = {b: [] for b in BANKS}
    for sp in splits["random"][:50]:  # 50 of the 200 random splits keep the per-unit banks affordable
        cal, test = usable(sp["calibration"]), usable(sp["test"])
        for b in BANKS:
            s = summarize([(bound(b, t, cal, rows, E, pair), rows[t]["pairs"][pair]["r"],
                            use_guard and guard_abstains(t, cal, E)) for t in test])
            if not math.isnan(s["coverage"]):
                acc[b].append(s["coverage"])
                widths[b].append(s["median_U"])
    out["random50"] = {b: {"mean_coverage": float(np.mean(acc[b])), "p2.5": float(np.percentile(acc[b], 2.5)),
                           "p97.5": float(np.percentile(acc[b], 97.5)), "median_U": float(np.median(widths[b]))}
                       for b in BANKS if acc[b]}
    return out


def guard_value(rows, E, splits, pair):
    """Do the guard's abstentions fall on units the all-bank fails to cover, more often than chance?"""
    out = {}
    for name in SPLITS:
        cal = [t for t in splits[name]["calibration"] if not math.isnan(rows[t]["pairs"][pair]["r"])]
        test = [t for t in splits[name]["test"] if not math.isnan(rows[t]["pairs"][pair]["r"])]
        U = conformal_upper([rows[t]["pairs"][pair]["r"] for t in cal])
        miss = {t for t in test if rows[t]["pairs"][pair]["r"] > U}
        abst = {t for t in test if guard_abstains(t, cal, E)}
        out[name] = {"test": len(test), "all_bank_failures": len(miss), "abstained": len(abst),
                     "failures_among_abstained": len(miss & abst),
                     "base_rate": len(miss) / len(test) if test else math.nan}
    return out


def ranks(x):
    """Average ranks (ties share the mean rank), as Spearman's correlation requires; many r values tie at 0."""
    x = np.asarray(x, float)
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    r[order] = np.arange(1, len(x) + 1)
    for v in np.unique(x):
        m = x == v
        r[m] = r[m].mean()
    return r


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return float(np.corrcoef(ranks(x), ranks(y))[0, 1])


def features(rows, units, E):
    U = {u["topic"]: u for u in units}
    ts = sorted(rows)
    F = {
        "review type (Intervention = 1)": [float(rows[t]["type"] == "Intervention") for t in ts],
        "search year": [float(rows[t]["date_year"]) for t in ts],
        "criteria length (words)": [float(len(U[t]["criteria"]["selection_criteria"].split())) for t in ts],
        "log candidates": [math.log(rows[t]["n_candidates"]) for t in ts],
        "share of random sample without abstract": [rows[t]["random_no_abstract_rate"] for t in ts],
        "first-agent exclusion rate, random sample": [rows[t]["random_first_exclusion_rate"] for t in ts],
        "C2 disagreement rate, random sample": [rows[t]["pairs"]["C2"]["random_disagreement_rate"] for t in ts],
        "max cosine to other units": [max(E[t] @ E[s] for s in ts if s != t) for t in ts],
    }
    return ts, F


def feature_analysis(rows, units, E):
    rng = np.random.default_rng(SEED)
    ts, F = features(rows, units, E)
    out = {}
    for target, get in (("C2 r", lambda t: rows[t]["pairs"]["C2"]["r"]), ("e1", lambda t: rows[t]["pairs"]["C1"]["e1"])):
        y = np.array([get(t) for t in ts])
        res = []
        for name, x in F.items():
            x = np.array(x)
            ok = ~np.isnan(x) & ~np.isnan(y)
            rho = spearman(x[ok], y[ok])
            null = np.array([spearman(x[ok], rng.permutation(y[ok])) for _ in range(PERMS)])
            p = float((1 + np.sum(np.abs(null) >= abs(rho))) / (PERMS + 1))
            res.append({"feature": name, "spearman": rho, "p": p, "n": int(ok.sum())})
        order = sorted(range(len(res)), key=lambda i: res[i]["p"])
        m = len(res)
        running = 0.0
        for rank, i in enumerate(order):  # Holm step-down adjusted p
            running = max(running, min(1.0, (m - rank) * res[i]["p"]))
            res[i]["p_holm"] = running
        X = np.column_stack([np.nan_to_num(np.array(v), nan=np.nanmean(v)) for v in F.values()])
        Z = (X - X.mean(0)) / np.where(X.std(0) > 0, X.std(0), 1)
        ok = ~np.isnan(y)
        Z, yy = Z[ok], y[ok]
        e_mean, e_knn, e_ridge = [], [], []
        for k in range(len(yy)):
            tr = np.arange(len(yy)) != k
            e_mean.append(abs(yy[k] - yy[tr].mean()))
            d = np.linalg.norm(Z[tr] - Z[k], axis=1)
            e_knn.append(abs(yy[k] - yy[tr][np.argsort(d)[:5]].mean()))
            A = np.column_stack([np.ones(tr.sum()), Z[tr]])
            beta = np.linalg.solve(A.T @ A + np.diag([0] + [1.0] * Z.shape[1]), A.T @ yy[tr])
            e_ridge.append(abs(yy[k] - np.r_[1, Z[k]] @ beta))
        out[target] = {"features": res, "loo_mae": {"predict mean": float(np.mean(e_mean)),
                                                    "5-nearest on features": float(np.mean(e_knn)),
                                                    "ridge on features": float(np.mean(e_ridge))}}
    return out


def ablations(rows, splits, pair):
    rng = np.random.default_rng(SEED)
    usable = lambda ts: [t for t in ts if not math.isnan(rows[t]["pairs"][pair]["r"])]  # noqa: E731
    r = lambda ts: [rows[t]["pairs"][pair]["r"] for t in ts]  # noqa: E731
    out = {"K": {}, "alpha": {}, "min_included_5": {}}
    for K in (10, 20, 30, "all"):
        cov, wid = [], []
        for sp in splits["random"]:
            cal, test = usable(sp["calibration"]), usable(sp["test"])
            if K != "all":
                cal = list(rng.choice(cal, size=min(K, len(cal)), replace=False))
            U = conformal_upper(r(cal))
            cov.append(np.mean([x <= U for x in r(test)]))
            wid.append(U)
        out["K"][str(K)] = {"coverage": float(np.mean(cov)), "median_U": float(np.median(wid))}
    for a in (0.05, 0.1, 0.2):
        cov, wid = [], []
        for sp in splits["random"]:
            cal, test = usable(sp["calibration"]), usable(sp["test"])
            U = conformal_upper(r(cal), a)
            cov.append(np.mean([x <= U for x in r(test)]))
            wid.append(U)
        cal, test = usable(splits["time"]["calibration"]), usable(splits["time"]["test"])
        Ut = conformal_upper(r(cal), a)
        out["alpha"][str(a)] = {"random_coverage": float(np.mean(cov)), "random_median_U": float(np.median(wid)),
                                "time_U": Ut, "time_coverage": float(np.mean([x <= Ut for x in r(test)]))}
    big = lambda ts: [t for t in usable(ts) if rows[t]["n_included"] >= 5]  # noqa: E731
    cov, wid = [], []
    for sp in splits["random"]:
        cal, test = big(sp["calibration"]), big(sp["test"])
        U = conformal_upper(r(cal))
        cov.append(np.mean([x <= U for x in r(test)]))
        wid.append(U)
    cal, test = big(splits["time"]["calibration"]), big(splits["time"]["test"])
    Ut = conformal_upper(r(cal))
    out["min_included_5"] = {"units": len(big(sorted(rows))), "random_coverage": float(np.mean(cov)),
                             "random_median_U": float(np.median(wid)), "time_U": Ut,
                             "time_coverage": float(np.mean([x <= Ut for x in r(test)])), "time_test": len(test)}
    return out


def main():
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    units = load_reviews("t10")
    E = embeddings(units)
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    res = {"banks": {p: bank_comparison(rows, E, splits, p, False) for p in PAIRS},
           "banks_with_guard": {"C2": bank_comparison(rows, E, splits, "C2", True)},
           "guard": {p: guard_value(rows, E, splits, p) for p in PAIRS},
           "features": feature_analysis(rows, units, E),
           "ablations": {p: ablations(rows, splits, p) for p in PAIRS}}
    json.dump(res, open(os.path.join(OUT, "results_t10_bank.json"), "w"), indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))
    write_md(res)


def write_md(res):
    L = ["# T10 bank construction, features and ablations (ticket 08)", "",
         f"Bound on the combined escape r; alpha = {ALPHA}; certified = U <= {TAU:.0%}.", ""]

    def cell(s):
        if not s or math.isnan(s["coverage"]):
            return f"abstain all ({s['n']})" if s else "n/a"
        return (f"{s['covered']}/{s['n'] - s['abstained']} = {s['coverage']:.0%} [{s['ci95'][0]:.0%}, {s['ci95'][1]:.0%}]; "
                f"U {pct(s['median_U'])}; abstain {s['abstained']}; cert {s['certified']} ({s['certified_unsafe']} unsafe)")
    for title, key, pairs in (("Banks, no guard", "banks", PAIRS), ("Banks with the guard (C2)", "banks_with_guard", ("C2",))):
        L += [f"## {title}", ""]
        for p in pairs:
            B = res[key][p]
            L += [f"### {p}", "", "| Split | " + " | ".join(BANKS) + " |", "|---|" + "---|" * len(BANKS)]
            for s in SPLITS:
                L.append(f"| {s} | " + " | ".join(cell(B[s][b]) for b in BANKS) + " |")
            L.append("| random (50 splits): mean coverage [2.5-97.5%]; median U | " + " | ".join(
                (f"{B['random50'][b]['mean_coverage']:.1%} [{B['random50'][b]['p2.5']:.0%}, {B['random50'][b]['p97.5']:.0%}]; "
                 f"{pct(B['random50'][b]['median_U'])}") if b in B["random50"] else "n/a" for b in BANKS) + " |")
            L.append("")
    L += ["## Guard: abstentions versus all-bank coverage failures", "",
          "| Pair | Split | test | all-bank failures | abstained | failures among abstained |", "|---|---|---|---|---|---|"]
    for p, G in res["guard"].items():
        for s, g in G.items():
            L.append(f"| {p} | {s} | {g['test']} | {g['all_bank_failures']} | {g['abstained']} | {g['failures_among_abstained']} |")
    for target, F in res["features"].items():
        L += ["", f"## What predicts {target} (80 units, label-free features)", "",
              "| Feature | Spearman | p | Holm p |", "|---|---|---|---|"]
        for f in F["features"]:
            L.append(f"| {f['feature']} | {f['spearman']:+.2f} | {f['p']:.3f} | {f['p_holm']:.3f} |")
        L.append("")
        L.append("Leave-one-out MAE: " + "; ".join(f"{k} {100 * v:.1f} pts" for k, v in F["loo_mae"].items()))
    L += ["", "## Ablations", ""]
    for p, A in res["ablations"].items():
        L.append(f"**{p}** K: " + "; ".join(f"K={k}: cov {v['coverage']:.1%}, U {pct(v['median_U'])}" for k, v in A["K"].items()))
        L.append(f"**{p}** alpha: " + "; ".join(
            f"{a}: random cov {v['random_coverage']:.1%} U {pct(v['random_median_U'])}, time U {pct(v['time_U'])} cov {v['time_coverage']:.0%}"
            for a, v in A["alpha"].items()))
        m = A["min_included_5"]
        L.append(f"**{p}** >= 5 included ({m['units']} units): random cov {m['random_coverage']:.1%} U {pct(m['random_median_U'])}; "
                 f"time U {pct(m['time_U'])} cov {m['time_coverage']:.0%} (n = {m['time_test']})")
        L.append("")
    open(os.path.join(OUT, "results_t10_bank.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
