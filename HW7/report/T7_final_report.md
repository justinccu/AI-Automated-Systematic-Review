---
subtitle: "CS 598 Task T7 — Building Trust into AI-Automated Systematic Reviews · Topic 3 · 2026-10-26"
---

# Summary

**Question (Topic 3).** Can we certify the performance and the independence of an AI verifier or reviewer agent, so that a systematic review (SR) can rely on it without re-checking every output?

**What we did.** We ran a protocol-driven review with Semantic Scholar (two query families), forward snowballing from two anchor papers, the T5 record pool, and Asta. That gave 11,387 records identified and 1,544 screened at title/abstract level. Screening was done by an AI screener, audited blind by a human checker, then corrected. From the 1,049 qualified records we drew a stratified random sample of **32 papers** and extracted them at full text. We built a taxonomy of four approach families and a comparison table, and rated evidence strength (A/B/C).

**Answer: partially.**

- **Performance can be certified, but only conditionally.** Finite-sample guarantees exist: selective "trust or escalate" judging [P01], conformal sets [P24, P27r, P30] and exact binomial bounds on a gate's sensitivity [P13]. Each certifies *agreement with a reference distribution*, assumes calibration and deployment data are exchangeable, and goes stale when the model or topic changes. Conformal coverage fell 0.92 → 0.61 while accuracy stayed within 3 points [P30]; screening recall changed from 0.838 to 0.235 between GPT-3.5 and GPT-4 on the same prompt [P20r].
- **Independence can be measured, and it is usually violated.** Errors are strongly correlated across models and providers [P02, P21, P08]. One round of debate turns 39.5% unanimity into 95.2% with no accuracy gain [P14]. A check that silently skips is recorded as a pass [P13]. None of the 32 papers *corrects* a combined guarantee for this dependence.
- **The SR-specific literature is the least statistically developed.** All 7 SR-native papers validate on one or a few reviews with point estimates or confidence intervals (CIs). None gives a guarantee or measures dependence between AI reviewers (evidence A0/B2/C5, against A7 of 25 outside SR).

**Our own pipeline reproduced the problem.** The AI screener read only the first 700 characters of each abstract. Agreement with the blind check was κ = 0.37. Seven of 20 audited AI exclusions were true escapes (one-sided 95% upper bound 0.558). The pipeline was corrected by a full-abstract re-screen (qualified pool 925 → 1,049). A cheap check (the AI's own consistency) would never have revealed this. Only the human audit did.

**Proposal.** We propose dependence-aware, drift-checked escape-rate certificates that extend our T6 proposal. The main elements:

- stratified audits with Clopper–Pearson bounds;
- a combined escape of e₁·P(e₂ | e₁) rather than e₁·e₂;
- conformal selective acceptance with escalation;
- re-calibration triggered by every model, prompt or topic update;
- propagation of escape bounds to each conclusion.

The evaluation plan uses CLEF TAR 2019, SYNERGY, SESR-Eval, Cochrane reviews and our own T5/T7 audit data. It compares against full human verification, κ-only, two-model agreement and selective evaluation without dependence correction.

# 1. Methods

The full protocol (versions v0–v1.4) with its changelog is in `protocol.md`, and every deviation is logged there. Term definitions are in `CONTEXT.md`. The research question has three sub-questions:

- **RQ1:** how is a verifier's or reviewer's performance measured against human experts?
- **RQ2:** how is the independence of errors between AI and human checkers measured?
- **RQ3:** which calibration or statistical-guarantee methods turn this into a certificate?

## 1.1 Search

There were five sources. Exact strings are in Appendix A and the raw exports are in `raw_exports/` and `asta/A1.json`.

| Source | What | Identified |
|---|---|---|
| FA1 (S2 bulk) | Q-A, no SR terms: LLM × {judge, evaluator, verifier, annotator, reviewer} × {human agreement, inter-rater, correlated errors, calibration, conformal, selective prediction, guarantee …}, 2022-01-01 onwards | 6,217 |
| FB1 (S2 bulk) | Q-B: SR context × LLM × {validation, agreement, recall, verification …} | 2,745 |
| SN1 | Forward snowballing: papers citing the two anchor papers, Jung et al. 2024 (S01) and Kim et al. 2025 (S02) | 199 |
| T5 pool | Records from our T5 searches that match the T7 criteria | 1,977 |
| A1 (Asta) | One protocol prompt, run by the reviewer (verbatim in Appendix A) | 249 |

**Design choices that respond to the T5 critique:**

- We set no citation threshold and no venue filter, because both caused recency bias in T5.
- We snowballed.
- We sampled from the *union* of sources, not the intersection.

A deterministic keyword filter (`scripts/strict_filter.py`) removed 9,754 off-topic records. This step is reported below as "marked ineligible by automation tools".

**Seed set.** We fixed 9 seed papers before the search (`seed_set.csv`) and used them to measure recall.

- **Independent recall of the frozen strategy was 4/9 seeds entering screening.** We report this figure as the honest one.
- Filter v3 (Deviation D1) raised recall to 7/9, but that figure is no longer independent, because the seeds informed the fix.
- Two seeds (S05 *Great Models Think Alike*; S09 *SAFE*) were not retrieved by any source, Asta included, and were not added by hand.

## 1.2 Screening and the screening audit

**AI screen.** Title/abstract screening of all 1,544 records was done by an AI screener (Claude Opus 5.5 under `screening_ai_criteria.md`). Records were shown in a random order and each decision got a one-line reason. The first pass gave I 740 / M 185 / E 619.

**Blind check.** A human checker then audited a stratified random sample of 30 records (20 AI-excluded, 10 AI-included; seed 2026) in a blind tool (`screening_tool.html`). The checker worked without AI assistance and took a median of 39 s per record. Results:

- Binary agreement was 20/30 (κ = 0.37).
- 9 of the 10 AI inclusions were confirmed.
- 9 of the 20 AI exclusions were judged I or M by the checker.
- Adjudication confirmed **7/20 as true escapes**, i.e. eligible records the AI had excluded. The one-sided 95% Clopper–Pearson upper bound is 0.558. Adjudication was proposed by the AI and accepted by the reviewer.

**Root cause.** The screener had seen only the first 700 characters of each abstract. In most escapes, the certification content (agreement with experts, calibration) appeared later in the abstract.

**Correction.**

- All 254 E2/E3 exclusions whose *full* abstract contained a certification term after character 700 were re-screened. 110 changed (62 I, 48 M).
- Rule v1.4 then made 8 consistency fixes.
- Final decisions: **I 808 / M 241 / E 495, so 1,049 records qualified.**

**Pool size.** Capture–recapture between the S2-side sources and Asta (918 and 181 qualified, overlap 50) estimates about 3,300 qualifying papers. This means the S2 side covers about 28% and Asta about 5%. The estimate is likely too low, because Asta searches the S2 corpus, so the two sources are not independent.

**This audit is itself a Topic-3 result.** The AI screener was internally consistent and gave a reason for every decision. Its error only showed up in a blind human audit. A κ-only check would have reported "moderate agreement" and stopped there. Instead, the escape-rate bound on exclusions showed that more than half of the AI exclusions could be wrong, and that is what drove the correction.

## 1.3 Sampling, full text, extraction

**Sampling.** The protocol required at least 30 papers, so we did not analyse all 1,049. We drew a stratified quota sample on a random order (seed 2026; `scripts/sample_papers.py`).

- **Period quotas:** 2022–24 / 2025 / 2026 = 6 / 8 / 18, proportional to the pool.
- **Topic-group quotas:** SR-domain / RQ1 / RQ2 / RQ3, at least 5 each.
- The two anchor papers were mandatory.
- The sample was drawn from the 925 qualified records *before* the screening correction (see §6).

**Full-text replacement.** Full texts were fetched only from open sources with an honest user agent. When a paper's full text could not be retrieved, it was replaced by the next record in the sampling order with the same period and topic group.

- 49 reports were sought and 15 could not be retrieved.
- Of the 34 retrieved, one (R0402) ranked after the needed replacement and was not used.
- 33 were assessed and 1 was excluded (P05: only agreement between LLM judges, so the judge's reliability is not measured against any reference; code E3).
- **32 papers were included.**

**Extraction.** We used a fixed schema (setting, SR step, what is certified and how, reference, guarantee, independence, human role, evaluation, cost, limitations, transferability). The extractor was Claude, working from full-text digests.

- Each paper has two supporting quotes, and all 66/66 were found verbatim in the full text by `scripts/check_quotes.py`.
- Extracted *fields* were not human-verified (§6).

**Evidence-strength rating** (protocol §9 adaptation):

- **A:** a formal or finite-sample guarantee, or an exact bound, validated against a ground-truth or human reference.
- **B:** empirical against a ground-truth or human reference on more than one dataset or task.
- **C:** a single dataset or review, qualitative evidence, or no human or ground-truth reference.

## 1.4 PRISMA 2020 flow

::::: prisma
:::: row
::: {.box}
**Identification.** Databases: S2 FA1 6,217 · S2 FB1 2,745 · Asta A1 249. Other methods: snowballing SN1 199 · T5 pool 1,977. **Total 11,387**
:::
::: side
Removed before screening: marked ineligible by automation tools (keyword filter) 9,754 · duplicates 89 (36 among S2-side + 53 Asta already present)
:::
::::
:::: row
::: {.box}
**Records screened** (title/abstract): **1,544**
:::
::: side
Excluded 495: E2 LLM not a judge/verifier and no LLM-output certification method 282 · E4 secondary literature (surveys, SRs, position papers) 143 · E1 not LLM-based 42 · E5 duplicate/superseded version 14 · E3 judge reliability not measured 10 · E7 not English or no content 4
:::
::::
:::: row
::: {.box}
**Qualified** (I 808 + M 241): **1,049** · capture–recapture N̂ ≈ 3,323
:::
::: side
Not sampled for analysis (stratified random sample, protocol §8): 1,017 qualified records (sample drawn from the 925 qualified before correction)
:::
::::
:::: row
::: {.box}
**Reports sought** for retrieval: 49 (32 sampled + 17 replacements in order)
:::
::: side
Not retrieved: 15 · retrieved but not needed: 1
:::
::::
:::: row
::: {.box}
**Reports assessed** for eligibility: 33
:::
::: side
Excluded at full text: 1 (E3)
:::
::::
:::: row
::: {.box .final}
**Studies included in synthesis: 32** (2022–24: 6 · 2025: 8 · 2026: 18)
:::
::: side
&nbsp;
:::
::::
:::::

**Time.** The whole pipeline ran within two calendar days, 2026-10-25 to 10-26 (`time_log.csv`). The human effort was:

- protocol and seed sign-off;
- the Asta run;
- the 30-record blind check (19.6 min in total);
- accepting adjudications.

Everything else was AI-assisted and scripted, so it can be re-run from `scripts/`.

# 2. Synthesis of approaches (Deliverable 1; O1)

## 2.1 Taxonomy

The 32 papers fall into four approach families, which we derived from the extracted "approach" field after extraction. They are not the sampling strata.

| Family | What it certifies | Papers | Evidence A/B/C |
|---|---|---|---|
| **F1 Agreement and meta-evaluation against a human reference** | How often the judge agrees with raters or experts, at item level or system level | P03, P04, P06, P09, P12, P16, P17, P23, P05r | 0 / 7 / 2 |
| **F2 Independence and error correlation** | Whether two checkers fail on the same items | P02, P07, P08, P14, P21, P31 | 1 / 4 / 1 |
| **F3 Calibration, selective prediction, guarantees and escalation** | Which outputs can be accepted with a bound, and where humans should look | P01, P10, P11, P13, P18, P19, P22, P24, P27r, P30 | 6 / 3 / 1 |
| **F4 SR-native validation** | Recall/specificity or extraction accuracy of an SR tool on past reviews | P15, P20r, P25, P26r, P28r, P29r, P32r | 0 / 2 / 5 |

Five dimensions cut across the families:

1. **Reference:** human experts or raters (20 papers), execution or answer keys (10), or constructed or no human reference (2).
2. **Guarantee:** a finite-sample or formal guarantee (7), CIs only (6), or none (19).
3. **Independence:** measured as a main contribution (6), flagged (3: P13, P16, P26r), or only noted in passing or not addressed (23).
4. **Drift:** measured across model or task updates in only 2 papers (P30, P20r).
5. **Human role:** a reference label source in most papers, and an *escalation target* in 6 (P01, P03, P10, P27r, P29r, P19).

## 2.2 Synthesis by approach: method, strengths, limitations

### F1 Agreement and meta-evaluation against a human reference

*Method.* The judge's verdicts are compared with raters or experts on a labelled set. Three levels are used:

- item level: accuracy, F1, κ, Spearman ρ [P03, P06, P09, P12, P23];
- system level: Kendall τ between judge-induced and human rankings [P04, P17];
- stress tests: perturbed responses, false or anchored references, exploit responses [P09, P16, P23, P05r].

*How it builds trust.* It shows that, on a known distribution, the judge reaches the verdicts experts reach.

*How well it works.* Results are high on structured tasks and fall on interpretive or item-level ones:

- 90–98.7% accuracy against moderation raters, with 41.5% of the queue automated at 95.1% recall [P03];
- citation-relevance F1 0.908 (κ 0.636) [P06];
- structured physics questions ρ > 0.6 and plots ρ > 0.83, but essays near zero [P23];
- item agreement 55–57%, yet system rankings τ up to 0.92 [P04, P17].

*Strengths.* It is cheap and interpretable and can reuse existing labels. Finer variants locate *where* the judge fails: by error direction (the false-pass rate in [P06]), by task [P23], and by conclusion level versus item level [P17].

*Limitations.*

- Results are point estimates on a past distribution, with CIs at best.
- Agreement is not validity: judges can agree on a flawed reading [P16].
- Judges defer to supplied references, even false ones [P23].
- The reference itself is noisy.
- Nothing is said about whether the judge's errors coincide with the first agent's.
- Repeatability without a human reference [P05r] does not establish accuracy.

### F2 Independence and error correlation

*Method.*

- How often two models agree *when both are wrong*, compared with chance [P02, P21];
- decomposing decision correlation into bias and residual parts [P08];
- tracking unanimity, flips and accuracy across debate rounds, with controls [P14];
- paired same-answer contrasts for self-leniency in a generator × judge matrix [P07];
- decorrelating by design: verifying through a dissociated route [P31].

*How it builds trust.* It tests the assumption behind dual review: that a second reviewer's errors are not the first reviewer's errors. Human SRs require two independent reviewers (Cochrane MECIR C39).

*How well it works.* Dependence is strong wherever it is measured:

- about 60% same-wrong-answer agreement against a 1/3 baseline; more accurate models correlate more [P02];
- systemic exclusion rises from 5.6% to 17.3% as consensus grows [P08];
- 96.3% of debate flips follow the displayed majority [P14].

There are two encouraging results: no robust same-family leniency on *induced* errors [P07], and route-dissociated verification raises the probability of selecting a correct program by 16% [P31].

*Strengths.* It is the only family that directly tests the independence that Topics 1–2 require. It can be measured cheaply from existing outputs. It also gives design rules: decide blind, use a different route, use a different model family.

*Limitations.*

- Settings are mostly multiple-choice, code and hiring; none is an SR.
- Natural (not induced) errors are rarely studied.
- Dependence is measured but never fed back into a corrected guarantee.

### F3 Calibration, selective prediction, guarantees and escalation

*Method.*

- Selective judging with a threshold set by fixed-sequence testing [P01];
- conformal prediction sets for answers or verifier choices [P24, P27r], re-validated after each update [P30];
- exact binomial bounds on a gate's sensitivity, plus an audit of skipped checks [P13];
- routing a fixed expert budget by epistemic uncertainty [P10] or by an envelope bound on regret [P19];
- calibrating judge scores or using pairwise aggregation [P11, P22];
- white-box selective prediction [P18].

*How it builds trust.* It attaches a confidence level or a finite-sample statement to each accepted output, and sends the rest to humans.

*How well it works.*

- Above 80% guaranteed human agreement at about 80% coverage, with 88.1% of covered items handled by cheaper judges [P01];
- 30% better decisions in ambiguous cases with fewer interventions [P27r];
- coverage collapses (0.92 → 0.61) under continual updates and is restored by replay with m = 200 [P30];
- only 2 of 13 deployed checks survive multiplicity correction [P13];
- epistemic routing removes 83% more error than total uncertainty, though a count-based rule matches it [P10];
- off-the-shelf score calibration was insufficient [P22].

*Strengths.* It is the only family with finite-sample guarantees (6 of 10 papers rated A). It defines the human role explicitly as an escalation target. It is budget-aware, so it fits the T6 idea of a verification budget.

*Limitations.*

- Every guarantee assumes exchangeability between calibration and use, and goes stale after model, prompt or topic changes [P30].
- What is certified is agreement with the reference, not truth.
- A labelled calibration set is needed per task or review.
- Some methods need white-box access [P18].
- None accounts for dependence between stacked checks.

### F4 SR-native validation

*Method.* Retrospective validation of an SR tool against completed reviews:

- screening recall, specificity and work saved against the original inclusion decisions [P25, P20r, P28r];
- a stratified blind audit by three physicians using PABAK and AC1 [P26r];
- multi-LLM suggest–verify–vote extraction with full human verification [P15];
- per-stage validation of an end-to-end network meta-analysis pipeline [P32r];
- routing boundary records to humans [P29r].

*How it builds trust.* It shows that the tool would have reproduced past reviews' decisions with little loss of recall.

*How well it works.*

- Recall 1.00 (pooled 95% CI 0.98–1.00) with specificity 0.61 across 10 Cochrane reviews [P25];
- recall 100% with about 50% work saved at one cut-off [P28r];
- recall above 0.9 with 40.1% workload reduction [P20r];
- retrieval recall 82.1% [P32r].

On the negative side, Stage-2 LLM adjudication missed most human INCLUDE labels [P26r].

*Strengths.* It uses real SR data and SR-relevant metrics (recall, work saved over sampling). It is directly usable as a conservative first-pass filter. [P26r] is a model of honest validation: stratified blind sampling, prevalence-robust agreement, and an explicit note that a designer who validates their own pipeline is not independent.

*Limitations.*

- One or a few reviews per study (evidence A0/B2/C5).
- Thresholds are tuned on the evaluation data [P20r, P26r].
- No guarantee carries over to the next review.
- Recall changes with the model version [P20r].
- Training-data contamination is possible [P25].
- Dependence between AI reviewers is never measured.
- Extraction is still verified entirely by humans [P15].
- Stages are validated separately, so compounding error is missed [P32r].

## 2.3 Comparison table

One row per included study. The full extraction (11 fields, quotes) is in Appendix E. Ev = evidence strength.

| P | Study | Setting | What is certified / how | Reference | Guarantee | Independence | Ev |
|---|---|---|---|---|---|---|---|
| P01 | Jung et al. 2024 | pairwise LLM eval | Selective judging: abstain unless confident; threshold set by fixed-sequence testing | human majority | PAC: agreement ≥ 1−α w.p. 1−δ (i.i.d.) | no | A |
| P02 | Kim et al. 2025 | 349+71 LLMs; resume screening | Agreement when both models are wrong; regression on provider/architecture | answer keys; human fit labels | none | **measured**: ~60% agreement when both wrong vs 1/3 chance | B |
| P03 | Thomas et al. 2024 | content moderation | Accuracy vs raters; pre-filter at 95.1% recall automates 41.5% | trained raters | none | no | B |
| P04 | Penha et al. 2025 | RecSys relevance | Item agreement (55–57%) vs system-ranking τ (up to 0.92) | user labels | none | circularity noted | B |
| P05r | Hossain et al. 2026 | drone segmentation | Repeatability and response to graded corruption | constructed | none | separate model | C |
| P06 | Leung et al. 2026 | citation verification | F1/κ plus *directional* false-pass vs false-fail rates | human-reviewed gold | bootstrap CI | no | B |
| P07 | Selvam & Ghosh 2026 | grounded RAG | 3×3 generator × judge matrix; self-leniency effect −0.5 pp [−2.7, +1.7] | induced contradictions | bootstrap CI | **tested** (same family) | C |
| P08 | Bone et al. 2026 | resume screening, 10 LLMs | Correlated decisions; systemic exclusion 5.6% → 17.3% with consensus | counterfactual variants | none | **measured** | B |
| P09 | Zhang et al. 2026 | health agents | Rubric judge vs physician panel; perturbation stress tests | expert panel | none | no | B |
| P10 | Lail 2026 | label distributions | Epistemic vs aleatoric uncertainty to route a fixed expert budget | known truth; ChaosNLI | none | no | B |
| P11 | Yang et al. 2026 | personality benchmark | Quantile calibration of judge scores to human distributions | annotators | none | no | C |
| P12 | Bokov et al. 2026 | clinical second opinions | Judge calibrated on 110 physician-rated cases, held out on 190 | physicians | none | partial | C |
| P13 | Xu 2026 | deployed validator suite | Per-check TPR−FPR; audit of skipped checks | outcome labels | exact binomial UB (sens. ≤ 3.3%) | **failure-correlated skips** | A |
| P14 | Yang 2026 | 7-judge panel, code | Unanimity vs accuracy across debate rounds | execution tests | bootstrap CI | **measured**: 96.3% of flips follow majority | B |
| P15 | Ding et al. 2025 | 7,271 Cochrane SRs | Multi-LLM suggest–verify–vote extraction; recall vs gold lists | 5 gold lists | none | voters not independent | C |
| P16 | Roy et al. 2026 | 4 preference corpora | Rubric audit: reliability, preference fit, exploit robustness | human prefs | none | agreement ≠ validity | B |
| P17 | Gera et al. 2024 | system ranking | Judge-induced vs human ranking τ | Chatbot Arena | bootstrap CI | no | B |
| P18 | Shamsi 2026 | hallucination detection | Selective prediction with 200 calibration labels | benchmark labels | none | no | B |
| P19 | Dandapanthula et al. 2026 | post-training on a judge | Envelope sampling picks which outputs experts label | physicians | regret upper bound | no | A |
| P20r | Cai et al. 2025 | SR screening, 4 meta-analyses | Recall and workload; criteria combinations meeting a recall threshold | manual curation | none | no | B |
| P21 | Bradley 2024 | 37 LLMs, MCQ | Error-correlation z-scores, clustering | answer keys | none | **measured** | B |
| P22 | Liu et al. 2024 | summary/story eval | Score misalignment; pairwise rank aggregation (PAIRS) | human scores | none | no | B |
| P23 | Yeadon et al. 2026 | physics marking | Validity by task format; anchored and false-solution conditions | human markers | none | defers to references | B |
| P24 | Kostumov et al. 2024 | 20+ VLMs | Conformal set size plus ECE alongside accuracy | answer keys | conformal coverage | no | A |
| P25 | Forbes et al. 2026 | SR screening, 10 Cochrane reviews | Recall/specificity on held-out reviews | original inclusions | CI (recall 0.98–1.00) | no | B |
| P26r | Pirani et al. 2026 | SR screening, 904 records | Stratified blind 3-physician audit; PABAK, AC1 | 3 physicians | CI | **designer-as-validator flagged** | C |
| P27r | Yuan et al. 2026 | robot steering | Conformal verifier: act / ask / escalate | task success | conformal coverage | no | A |
| P28r | Nykvist et al. 2025 | environmental SR | Recall/work saved at probability cut-offs | human screeners | none | no | C |
| P29r | Huotala et al. 2025 | SE SR tool | Routing boundary cases to humans (qualitative) | expert gold | none | no | C |
| P30 | Shihab et al. 2026 | continual fine-tuning | Conformal coverage and ECE after each update; calibration replay | benchmark labels | conformal (re-validated) | no | A |
| P31 | Dai et al. 2025 | code selection | Semantic triangulation: verify through a *different* route | tests | formal model | **decorrelation by design** | A |
| P32r | Livieratos et al. 2025 | network meta-analysis | Per-stage recall/precision vs manual NMA | manual NMAs | none | aggregator not independent | C |

## 2.4 Answer to the research question

**RQ1: performance against experts.** This is mature as *measurement* and immature as *certification*.

- Most papers (F1, F4) report agreement, accuracy, recall or rank correlation with CIs.
- Agreement statistics hide the direction of error. Judges with the same F1 differ in false-pass rate [P06], and false passes are what an SR verifier must bound.
- Item-level and conclusion-level validity diverge. Item agreement was moderate (55–57%) while system rankings reached τ = 0.92 [P04, P17], so an SR's conclusions can be robust even when individual screening calls are not, or the reverse.

**RQ2: independence.** This can be measured, and wherever it was measured it was violated.

- Errors correlate across providers, and more accurate models correlate more [P02, P21].
- Post-training increases correlation and systemic exclusion [P08].
- Exposure to peer verdicts collapses independence [P14].
- A designer who validates their own pipeline is not independent [P26r].
- The one controlled test found no same-family leniency on *induced* errors [P07], but it says nothing about shared blind spots on natural errors.
- The only constructive answer in the sample is to verify through a different route [P31].
- No paper turns a measured dependence into a corrected combined guarantee.

**RQ3: certificates.** Distribution-free tools exist and work on their own terms:

- PAC-style selective evaluation [P01];
- conformal sets [P24, P27r];
- exact sensitivity bounds [P13];
- regret bounds for which items to audit [P19].

All of them assume exchangeability between calibration and use. All of them certify agreement with the reference, which is not truth. Only P30 studies what happens after an update: coverage collapses before accuracy does, and a small labelled replay buffer (m = 200) restores it.

**Overall.** An SR team today can certify *a* verifier on *a* past distribution. It cannot yet certify that a dual-AI review is better than one AI, or that a certificate survives the next model update. In the SR literature, the validation of record [P25] is a recall CI on 10 held-out reviews, with no guarantee for the next review.

## 2.5 Non-obvious insights

1. **Agreement is not validity, and consensus can make things worse.** Rubric refinement cut exploit acceptance from 46.4% to 36.0% while inter-judge α barely moved [P16]. More consensus raised systemic exclusion threefold [P08]. After debate, every wrong decision was unanimous [P14]. In SR terms, two AI reviewers agreeing is *weaker* evidence than it looks, and AI-mediated "resolution of disagreements" destroys the signal that dual independent review (Cochrane MECIR C39) is meant to provide.
2. **Validity depends on the task and the level.** The same judges reached ρ > 0.83 on plots and near zero on essays [P23]. A screening certificate therefore does not carry over to risk-of-bias (RoB) assessment or extraction. Judges also defer to supplied references, even false ones [P23]. A verifier shown the first agent's answer is anchored by it.
3. **Certificates go stale silently.** Coverage fell 0.92 → 0.61 within a 3-point accuracy band [P30], and recall changed 0.838 → 0.235 between model versions [P20r]. For a *living* review, a certificate needs a version tag and an expiry. This answers the open question from our T6 feedback: escape rates are not stable across updates and must be re-estimated after each update.
4. **The checker's own failure modes create escapes.** Skipped checks were logged as passes, capping detectable sensitivity at about 84% [P13]. Our own screener's 700-character truncation was the same kind of failure: invisible to the tool, and caught only by a blind audit. A certificate must record *whether the check ran on the full input*.
5. **Where the experts look matters more than how many items they check.** Random audits miss rare outputs that the judge overrates [P19]. Stated confidence is no guide to error, but epistemic uncertainty is [P10]. Expert hours should target items where the judge is ignorant, plus a random component that keeps the estimate unbiased.
6. **The SR-tool literature is the least statistically developed** (evidence 0/2/5). It also repeats known pitfalls: thresholds tuned on the evaluation set [P20r, P26r], one review per study [P28r, P26r], and component-level validation that misses errors compounding across the pipeline [P32r].

# 3. Gaps by SR step (Deliverable 2; O2, C2.1)

| SR step | What the sample offers | Gap |
|---|---|---|
| **Search** | Retrieval recall against a manual NMA (82.1%) [P32r]; nothing for AI search tools | No certificate for search completeness. Our seed recall was 4/9 independent, and capture–recapture assumes independent sources, but AI search tools share corpora (Asta ⊂ S2), so the estimate itself is biased by dependence. |
| **Title/abstract screening** | Most SR-native evidence: recall with CIs on past reviews [P25, P20r, P28r]; stratified blind audit [P26r]; boundary-case routing [P29r] | Per-review guarantees are missing (no selective or conformal acceptance like [P01]); thresholds are tuned on evaluation data; version drift is not monitored [P20r]; dependence between dual AI screeners is not measured. Our own audit found 7/20 escapes. |
| **Data extraction** | Multi-LLM voting plus full human verification [P15]; aggregator cross-check [P32r]; directional error of evidence-support judges [P06]; same-family leniency test [P07] | No escape-rate bound for extraction verifiers on *natural* errors, especially grounded-but-wrong extractions (verbatim quote, wrong claim); verification is still fully human [P15]. |
| **Risk of bias / quality** | None of the 32 papers. Indirect evidence: validity collapses on interpretive tasks [P23]; pairwise beats absolute scoring [P22] | No validated verifier and no certificate. A screening certificate cannot be reused here [P23]. |
| **Synthesis / conclusions** | Conclusion-level vs item-level agreement [P04, P17]; component validation only [P32r] | No method propagates verifier escape bounds to a conclusion (e.g. "would k escapes flip this count or pooled estimate?"). |
| **Cross-cutting** | Independence measured [P02, P08, P14, P21]; decorrelation by design [P31]; drift [P30] | No combined guarantee that corrects for dependence; no update protocol for living reviews; no record of whether checks actually ran [P13]. |

# 4. Proposed approach (C2.2): dependence-aware, drift-checked escape-rate certificates

This extends our T6 proposal, which found that every cheap check let wrong outputs through: citation matching 9/9, link checks 10/11, κ-gated screening 1/35 and search completion 6/13 seeds missed. Here the T6 idea is made computable and robust to the two failure modes that O1 exposed: dependence and drift.

**Unit of certification.** One certificate covers one (SR step, verifier, error class) and carries a version tag (model, prompt, topic window). Its claim is:

> *The escape rate (the probability that the verifier passes a wrong output) is at most u with 95% confidence on this distribution.*

The certificate is built in five steps.

1. **Stratified audit, then a bound.** Audit items are drawn from strata defined by the verifier's verdict and its epistemic uncertainty [P10]. Most of the budget goes to high-uncertainty and high-impact strata, following [P19]. A fixed random share in every stratum keeps the estimate unbiased.
   - Per-stratum escapes x/n give a Clopper–Pearson upper bound, combined with stratum weights.
   - Worked examples: T5 κ-gated screening, 1/35 → u = 0.129; our T7 screener, 7/20 → u = 0.558. Zero escapes in 59–60 audits gives u ≈ 0.05.
   - The audit records whether every check *ran on the full input* [P13]. A skip counts as a failure, never as a pass.
2. **Dependence-corrected combination.** When outputs pass two checks in series (AI reviewer then AI verifier, or two AI screeners), the combined escape is e₁·P(e₂ | e₁), not e₁·e₂.
   - P(e₂ | e₁) is estimated on the audited wrong items that the first check passed, and both numbers are reported.
   - For example, with e₁ = 0.10, the naive product with e₂ = 0.10 claims 1%. If P(e₂ | e₁) = 0.6, which is in the range of the both-wrong agreement reported in [P02], the true combined rate is 6%.
   - Design rules that keep the conditional low: decide blind to the other verdict [P14]; verify through a different route (recompute a number from another table, ask the inverse question) [P31]; pick the least-correlated model family [P02, P21]; never show the verifier the first agent's answer as a reference [P23].
3. **Selective acceptance with escalation.** Auto-accept only the items where a calibrated threshold certifies agreement ≥ 1−α with probability 1−δ [P01]; otherwise *ask* (criterion ambiguity goes back to the review team) or *escalate* to a human [P27r]. For screening, the acceptance target is set on false exclusions, not on accuracy.
4. **Drift check on every update.** Every model, prompt or topic-window change opens a small labelled buffer, analogous to P30's m = 200, scaled to SR budgets:
   - if escapes in the buffer stay within the current bound, the certificate is renewed and the audits are pooled;
   - if they exceed it, the certificate expires and full recalibration is triggered.
   Certificates are shown with their version tag and date, never as a permanent property of the tool.
5. **Propagation to conclusions.** For each conclusion, take the number of unverified items N and the escape bound u, and compute the 95% binomial upper quantile of escapes.
   - Example: 300 unverified exclusions with u = 0.049 → at most 21 missed; with u = 0.558 → 182.
   - If that many escapes could flip the conclusion (a count comparison, the direction of a pooled estimate), the conclusion is *fragile* and receives the targeted human hours. Otherwise it is labelled *robust*, as in T6.

**Cost.** These are scenario estimates per monthly update, not measurements. Unit times come from our data: 39 s per screening record (T7 blind check) and 30 min per extraction verification (T6).

| Component | Items per update | Expert time |
|---|---|---|
| Screening exclusion audit (stratified, target u ≤ 0.05) | 60 records | ~0.7 h |
| Screening drift buffer (only on a model or prompt change) | 200 records | ~2.2 h |
| Extraction verifier audit (pooled across months while no drift) | 20 papers | ~10 h |
| Dependence estimate P(e₂ given e₁) (shares the audit items) | 0 extra | ~0 h |
| Targeted checks on fragile conclusions (e.g. 5 conclusions × 4 papers) | 20 papers | ~10 h |
| **Total** | | **~21–23 h per month** |
| T6 baseline: verify every included paper (360/month × 30 min) | 360 papers | 180 h per month |

The cost scales with the number of (step × verifier) pairs and fragile conclusions, not with the number of papers. The price is that certificates are statistical: a 95% bound means some certified batches will contain more escapes than u.

# 5. Evaluation plan (C2.3)

**Data.** All datasets have expert labels and, where possible, a time order that allows realistic update splits:

- **CLEF eHealth TAR 2017–2019** and **SYNERGY** (screening with full inclusion labels);
- **SESR-Eval** (software-engineering SR screening, R0258);
- Cochrane reviews with published characteristics-of-studies tables, for extraction and RoB;
- our own **T5/T7 audit data**: T5's 35 audited exclusions and 7 verified papers; T7's 30-record blind check and 262 re-screened records with before/after labels.

**Experiments.**

1. **Coverage validity.** For each step, build certificates on review *i* and test on later reviews or time splits. Measure realised escape rate versus the claimed bound (target: violated in ≤ 5% of batches), plus ECE for the verifier's confidence.
2. **Dependence correction.** Run pairs of AI screeners or extractors (same family, cross-family, blind or shown each other's verdicts). Compare the realised combined escape with the naive product and with the corrected estimate. Success means the corrected bound holds where the naive one fails.
3. **Drift.** Swap model versions and prompts, as in P20r's GPT-3.5 → GPT-4 change, and shift topics across reviews. Measure detection delay and false alarms of the buffer test, and coverage before and after recalibration.
4. **Cost and outcomes.** Measure expert hours per update against the T6 full-verification baseline, and the number of conclusions whose robust/fragile label matches what full human verification would show.

**Baselines.**

- full human verification (gold, most expensive);
- κ-only acceptance, the common SR practice;
- two-model agreement without dependence correction;
- Jung-style selective evaluation [P01] without dependence correction or drift checks;
- a single recall CI from past reviews [P25].

**Success criteria.** The certificate holds its stated coverage after updates where the baselines do not, at less than 20% of full-verification hours, with no fragile conclusion labelled robust.

# 6. Limitations (C2.4)

## 6.1 Of the proposed method

- **It certifies agreement with an imperfect reference.** Experts disagree too: the three-reviewer agreement was 88% [P28r], and the external–designer PABAK was lower [P26r]. An escape bound is only as good as its adjudication.
- **Exchangeability within a version is assumed.** Adversarial or sudden topic shifts between buffer checks are not covered.
- **Rare error classes need many audits.** Bounding a 1% escape rate needs about 300 clean audits. For rare classes the certificate stays loose, and that is reported rather than hidden.
- **P(e₂ | e₁) is estimated from few wrong items,** so its upper bound is wide early in a review.
- **The cost table is a scenario.** It assumes T6's monthly volume and unit times.

## 6.2 Of this survey

- **AI screener.** Title/abstract screening was done by an AI. It was audited on only 30 records, and its 700-character truncation was found and corrected *after* the sample had been drawn from the pre-correction pool of 925. The net 124 records added by the correction had no chance of being sampled.
- **Recall and coverage.** Independent seed recall was 4/9, two seeds were never retrieved, and capture–recapture suggests the S2 side covers about 28% of the qualifying literature. That estimate is likely optimistic, given the correlated sources.
- **Extraction and adjudication.** Extraction fields were produced by Claude and not human-verified; only the quotes were checked against the full text. Adjudication of the blind check was AI-proposed and reviewer-accepted.
- **Time and sample size.** The work was compressed into two days. With 32 papers, family counts (e.g. "0 of 7 SR papers give a guarantee") are descriptive and not precise estimates. Full texts behind publisher access were replaced in sampling order, which may tilt the sample towards open-access preprints.

# References (included studies)

- **P01** Jung, Brahman & Choi 2024. Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement. ICLR 2025. arXiv 2407.18370
- **P02** Kim et al. 2025. Correlated Errors in Large Language Models. ICML. arXiv 2506.07962
- **P03** Thomas et al. 2024. Supporting Human Raters with the Detection of Harmful Content using Large Language Models. IEEE S&P. arXiv 2406.12800
- **P04** Penha et al. 2025. From IR to RecSys: Evaluating LLM-based Judges in Cranfield-style Recommendation Collections. arXiv 2511.23312
- **P05r** Hossain et al. 2026. LLM-as-Judge for Semantic Judging of Powerline Segmentation in UAV Inspection. arXiv 2604.05371
- **P06** Leung et al. 2026. Do You Need a Frontier Model as a Citation Verifier? Benchmarking Rubric LLMs for Deep-Research Source Attribution. arXiv 2607.08700
- **P07** Selvam & Ghosh 2026. Eval-Pair Matrix: Answer-Paired Meta-Evaluation of LLM Judges for Grounded RAG. arXiv 2607.10626
- **P08** Bone et al. 2026. Monocultural Biases: Correlated biases in large language models lead to unequal systemic exclusion rates in hiring. arXiv 2609.22169
- **P09** Zhang et al. 2026. RubricsTree: Scalable and Evolving Open-Ended Evaluation of Personal Health Agents. arXiv 2606.18203
- **P10** Lail 2026. Decomposing LLM-Judge Uncertainty to Target Expert Labels. arXiv 2609.06444
- **P11** Yang et al. 2026. ActTraitBench: Quantifying the Knowledge-Decision Gap in LLMs via Human-Grounded Behavioral Validation. arXiv 2605.29791
- **P12** Bokov et al. 2026. AI Consilium: a Benchmark of LLM Clinical Multidisciplinary Second Opinions. arXiv 2610.22298
- **P13** Xu 2026. Hard-Gate Candidacy in a Deployed Validator Suite. arXiv 2609.39037
- **P14** Yang 2026. Unanimity Without Persuasion: A Single Round of Debate Erases the Disagreement That Verification Needs. arXiv 2609.26145
- **P15** Ding et al. 2025. Computational Review of Technology-Assisted Medical Evidence Synthesis through Human-LLM Collaboration: A Case Study of Cochrane. medRxiv 10.1101/2025.11.08.25339805
- **P16** Roy et al. 2026. PReMISE: Policy Rubrics as Measurement Specifications for LLM Judges. arXiv 2605.30803
- **P17** Gera et al. 2024. JuStRank: Benchmarking LLM Judges for System Ranking. ACL 2025. arXiv 2412.09569
- **P18** Shamsi 2026. Density Ridge Selective Prediction for LLM and VLM Hallucination Detection under Calibration Label Scarcity. arXiv 2606.10198
- **P19** Dandapanthula et al. 2026. How to post-train on a surrogate: Envelope sampling mitigates reward hacking. arXiv 2610.11281
- **P20r** Cai et al. 2025. Utilizing Large language models to select literature for meta-analysis shows workload reduction while maintaining a similar recall level as manual curation. BMC Med Res Methodol. 10.1186/s12874-025-02569-3
- **P21** Bradley 2024. LLMs and the Madness of Crowds. arXiv 2411.01539
- **P22** Liu et al. 2024. Aligning with Human Judgement: The Role of Pairwise Preference in LLM Evaluators. arXiv 2403.16950
- **P23** Yeadon et al. 2026. LLM-as-a-judge validity is strongly task-dependent across physics assessment formats. arXiv 2603.14732
- **P24** Kostumov et al. 2024. Uncertainty-Aware Evaluation for Vision-Language Models. arXiv 2402.14418
- **P25** Forbes et al. 2026. MechaScreener: LLM-Based Automated Screening for Systematic Reviews and Research. medRxiv 10.64898/2026.04.28.26352009
- **P26r** Pirani et al. 2026. Validation of a two-stage automated screening pipeline for medical systematic reviews: a stratified concordance study with three independent human reviewers. medRxiv 10.64898/2026.10.05.26364147
- **P27r** Yuan et al. 2026. When to Act, Ask, or Learn: Uncertainty-Aware Policy Steering. arXiv 2602.22474
- **P28r** Nykvist et al. 2025. Testing the utility of GPT for title and abstract screening in environmental systematic evidence synthesis. Environ Evid. 10.1186/s13750-025-00360-x
- **P29r** Huotala et al. 2025. AISysRev: LLM-based Tool for Title-abstract Screening. FSE Companion. arXiv 2510.06708
- **P30** Shihab et al. 2026. Continual Calibration: Coverage Can Collapse Before Accuracy in Lifelong LLM Fine-Tuning. arXiv 2604.23987
- **P31** Dai et al. 2025. Reducing Hallucinations in LLM-Generated Code via Semantic Triangulation. PACMPL. arXiv 2511.12288
- **P32r** Livieratos et al. 2025. MetaMind: A multi-agent transformer-driven framework for automated network meta-analyses. PLOS ONE. 10.1371/journal.pone.0342895

Paper IDs follow the sampling order. The suffix r marks a same-period, same-topic replacement (Appendix D).
