"""T11 round 2 evaluation: do label-free paper features find bank reviews with similar escape? (PROTOCOL_T11_round2.md,
amendment v4, section 4c).

Leave one review out: each of the 80 reviews is the new review once; the bank is the other 79 and the matched bank is
always K = 30. Method A matches on one feature at a time; method B (primary) fits ridge regression of rank(r) on the 16
frozen features within the bank and matches on predicted rank. Closeness uses the matched bank's mean r (and, as a
size control, its pooled study-level escape). Validity uses U = 28th smallest r of the matched bank.

Usage: python -I scripts/round2_eval.py   -> outputs/t11_r2_results.{json,md}
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank_study import ranks  # noqa: E402
from certify_t10 import conformal_upper  # noqa: E402
from common import OUT, ROOT  # noqa: E402

SEED, K, PERMS, RAND, LAMBDAS = 2026, 30, 1000, 1000, (0.1, 1.0, 10.0, 100.0)
FROZEN = "e4b823a7cbc2"


def zfit(X):
    mu, sd = np.nanmean(X, 0), np.nanstd(X, 0)
    sd = np.where(sd > 0, sd, 1.0)
    return mu, sd


def ridge_fit(X, y):
    """Centred ridge; lambda by closed-form leave-one-out within the bank. Returns predict(Xnew)."""
    med = np.nanmedian(X, 0)
    X = np.where(np.isnan(X), med, X)
    mu, sd = zfit(X)
    Z = (X - mu) / sd
    ym = y.mean()
    yc = y - ym
    best = None
    for lam in LAMBDAS:
        A = Z.T @ Z + lam * np.eye(Z.shape[1])
        H = Z @ np.linalg.solve(A, Z.T)
        res = (yc - H @ yc) / np.clip(1 - np.diag(H) - 1 / len(y), 1e-6, None)
        err = float(np.mean(res ** 2))
        if best is None or err < best[0]:
            best = (err, lam, np.linalg.solve(A, Z.T @ yc))
    _, lam, beta = best

    def predict(Xn):
        Xn = np.where(np.isnan(Xn), med, Xn)
        return ym + ((Xn - mu) / sd) @ beta
    return predict, lam


def loo_predictions(X, r):
    pred, lams = np.zeros(len(r)), []
    for i in range(len(r)):
        m = np.arange(len(r)) != i
        y = ranks(r[m]) / m.sum()
        f, lam = ridge_fit(X[m], y)
        pred[i] = f(X[i:i + 1])[0]
        lams.append(lam)
    return pred, lams


def matched_sets(score, rng):
    """For each held-out i: indices of the K bank reviews nearest in `score` (random tie-break)."""
    n, out = len(score), []
    for i in range(n):
        idx = np.array([j for j in range(n) if j != i])
        d = np.abs(score[idx] - score[i]) + rng.random(len(idx)) * 1e-9
        out.append(idx[np.argsort(d)[:K]])
    return out


def evaluate(sets, r, both, nin, keep):
    """Closeness, informativeness and validity of the matched banks, over held-out reviews in `keep`."""
    rng = np.random.default_rng(SEED)
    mean_m = np.array([r[s].mean() for s in sets])
    pooled_m = np.array([both[s].sum() / nin[s].sum() for s in sets])
    U = np.array([conformal_upper(list(r[s])) for s in sets])
    pit = []
    for i, s in enumerate(sets):
        lo, eq = np.sum(r[s] < r[i]), np.sum(r[s] == r[i])
        pit.append((lo + rng.random() * (eq + 1)) / (K + 1))
    pit = np.array(pit)
    k = np.where(keep)[0]
    close = float(np.mean(np.abs(r[k] - mean_m[k])))
    close_pooled = float(np.mean(np.abs(r[k] - pooled_m[k])))
    rho = float(np.corrcoef(ranks(r[k]), ranks(mean_m[k]))[0, 1]) if np.std(mean_m[k]) > 0 else math.nan
    # random-bank reference: same held-out set, random 30 of the other 79
    others = {i: np.delete(np.arange(len(r)), i) for i in k}
    rc, rr = [], []
    for _ in range(RAND):
        sm = np.array([r[rng.choice(others[i], K, replace=False)].mean() for i in k])
        rc.append(np.mean(np.abs(r[k] - sm)))
        rr.append(np.corrcoef(ranks(r[k]), ranks(sm))[0, 1])
    rc, rr = np.array(rc), np.array(rr)
    cov = float(np.mean(r[k] <= U[k]))
    D = ks_uniform(pit[k])
    return {"n": int(len(k)), "closeness": close, "closeness_random_mean": float(rc.mean()),
            "closeness_p": float((1 + np.sum(rc <= close)) / (RAND + 1)), "closeness_pooled": close_pooled,
            "rho_r_vs_matched_mean": rho, "rho_random_mean": float(np.nanmean(rr)),
            "rho_p": float((1 + np.sum(rr >= rho)) / (RAND + 1)) if not math.isnan(rho) else math.nan,
            "coverage": cov, "coverage_ci": cp(int(np.sum(r[k] <= U[k])), len(k)), "median_U": float(np.median(U[k])),
            "ks_D": D[0], "ks_p": D[1], "U": U.tolist(), "mean_matched": mean_m.tolist()}


def ks_uniform(u):
    u = np.sort(u)
    n = len(u)
    d = max(np.max(np.arange(1, n + 1) / n - u), np.max(u - np.arange(n) / n))
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * d
    p = 2 * sum((-1) ** (j - 1) * math.exp(-2 * j * j * lam * lam) for j in range(1, 101))
    return float(d), float(min(max(p, 0.0), 1.0))


def cp(x, n, a=0.05):
    def cdf(k, p):
        return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1))

    def bis(f):
        lo, hi = 0.0, 1.0
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if f(m) else (lo, m)
        return (lo + hi) / 2
    lo = 0.0 if x == 0 else bis(lambda p: 1 - cdf(x - 1, p) < a / 2)
    hi = 1.0 if x == n else bis(lambda p: cdf(x, p) > a / 2)
    return [lo, hi]


def auc(score, y):
    pos, neg = score[y == 1], score[y == 0]
    return float(np.mean([(p > q) + 0.5 * (p == q) for p in pos for q in neg]))


def main():
    F = json.load(open(os.path.join(OUT, "t11_r2_features.json")))
    import hashlib
    sha = hashlib.sha256(open(os.path.join(OUT, "t11_r2_features.json"), "rb").read()).hexdigest()[:12]
    assert sha == FROZEN, f"features file changed: {sha}"
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    ts = sorted(F["features"])
    keys = list(F["summary"])
    X = np.array([[F["features"][t][k] for k in keys] for t in ts], float)
    r = np.array([rows[t]["pairs"]["C2"]["r"] for t in ts])
    both = np.array([rows[t]["pairs"]["C2"]["both"] for t in ts], float)
    nin = np.array([rows[t]["pairs"]["C2"]["n_ok"] for t in ts], float)
    big = nin >= 10
    rng = np.random.default_rng(SEED)
    res = {"n_reviews": len(ts), "n_big": int(big.sum())}

    # ---- method B: leave-one-out predictions, S1 and permutation
    pred, lams = loo_predictions(X, r)
    rho_b = float(np.corrcoef(ranks(pred), ranks(r))[0, 1])
    null = []
    prng = np.random.default_rng(SEED)
    for _ in range(PERMS):
        rp = prng.permutation(r)
        pp, _ = loo_predictions(X, rp)
        null.append(np.corrcoef(ranks(pp), ranks(rp))[0, 1])
    null = np.array(null)
    res["S1"] = {"spearman_loo": rho_b, "perm_p": float((1 + np.sum(null >= rho_b)) / (PERMS + 1)),
                 "auc_r_gt_5pct": auc(pred, (r > 0.05).astype(int)), "lambda_counts": {str(l): lams.count(l) for l in LAMBDAS},
                 "S1_met": bool(rho_b > 0 and (1 + np.sum(null >= rho_b)) / (PERMS + 1) < 0.05)}
    # matched sets for method B: score bank members with the same held-out fit (pred of held-out vs bank fitted values)
    setsB = []
    for i in range(len(r)):
        m = np.arange(len(r)) != i
        f, _ = ridge_fit(X[m], ranks(r[m]) / m.sum())
        sc = f(X)
        idx = np.where(m)[0]
        d = np.abs(sc[idx] - sc[i]) + rng.random(len(idx)) * 1e-9
        setsB.append(idx[np.argsort(d)[:K]])
    res["method_B"] = {"all": evaluate(setsB, r, both, nin, np.ones(len(r), bool)), "n_included_ge_10": evaluate(setsB, r, both, nin, big)}

    # all-bank reference (leave-one-out, K = 79)
    U_all = np.array([conformal_upper(list(np.delete(r, i))) for i in range(len(r))])
    res["all_bank"] = {"coverage": float(np.mean(r <= U_all)), "median_U": float(np.median(U_all))}
    low = pred <= np.median(pred)
    UB = np.array(res["method_B"]["all"]["U"])
    res["S3b"] = {"n_low": int(low.sum()), "median_U_low_matched": float(np.median(UB[low])), "median_U_low_allbank": float(np.median(U_all[low])),
                  "coverage_low_matched": float(np.mean(r[low] <= UB[low])), "coverage_high_matched": float(np.mean(r[~low] <= UB[~low]))}

    # ---- method A: one feature at a time, plus the non-deployable size matcher
    res["method_A"] = {}
    for j, k in enumerate(keys):
        col = np.where(np.isnan(X[:, j]), np.nanmedian(X[:, j]), X[:, j])
        res["method_A"][k] = evaluate(matched_sets(col, rng), r, both, nin, np.ones(len(r), bool))
    ps = sorted((v["closeness_p"], k) for k, v in res["method_A"].items())
    holm = {}
    run = 0.0
    for i, (p, k) in enumerate(ps):
        run = max(run, min(1.0, (len(ps) - i) * p))
        holm[k] = run
    for k in holm:
        res["method_A"][k]["closeness_p_holm"] = holm[k]
    res["size_matcher"] = evaluate(matched_sets(nin, rng), r, both, nin, np.ones(len(r), bool))

    # ---- held-out time and type splits: method B fitted on the bank side, Spearman on the test side
    splits = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    res["splits"] = {}
    for name in ("time", "type"):
        cal = np.array([ts.index(t) for t in splits[name]["calibration"]])
        test = np.array([ts.index(t) for t in splits[name]["test"]])
        f, lam = ridge_fit(X[cal], ranks(r[cal]) / len(cal))
        pt = f(X[test])
        res["splits"][name] = {"spearman_test": float(np.corrcoef(ranks(pt), ranks(r[test]))[0, 1]),
                               "auc_test_r_gt_5pct": auc(pt, (r[test] > 0.05).astype(int)), "lambda": lam}

    # ---- round-1 comparison: method B with the 14 profile features
    P = json.load(open(os.path.join(OUT, "t11_profiles.json")))["profiles"]
    XP = np.array([P[t] for t in ts], float)
    pp, _ = loo_predictions(XP, r)
    res["round1_profiles_methodB"] = {"spearman_loo": float(np.corrcoef(ranks(pp), ranks(r))[0, 1])}

    for blk in (res["method_B"]["all"], res["method_B"]["n_included_ge_10"], res["size_matcher"], *res["method_A"].values()):
        blk.pop("U", None)
        blk.pop("mean_matched", None)
    json.dump(res, open(os.path.join(OUT, "t11_r2_results.json"), "w"), indent=1)
    write_md(res, keys, F["summary"])


def write_md(res, keys, summary):
    S1, B, Bb = res["S1"], res["method_B"]["all"], res["method_B"]["n_included_ge_10"]
    f = lambda x: f"{100 * x:.1f}%"
    L = ["# T11 round 2 results (PROTOCOL_T11_round2.md, amendment v4)", "",
         f"80 reviews, leave one out, matched bank K = {K}; features frozen (sha256 {FROZEN}...).", "",
         "## S1: do the features predict escape? (method B, ridge on rank r)", "",
         f"- Leave-one-out Spearman(predicted, r) = {S1['spearman_loo']:+.3f}; permutation p (refit, {PERMS}) = {S1['perm_p']:.3f}; "
         f"S1 met: {'YES' if S1['S1_met'] else 'NO'}",
         f"- Secondary: AUC for r > 5% = {S1['auc_r_gt_5pct']:.3f}; lambda chosen: {S1['lambda_counts']}", "",
         "## Matched banks (method B) against random 30-review banks", "",
         "| Held-out set | n | closeness abs(r - matched mean r) | random | p | pooled-escape closeness | Spearman(r, matched mean) | random | p | coverage (95% CI) | median U | KS p |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab, v in (("all reviews", B), ("reviews with >= 10 included", Bb), ("size matcher (needs labels)", res["size_matcher"])):
        L.append(f"| {lab} | {v['n']} | {f(v['closeness'])} | {f(v['closeness_random_mean'])} | {v['closeness_p']:.3f} | {f(v['closeness_pooled'])} | "
                 f"{v['rho_r_vs_matched_mean']:+.2f} | {v['rho_random_mean']:+.2f} | {v['rho_p']:.3f} | {f(v['coverage'])} "
                 f"({f(v['coverage_ci'][0])}-{f(v['coverage_ci'][1])}) | {f(v['median_U'])} | {v['ks_p']:.2f} |")
    a, s3 = res["all_bank"], res["S3b"]
    L += ["", f"All-bank leave-one-out reference (K = 79): coverage {f(a['coverage'])}, median U {f(a['median_U'])}.",
          f"S3b, lower half of predicted risk ({s3['n_low']} reviews): median U matched {f(s3['median_U_low_matched'])} vs all-bank "
          f"{f(s3['median_U_low_allbank'])}; coverage matched low {f(s3['coverage_low_matched'])}, high {f(s3['coverage_high_matched'])}.", "",
          "## Method A: one feature at a time (all 80 held out)", "",
          "| Feature | closeness | random | p | Holm p | Spearman(r, matched mean) | p | coverage |", "|---|---|---|---|---|---|---|---|"]
    for k in keys:
        v = res["method_A"][k]
        L.append(f"| {k} {summary[k]['name']} | {f(v['closeness'])} | {f(v['closeness_random_mean'])} | {v['closeness_p']:.3f} | "
                 f"{v['closeness_p_holm']:.3f} | {v['rho_r_vs_matched_mean']:+.2f} | {v['rho_p']:.3f} | {f(v['coverage'])} |")
    L += ["", "## Held-out splits (method B fitted on the bank side) and round-1 comparison", ""]
    for name, v in res["splits"].items():
        L.append(f"- {name}: Spearman on test {v['spearman_test']:+.3f}; AUC r > 5% {v['auc_test_r_gt_5pct']:.3f} (lambda {v['lambda']})")
    L.append(f"- Round-1 profile features through method B: leave-one-out Spearman {res['round1_profiles_methodB']['spearman_loo']:+.3f}")
    open(os.path.join(OUT, "t11_r2_results.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
