"""Build the T7 final report: report/T7_final_report.md + generated appendix -> HTML -> PDF.

The appendix is generated from the project files so the report never drifts from the data:
  A. search log                         search_log.csv
  B. PRISMA counts and seed recall      prisma_counts.json, seed_set.csv
  C. screening decisions + blind check  screening_final.csv, screening_human_t7.csv, screening_adjudication.csv
  D. sampling and full-text log         analysis_sample.csv, extraction.jsonl, fulltext_fetch_log.csv
  E. extraction data (one row/paper)    extraction.jsonl, records_dedup.csv
  F. quote verification                 quote_checks.csv
  G. file index
Usage:  python3 scripts/build_report.py
Output: report/T7_final_report_full.md, report/T7_final_report.html, T7_Final_Report.pdf
"""
import collections
import csv
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "report"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
csv.field_size_limit(10**8)

CSS = """
@page { size: Letter; margin: 17mm 15mm; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 10.3pt; line-height: 1.4; color: #1a1a1a; max-width: 100%; }
h1 { font-size: 14.5pt; margin: 1.1em 0 0.4em; border-bottom: 1px solid #bbb; padding-bottom: 2px; }
h2 { font-size: 11.8pt; margin: 0.9em 0 0.3em; }
h3 { font-size: 10.8pt; margin: 0.8em 0 0.2em; }
header h1.title { font-size: 18pt; border: none; margin-bottom: 0; }
header p.subtitle { color: #555; margin-top: 2px; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin: 0.5em 0; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #ccc; padding: 3px 5px; vertical-align: top; text-align: left; }
th { background: #f0eee9; }
code { font-size: 8.6pt; }
blockquote { color: #444; border-left: 3px solid #ccc; margin: 0.4em 0; padding-left: 8px; }
.prisma { margin: 0.6em 0; font-size: 8.8pt; }
.prisma .row { display: flex; gap: 10px; margin-bottom: 6px; page-break-inside: avoid; }
.prisma .box { flex: 1.1; border: 1.5px solid #555; padding: 4px 7px; background: #faf9f6; }
.prisma .box.final { background: #eef3ea; border-color: #3b6b35; }
.prisma .side { flex: 1; border: 1px dashed #999; padding: 4px 7px; color: #444; }
.prisma p { margin: 0; }
.small table { font-size: 6.6pt; }
.small td, .small th { padding: 1px 3px; }
"""

# Evidence-strength rating per paper (protocol §9): A = formal guarantee or exact bound validated on
# human/expert data; B = empirical on more than one dataset or task with a human/ground-truth reference;
# C = single dataset, single review, qualitative, or no human reference.
EVIDENCE = {"P01": "A", "P02": "B", "P03": "B", "P04": "B", "P06": "B", "P07": "C", "P08": "B", "P09": "B",
            "P10": "B", "P11": "C", "P12": "C", "P13": "A", "P14": "B", "P15": "C", "P16": "B", "P17": "B",
            "P18": "B", "P19": "A", "P21": "B", "P22": "B", "P23": "B", "P24": "A", "P25": "B", "P30": "A",
            "P31": "A", "P05r": "C", "P20r": "B", "P28r": "C", "P26r": "C", "P27r": "A", "P29r": "C", "P32r": "C"}
FAMILY = {"P03": "F1", "P04": "F1", "P06": "F1", "P09": "F1", "P12": "F1", "P16": "F1", "P17": "F1", "P23": "F1",
          "P05r": "F1", "P07": "F2", "P02": "F2", "P08": "F2", "P14": "F2", "P21": "F2", "P31": "F2",
          "P01": "F3", "P10": "F3", "P11": "F3", "P13": "F3", "P18": "F3", "P19": "F3", "P22": "F3", "P24": "F3",
          "P27r": "F3", "P30": "F3", "P15": "F4", "P25": "F4", "P20r": "F4", "P28r": "F4", "P26r": "F4",
          "P29r": "F4", "P32r": "F4"}


def esc(c):
    return str(c).replace("|", "/").replace("\n", " ").replace("*", "\\*").replace("_", "\\_")


def md_table(header, rows, widths=None):
    # widths: relative column widths, written as dash counts so pandoc sizes the columns
    seps = ["-" * w for w in widths] if widths else ["---"] * len(header)
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(seps) + "|"]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def appendix():
    recs = {r["record_id"]: r for r in csv.DictReader(open(ROOT / "records_dedup.csv"))}
    out = ["\n\n# Appendix (Deliverable 3)\n"]
    # A. search log
    sl = list(csv.DictReader(open(ROOT / "search_log.csv")))
    out.append("## A. Search log\n\nAll searches (pilots marked P). Exact query strings, filters and raw exports are in `search_log.csv` and `raw_exports/`.\n")
    out.append(md_table(["id", "date", "tool / source", "query (truncated)", "filters", "returned", "notes"],
                        [[r["search_id"], r["date"], r["tool"], r["query_exact"][:150] + ("..." if len(r["query_exact"]) > 150 else ""),
                          r["filters_applied"], r["n_returned"], r["notes"]] for r in sl]))
    # B. PRISMA counts and seeds
    p = json.load(open(ROOT / "prisma_counts.json"))
    out.append("\n## B. PRISMA counts and seed recall\n")
    rows = [[k, v.get("identified", ""), v.get("removed_by_filter", ""), v.get("kept", "")] for k, v in p.items()
            if isinstance(v, dict) and "identified" in v]
    out.append(md_table(["source", "identified", "removed by strict filter", "kept"], rows))
    out.append(f"\nDuplicates removed among S2-side sources: {p['duplicates_removed']}. Asta A1: {p['A1']['identified']} returned, "
               f"{p['A1']['already_in_records']} already present, {p['A1']['new']} new. Records screened: {p['records_to_screen']}.\n")
    seeds = list(csv.DictReader(open(ROOT / "seed_set.csv")))
    out.append(md_table(["seed", "title", "role", "identified by any source?"],
                        [[s["seed_id"], s["title"], s["role"], "no" if s["seed_id"] in ("S05", "S09") else "yes"] for s in seeds]))
    # C. screening
    fin = list(csv.DictReader(open(ROOT / "screening_final.csv")))
    c = collections.Counter(r["final_decision"] for r in fin)
    codes = collections.Counter(r["final_code"] for r in fin if r["final_decision"] == "E")
    src = collections.Counter(r["source"] for r in fin)
    out.append("\n## C. Screening decisions\n")
    out.append(f"Final title/abstract decisions on {len(fin)} records: I {c['I']}, M {c['M']}, E {c['E']} "
               f"(E1 {codes['E1']}, E2 {codes['E2']}, E3 {codes['E3']}, E4 {codes['E4']}, E5 {codes['E5']}, E7 {codes['E7']}). "
               f"Decision source: AI screen {src['ai']}, full-abstract re-screen {src['rescreen']}, adjudication {src['adjudicated']}. "
               "Every per-record decision with a one-line reason is in `screening_ai.csv`, `screening_rescreen.csv`, "
               "`screening_adjudication.csv`; the merged result is `screening_final.csv`.\n")
    hum = {r["record_id"]: r for r in csv.DictReader(open(ROOT / "screening_human_t7.csv"))}
    ai = {r["record_id"]: r for r in csv.DictReader(open(ROOT / "screening_ai.csv"))}
    adj = {r["record_id"]: r for r in csv.DictReader(open(ROOT / "screening_adjudication.csv"))}
    samp = [r["record_id"] for r in csv.DictReader(open(ROOT / "screening_human_sample.csv"))]
    out.append("Blind check (30 records; 20 AI-E, 10 AI-I):\n")
    out.append(md_table(["record", "AI", "checker", "adjudicated", "title"],
                        [[k, ai[k]["decision"] + ("/" + ai[k]["code"] if ai[k]["code"] else ""), hum[k]["human_decision"],
                          adj[k]["final_decision"] if k in adj else "", recs[k]["title"][:70]] for k in samp]))
    # C2. every record's final decision with its reason, from the step that made it
    reason = {k: v["reason"] for k, v in ai.items()}
    reason.update({r["record_id"]: r["reason"] for r in csv.DictReader(open(ROOT / "screening_rescreen.csv"))})
    reason.update({k: v["rationale"] for k, v in adj.items()})
    out.append("\n### C2. All title/abstract decisions\n\nOne row per record (I include, M maybe, E exclude with code). "
               "Source: ai = AI screen, rescreen = full-abstract re-screen or rule v1.4 fix, adjudicated = blind-check adjudication. "
               "Titles truncated to 60 characters.\n\n::: {.small}")
    out.append(md_table(["record", "year", "title", "dec.", "code", "source", "reason"],
                        [[r["record_id"], recs[r["record_id"]]["year"], recs[r["record_id"]]["title"][:60], r["final_decision"],
                          r["final_code"], r["source"], reason.get(r["record_id"], "")[:110]]
                         for r in sorted(fin, key=lambda r: r["record_id"])], widths=[6, 4, 32, 3, 3, 7, 45]))
    out.append(":::\n")
    # D. sampling and full text
    ex = [json.loads(l) for l in open(ROOT / "extraction.jsonl")]
    out.append("\n## D. Sampling and full-text assessment\n")
    out.append("Stratified quota sample on a random order (seed 2026), `scripts/sample_papers.py`; full order in `sampling_order.csv`. "
               "Replacements (suffix r) follow the order within the same period and topic group.\n")
    out.append(md_table(["paper", "record", "full-text decision", "note"],
                        [[r["paper_id"], r["record_id"], r["ft_eligible"], r.get("ft_note", "")] for r in ex]))
    # E. extraction
    out.append("\n## E. Extraction data\n\nOne row per included paper (full fields and quotes in `extraction.jsonl`). F = approach family (§2.1), Ev = evidence strength.\n")
    rows = []
    for r in ex:
        if r["ft_eligible"] != "Y":
            continue
        rec = recs[r["record_id"]]
        rows.append([r["paper_id"], rec["title"], rec["year"], FAMILY.get(r["paper_id"], ""), EVIDENCE.get(r["paper_id"], ""),
                     r["sr_step"], r["method_what"], r["reference"], r["guarantee"],
                     r["independence"], r["transferability"]])
    out.append(md_table(["P", "title", "yr", "F", "Ev", "SR step", "what is certified / how", "reference", "guarantee",
                         "independence", "SR transfer"], rows))
    # F. quotes
    qc = list(csv.DictReader(open(ROOT / "quote_checks.csv")))
    ok = sum(r["verbatim_found"] == "True" for r in qc)
    out.append(f"\n## F. Quote verification\n\n{ok}/{len(qc)} extraction quotes found verbatim (whitespace/hyphenation-normalised) "
               "in the full texts by `scripts/check_quotes.py`; per-quote results in `quote_checks.csv`.\n")
    # G. files
    out.append("\n## G. File index\n\n`protocol.md` (with changelog), `CONTEXT.md` (terms), `search_log.csv`, `raw_exports/`, `asta/A1.json`, "
               "`records_dedup.csv`, `screening_*.csv`, `prisma_counts.json`, `seed_set.csv`, `sampling_order.csv`, `analysis_sample.csv`, "
               "`fulltext_fetch_log.csv`, `fulltext_txt/`, `extraction.jsonl`, `quote_checks.csv`, `time_log.csv`, `scripts/`.\n")
    return "\n".join(out)


def main():
    body = (REP / "T7_final_report.md").read_text()
    full = body + appendix()
    (REP / "T7_final_report_full.md").write_text(full)
    (REP / "report.css").write_text(CSS)
    subprocess.run(["pandoc", str(REP / "T7_final_report_full.md"), "-s", "-o", str(REP / "T7_final_report.html"),
                    "--css", "report.css", "--embed-resources", "--metadata", "title=Can We Certify Verifier and Reviewer Agents?"],
                   check=True, cwd=REP)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={ROOT / 'T7_Final_Report.pdf'}", str(REP / "T7_final_report.html")], check=True)
    print("built", ROOT / "T7_Final_Report.pdf")


if __name__ == "__main__":
    main()
