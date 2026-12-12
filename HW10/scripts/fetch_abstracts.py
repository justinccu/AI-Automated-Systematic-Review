"""Fetch title and full abstract for every dev record from PubMed, and report completeness (T9).

The T7 screener silently read only the first 700 characters of each abstract; here every structured section is kept
and joined, and the character count is stored so truncation can be checked downstream.

Usage: python -I scripts/fetch_abstracts.py [--units dev|t10]   -> data/abstracts.json (new PMIDs are added; existing
entries are never overwritten, so T9 prompts stay identical)
"""
import json
import os
import statistics
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HW9  # noqa: E402
from reviews import load_reviews  # noqa: E402

EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
BATCH = 200


def fetch(pmids):
    body = urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "id": ",".join(pmids)}).encode()
    for i in range(5):
        try:
            with urllib.request.urlopen(EFETCH, data=body, timeout=120) as r:
                return ET.fromstring(r.read())
        except Exception:
            if i == 4:
                raise
            time.sleep(2 ** i)


def parse(art):
    parts = []
    for a in art.iter("AbstractText"):
        text = "".join(a.itertext()).strip()
        if text:
            parts.append(f"{a.get('Label')}: {text}" if a.get("Label") else text)
    title = art.find(".//ArticleTitle")  # an Element with no children is falsy, so test against None
    return {"title": "".join(title.itertext()).strip() if title is not None else "",
            "abstract": "\n".join(parts),
            "year": art.findtext(".//PubDate/Year") or (art.findtext(".//PubDate/MedlineDate") or "")[:4],
            "pub_types": [p.text for p in art.iter("PublicationType")]}


def main():
    path = os.path.join(HW9, "data", "abstracts.json")
    out = json.load(open(path)) if os.path.exists(path) else {}
    which = sys.argv[sys.argv.index("--units") + 1] if "--units" in sys.argv else "dev"
    dev = load_reviews(which)
    need = sorted({p for d in dev for p in d["records"]} - set(out))
    for i in range(0, len(need), BATCH):
        root = fetch(need[i:i + BATCH])
        for art in root.iter("PubmedArticle"):
            out[art.findtext(".//PMID")] = parse(art)
        json.dump(out, open(path, "w"))
        print(f"fetched {min(i + BATCH, len(need))}/{len(need)}", flush=True)
        time.sleep(0.5)

    allp = [p for d in dev for p in d["records"]]
    lens = [len(out[p]["abstract"]) for p in allp if p in out]
    print("records:", len(allp), "| not returned by PubMed:", sum(p not in out for p in allp),
          "| empty abstract:", sum(p in out and not out[p]["abstract"] for p in allp))
    print("abstract chars: median", statistics.median(lens), "| max", max(lens), "| >700 chars:", sum(l > 700 for l in lens))
    for d in dev:
        el = d.get("included", d.get("eligible"))
        print(f"  {d['topic']}: eligible with empty/missing abstract",
              sum(p not in out or not out[p]["abstract"] for p in el), "of", len(el))


if __name__ == "__main__":
    main()
