"""Look up each candidate seed paper on Semantic Scholar (title match) to confirm it exists.

Usage:  python3 scripts/verify_seeds.py
Output: prints corpusId, arXiv ID, year, venue, matched title for each candidate.
"""
import json, time, urllib.parse, urllib.request

CANDIDATES = [
    "Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement",
    "Correlated Errors in Large Language Models",
    "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena",
    "Language Models with Conformal Factuality Guarantees",
    "Robots That Ask For Help: Uncertainty Alignment for Large Language Model Planners",
    "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback",
    "Great Models Think Alike and this Undermines AI Oversight",
    "AutoEval Done Right: Using Synthetic Data for Model Evaluation",
    "Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges",
    "Automation of Systematic Reviews with Large Language Models",
    "Can large language models replace humans in systematic reviews? Evaluating GPT-4's efficacy in screening and extracting data from peer-reviewed and grey literature in multiple languages",
    "Long-form factuality in large language models",
]
API = "https://api.semanticscholar.org/graph/v1/paper/search/match"
FIELDS = "title,externalIds,year,publicationDate,venue,citationCount"

for t in CANDIDATES:
    url = API + "?" + urllib.parse.urlencode({"query": t, "fields": FIELDS})
    for attempt in range(8):
        try:
            p = json.load(urllib.request.urlopen(url, timeout=60))["data"][0]
            ids = p.get("externalIds") or {}
            print(f'{ids.get("CorpusId")}\t{ids.get("ArXiv")}\t{p.get("publicationDate") or p.get("year")}\t{p.get("venue")}\t{p.get("citationCount")}\t{p["title"]}')
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print("NOT FOUND\t" + t); break
            time.sleep(10 * (attempt + 1))
        except Exception as e:
            time.sleep(10 * (attempt + 1))
    time.sleep(3)
