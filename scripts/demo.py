"""Class demo: certify an agent pair for one held-out review, from the cache only (no API call, a few seconds).

Shows the review, where it sits in the chosen split, the certificate the pair receives from that split's bank, what
actually happened on the review (every included study each agent excluded), and whether the bound held, next to the
independence-product baseline.

Usage: python -I scripts/demo.py --review CD010558 [--pair C2] [--split time]
       python -I scripts/demo.py --list            (reviews in the time split's test side)
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import certificate, independence_bound, pct  # noqa: E402
from common import OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402
from score import PAIRS, decisions  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--review")
    ap.add_argument("--pair", default="C2", choices=list(PAIRS))
    ap.add_argument("--split", default="time")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    sp = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))[a.split]
    if a.list or not a.review:
        print(f"Test side of the {a.split} split ({sp['rule']}):")
        for t in sp["test"]:
            q = rows[t]["pairs"][a.pair]
            print(f"  {t}  {rows[t]['type']:<12} {rows[t]['date_year']}  included {rows[t]['n_included']:>3}  r = {pct(q['r'])}")
        return
    t = a.review
    u = {x["topic"]: x for x in load_reviews("t10")}[t]
    row = rows[t]
    side = "test" if t in sp["test"] else "calibration (bank)"
    bank = [rows[x] for x in sp["calibration"] if x != t]
    c = certificate(bank, a.pair)
    b1 = independence_bound(bank, a.pair)
    q = row["pairs"][a.pair]
    second = PAIRS[a.pair]
    print(f"\n{t}: {u['title']}\n  type {u['type']}, search year {u['date_year']}, {row['n_included']} included studies, "
          f"{a.split} split: {side}")
    print(f"\nCertificate for pair {a.pair} (first = DeepSeek, second = {second}) from {c['K']} bank reviews, 0 labels from {t}:")
    print(f"  U1 (first agent)   {pct(c['U1'])}\n  U2 (second agent)  {pct(c['U2'])}\n  rescue rate        {pct(c['rho'])} "
          f"(95% lower bound {pct(c['rho_L'])}; pass needs >= 50%) -> independence {c['independence'].upper()}\n"
          f"  U (combined)       {pct(c['U'])}\n  decision           {c['decision'].upper()}  (issue only if U <= 5%)")
    d1, d2 = decisions("first", t, u["included"]), decisions(second, t, u["included"])
    print(f"\nWhat happened on {t}: first agent excluded {q['x1']} of {q['n_ok']} included studies; "
          f"the second agent rescued {q['rescued']}.")
    ab = json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    for p in u["included"]:
        if d1[p] == "exclude":
            print(f"  PMID {p}: first {d1[p]}, second {d2[p]}  | {ab[p]['title'][:80]}")
    print(f"\nRealized combined escape r = {pct(q['r'])}")
    print(f"  certificate U = {pct(c['U'])}: {'HELD' if q['r'] <= c['U'] else 'VIOLATED'}")
    if b1 is not None:
        print(f"  independence-product baseline = {pct(b1)}: {'held' if q['r'] <= b1 else 'VIOLATED'}")


if __name__ == "__main__":
    main()
