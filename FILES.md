# HW10 file map (for your own `git add / commit / push`)

Repository: https://github.com/justinccu/AI-Automated-Systematic-Review (public); its root is this `HW10/` folder.

`.gitignore` keeps out:
- `data/abstracts.json`: PubMed text, which can be re-fetched.
- `outputs/losses_C2.md` and `outputs/examples_*.md`: they quote abstracts; regenerate with `error_analysis.py --list` and `certify.py`.
- `data/raw/`: CLEF TAR, which can be re-cloned.
- `報告.md` and `.scratch/`: personal notes.
- caches and `.env`.

## Deliverables

| Path | What it is |
|---|---|
| `T10_Slides.pptx` | T10 report: 9 slides (title, then C10.1–C10.5), no speaker notes; import into the course Google Slides work doc |
| `README.md` | What T10 does, results at a glance, rerun order, demo commands, models and costs |
| `PROTOCOL.md` | Pre-registered evaluation protocol and the deviations log (approved 2026-11-30) |
| `outputs/insights_t10.md` | Draft insights (C10.4) and T11 ideas (C10.5), for your review |

## Code (`scripts/`)

| File | Role |
|---|---|
| `build_bank.py`, `select_dev.py`, `fetch_abstracts.py`, `inspect_qrels.py`, `certify.py`, `embed_trial.py` | T9 code, kept so dev reruns byte-identically (`certify.py` now imports scoring from `score.py`) |
| `build_bank_t10.py`, `patch_objectives.py`, `freeze_splits.py` | T10 bank, objectives fix, frozen units and splits |
| `screen.py` | The four screening agents, cached; `--units dev|t10|gate0|smoke`, `--dry-run`, `--max-new-calls` |
| `common.py`, `reviews.py`, `score.py` | Paths, review loading, per-review scoring |
| `gate0.py` | Gate 0: drift, price and Intervention smoke test |
| `certify_t10.py` | Four-part certificate, decision rule, shuffled control, Clopper–Pearson CI; `--tracer` (ticket 04) |
| `main_results.py`, `baselines.py`, `bank_study.py`, `error_analysis.py` | Tickets 06, 07, 08 and 09 |
| `demo.py` | One-command class demo (cache only) |
| `build_t10_deck.js` | Builds `T10_Slides.pptx` from `outputs/*.json`; `--draft` builds the tracer slide |

## Data (`data/`)

| File | What it is |
|---|---|
| `raw/clef-tar/` (2017-TAR, 2018-TAR, 2019-TAR) | CLEF TAR topics and qrels (github.com/CLEF-TAR/tar, commit dbc13d0) |
| `bank.json`, `dev.json`, `groups.json`, `overlap.csv` | T9 bank (72 reviews) and the 10 dev reviews, unchanged |
| `bank_t10.json`, `overlap_t10.csv` | T10 bank: 120 reviews with type, included studies, date proxy |
| `units_t10.json`, `splits_t10.json` | Frozen: 80 units, record samples, exclusion flow, 200 random + 4 fixed splits |
| `abstracts.json` | PubMed titles and abstracts of every screened record |
| `tracer_units.json`, `gate0_dev_sample.json`, `gate0_smoke.json` | Ticket 04 units; Gate 0 dev sample and smoke-test reviews |
| `error_codes_reviewed.json` | Reason code and judgment for each of the 105 C2 losses (AI-assisted) |

## Cache and outputs

| Path | What it is |
|---|---|
| `cache/<agent>/` | One JSON per LLM call: prompt hash, raw reply, decision, tokens, model returned |
| `cache/embeddings/` | T9 pilot embeddings; `t10_review_text.json` (80 units) |
| `outputs/results_t10_*.{md,json}`, `outputs/scores_t10.json` | All T10 numbers (tables in the `.md` files) |
| `outputs/gate0_report.md` | Gate 0 result (the local `outputs/gate0_balances.txt` with account balances is not in the repository) |
| `outputs/tracer_report.*`, `outputs/T10_tracer_draft.pptx` | Ticket 04 tracer |
| `outputs/losses_C2.md`, `outputs/exploratory_label_granularity.json` | Every C2 loss for reading; post hoc exploratory bounds |
| `outputs/results_{ta,included}.*`, `outputs/examples_*.md` | T9 dev outputs, regenerated to verify that they are identical |
| `outputs/logs/` | Screening logs |
| `.scratch/t10/issues/01–11` | The T10 tickets (local only, not in the repository) |
