"""Fill empty OBJECTIVES in data/bank_t10.json from the review's own objective sections (T10 preflight, 2026-11-30).

build_bank.py (T9) reads only the section labelled OBJECTIVES. Two Cochrane abstracts label theirs PRIMARY/SECONDARY
OBJECTIVE(S) (NLM category OBJECTIVE), so their prompts had an empty OBJECTIVES line. For reviews whose objectives are
empty, this joins every NLM-category OBJECTIVE section, label included, from the same PubMed record the criteria came
from. Reviews with objectives already present, including every dev review, are untouched. Logged in PROTOCOL.md.

Usage: python -I scripts/patch_objectives.py
"""
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT  # noqa: E402

EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id="


def main():
    path = os.path.join(ROOT, "data", "bank_t10.json")
    bank = json.load(open(path))
    for r in bank:
        c = r["criteria"]
        if not c or c["objectives"]:
            continue
        art = ET.fromstring(urllib.request.urlopen(EFETCH + c["pmid"], timeout=60).read()).find(".//Article/Abstract")
        parts = [f"{a.get('Label')}: {''.join(a.itertext()).strip()}" for a in art.iter("AbstractText")
                 if a.get("NlmCategory") == "OBJECTIVE"]
        c["objectives"] = "\n".join(parts)
        c["objectives_patched"] = "joined NLM-category OBJECTIVE sections (labels: PRIMARY/SECONDARY OBJECTIVE(S))"
        print(r["topic"], "pmid", c["pmid"], "->", len(c["objectives"]), "chars")
    json.dump(bank, open(path, "w"), indent=1)


if __name__ == "__main__":
    main()
