"""Compact full-text digest for eligibility checking and extraction (not a substitute for the PDF).

Usage:  python3 scripts/ft_digest.py <record_id> [max_words]
Prints: the opening (abstract + introduction), the conclusion/limitations section, and keyword-in-context
        lines for certification terms. Every quote used in extraction is later checked verbatim
        against fulltext_txt/ by scripts/check_quotes.py.
"""
import re, sys

rid = sys.argv[1]
cap = int(sys.argv[2]) if len(sys.argv) > 2 else 2200
t = re.sub(r"[ \t]+", " ", open(f"fulltext_txt/{rid}.txt", errors="ignore").read())
words = t.split()
print(f"=== {rid} ({len(words)} words) ===")
print("[OPENING]", " ".join(words[:450]))
low = t.lower()
for head in ["limitation", "conclusion", "discussion"]:
    i = low.rfind("\n" + head) if ("\n" + head) in low else low.rfind(head)
    if i > len(t) * 0.5:
        print(f"[{head.upper()}]", " ".join(t[i:].split()[:350]))
        break
KEY = (r"(cohen|kappa|κ|agreement|correlat|human (annotat|expert|judg|rater|label)|expert|gold|sensitivity|recall|"
       r"specificity|calibrat|ece|conformal|coverage|guarantee|abstain|abstention|escalat|independen|"
       r"cost|\$|dollar|hours|limitation|drift|shift)")
seen, n = set(), 0
for s in re.split(r"(?<=[.!?])\s+", " ".join(words)):
    if re.search(KEY, s.lower()) and len(s) < 400 and s not in seen:
        seen.add(s); print("-", s); n += len(s.split())
        if n > cap:
            break
