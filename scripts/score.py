"""Per-review scoring shared by the T9 dev certifier and every T10 analysis.

review_stats (T9, moved here unchanged) scores a dev review; unit_stats scores a frozen T10 unit. Both give, per pair,
e1 and e2 (share of the review's target records each agent excludes), r (share both exclude), the counts behind them
(x1, x2, both, n_ok, failed), and label-free statistics from the random sample. A call that failed or is missing is
never counted as include or exclude: the record leaves that pair's rates and is counted in `failed`.
"""
import json
import os

from common import CACHE, HW9

PAIRS = {"C1": "c1_second", "C2": "c2_second", "C3": "c3_verify"}
OK = ("include", "exclude")
NAN = float("nan")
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



def unit_stats(u, abstracts):
    """Score one T10 unit at the included level. C3 (the verifier) is called only where the first agent excluded an
    included study, so its e2 and workload are undefined; its r and rescues are exact."""
    t, inc, rnd = u["topic"], u["included"], u["random_sample"]
    d1 = decisions("first", t, u["records"])
    g1 = [p for p in rnd if d1[p] in OK]
    row = {"topic": t, "type": u["type"], "date_year": u["date_year"], "n_included": len(inc),
           "n_candidates": u["n_candidates"], "first_failed": sum(d1[p] not in OK for p in u["records"]),
           "included_no_abstract": sum(not abstracts[p]["abstract"] for p in inc if p in abstracts),
           "random_no_abstract_rate": (sum(not abstracts[p]["abstract"] for p in rnd if p in abstracts) / len(rnd)
                                       if rnd else NAN),
           "random_first_exclusion_rate": sum(d1[p] == "exclude" for p in g1) / len(g1) if g1 else NAN,
           "pairs": {}}
    for name, agent in PAIRS.items():
        d2 = decisions(agent, t, u["records"])
        if name == "C3":
            ok = [p for p in inc if d1[p] == "include" or (d1[p] == "exclude" and d2[p] in OK)]
        else:
            ok = [p for p in inc if d1[p] in OK and d2[p] in OK]
        n = len(ok)
        x1 = sum(d1[p] == "exclude" for p in ok)
        both = sum(d1[p] == "exclude" and d2[p] == "exclude" for p in ok)
        rec = {"n_ok": n, "failed": len(inc) - n, "x1": x1, "both": both, "rescued": x1 - both,
               "e1": x1 / n if n else NAN, "r": both / n if n else NAN, "p_e2_given_e1": both / x1 if x1 else NAN,
               "x2": None, "e2": NAN, "workload": NAN, "random_disagreement_rate": NAN, "kappa_random": NAN}
        if name != "C3":
            x2 = sum(d2[p] == "exclude" for p in ok)
            g = [p for p in rnd if d1[p] in OK and d2[p] in OK]
            rec.update(x2=x2, e2=x2 / n if n else NAN,
                       # the random sample is a uniform draw from all candidates, so its send-on rate is the workload
                       workload=sum(d1[p] == "include" or d2[p] == "include" for p in g) / len(g) if g else NAN,
                       random_disagreement_rate=sum(d1[p] != d2[p] for p in g) / len(g) if g else NAN,
                       kappa_random=kappa([d1[p] for p in g], [d2[p] for p in g]))
        row["pairs"][name] = rec
    return row
