# AI Title/Abstract Screening Rules (T7, protocol v1.2)

Screener: Claude Code (Opus 5.5), reading title + first 700 characters of the abstract, in random order (seed 2026, `screening_order.csv`).
Decision per record: **I** (include → full text), **M** (maybe → full text), **E** (exclude, with one code). One-line reason.

## Include (I) when all hold
1. An LLM / LLM-based system produces judgments: judge, verifier, evaluator, annotator, rater, screener, reviewer, classifier of items — or the paper certifies LLM outputs in general with a method that applies directly to such judgments (IC1).
2. The paper reports a certification method (IC2): (a) error rate or agreement against a human reference (κ, agreement %, sensitivity/specificity/recall vs human labels); (b) error correlation between models; (c) calibration, abstention/escalation, or a statistical guarantee for the judgments. Formal-guarantee papers without experiments count.
3. Date ≥ 2022-01-01; English.

## Maybe (M)
Abstract too short or ambiguous to tell whether a human reference / certification is reported; or the LLM's role as judge is unclear.

## Exclude (E) — one primary code
| Code | Use when |
|---|---|
| E1 | Not LLM-based |
| E2 | LLM is not a judge/verifier/reviewer, and no general LLM-output certification method (e.g., LLM only generates content; LLM application without judgments) |
| E3 | LLM judge used, but its reliability is not measured, correlated, or given confidence (e.g., judge used only as a metric) |
| E4 | Secondary literature: survey, systematic/scoping review, meta-analysis of other studies, position paper, editorial, protocol without results |
| E5 | Duplicate / superseded version |
| E6 | Outside date range |
| E7 | Not English, or no title/abstract content to judge |

Rules of thumb: an SR-automation study that compares LLM screening/extraction with human reviewers → **I**. A systematic review *of* LLM performance → **E4**. Benchmarks that only report LLM task accuracy (LLM as answerer, not judge) without calibration/guarantees → **E2**.
