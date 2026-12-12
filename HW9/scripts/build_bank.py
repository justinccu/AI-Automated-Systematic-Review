"""Build the DTA review bank from CLEF TAR 2017-18 (T9).

Bank = the 42 reliable CLEF 2017 topics (shipped as 2018 Task 2 Training) + the 30 CLEF 2018 Task 2 Testing topics,
all Cochrane Diagnostic Test Accuracy reviews. Eligible (TA level) = abstract-level qrels, i.e. the review's included
plus excluded references (CLEF 2017 overview, Sec. 2). Eligibility criteria are not in the topic files, so we fetch
the review's own PubMed abstract and keep only its OBJECTIVES and SELECTION CRITERIA sections (never the results).

Usage: python -I scripts/build_bank.py   -> data/bank.json, data/overlap.csv
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HW9, RAW  # noqa: E402

CLEF = os.path.join(RAW, "clef-tar")
SOURCES = [  # (topics dir, abstract qrels, split label)
    ("2018-TAR/Task2/Training/topics", "2018-TAR/Task2/Training/qrels/full.train.abs.2018.qrels", "clef2017"),
    ("2018-TAR/Task2/Testing/topics", "2018-TAR/Task2/Testing/qrels/full.test.abs.2018.qrels", "clef2018"),
]
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception:  # transient NCBI errors
            if i == tries - 1:
                raise
            time.sleep(2 ** i)


def parse_topic(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    topic = re.search(r"Topic:\s*(\S+)", text).group(1)
    title = re.search(r"Title:\s*(.+)", text).group(1).strip()
    pids = re.findall(r"^\s*(\d{5,9})\s*$", text.split("Pids:", 1)[1], flags=re.M)
    return topic, title, pids


def load_qrels(path):
    out = {}
    for line in open(path):
        p = line.split()
        if len(p) >= 4:
            out.setdefault(p[0], {})[p[2]] = int(p[3]) > 0
    return out


def cochrane_criteria(cd):
    """Earliest PubMed record for this Cochrane review id; returns (pmid, year, objectives, selection criteria)."""
    q = urllib.parse.quote(f"{cd}[lid]")
    ids = json.loads(get(f"{EUTILS}esearch.fcgi?db=pubmed&retmode=json&retmax=20&term={q}"))["esearchresult"]["idlist"]
    time.sleep(0.4)
    if not ids:
        return None
    root = ET.fromstring(get(f"{EUTILS}efetch.fcgi?db=pubmed&retmode=xml&id={','.join(ids)}"))
    time.sleep(0.4)
    versions = []
    for art in root.iter("PubmedArticle"):
        secs = {a.get("Label"): "".join(a.itertext()).strip() for a in art.iter("AbstractText")}
        if "SELECTION CRITERIA" in secs:
            year = int(art.findtext(".//PubDate/Year") or art.findtext(".//ArticleDate/Year") or 9999)
            versions.append((year, art.findtext(".//PMID"), secs.get("OBJECTIVES", ""), secs["SELECTION CRITERIA"]))
    if not versions:
        return None
    versions.sort()
    year, pmid, obj, crit = versions[0]
    return {"pmid": pmid, "year": year, "n_versions": len(versions), "objectives": obj, "selection_criteria": crit}


def main():
    bank = []
    for tdir, qpath, split in SOURCES:
        qrels = load_qrels(os.path.join(CLEF, qpath))
        for fn in sorted(os.listdir(os.path.join(CLEF, tdir))):
            topic, title, pids = parse_topic(os.path.join(CLEF, tdir, fn))
            rel = qrels.get(topic, {})
            eligible = sorted(p for p, r in rel.items() if r)
            # candidates = PIDs judged in the qrels (the topic file and the qrels should agree; we record both)
            bank.append({"topic": topic, "split": split, "title": title, "n_topic_pids": len(set(pids)),
                         "candidates": sorted(rel), "eligible": eligible})
    for r in bank:
        r["criteria"] = cochrane_criteria(r["topic"])
        print(r["topic"], r["split"], "cand", len(r["candidates"]), "elig", len(r["eligible"]),
              "criteria", "yes" if r["criteria"] else "MISSING", flush=True)
    json.dump(bank, open(os.path.join(HW9, "data", "bank.json"), "w"), indent=1)

    # overlap between candidate sets (reviews built from the same search are not independent units)
    sets = {r["topic"]: set(r["candidates"]) for r in bank}
    with open(os.path.join(HW9, "data", "overlap.csv"), "w") as f:
        f.write("topic_a,topic_b,jaccard,shared_eligible\n")
        el = {r["topic"]: set(r["eligible"]) for r in bank}
        names = sorted(sets)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                inter = len(sets[a] & sets[b])
                if inter:
                    j = inter / len(sets[a] | sets[b])
                    if j >= 0.05 or el[a] & el[b]:
                        f.write(f"{a},{b},{j:.3f},{len(el[a] & el[b])}\n")


if __name__ == "__main__":
    main()
