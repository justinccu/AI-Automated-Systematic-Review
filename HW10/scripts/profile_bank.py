"""T11: agent-behaviour profiles and the profile-nearest bank (PROTOCOL_T11.md, sections 3-5).

A review's profile is 14 label-free numbers computed from the three blind agents' decisions and stated reasons on its
probe set (round 1: the 50 random candidates screened in T10). Two reviews are "close" if their z-scored profiles are
close in Euclidean distance, with z-scores taken over the calibration units of the split. A new review's bank is its
19 profile-nearest calibration reviews; its certificate is computed from their r exactly as in T10.

Usage: python -I scripts/profile_bank.py --s1   -> outputs/t11_profiles.json, outputs/t11_round1_S1.{json,md}
"""
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import conformal_upper, pct  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from error_analysis import RULES  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import decisions  # noqa: E402

AGENTS = ("first", "c1_second", "c2_second")
REASONS = ["outcome or accuracy data not mentioned", "study design", "not a primary study", "population mismatch",
           "index test or intervention mismatch"]
FEATURES = ["P1 include rate first", "P2 include rate c1_second", "P3 include rate c2_second",
            "P4 disagree first-c2", "P5 disagree first-c1", "P6 not unanimous (3 agents)",
            "P7 first excl & c2 incl", "P8 first incl & c2 excl",
            "P9 reason: accuracy/outcome not mentioned", "P10 reason: study design", "P11 reason: not primary study",
            "P12 reason: population", "P13 reason: index test/intervention", "P14 no abstract"]
K_NEAR, SEED, PERMS = 19, 2026, 10000


def reason_code(text):
    for code, pat in RULES:
        if re.search(pat, (text or "").lower()):
            return code
    return "other"


def profile(unit, abstracts, probe_key="random_sample"):
    """14 features on the unit's probe set; NaN where undefined (filled with the bank median later)."""
    t, probe = unit["topic"], unit[probe_key]
    dec = {a: decisions(a, t, probe) for a in AGENTS}
    ok = [p for p in probe if all(dec[a][p] in ("include", "exclude") for a in AGENTS)]
    n = len(ok)
    inc = {a: [dec[a][p] == "include" for p in ok] for a in AGENTS}
    f = [np.mean(inc["first"]), np.mean(inc["c1_second"]), np.mean(inc["c2_second"]),
         np.mean([x != y for x, y in zip(inc["first"], inc["c2_second"])]),
         np.mean([x != y for x, y in zip(inc["first"], inc["c1_second"])]),
         np.mean([len({inc[a][i] for a in AGENTS}) > 1 for i in range(n)]),
         np.mean([(not x) and y for x, y in zip(inc["first"], inc["c2_second"])]),
         np.mean([x and (not y) for x, y in zip(inc["first"], inc["c2_second"])])]
    reasons = []
    for p in ok:
        if dec["first"][p] == "exclude":
            fpath = os.path.join(ROOT, "cache", "first", f"{t}_{p}.json")
            reasons.append(reason_code(json.load(open(fpath)).get("reason", "")))
    f += [reasons.count(c) / len(reasons) if reasons else math.nan for c in REASONS]
    f.append(np.mean([not abstracts[p]["abstract"] for p in probe]))
    return [float(x) for x in f], n


def zscore(P, cal):
    """Fill NaN with the calibration median, z-score with calibration mean/SD; returns {topic: vector}."""
    M = np.array([P[t] for t in cal], float)
    med = np.nanmedian(M, axis=0)
    filled = {t: np.where(np.isnan(np.array(P[t], float)), med, np.array(P[t], float)) for t in P}
    C = np.array([filled[t] for t in cal])
    mu, sd = C.mean(0), C.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    return {t: (v - mu) / sd for t, v in filled.items()}


def nearest(t, cal, Z, k=K_NEAR):
    d = sorted((float(np.linalg.norm(Z[t] - Z[c])), c) for c in cal if c != t)
    return d[:k]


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


def mantel(D, r, rng):
    """Spearman(pairwise distance, |r_i - r_j|) and a one-sided permutation p for a negative correlation."""
    n = len(r)
    iu = np.triu_indices(n, 1)
    dvec = ranks(D[iu])

    def stat(rr):
        diff = np.abs(rr[:, None] - rr[None, :])[iu]
        return float(np.corrcoef(dvec, ranks(diff))[0, 1])
    obs = stat(r)
    null = np.array([stat(rng.permutation(r)) for _ in range(PERMS)])
    return obs, float((1 + np.sum(null <= obs)) / (PERMS + 1))


def s1():
    units = load_reviews("t10")
    ab = json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    P, n_probe = {}, {}
    for u in units:
        P[u["topic"]], n_probe[u["topic"]] = profile(u, ab)
    json.dump({"features": FEATURES, "profiles": P, "probe_n": n_probe},
              open(os.path.join(OUT, "t11_profiles.json"), "w"), indent=1)
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    cal = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))["time"]["calibration"]
    r = np.array([rows[t]["pairs"]["C2"]["r"] for t in cal])
    Z = zscore(P, cal)
    Dp = np.array([[np.linalg.norm(Z[a] - Z[b]) for b in cal] for a in cal])
    E = json.load(open(os.path.join(ROOT, "cache", "embeddings", "t10_review_text.json")))
    Ev = {t: np.array(v) / np.linalg.norm(v) for t, v in E.items() if t != "model"}
    De = np.array([[1 - float(Ev[a] @ Ev[b]) for b in cal] for a in cal])
    rng = np.random.default_rng(SEED)
    rho_p, p_p = mantel(Dp, r, rng)
    rho_e, p_e = mantel(De, r, np.random.default_rng(SEED))
    feat = []
    for j, name in enumerate(FEATURES):
        x = np.array([Z[t][j] for t in cal])
        feat.append({"feature": name, "spearman_with_r": float(np.corrcoef(ranks(x), ranks(r))[0, 1])})
    # worked examples: leave-one-out profile banks for an easy and a hard calibration review
    examples = {}
    for t in ("CD007427", "CD009647"):
        nb = nearest(t, cal, Z)
        others = sorted(rows[c]["pairs"]["C2"]["r"] for c in cal if c != t)
        examples[t] = {"r": rows[t]["pairs"]["C2"]["r"],
                       "neighbours": [{"review": c, "distance": d, "r": rows[c]["pairs"]["C2"]["r"]} for d, c in nb],
                       "U_profile_bank": conformal_upper([rows[c]["pairs"]["C2"]["r"] for _, c in nb]),
                       "U_all_other_36": conformal_upper(others)}
    res = {"n_units": len(cal), "pairs": len(cal) * (len(cal) - 1) // 2,
           "S1_profile": {"spearman": rho_p, "p_one_sided": p_p},
           "S1_embedding": {"spearman": rho_e, "p_one_sided": p_e},
           "S1_met": bool(rho_p < 0 and p_p < 0.05), "features": feat, "examples": examples}
    json.dump(res, open(os.path.join(OUT, "t11_round1_S1.json"), "w"), indent=1)
    L = ["# T11 round 1, S1: does profile distance track escape? (37 time-split calibration reviews only)", "",
         f"{res['pairs']} review pairs. Spearman(distance, |r_i - r_j|), C2; one-sided permutation p ({PERMS:,}), "
         "negative = closer reviews have closer escape.", "",
         "| Distance | Spearman | one-sided p |", "|---|---|---|",
         f"| Profile (14 features, z-scored) | {rho_p:+.3f} | {p_p:.4f} |",
         f"| Embedding (T10, title + objectives + criteria) | {rho_e:+.3f} | {p_e:.4f} |", "",
         f"S1 met: {'YES' if res['S1_met'] else 'NO'}", "", "## Each feature against r (descriptive)", "",
         "| Feature | Spearman with r |", "|---|---|"]
    L += [f"| {f['feature']} | {f['spearman_with_r']:+.2f} |" for f in feat]
    for t, ex in examples.items():
        L += ["", f"## Worked example: {t} (r = {pct(ex['r'])}), its 19 profile-nearest bank reviews", "",
              "| # | Review | distance | r |", "|---|---|---|---|"]
        L += [f"| {i} | {n['review']} | {n['distance']:.2f} | {pct(n['r'])} |" for i, n in enumerate(ex["neighbours"], 1)]
        L.append(f"\nU from these 19 (18th smallest): {pct(ex['U_profile_bank'])}; U from all other 36: "
                 f"{pct(ex['U_all_other_36'])}")
    open(os.path.join(OUT, "t11_round1_S1.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if "--s1" in sys.argv:
        s1()
