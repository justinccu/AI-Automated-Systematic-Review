"""The reviews an agent screens: the 10 T9 dev reviews, or the 80 frozen T10 units (data/units_t10.json).

Both come back as dicts with topic, title, criteria, type and records, so screening and abstract fetching treat them
alike. Dev reviews are all DTA; T10 units carry their CLEF review type. Gate 0 (PROTOCOL.md, section 2) adds two
fixed record lists, written by scripts/gate0.py: "gate0" = 100 dev records, "smoke" = the three Intervention reviews
that have no included study.
"""
import json
import os

from common import ROOT


def load_reviews(which):
    if which == "dev":
        return [dict(d, type="DTA") for d in json.load(open(os.path.join(ROOT, "data", "dev.json")))]
    if which == "gate0":
        pick = json.load(open(os.path.join(ROOT, "data", "gate0_dev_sample.json")))
        return [dict(d, records=sorted(pick[d["topic"]])) for d in load_reviews("dev") if d["topic"] in pick]
    bank = {r["topic"]: r for r in json.load(open(os.path.join(ROOT, "data", "bank_t10.json")))}
    if which == "smoke":
        smoke = json.load(open(os.path.join(ROOT, "data", "gate0_smoke.json")))
        return [dict(u, title=bank[u["topic"]]["title"], criteria=bank[u["topic"]]["criteria"]) for u in smoke]
    units = json.load(open(os.path.join(ROOT, "data", "units_t10.json")))["units"]
    return [dict(u, title=bank[u["topic"]]["title"], criteria=bank[u["topic"]]["criteria"]) for u in units]
