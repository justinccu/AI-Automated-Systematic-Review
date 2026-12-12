# Review Protocol — Certifying the Performance and Independence of Verifier and Reviewer Agents (T7, Topic 3)

**Version:** v1 (search strategy FROZEN 2026-10-25; eligibility details pending reviewer confirmation) · **Reviewer:** <name> (AI screener on all records + single human reviewer on a blind verification sample)
**Reporting guideline:** PRISMA 2020, adapted for a CS literature review (see §9)
**Terminology:** see `CONTEXT.md`

> After freezing, every change goes into the changelog (§10) with date and rationale.

---

## 1. Objectives and research questions

**Main question (Topic 3).** Can we certify the performance and independence of a verifier or reviewer agent?

- **RQ1 (error rates).** How do current methods estimate an LLM verifier's or reviewer's error rates against expert judgments, and how accurate are those estimates?
- **RQ2 (independence).** How do current methods test whether its errors are independent of the first agent's, and what do they find?
- **RQ3 (confidence).** How do current methods attach a confidence level or guarantee to its outputs, and do those guarantees hold?
- **RQ4 (transfer to SR).** Which of these methods transfer to systematic-review steps (search, screening, extraction, risk of bias, synthesis), and what gaps remain?

## 2. Operational definitions

- **Verifier / reviewer agent:** An LLM (or LLM-based system) whose output is a judgment about some item: a label, a score, a verdict on another model's answer, or an answer that is compared with another agent's. "LLM-as-a-judge", "LLM evaluator", "LLM annotator", "LLM screener" all count.
- **Certification method:** Any procedure that (a) estimates the agent's error rate or agreement against a human reference, (b) measures whether its errors correlate with another model's, or (c) attaches a confidence score, abstention rule, or statistical guarantee to its outputs.
- **Procedural independence:** The agent does not see the first agent's answer and does not share its model, prompt, or evidence.
- **Statistical independence:** The agent's errors are uncorrelated with the first agent's errors on the same items.
- **Expert judgment:** A human reference decision (expert, trained annotator, or crowd majority; the type is recorded during extraction).

## 3. Eligibility criteria

**Inclusion (all must hold)**
- **IC1:** The paper studies the outputs of an LLM or LLM-based system acting as a judge, verifier, evaluator, annotator, screener, or reviewer (§2). Papers on SR automation with LLMs qualify when they evaluate the LLM's decisions. *Clarified v1.2:* papers that certify LLM outputs in general also qualify when the method applies directly to a reviewer's or verifier's judgments (e.g., error correlation across LLMs, conformal or selective guarantees on LLM answers).
- **IC2:** The paper reports at least one certification method (§2): (a) error rate or agreement against a human reference, (b) error correlation between models, or (c) calibration, abstention, or a statistical guarantee for the judgments. A method proposal counts only if it is evaluated empirically or comes with a formal guarantee.
- **IC3:** First posted or published on or after **2022-01-01** (the task says "focus on work from 2022 onward").
- **IC4:** English; full text or at least a full abstract is accessible.

**Exclusion codes** (one primary code per excluded record)

| Code | Reason |
|---|---|
| E1 | Not LLM-based (classical ML, rule-based, or human-only) |
| E2 | The LLM is not used as a judge, verifier, annotator, screener, or reviewer (e.g., it only generates content that nobody judges) |
| E3 | No certification method: the LLM judge is used, but its reliability is not measured, tested for correlation, or given a confidence level |
| E4 | Secondary literature (survey, position paper, editorial, protocol without results) — kept in a list as a snowballing source |
| E5 | Duplicate or superseded version |
| E6 | Outside the date range |
| E7 | Not in English, or no abstract or full text accessible |

## 4. Information sources

| Source | Role | Access |
|---|---|---|
| Semantic Scholar | Primary keyword search; two query families (§5) | Academic Graph API, `/paper/search/bulk` |
| Asta (Ai2) | AI-assisted discovery with **one** general prompt (§5) | Web UI, operated by the reviewer |
| Forward snowballing | Papers citing Jung et al. 2025 and Kim et al. 2025, to capture recent work | Semantic Scholar API `/paper/{id}/citations` |
| T5 record pool | Supplementary: records from the T5 searches that match the T7 criteria | `HW5/records_dedup.csv`; PRISMA "other methods" column |

Raw results are saved **unmodified** in `raw_exports/`. Every search is logged in `search_log.csv`. Records are deduplicated by Semantic Scholar CorpusId, then normalized title → `records_dedup.csv`.

## 5. Search strategy

Two query families, as the task requires: trust-related terms **without** SR terms (methods from general AI/NLP) and **with** SR terms.

**Q-A (no SR terms).** Semantic Scholar bulk search, publication date 2022-01-01 onward, no citation threshold.
```
(LLM | LLMs | "large language model" | "large language models" | "language model" | "language models")
+ (judge | judges | evaluator | evaluators | verifier | verifiers | annotator | annotators | "LLM-as-a-judge")
+ ("human agreement" | "agreement with human" | "agreement with humans" | "expert agreement" | "inter-rater"
   | "correlated errors" | "error correlation" | calibration | calibrated | conformal | "selective prediction"
   | abstention | abstain | "risk control" | "statistical guarantee" | "meta-evaluation" | "prediction-powered")
```

**Q-B (with SR terms).**
```
("systematic review" | "systematic reviews" | "evidence synthesis" | "abstract screening" | "citation screening"
 | "data extraction" | "risk of bias" | "meta-analysis")
+ (LLM | LLMs | "large language model" | "large language models" | GPT | ChatGPT)
+ (agreement | kappa | sensitivity | specificity | recall | accuracy | reliability | validation | "second reviewer"
   | "error rate" | "human reviewers")
```

**Asta prompt (single, general).** "Show an extensive set of papers that measure, test, or certify the reliability of large language models used as judges, verifiers, annotators, or reviewers, by comparing them with human experts, measuring correlated errors, calibrating their confidence, or giving statistical guarantees, published since 2022."

**Forward snowballing.** All papers that cite Jung et al. 2025 or Kim et al. 2025, as returned by the API on the search date; one iteration.

**Strict phrase filter (automation tool, applied before screening).** Semantic Scholar bulk search stems and loosely matches terms: in pilot PA1, only ~25% of hits contained a judge/verifier word at all. All formal results are therefore passed through `scripts/strict_filter.py` (v2), which keeps a record only if its title + abstract contain, as exact case-insensitive phrases:
- **Q-A:** an LLM-attached role ("LLM judge", "LLM-as-a-judge", "LLM evaluator", "model-based annotator", "judge model", …) **and** a trust term (as in Q-A, plus "Cohen's kappa", "agreement with gold/reference").
- **Q-B:** an SR context ("systematic/scoping review", "meta-analysis", "evidence synthesis", "living review") **and** an SR step ("abstract screening", "study selection", "data extraction", "risk of bias", …) **and** an LLM term **and** a check term (agreement, kappa, sensitivity, specificity, recall, inter-rater, error rate, human reviewers). Generic "accuracy" is not enough.

Records removed by the filter are reported in the PRISMA flow as "marked ineligible by automation tools". Records without an abstract can match on title only; this is a known recall cost.

**Volume rule.** Pilot runs are logged with `P` ids. If the deduplicated total exceeds ~1,500 records, the query is narrowed (new search id + rationale) **before** screening, so that 100% of identified records can be screened. No citation-count threshold is used, to avoid the recency bias seen in T5.

## 6. Seed set (independent recall check)

`seed_set.csv` lists known relevant papers fixed **before** the formal searches. The seeds are **not** used to design or tune the queries; recall against them is computed only after the queries are frozen, so it is an independent estimate. Jung et al. 2025 (task example) and Kim et al. 2025 (task citation) are also mandatory inclusions in the analytic sample.

## 7. Screening

1. All deduplicated records are put in a random order (fixed seed) — not ordered by date.
2. **AI screener** (Claude Code; rules in `screening_ai_criteria.md`) screens 100% of titles and abstracts: Include / Maybe / Exclude + exclusion code + one-line reason.
3. **Human blind check:** the reviewer screens a stratified sample without seeing the AI decisions, oversampling AI exclusions. Report Cohen's κ and the escape rate among AI exclusions with a 95% Clopper–Pearson upper bound.
4. Disagreements in the sample are resolved by the reviewer; the AI criteria are not changed after the check (any change goes to the changelog).

## 8. Full-text eligibility, sampling and extraction

**Sampling.** If more than 40 records qualify, sample at least 30: stratify by period (2022–24, 2025, 2026) in proportion to the qualified pool, with at least 6 papers from 2022–24, and draw randomly within strata (fixed seed). *(Changed v1.2: the identified pool is 67% from 2026, so the earlier "≥ 40% from 2025–26" rule no longer protected anything; the risk is now under-representing foundational 2022–24 work.)* Jung et al. 2025 and Kim et al. 2025 are always included. Sampled papers are checked at full text; excluded ones are replaced by the next in the sampling order. If ≤ 40 qualify, include all.

**Extraction schema** (`extraction.csv`; one row per paper; every field backed by a verbatim quote):

| Field | Content |
|---|---|
| setting | Task domain; SR step if any (search / screening / extraction / RoB / synthesis / none) |
| object | What is certified: LLM judge, verifier, second reviewer, ensemble |
| method_what | Error rate / agreement / error correlation / calibration / abstention / statistical guarantee |
| independence | Procedural independence (sees the other answer? shared model, prompt, evidence?); is statistical independence measured? |
| reference | Human reference: expert / trained annotators / crowd / other model / none |
| guarantee | Point estimate / confidence interval / distribution-free (conformal, PAC, risk control) / none |
| human_role | Annotator / escalation target / auditor / none |
| evaluation | Data, metrics, key results |
| cost | Human labels needed, API calls, compute |
| limitations | Stated by authors + observed |
| transferability | To SR steps: high / medium / low + reason |

**Verification.** Quotes are checked verbatim against the full text by script. The reviewer checks `method_what`, `independence`, and `guarantee` on a sample of papers; agreement is reported.

## 9. PRISMA adaptation

PRISMA 2020 flow with two columns: databases (Semantic Scholar, Asta) and other methods (forward snowballing, T5 record pool). Counts are reported at identification, deduplication, title/abstract screening, full-text assessment, and sampling. Risk-of-bias items of PRISMA for clinical studies are replaced by an evidence-strength rating per approach (A: formal guarantee + validated on expert data; B: empirical on more than one dataset or task; C: single dataset or no comparison).

## 10. Changelog

| Date | Version | Change | Rationale |
|---|---|---|---|
| 2026-10-25 | v0 | Draft created | — |
| 2026-10-25 | v0 | Seed set fixed at 9 papers (S01–S09); reviewer signed off without additions | Fixed before any formal search so recall is independent. Known bias: seeds are well-cited, so recall against them is likely an upper bound; only RQ2 and RQ3 have 2 seeds each |
| 2026-10-25 | v1 (search frozen) | Pilots PA1/PB1: Q-A reported 6,217 and Q-B 2,745 records, far above the ~1,500 screening budget, with low precision (S2 stemming). Added the strict phrase filter (§5); v1 filter estimate kept ~3,600 and was still noisy, so v2 requires an LLM-attached role (Q-A) and a named SR step with agreement-type checks (Q-B). Estimated ~470 + ~330 after filtering. Seeds were **not** consulted for this tuning | Keep 100% of identified records screenable (T5 lesson: 1,227 records left unscreened) |
| 2026-10-25 | v1 | Search strategy frozen; eligibility details (E3 scope, formal-only papers) still awaiting reviewer confirmation before screening | Searches can run while screening rules are confirmed |
| 2026-10-26 | v1.2 | Reviewer decisions before screening: (1) E3 confirmed — LLM-judge papers with no reliability measurement are excluded; (2) method papers with a formal guarantee but no experiments are included (IC2 unchanged); (3) sampling stratified by period 2022–24 / 2025 / 2026 with ≥ 6 from 2022–24 (§8); (4) IC1 clarified to cover general LLM-output certification methods that apply directly to reviewer judgments | Made before any screening decision; (4) aligns IC1 with filter v3 and with the seeds S02 and S04 |
| 2026-10-26 | v1.4 | **Deviation D2 (screening correction).** Blind check of 30 records (20 AI-E / 10 AI-I): binary agreement 20/30, κ = 0.37; 9 of 20 AI exclusions judged I/M by the checker. Root cause found: the AI screener read only the first 700 characters of each abstract, and validation results often appear later. Actions: (1) the reviewer adjudicated the 10 disagreements (`screening_adjudication.csv`); (2) all 254 remaining E2/E3 exclusions whose abstract contains certification terms after character 700 were re-screened on the full abstract — 110 changed (62 I, 48 M), 144 confirmed (`screening_rescreen.csv`); (3) rule made explicit — a reported quantitative judge-vs-human agreement or calibration counts for IC2(a) even when it is not the paper's main contribution — and applied to 8 further E3 records. Qualified pool 925 → 1,049 (`screening_final.csv`). The analytic sample (drawn earlier from the 925) is kept; the 124 newly qualified records are reported as a measured screening escape | The blind check is exactly the certification step Topic 3 studies; reporting the uncorrected κ and the correction keeps the audit trail honest. Independence: the reviewer confirmed (2026-10-26) that the blind check was done without AI assistance |
| 2026-10-26 | v1.4 | Full-text replacements: P05 (E3 at full text) → R1426; six papers without retrievable full text replaced by the next record in `sampling_order.csv` from the **same period and topic group**: R0204 → R0192, R0194 → R0186, R0361 → next 2025 SR with full text, R0229 → next 2025 SR with full text, R1142 → R1288, R0949 → R0581 | Same-topic replacement keeps SR-domain studies from being under-represented (open-access PDFs were blocked to automated download) |
| 2026-10-26 | v1.3 | Sampling (§8) implemented as stratified quota sampling on a random order (seed 2026, `scripts/sample_papers.py`): 32 papers; period quotas 2022–24 / 2025 / 2026 = 6 / 8 / 18 (proportional, min 6 for 2022–24); added a second stratifier, a coarse keyword topic group (SR-domain / RQ1 meta-evaluation / RQ2 error correlation / RQ3 confidence & guarantees; min 5 each); mandatory R0073 (Jung) and R0220 (Kim) first. One slot could not satisfy both quotas (2025 × RQ2 exhausted) and was filled by a fallback pass that keeps the period quota and relaxes the topic quota (RQ2 got 4 of 5). Full-text exclusions are replaced by the next record in `sampling_order.csv` from the same period | Reviewer rejected citation- or venue-based selection to avoid the T5 recency bias; the topic stratifier keeps RQ2, the rarest group (27 of 925), represented |
| 2026-10-26 | v1.2 | Asta A1 run by the reviewer with the protocol prompt (verbatim); 249 returned, 53 already in records, 196 new (records R1349–R1544), screened with the same rules: I 88 / M 29 / E 79. Asta did not retrieve S05 or S09 either. Run start time and duration were not recorded | Merged without renumbering existing records so earlier screening decisions stay valid |
| 2026-10-25 | v1.1 | **Deviation D1.** Independent seed recall of the frozen strategy: 7/9 identified, but only **4/9 entering screening** — the v2 filter removed S02 (correlated errors, no judge role), S04 (conformal guarantees on LM outputs, no judge role) and S03 (reports "80% agreement" without the phrase "human agreement"). Filter v3 for Q-A: keep if (LLM-attached role AND (trust term OR plain agreement/human-judgment term)) OR (LLM term AND strong certification term: correlated errors, conformal, prediction-powered, statistical/provable/coverage guarantee, risk control, selective prediction). Q-A kept 510 → 859; records to screen 1,337 → 1,348 after dedup (T5 pool also re-filtered with v3). Recall after D1: 7/9 entering screening | The v2 filter encoded "judge" too narrowly for Topic 3, whose RQ2–RQ3 methods are often stated for LLM outputs in general. **Recall after D1 is no longer independent** (seeds informed the fix); the independent figure to report is 4/9. S05 and S09 were not retrieved by either query; not added by hand |
