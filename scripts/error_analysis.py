"""Ticket 09: why pairs lose included studies, how losses concentrate, and how the second agents behave (PROTOCOL.md sec. 8).

A loss = an included study that both agents of a pair exclude. Each C2 loss gets one reason code from the protocol's
fixed list. Codes are first assigned by keyword rules on the first agent's stated reason (and the abstract length),
then every loss is read and the code corrected where the rule is wrong; corrections live in
data/error_codes_reviewed.json (AI-assisted coding, disclosed on the slides).
Added after reading (logged in PROTOCOL.md): a second axis, whether the abstract supports the exclusion:
companion report of an included trial / evidence only in full text / review broader than its stated criteria /
no abstract / genuine agent error. Judged from title, abstract and criteria only, not from full texts.

Usage: python -I scripts/error_analysis.py --list     -> outputs/losses_C2.md (every C2 loss, for reading)
       python -I scripts/error_analysis.py            -> outputs/results_t10_errors.{json,md}
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CACHE, OUT, ROOT  # noqa: E402
from reviews import load_reviews  # noqa: E402

CODES = ["no or very short abstract", "not a primary study", "study design", "outcome or accuracy data not mentioned",
         "population mismatch", "index test or intervention mismatch", "other"]
RULES = [  # checked in order on the first agent's reason; the abstract-length rule comes first
    ("not a primary study", r"\b(systematic review|meta-analys|narrative review|literature review|a review\b|review article|"
                            r"protocol|editorial|commentary|letter|guideline|consensus)"),
    ("study design", r"\b(case report|case series|randomi[sz]ed|rct|quasi|non-?randomi|cohort|case-control|cross-sectional|"
                     r"study design|retrospective|single-arm|single group|uncontrolled|no control|not a trial)"),
    ("outcome or accuracy data not mentioned", r"\b(sensitivity|specificity|accuracy|reference standard|2x2|diagnostic "
                                               r"performance|does not report|no (outcome|data)|outcome)"),
    ("population mismatch", r"\b(population|patients? with|participants?|children|adults|infants|neonates|pregnan|"
                            r"women|men\b|healthy)"),
    ("index test or intervention mismatch", r"\b(index test|intervention|test(s|ing)?\b|assay|imaging|biomarker|"
                                            r"treatment|therapy|drug|procedure)"),
]
SHORT = 200
JUDGMENTS = ["companion report of an included trial", "evidence only in full text",
             "review broader than its stated criteria", "no abstract", "genuine agent error"]


def load(agent, topic, pmid):
    f = os.path.join(CACHE, agent, f"{topic}_{pmid}.json")
    return json.load(open(f)) if os.path.exists(f) else {}


def rule_code(reason, abstract):
    if len(abstract or "") < SHORT:
        return CODES[0]
    for code, pat in RULES:
        if re.search(pat, reason.lower()):
            return code
    return "other"


def losses(pair_agent):
    ab = json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    out = []
    for u in load_reviews("t10"):
        for p in u["included"]:
            a, b = load("first", u["topic"], p), load(pair_agent, u["topic"], p)
            if a.get("decision") == "exclude" and b.get("decision") == "exclude":
                out.append({"topic": u["topic"], "type": u["type"], "pmid": p, "title": ab[p]["title"],
                            "abstract_chars": len(ab[p]["abstract"]), "first_reason": a.get("reason", ""),
                            "second_reason": b.get("reason", ""),
                            "rule_code": rule_code(a.get("reason", ""), ab[p]["abstract"])})
    return out


def write_listing():
    ab = json.load(open(os.path.join(ROOT, "data", "abstracts.json")))
    U = {u["topic"]: u for u in load_reviews("t10")}
    L = ["# Every C2 loss (included study excluded by first and c2_second), for reading", ""]
    for i, x in enumerate(losses("c2_second"), 1):
        u = U[x["topic"]]
        L += [f"## {i}. {x['topic']} ({x['type']}) / PMID {x['pmid']} / rule: {x['rule_code']}",
              f"Review: {u['title']}", f"Criteria: {u['criteria']['selection_criteria'][:500]}",
              f"Record: {x['title']}", f"Abstract ({x['abstract_chars']} chars): {ab[x['pmid']]['abstract'][:700]}",
              f"- first: {x['first_reason']}", f"- c2: {x['second_reason']}", ""]
    open(os.path.join(OUT, "losses_C2.md"), "w").write("\n".join(L) + "\n")
    print("wrote", len(L), "lines")


def main():
    reviewed_path = os.path.join(ROOT, "data", "error_codes_reviewed.json")
    reviewed = json.load(open(reviewed_path)) if os.path.exists(reviewed_path) else {}
    res = {"pairs": {}}
    for pair, agent in (("C1", "c1_second"), ("C2", "c2_second"), ("C3", "c3_verify")):
        ls = losses(agent)
        for x in ls:
            k = f"{x['topic']}_{x['pmid']}"
            x["code"] = reviewed.get(k, {}).get("code", x["rule_code"]) if pair == "C2" else x["rule_code"]
            x["note"] = reviewed.get(k, {}).get("note", "") if pair == "C2" else ""
            x["judgment"] = reviewed.get(k, {}).get("judgment") if pair == "C2" else None
        by_unit = {}
        for x in ls:
            by_unit[x["topic"]] = by_unit.get(x["topic"], 0) + 1
        top = sorted(by_unit.values(), reverse=True)
        n_top = max(1, round(0.1 * 80))
        res["pairs"][pair] = {"losses": len(ls), "units_with_loss": len(by_unit),
                              "share_from_top_10pct_units": sum(top[:n_top]) / len(ls) if ls else 0,
                              "codes": {c: sum(x["code"] == c for x in ls) for c in CODES},
                              "rule_vs_reviewed_changed": sum(x["code"] != x["rule_code"] for x in ls),
                              "by_type": {t: sum(x["type"] == t for x in ls) for t in ("DTA", "Intervention")},
                              "judgments": {j: sum(x["judgment"] == j for x in ls) for j in JUDGMENTS} if pair == "C2" else None,
                              "items": ls}
    # echo: among included studies the first agent excluded, blind Kimi includes but the verifier excludes, and reverse
    flips = {"echo": [], "reverse": [], "first_misses": 0}
    for u in load_reviews("t10"):
        for p in u["included"]:
            a = load("first", u["topic"], p)
            if a.get("decision") != "exclude":
                continue
            flips["first_misses"] += 1
            c2, c3 = load("c2_second", u["topic"], p).get("decision"), load("c3_verify", u["topic"], p).get("decision")
            if c2 == "include" and c3 == "exclude":
                flips["echo"].append(f"{u['topic']}_{p}")
            if c2 == "exclude" and c3 == "include":
                flips["reverse"].append(f"{u['topic']}_{p}")
    res["echo_flips"] = flips
    json.dump(res, open(os.path.join(OUT, "results_t10_errors.json"), "w"), indent=1)
    L = ["# T10 error analysis (ticket 09)", "", "| Pair | losses | units with a loss | share from top 10% of units | DTA / Int. |",
         "|---|---|---|---|---|"]
    for p, v in res["pairs"].items():
        L.append(f"| {p} | {v['losses']} | {v['units_with_loss']} | {v['share_from_top_10pct_units']:.0%} | "
                 f"{v['by_type']['DTA']} / {v['by_type']['Intervention']} |")
    L += ["", "## Reason codes (C2 reviewed; C1 and C3 by rule only)", "", "| Code | " + " | ".join(res["pairs"]) + " |",
          "|---|---|---|---|"]
    for c in CODES:
        L.append(f"| {c} | " + " | ".join(str(v["codes"][c]) for v in res["pairs"].values()) + " |")
    L += ["", "## C2 losses: does the abstract support the exclusion? (AI-assisted, from abstracts only)", "",
          "| Judgment | C2 losses |", "|---|---|"]
    for j, n in res["pairs"]["C2"]["judgments"].items():
        L.append(f"| {j} | {n} |")
    L += ["", f"C2 codes changed on reading: {res['pairs']['C2']['rule_vs_reviewed_changed']} of {res['pairs']['C2']['losses']}",
          "", f"First-agent misses: {flips['first_misses']}; echo flips (blind Kimi includes, verifier Kimi excludes): "
          f"{len(flips['echo'])}; reverse flips: {len(flips['reverse'])}"]
    open(os.path.join(OUT, "results_t10_errors.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    write_listing() if "--list" in sys.argv else main()
