"""Grow the review bank to every CLEF TAR 2017-19 review (T10).

The 72 DTA reviews of T9 (CLEF 2017 + 2018) are copied unchanged from data/bank.json, criteria included, so the T9
prompts and caches stay valid. CLEF 2019 Task 2 adds 8 DTA, 38 Intervention, 1 Prognosis and 2 Qualitative reviews
(CD011571 and CD012164 appear in both the 2019 Training and Testing Intervention sets with slightly different qrels;
the Testing version is kept). Criteria come from the review's own PubMed abstract (OBJECTIVES + SELECTION CRITERIA,
earliest version), the same rule as T9.

Added per review:
  type       DTA / Intervention / Prognosis / Qualitative (from the CLEF directory)
  included   studies the review finally included (content qrels); every included study is TA-eligible
  date_pmid  95th percentile of the candidate PMIDs, a label-free proxy for the search date (PMIDs are assigned in
             time order); date_year is that PMID's publication year

Usage: python -I scripts/build_bank_t10.py   -> data/bank_t10.json, data/overlap_t10.csv
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_bank import cochrane_criteria, get, load_qrels, parse_topic  # noqa: E402
from common import ROOT, RAW  # noqa: E402

CLEF = os.path.join(RAW, "clef-tar")
T2 = "2019-TAR/Task2"
OLD_CONTENT = {"clef2017": "2018-TAR/Task2/Training/qrels/full.train.content.2018.qrels",
               "clef2018": "2018-TAR/Task2/Testing/qrels/full.test.content.2018.qrels"}
NEW = [  # (topics dir, abstract qrels, content qrels, split, type); Testing before Training so duplicates keep Testing
    (f"{T2}/Testing/DTA/topics", f"{T2}/Testing/DTA/qrels/full.test.dta.abs.2019.qrels",
     f"{T2}/Testing/DTA/qrels/full.test.dta.content.2019.qrels", "clef2019", "DTA"),
    (f"{T2}/Testing/Intervention/topics", f"{T2}/Testing/Intervention/qrels/full.test.intervention.abs.2019.qrels",
     f"{T2}/Testing/Intervention/qrels/full.test.intervention.content.2019.qrels", "clef2019", "Intervention"),
    (f"{T2}/Training/Intervention/topics", f"{T2}/Training/Intervention/qrels/full.train.int.abs.2019.qrels",
     f"{T2}/Training/Intervention/qrels/full.train.int.content.2019.qrels", "clef2019", "Intervention"),
    (f"{T2}/Testing/Prognosis/topics", f"{T2}/Testing/Prognosis/qrels/full.test.prognosis.abs.2019.qrels",
     f"{T2}/Testing/Prognosis/qrels/full.test.prognosis.content.2019.qrels", "clef2019", "Prognosis"),
    (f"{T2}/Testing/Qualitative/topics", f"{T2}/Testing/Qualitative/qrels/full.test.qualitative.abs.2019.qrels",
     f"{T2}/Testing/Qualitative/qrels/full.test.qualitative.content.2019.qrels", "clef2019", "Qualitative"),
]
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def pmid_years(pmids):
    """Publication year of each PMID via esummary (POST, 200 per call)."""
    out = {}
    for i in range(0, len(pmids), 200):
        body = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(pmids[i:i + 200])}).encode()
        for t in range(5):
            try:
                with urllib.request.urlopen(EUTILS + "esummary.fcgi", data=body, timeout=120) as r:
                    root = ET.fromstring(r.read())
                break
            except Exception:
                if t == 4:
                    raise
                time.sleep(2 ** t)
        for doc in root.iter("DocSum"):
            pid = doc.findtext("Id")
            pub = next((it.text for it in doc.iter("Item") if it.get("Name") == "PubDate"), "") or ""
            out[pid] = int(pub[:4]) if pub[:4].isdigit() else None
        time.sleep(0.4)
    return out


def main():
    old = json.load(open(os.path.join(ROOT, "data", "bank.json")))
    bank = []
    for r in old:
        inc = load_qrels(os.path.join(CLEF, OLD_CONTENT[r["split"]])).get(r["topic"], {})
        bank.append(dict(r, type="DTA", included=sorted(p for p, v in inc.items() if v)))
    seen = {r["topic"] for r in bank}
    for tdir, qabs, qcon, split, rtype in NEW:
        qa, qc = load_qrels(os.path.join(CLEF, qabs)), load_qrels(os.path.join(CLEF, qcon))
        for fn in sorted(os.listdir(os.path.join(CLEF, tdir))):
            topic, title, pids = parse_topic(os.path.join(CLEF, tdir, fn))
            if topic in seen:  # CD011686 is a T9 dev review (2018); two Intervention reviews are in both 2019 sets
                print("skip duplicate", topic, split, rtype)
                continue
            seen.add(topic)
            rel, con = qa.get(topic, {}), qc.get(topic, {})
            bank.append({"topic": topic, "split": split, "type": rtype, "title": title,
                         "n_topic_pids": len(set(pids)), "candidates": sorted(rel),
                         "eligible": sorted(p for p, v in rel.items() if v),
                         "included": sorted(p for p, v in con.items() if v), "criteria": cochrane_criteria(topic)})
            r = bank[-1]
            print(topic, rtype, "cand", len(r["candidates"]), "elig", len(r["eligible"]), "incl", len(r["included"]),
                  "criteria", "yes" if r["criteria"] else "MISSING", flush=True)
    for r in bank:
        bad = set(r["included"]) - set(r["eligible"])
        r["included_not_ta_eligible"] = len(bad)
        cand = sorted(int(p) for p in r["candidates"])
        r["date_pmid"] = str(cand[int(0.95 * (len(cand) - 1))])
    years = pmid_years(sorted({r["date_pmid"] for r in bank}))
    for r in bank:
        r["date_year"] = years.get(r["date_pmid"])
    json.dump(bank, open(os.path.join(ROOT, "data", "bank_t10.json"), "w"), indent=1)

    sets = {r["topic"]: set(r["candidates"]) for r in bank}
    el = {r["topic"]: set(r["eligible"]) for r in bank}
    with open(os.path.join(ROOT, "data", "overlap_t10.csv"), "w") as f:
        f.write("topic_a,topic_b,jaccard,shared_eligible\n")
        names = sorted(sets)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                inter = len(sets[a] & sets[b])
                if inter:
                    j = inter / len(sets[a] | sets[b])
                    if j >= 0.05 or el[a] & el[b]:
                        f.write(f"{a},{b},{j:.3f},{len(el[a] & el[b])}\n")
    print("reviews:", len(bank), {t: sum(r["type"] == t for r in bank) for t in ("DTA", "Intervention", "Prognosis", "Qualitative")})


if __name__ == "__main__":
    main()
