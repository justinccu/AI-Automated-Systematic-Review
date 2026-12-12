"""Append one extraction record (JSON on stdin) to extraction.jsonl; fields follow protocol §8.

Required keys: paper_id, record_id, ft_eligible (Y / E-code), setting, sr_step, object, method_what,
independence, reference, guarantee, human_role, evaluation, cost, limitations, transferability,
approach, quotes (list of verbatim strings from fulltext_txt/<record_id>.txt).
"""
import json, sys

rec = json.load(sys.stdin)
need = ["paper_id", "record_id", "ft_eligible", "setting", "sr_step", "object", "method_what", "independence",
        "reference", "guarantee", "human_role", "evaluation", "cost", "limitations", "transferability",
        "approach", "quotes"]
missing = [k for k in need if k not in rec]
if missing:
    sys.exit(f"missing keys: {missing}")
open("extraction.jsonl", "a").write(json.dumps(rec, ensure_ascii=False) + "\n")
print("added", rec["paper_id"], rec["record_id"], rec["ft_eligible"])
