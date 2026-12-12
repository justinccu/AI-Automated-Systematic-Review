"""Pilot: do reviews that look alike (by text embedding) have alike escape rates? Ten dev reviews, descriptive only.

Three embeddings per review: (1) title + objectives + selection criteria, (2) mean of the 50 random candidate
abstracts (the guard sample), (3) selection criteria only. Targets: C2 combined escape r at the TA and included
levels, and the first agent's own escape e1 (TA). Two checks:
  A. over the 45 review pairs, Spearman correlation between cosine similarity and |r_i - r_j| (useful embeddings
     give a negative value), with a Mantel permutation p-value because pairs share reviews;
  B. leave-one-out prediction of r from the 3 most similar reviews vs from all other reviews (mean absolute error).

The OpenAI key has no embedding model, so a local open model runs instead (fastembed + BAAI/bge-small-en-v1.5,
384 dimensions, inputs truncated at 512 tokens). No API cost.

Usage: EMBEDLIB=<dir with fastembed> HF_HOME=<model cache> python -I scripts/embed_trial.py
       -> outputs/embedding_trial.{md,json}, cache/embeddings/
"""
import itertools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if os.environ.get("EMBEDLIB"):  # -I ignores PYTHONPATH, so the fastembed install dir is passed explicitly
    sys.path.insert(0, os.environ["EMBEDLIB"])
from common import CACHE, HW9, OUT  # noqa: E402
from fastembed import TextEmbedding  # noqa: E402

MODEL, PERMS, KNN, SEED = "BAAI/bge-small-en-v1.5", 10000, 3, 2026


def embed(client, texts, name):
    path = os.path.join(CACHE, "embeddings", f"{name}.json")
    if os.path.exists(path):
        return np.array(json.load(open(path)))
    vecs = [v.tolist() for v in client.embed(texts)]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(vecs, open(path, "w"))
    return np.array(vecs)


def unit(m):
    return m / np.linalg.norm(m, axis=1, keepdims=True)


def ranks(x):
    return np.argsort(np.argsort(x)).astype(float)


def spearman(x, y):
    return float(np.corrcoef(ranks(x), ranks(y))[0, 1])


def pair_stats(sim, y, rng):
    """Spearman(similarity, |y_i - y_j|) over all pairs, and a one-sided Mantel p-value (more negative = useful)."""
    pairs = list(itertools.combinations(range(len(y)), 2))
    s = np.array([sim[i, j] for i, j in pairs])
    rho = spearman(s, [abs(y[i] - y[j]) for i, j in pairs])
    null = []
    for _ in range(PERMS):
        p = rng.permutation(len(y))
        null.append(spearman(s, [abs(y[p[i]] - y[p[j]]) for i, j in pairs]))
    return rho, float((1 + sum(n <= rho for n in null)) / (PERMS + 1))


def knn_mae(sim, y):
    errs_knn, errs_all = [], []
    for k in range(len(y)):
        others = [i for i in range(len(y)) if i != k]
        near = sorted(others, key=lambda i: -sim[k, i])[:KNN]
        errs_knn.append(abs(y[k] - np.mean([y[i] for i in near])))
        errs_all.append(abs(y[k] - np.mean([y[i] for i in others])))
    return float(np.mean(errs_knn)), float(np.mean(errs_all))


def main():
    client = TextEmbedding(MODEL, cache_dir=os.environ.get("HF_HOME"))
    dev = json.load(open(os.path.join(HW9, "data", "dev.json")))
    ab = json.load(open(os.path.join(HW9, "data", "abstracts.json")))
    ta = {r["topic"]: r for r in json.load(open(os.path.join(OUT, "results_ta.json")))["rows"]}
    inc = {r["topic"]: r for r in json.load(open(os.path.join(OUT, "results_included.json")))["rows"]}
    topics = [d["topic"] for d in dev]

    review_txt = [f"{d['title']}\n\nObjectives: {d['criteria']['objectives']}\n\nSelection criteria: "
                  f"{d['criteria']['selection_criteria']}" for d in dev]
    crit_txt = [d["criteria"]["selection_criteria"] for d in dev]
    guard = [(d["topic"], p) for d in dev for p in d["guard_sample"]]
    abs_txt = [f"{ab[p]['title']}\n{ab[p]['abstract']}" for _, p in guard]
    E = {"(1) title + objectives + criteria": unit(embed(client, review_txt, "review_text")),
         "(3) criteria only": unit(embed(client, crit_txt, "criteria_only"))}
    A = unit(embed(client, abs_txt, "guard_abstracts"))
    E["(2) mean of 50 candidate abstracts"] = unit(np.array([A[[i for i, (t, _) in enumerate(guard) if t == tp]].mean(0)
                                                            for tp in topics]))

    targets = {"C2 r (TA)": [ta[t]["pairs"]["C2"]["r"] for t in topics],
               "C2 r (included)": [inc[t]["pairs"]["C2"]["r"] for t in topics],
               "first agent e1 (TA)": [ta[t]["pairs"]["C2"]["e1"] for t in topics]}
    rng = np.random.default_rng(SEED)
    res = {"model": MODEL, "topics": topics, "results": []}
    for en, M in E.items():
        sim = M @ M.T
        off = sim[np.triu_indices(len(topics), 1)]
        for tn, y in targets.items():
            rho, p = pair_stats(sim, y, rng)
            mk, ma = knn_mae(sim, y)
            res["results"].append({"embedding": en, "target": tn, "spearman": rho, "mantel_p": p,
                                   "mae_knn3": mk, "mae_all": ma, "sim_min": float(off.min()),
                                   "sim_median": float(np.median(off)), "sim_max": float(off.max())})
        res.setdefault("nearest", {})[en] = {t: [topics[i] for i in np.argsort(-sim[k]) if i != k][:KNN]
                                            for k, t in enumerate(topics)}
    json.dump(res, open(os.path.join(OUT, "embedding_trial.json"), "w"), indent=1)

    L = ["# Embedding pilot on the 10 dev reviews (descriptive only)", "",
         f"Model {MODEL}. 45 review pairs. Spearman(similarity, |difference in target|): negative means similar "
         f"reviews have similar escape rates. Mantel one-sided p from {PERMS} label permutations. "
         f"MAE: leave-one-out error predicting the target from the {KNN} most similar reviews vs from all 9 others.", "",
         "| Embedding | Target | Spearman | Mantel p | MAE kNN-3 | MAE all | cosine sim min / median / max |",
         "|---|---|---|---|---|---|---|"]
    for r in res["results"]:
        L.append(f"| {r['embedding']} | {r['target']} | {r['spearman']:+.2f} | {r['mantel_p']:.3f} | "
                 f"{100 * r['mae_knn3']:.1f} pts | {100 * r['mae_all']:.1f} pts | "
                 f"{r['sim_min']:.2f} / {r['sim_median']:.2f} / {r['sim_max']:.2f} |")
    L += ["", "## Three nearest reviews (embedding 1)", ""]
    for t, near in res["nearest"]["(1) title + objectives + criteria"].items():
        L.append(f"- {t}: {', '.join(near)}")
    open(os.path.join(OUT, "embedding_trial.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
