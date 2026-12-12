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


# Appendix (Deliverable 3)

## A. Search log

All searches (pilots marked P). Exact query strings, filters and raw exports are in `search_log.csv` and `raw_exports/`.

| id | date | tool / source | query (truncated) | filters | returned | notes |
|---|---|---|---|---|---|---|
| PA1 | 2026-10-25 | Semantic Scholar API (bulk) | (LLM / LLMs / "large language model" / "large language models" / "language model" / "language models") + (judge / judges / evaluator / evaluators / ve... | publicationDateOrYear 2022-01-01:; no FoS filter; no citation threshold | 6217 reported / 1000 retrieved (first page) | PILOT (first page only). Low precision: S2 stems terms; ~25% of hits contain a role word. Strict filter v2 keeps 76/1000 (est. ~470 of total) |
| PB1 | 2026-10-25 | Semantic Scholar API (bulk) | ("systematic review" / "systematic reviews" / "evidence synthesis" / "abstract screening" / "citation screening" / "data extraction" / "risk of bias" ... | publicationDateOrYear 2022-01-01:; no FoS filter; no citation threshold | 2745 reported / 1000 retrieved (first page) | PILOT (first page only). Strict filter v2 keeps 121/1000 (est. ~330 of total) |
| FA1 | 2026-10-25 | Semantic Scholar API (bulk) | (LLM / LLMs / "large language model" / "large language models" / "language model" / "language models") + (judge / judges / evaluator / evaluators / ve... | publicationDateOrYear 2022-01-01:; no FoS filter; no citation threshold | 6217 reported / 6217 retrieved | FORMAL Q-A (no SR terms). Strict filter v3 kept 859 (v2 kept 510; see protocol deviation D1) |
| FB1 | 2026-10-25 | Semantic Scholar API (bulk) | ("systematic review" / "systematic reviews" / "evidence synthesis" / "abstract screening" / "citation screening" / "data extraction" / "risk of bias" ... | publicationDateOrYear 2022-01-01:; no FoS filter; no citation threshold | 2745 reported / 2745 retrieved | FORMAL Q-B (SR terms). Strict filter kept 308 |
| SN1 | 2026-10-25 | Semantic Scholar API (citations) | Forward snowballing: papers citing CorpusId 271516195 (Jung et al. 2025) and 279250421 (Kim et al. 2025) | none (all citing papers; one iteration) | 199 unique | FORMAL other methods. 132 + 70 citing records, 199 unique; no strict filter |
| T5P | 2026-10-25 | Local file | Strict filter v3 (Q-A or Q-B rules) applied to ../HW5/records\_dedup.csv | strict filter v3 | 1977 records / 18 kept | Supplementary other methods |
| A1 | 2026-10-26 | Asta Find papers (deep search) | Show an extensive set of papers that measure, test, or certify the reliability of large language models used as judges, verifiers, annotators, or revi... | none (date requested in prompt only) | 249 | FORMAL. 53 already in records, 196 new; no strict filter (protocol §4). Start time and run time not recorded |

## B. PRISMA counts and seed recall

| source | identified | removed by strict filter | kept |
|---|---|---|---|
| FA1 | 6217 | 5358 | 859 |
| FB1 | 2745 | 2437 | 308 |
| SN1 | 199 | 0 | 199 |
| T5pool | 1977 | 1959 | 18 |
| A1 | 249 |  |  |

Duplicates removed among S2-side sources: 36. Asta A1: 249 returned, 53 already present, 196 new. Records screened: 1544.

| seed | title | role | identified by any source? |
|---|---|---|---|
| S01 | Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement | mandatory (task example Topic 3) | yes |
| S02 | Correlated Errors in Large Language Models | mandatory (cited in task) | yes |
| S03 | Judging LLM-as-a-judge with MT-Bench and Chatbot Arena | seed | yes |
| S04 | Language Models with Conformal Factuality Guarantees | seed | yes |
| S05 | Great Models Think Alike and this Undermines AI Oversight | seed | no |
| S06 | Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges | seed | yes |
| S07 | Automation of Systematic Reviews with Large Language Models | seed (task example Topic 2) | yes |
| S08 | Can large language models replace humans in systematic reviews? Evaluating GPT-4's efficacy in screening and extracting data from peer-reviewed and grey literature in multiple languages | seed | yes |
| S09 | Long-form factuality in large language models | seed (task example Topic 1) | no |

## C. Screening decisions

Final title/abstract decisions on 1544 records: I 808, M 241, E 495 (E1 42, E2 282, E3 10, E4 143, E5 14, E7 4). Decision source: AI screen 1272, full-abstract re-screen 262, adjudication 10. Every per-record decision with a one-line reason is in `screening_ai.csv`, `screening_rescreen.csv`, `screening_adjudication.csv`; the merged result is `screening_final.csv`.

Blind check (30 records; 20 AI-E, 10 AI-I):

| record | AI | checker | adjudicated | title |
|---|---|---|---|---|
| R0798 | E/E2 | E |  | BC Protocol: Structured Dual-Expert Dialogue for Eliciting High-Qualit |
| R1539 | E/E2 | E |  | An LLM-based Simulation Framework for Embodied Conversational Agents i |
| R1068 | E/E2 | E |  | Research on the Architecture Design and Efficiency Evaluation of Multi |
| R0363 | E/E3 | I | I | The Spark Effect: On Engineering Creative Diversity in Multi-Agent AI  |
| R1446 | E/E2 | E |  | An Expert Schema for Evaluating Large Language Model Errors in Scholar |
| R0289 | E/E5 | I | E | A LLM-based Multi-Agent Collaborative Approach for Screening Prioritiz |
| R0628 | E/E2 | I | I | Ego2Web: A Web Agent Benchmark Grounded in Egocentric Videos |
| R1188 | E/E2 | I | M | Structured Claim-Level Discourse Representations for Dense Health Narr |
| R0330 | E/E2 | E |  | Fingerprinting LLMs via Prompt Injection |
| R0045 | E/E1 | E |  | Where on Earth Do Users Say They Are?: Geo-Entity Linking for Noisy Mu |
| R1428 | I | I |  | RTP-LX: Can LLMs Evaluate Toxicity in Multilingual Scenarios? |
| R0616 | I | I |  | The Hrunting of AI: Where and How to Improve English Dialectal Fairnes |
| R0008 | I | E | E | Selective-LAMA: Selective Prediction for Confidence-Aware Evaluation o |
| R0021 | I | I |  | Can large language models replace humans in systematic reviews? Evalua |
| R0994 | I | I |  | Though Language Models Err While They Strive: Conformal Prediction for |
| R0970 | E/E2 | E |  | Safe Operation in Clean Energy: A Knowledge-Enhanced Generative Framew |
| R0909 | E/E2 | E |  | Towards Spec Learning: Inference-Time Alignment from Preference Pairs |
| R1491 | E/E2 | I | E | How Ready Are Generative Pre-trained Large Language Models for Explain |
| R1279 | E/E3 | I | I | Evaluating Safety Embedding Prefiltering for Analyzing Millions of LLM |
| R0462 | E/E2 | E |  | LLM-Gated FinRL: Point-in-Time Risk Auditing for Reinforcement Learnin |
| R1441 | I | I |  | Leveraging Large Language Models for Semantic Evaluation of RDF Triple |
| R1398 | E/E2 | E |  | On the Effectiveness of LLMs for Manual Test Verifications |
| R1038 | E/E2 | I | I | Robust and Risk-Controlled Malicious URL Detection via Certified Canon |
| R0696 | I | I |  | Performance of Large Language Models in Oral Health Consultations and  |
| R0805 | E/E3 | M | M | Beyond Recall: Behavioral Specification as an Interpretive Layer for A |
| R0634 | I | I |  | Fine-Tuning A Large Language Model for Systematic Review Screening |
| R1516 | E/E2 | E |  | On the Role of Model Prior in Real-World Inductive Reasoning |
| R1337 | I | I |  | B-CARE: Blind Classwise Assessment of Relative Evidence for Stance Err |
| R0936 | E/E2 | I | I | Certified Speculative Execution for Untrusted AI Agents |
| R1070 | I | I |  | Making Broad Evidence Synthesis Feasible: An LLM Screening Agent for M |

### C2. All title/abstract decisions

One row per record (I include, M maybe, E exclude with code). Source: ai = AI screen, rescreen = full-abstract re-screen or rule v1.4 fix, adjudicated = blind-check adjudication. Titles truncated to 60 characters.

::: {.small}
| record | year | title | dec. | code | source | reason |
|------|----|--------------------------------|---|---|-------|---------------------------------------------|
| R0001 |  | A Survey on Mental Health Datasets and Resources | E | E7 | ai | no abstract (survey title) |
| R0002 |  | A UTOMATING P EER R EVIEW W ITHOUT R IGOR - OUS E VALUATION | M |  | ai | no abstract; title suggests automated peer review evaluation |
| R0003 |  | CreativityPrism: A Holistic Evaluation Framework for Large L | E | E7 | ai | no abstract; creativity evaluation framework title |
| R0004 |  | Evaluation at the frontier | M |  | ai | no abstract; title only |
| R0005 |  | O PTIMAL , A CTIVE , P REDICTION - POWERED AI M ODEL E VALUA | I |  | ai | prediction-powered AI model evaluation on a budget (title; no abstract) |
| R0006 |  | The Access–Similarity Lens: An Operational Copyright Framewo | E | E7 | ai | no abstract (copyright framework title) |
| R0007 | 2022 | Research on Classification Method of Bank Statement in Low R | E | E2 | ai | bank statement classification |
| R0008 | 2023 | Selective-LAMA: Selective Prediction for Confidence-Aware Ev | E | E1 | adjudicated | Selective-LAMA: 2021 masked LMs (BERT era), not LLM judge |
| R0009 | 2023 | Automated Paper Screening for Clinical Reviews Using Large L | I |  | ai | GPT/GPT-4 paper screening vs human decisions |
| R0010 | 2023 | Judging LLM-as-a-judge with MT-Bench and Chatbot Arena | I |  | ai | MT-Bench / Chatbot Arena (seed S03) |
| R0011 | 2023 | Robots That Ask For Help: Uncertainty Alignment for Large La | I |  | ai | KnowNo conformal uncertainty for LLM planners asking for help |
| R0012 | 2023 | TRAQ: Trustworthy Retrieval Augmented Question Answering via | I |  | ai | TRAQ conformal guarantees for RAG QA |
| R0013 | 2023 | Selective Generation for Controllable Language Models | I |  | ai | selective generation with FDR control via entailment |
| R0014 | 2023 | ChatEval: Towards Better LLM-based Evaluators through Multi- | I |  | ai | ChatEval multi-agent debate evaluators vs human judgments |
| R0015 | 2023 | ChatGPT and the Future of Journal Reviews: A Feasibility Stu | M |  | ai | ChatGPT as journal reviewer compared with human reviews; reference unclear |
| R0016 | 2023 | Are Large Language Model-based Evaluators the Solution to Sc | I |  | ai | LLM-based evaluators calibrated against 20K human judgments |
| R0017 | 2023 | Calibrating LLM-Based Evaluator | I |  | ai | AutoCalibrate aligning LLM evaluators with human preferences |
| R0018 | 2023 | Split and Merge: Aligning Position Biases in LLM-based Evalu | I |  | ai | position-bias calibration of LLM evaluators vs human |
| R0019 | 2023 | Evaluating Large Language Models at Evaluating Instruction F | I |  | ai | LLMBar meta-evaluation of LLM evaluators on instruction following |
| R0020 | 2023 | Adaptation with Self-Evaluation to Improve Selective Predict | I |  | ai | selective prediction with self-evaluation for LLMs |
| R0021 | 2023 | Can large language models replace humans in systematic revie | I |  | ai | GPT-4 SR screening and extraction vs humans (seed S08) |
| R0022 | 2023 | JudgeLM: Fine-tuned Large Language Models are Scalable Judge | I |  | ai | JudgeLM fine-tuned judges with agreement analysis |
| R0023 | 2023 | Development of meta-prompts for Large Language Models to scr | I |  | ai | meta-prompts for DTA screening validated externally |
| R0024 | 2023 | Automated title and abstract screening for scoping reviews u | I |  | ai | GPTscreenR scoping-review screening vs human consensus |
| R0025 | 2023 | ChatGPT for assessing risk of bias of randomized trials usin | I |  | ai | ChatGPT RoB 2 reliability vs Cochrane reviewers |
| R0026 | 2023 | RoBuster—Corpus Annotated With Risk of Bias Text Spans in Ra | M |  | rescreen | changed: RoB span corpus with IAA; LLM evaluated on corpus (tail truncated) |
| R0027 | 2023 | Systematic Searching in a Post-Pandemic World: New Direction | E | E4 | ai | commentary on systematic searching |
| R0028 | 2023 | Sensitivity, specificity and avoidable workload of using a l | E | E5 | ai | preprint of R0050 (GPT-3.5 screening sensitivity/specificity) |
| R0029 | 2024 | Stratified Prediction-Powered Inference for Effective Hybrid | E | E5 | ai | other version of R0055 (stratified PPI) |
| R0030 | 2024 | Zero-shot Generative Large Language Models for Systematic Re | I |  | ai | zero-shot LLM screening with recall-threshold calibration |
| R0031 | 2024 | Self-Rewarding Language Models | E | E2 | ai | self-rewarding training |
| R0032 | 2024 | Automated Radiology Report Generation Using Multimodal Found | E | E4 | ai | systematic review |
| R0033 | 2024 | Introspective Planning: Aligning Robots' Uncertainty with In | I |  | ai | introspective planning with conformal guarantees for LLM uncertainty |
| R0034 | 2024 | Language Models with Conformal Factuality Guarantees | I |  | ai | Conformal Factuality (seed S04) |
| R0035 | 2024 | AFaCTA: Assisting the Annotation of Factual Claim Detection  | I |  | ai | LLM annotators for claim detection with reliability/consistency signals |
| R0036 | 2024 | How Reliable Are Automatic Evaluation Methods for Instructio | I |  | ai | meta-evaluation of automatic evaluation incl. LLM judges vs humans |
| R0037 | 2024 | Integrating large language models in systematic reviews: a f | I |  | ai | GPT-4 ROBINS-I RoB agreement with human reviewers |
| R0038 | 2024 | Uncertainty-Aware Evaluation for Vision-Language Models | I |  | ai | conformal uncertainty-aware evaluation of VLMs |
| R0039 | 2024 | An Empirical Study of LLM-as-a-Judge for LLM Evaluation: Fin | I |  | ai | fine-tuned judges vs GPT-4 generalizability and fairness |
| R0040 | 2024 | Aligning with Human Judgement: The Role of Pairwise Preferen | I |  | ai | LLM evaluator misalignment with human evaluation; uncertainty-guided ranking |
| R0041 | 2024 | Methodological insights into ChatGPT’s screening performance | I |  | ai | ChatGPT screening performance vs reviewers in radiology SRs |
| R0042 | 2024 | METAL: Towards Multilingual Meta-Evaluation | I |  | ai | multilingual meta-evaluation of LLM evaluators vs humans |
| R0043 | 2024 | Mitigating LLM Hallucinations via Conformal Abstention | I |  | ai | conformal abstention with hallucination-rate guarantees |
| R0044 | 2024 | Evaluating Mathematical Reasoning Beyond Accuracy | I |  | ai | LLM-based evaluators of reasoning steps validated |
| R0045 | 2024 | Where on Earth Do Users Say They Are?: Geo-Entity Linking fo | E | E1 | ai | geo-entity linking with embeddings; not LLM judge |
| R0046 | 2024 | Open Source Language Models Can Provide Feedback: Evaluating | M |  | ai | GPT-4-as-judge evaluating feedback; judge validation vs humans? |
| R0047 | 2024 | Bayesian Prediction-Powered Inference | I |  | ai | Bayesian prediction-powered inference for LLM judges |
| R0048 | 2024 | Conformal Alignment: Knowing When to Trust Foundation Models | I |  | ai | conformal alignment: guarantees on which outputs meet human criterion |
| R0049 | 2024 | DEBATE: Devil's Advocate-Based Assessment and Text Evaluatio | I |  | ai | devil's advocate multi-agent evaluator vs human judgments |
| R0050 | 2024 | Sensitivity and Specificity of Using GPT-3.5 Turbo Models fo | I |  | ai | GPT-3.5 single-reviewer screening sensitivity/specificity |
| R0051 | 2024 | Risk-Bounded GPU Resource Oversubscription via Conformal Dem | E | E1 | ai | GPU oversubscription |
| R0052 | 2024 | Prompting is all you need: LLMs for systematic review screen | I |  | ai | Framework CoT prompting LLM screening across ten SRs |
| R0053 | 2024 | Evaluating the Efficacy of Large Language Models for Systema | I |  | ai | GPT-3.5 SR screening vs expert reviews |
| R0054 | 2024 | Large Language Models as Evaluators for Recommendation Expla | I |  | ai | LLMs as evaluators of recommendation explanations vs human labels |
| R0055 | 2024 | Stratified Prediction-Powered Inference for Hybrid Language  | I |  | ai | stratified prediction-powered inference for LM evaluation |
| R0056 | 2024 | Large language model validity via enhanced conformal predict | I |  | ai | enhanced conformal methods for LLM validity guarantees |
| R0057 | 2024 | A Peek into Token Bias: Large Language Models Are Not Yet Ge | E | E2 | ai | token bias in reasoning |
| R0058 | 2024 | Can LLM be a Personalized Judge? | I |  | ai | LLM-as-personalized-judge low agreement with human ground truth |
| R0059 | 2024 | Fairer Preferences Elicit Improved Human-Aligned Large Langu | I |  | ai | fairer preferences improve LLM judgment alignment with humans |
| R0060 | 2024 | Judging the Judges: Evaluating Alignment and Vulnerabilities | I |  | ai | Judging the Judges (seed S06) |
| R0061 | 2024 | SORRY-Bench: Systematically Evaluating Large Language Model  | M |  | ai | safety refusal benchmark; may include judge-human agreement |
| R0062 | 2024 | PARIKSHA: A Large-Scale Investigation of Human-LLM Evaluator | I |  | ai | human-LLM evaluator agreement on multilingual data |
| R0063 | 2024 | Accelerating clinical evidence synthesis with large language | I |  | ai | TrialMind pipeline for SR search/screening/extraction vs human |
| R0064 | 2024 | Length Optimization in Conformal Prediction | E | E1 | ai | general conformal prediction; not LLM |
| R0065 | 2024 | ConU: Conformal Uncertainty in Large Language Models with Co | I |  | ai | conformal uncertainty with correctness coverage guarantees for LLMs |
| R0066 | 2024 | Performance of a Large Language Model in Screening Citations | I |  | ai | LLM citation screening sensitivity/specificity |
| R0067 | 2024 | Reliable Confidence Intervals for Information Retrieval Eval | I |  | ai | confidence intervals for IR evaluation with LLM relevance labels |
| R0068 | 2024 | Efficacy of relational agents for loneliness across age grou | E | E4 | ai | systematic review and meta-analysis |
| R0069 | 2024 | OffsetBias: Leveraging Debiased Data for Tuning Evaluators | I |  | ai | EvalBiasBench meta-evaluation of judge biases |
| R0070 | 2024 | CLAVE: An Adaptive Framework for Evaluating Values of LLM Ge | M |  | ai | value evaluator framework alignment with human labels |
| R0071 | 2024 | Exploring the potential of Claude 2 for risk of bias assessm | I |  | ai | Claude 2 RoB 2 assessment vs reference |
| R0072 | 2024 | Know Your Limits: A Survey of Abstention in Large Language M | E | E4 | ai | survey |
| R0073 | 2024 | Trust or Escalate: LLM Judges with Provable Guarantees for H | I |  | ai | Trust or Escalate (seed S01) |
| R0074 | 2024 | Geometric Algebra Meets Large Language Models: Instruction-B | E | E2 | ai | 3D scene editing |
| R0075 | 2024 | ChatGPT in medicine: A cross-disciplinary systematic review  | E | E4 | ai | systematic review |
| R0076 | 2024 | Leveraging Large Language Models in Gynecologic Oncology: A  | E | E4 | ai | systematic review |
| R0077 | 2024 | The accuracy of large language models in labelling neurosurg | E | E4 | ai | protocol without results |
| R0078 | 2024 | Human-Comparable Sensitivity of Large Language Models in Ide | I |  | ai | 3-layer GPT screening sensitivity vs human |
| R0079 | 2024 | Evaluating the effectiveness of large language models in abs | I |  | ai | LLM abstract screening sensitivity/specificity comparison |
| R0080 | 2024 | Zero‐ and few‐shot prompting of generative large language mo | I |  | ai | zero/few-shot LLM RoB2 assessment vs reference |
| R0081 | 2024 | The emergence of large language models as tools in literatur | E | E4 | ai | LLM-assisted systematic review |
| R0082 | 2024 | GroUSE: A Benchmark to Evaluate Evaluators in Grounded Quest | I |  | ai | GroUSE meta-evaluation of judge calibration and discrimination |
| R0083 | 2024 | Collaborative Human-AI Risk Annotation: Co-Annotating Online | M |  | ai | human-AI co-annotation of incivility; LLM agreement likely |
| R0084 | 2024 | Controlling Risk of Retrieval-augmented Generation: A Counte | I |  | ai | risk control for RAG with refusal of low-confidence answers |
| R0085 | 2024 | Exploring the Role of Large Language Models in Melanoma: A S | E | E4 | ai | systematic review |
| R0086 | 2024 | Mitigating the Bias of Large Language Model Evaluation | I |  | ai | calibration to mitigate LLM-judge bias |
| R0087 | 2024 | A Survey on the Honesty of Large Language Models | E | E4 | ai | survey |
| R0088 | 2024 | Large language models for abstract screening in systematic-  | I |  | ai | six LLMs abstract screening diagnostic accuracy |
| R0089 | 2024 | Self-rationalization improves LLM as a fine-grained judge | I |  | ai | self-rationalization improves judge calibration vs human scores |
| R0090 | 2024 | ReIFE: Re-evaluating Instruction-Following Evaluation | I |  | ai | meta-evaluation of 25 LLM evaluators on human-annotated data |
| R0091 | 2024 | Sample then Identify: A General Framework for Risk Control a | I |  | ai | conformal risk control with guarantees on MLLM outputs |
| R0092 | 2024 | Accuracy of Large Language Models for Literature Screening i | I |  | ai | LLM screening sensitivity/specificity in thoracic surgery meta-analyses |
| R0093 | 2024 | Agent-as-a-Judge: Evaluate Agents with Agents | I |  | ai | Agent-as-a-Judge vs human evaluators on DevAI |
| R0094 | 2024 | Cost-Calibrated Escalation: Learning Confidence-to-Tier Rout | I |  | ai | confidence-calibrated escalation of LLM triage verdicts to analyst tiers |
| R0095 | 2024 | Varying Shades of Wrong: Aligning LLMs with Wrong Answers On | E | E2 | rescreen | confirmed on full abstract: alignment with wrong-over-wrong preferences |
| R0096 | 2024 | JudgeBench: A Benchmark for Evaluating LLM-based Judges | I |  | ai | JudgeBench: evaluates LLM judges against objective correctness |
| R0097 | 2024 | Limits to scalable evaluation at the frontier: LLM as Judge  | I |  | ai | limits of debiasing LLM-as-judge with few labels |
| R0098 | 2024 | CalibraEval: Calibrating Prediction Distribution to Mitigate | I |  | ai | label-free calibration of LLM judge selection bias |
| R0099 | 2024 | MM-Eval: A Multilingual Meta-Evaluation Benchmark for LLM-as | I |  | ai | multilingual meta-evaluation benchmark for LLM judges and reward models |
| R0100 | 2024 | Capability of ChatGPT to support the screening process of sc | E | E5 | ai | earlier version of R0482 (ChatGPT scoping-review screening feasibility) |
| R0101 | 2024 | Leveraging ChatGPT for systematic reviews: how accurate is i | I |  | ai | ChatGPT 4 screening accuracy for published SR |
| R0102 | 2024 | RoBIn: A Transformer-Based Model For Risk Of Bias Inference  | E | E1 | ai | transformer RoB model; not LLM |
| R0103 | 2024 | 1209 Feasibility of AI based framework for new product asses | E | E1 | ai | encoder-decoder KG extraction; not LLM judge |
| R0104 | 2024 | High-performance automated abstract screening with large lan | I |  | ai | LLM ensembles for abstract screening on Cochrane issue |
| R0105 | 2024 | LLMs and the Madness of Crowds | I |  | ai | error patterns correlated across LLMs; taxonomy by error correlation |
| R0106 | 2024 | Open-Ethical AI: Advancements in Open-Source Human-Centric N | E | E4 | ai | survey |
| R0107 | 2024 | Bayesian Calibration of Win Rate Estimation with LLM Evaluat | I |  | ai | Bayesian calibration of win rates from LLM evaluators |
| R0108 | 2024 | Evaluating a Customized Version of ChatGPT for Systematic Re | I |  | ai | custom GPT data extraction evaluation vs reference |
| R0109 | 2024 | Dialectal Toxicity Detection: Evaluating LLM-as-a-Judge Cons | I |  | ai | LLM-as-judge toxicity consistency across dialects vs humans |
| R0110 | 2024 | Towards Full Delegation: Designing Ideal Agentic Behaviors f | E | E2 | ai | travel planning agent evaluation |
| R0111 | 2024 | From Generation to Judgment: Opportunities and Challenges of | E | E4 | ai | survey |
| R0112 | 2024 | Human-Calibrated Automated Testing and Validation of Generat | I |  | ai | human-calibrated automated testing of generative models |
| R0113 | 2024 | Screening Automation for Systematic Reviews: A 5-Tier Prompt | I |  | ai | LLM screening tuned to Cochrane sensitivity requirement |
| R0114 | 2024 | Identifying Deprescribing Opportunities With Large Language  | M |  | rescreen | changed: LLM recommendation confidence calibration vs reference |
| R0115 | 2024 | Evaluating GPT Models for Automated Literature Screening in  | I |  | ai | GPT screening for meta-analysis vs human decisions |
| R0116 | 2024 | A Survey on Uncertainty Quantification of Large Language Mod | E | E4 | ai | survey |
| R0117 | 2024 | LLMs-as-Judges: A Comprehensive Survey on LLM-based Evaluati | E | E4 | ai | survey |
| R0118 | 2024 | Accelerating the pace and accuracy of systematic reviews usi | I |  | ai | GPT-4 Review Copilot screening vs human decisions |
| R0119 | 2024 | Streamlining systematic reviews with large language models u | I |  | ai | LLM/RAG screening vs Rayyan on completed SR (Vitamin D and falls) |
| R0120 | 2024 | The superalignment of superhuman intelligence with large lan | E | E4 | ai | position paper |
| R0121 | 2024 | GLIDER: Grading LLM Interactions and Decisions using Explain | I |  | ai | small evaluator correlation with human scores |
| R0122 | 2024 | RAG-RewardBench: Benchmarking Reward Models in Retrieval Aug | I |  | ai | benchmark of reward models in RAG vs human preference |
| R0123 | 2024 | HREF: Human Response-Guided Evaluation of Instruction Follow | I |  | ai | human-response-guided evaluation improves judge agreement with humans |
| R0124 | 2024 | Variability Need Not Imply Error: The Case of Adequate but S | I |  | ai | semantic variability need not imply error for UQ |
| R0125 | 2025 | A Monte-Carlo Sampling Framework For Reliable Evaluation of  | M |  | ai | Monte-Carlo evaluation with statistical guarantees for LLM bias tests |
| R0126 | 2025 | AI for Systematic Reviews & Meta-Analysis | E | E4 | ai | seminar description |
| R0127 | 2025 | Attractor-Aware Hyperbolic Lipschitz-Constrained-Reinforceme | E | E2 | ai | FX trading |
| R0128 | 2025 | C-SafeGen: Certified Safe LLM Generation with Claim-Based St | I |  | ai | certified safe generation via claim-based guardrails with guarantees |
| R0129 | 2025 | Comparative Assessment of ChatGPT, DeepSeek, and Human Revie | I |  | ai | ChatGPT/DeepSeek vs human full-text screening (title; no abstract) |
| R0130 | 2025 | CreativityPrism: A Holistic Benchmark for Large Language Mod | E | E5 | ai | duplicate of R0003 (no abstract) |
| R0131 | 2025 | EXPERT-ORIENTED METHODS FOR EVALUATING THE QUALITY OF TEXTUA | E | E4 | ai | review of evaluation methods |
| R0132 | 2025 | Enhancing RAG and Knowledge Graphs with Discourse | E | E2 | ai | RAG architectures |
| R0133 | 2025 | Evaluating Large Language Models for Literature Screening: A | E | E4 | ai | systematic review of LLM screening |
| R0134 | 2025 | Findings of the WMT25 Multilingual Instruction Shared Task:  | M |  | ai | shared task including LLM-as-judge with human annotations |
| R0135 | 2025 | Human Versus AI: A Comparative Study of Zero-Shot LLMs and T | I |  | ai | GPT-4o zero-shot annotation vs human expert labels |
| R0136 | 2025 | INSTABILITY IN VERTEBRAL METASTASES: APPLICABILITY, LIMITATI | E | E4 | ai | narrative review |
| R0137 | 2025 | LEC: Linear Expectation Constraints for False-Discovery Cont | E | E5 | ai | other version of R0420 (LEC) |
| R0138 | 2025 | The Progress Illusion: Revisiting meta-evaluation standards  | I |  | ai | meta-evaluation standards of LLM evaluators (title; no abstract) |
| R0139 | 2025 | A Systematic Review of Intelligent Agents, Language Models,  | E | E4 | ai | systematic review |
| R0140 | 2025 | Can machine learning help accelerate article screening for s | I |  | ai | ML and GPT screening performance across SR datasets |
| R0141 | 2025 | Full-conformal novelty detection | E | E1 | ai | general conformal novelty detection; not LLM |
| R0142 | 2025 | ChatGPT-4o can serve as the second rater for data extraction | I |  | ai | ChatGPT-4o as second rater for data extraction vs human reference |
| R0143 | 2025 | Seeing with Partial Certainty: Conformal Prediction for Robo | I |  | ai | conformal prediction for VLM scene recognition |
| R0144 | 2025 | Evaluating the Reliability of ChatGPT for Health-Related Que | E | E4 | ai | systematic review |
| R0145 | 2025 | The Alternative Annotator Test for LLM-as-a-Judge: How to St | I |  | ai | Alternative Annotator Test: statistical test to justify LLM annotators |
| R0146 | 2025 | AI-Assisted Data Extraction for Systematic Reviews in Educat | I |  | ai | LLM data extraction for education SRs vs human coders |
| R0147 | 2025 | Atla Selene Mini: A General Purpose Evaluation Model | I |  | ai | small judge model evaluated across OOD benchmarks of human preference |
| R0148 | 2025 | Training an LLM-as-a-Judge Model: Pipeline, Insights, and Pr | I |  | ai | trained LLM judge with human-labeled meta-evaluation |
| R0149 | 2025 | Dynamic Optimizations of LLM Ensembles with Two-Stage Reinfo | M |  | rescreen | changed: focal diversity modelling error correlations among LLM ensemble members |
| R0150 | 2025 | When One LLM Drools, Multi-LLM Collaboration Rules | E | E4 | ai | position paper |
| R0151 | 2025 | Evaluating the Reliability of a Custom GPT in Full-Text Scre | E | E5 | ai | earlier version of R0610 (custom GPT full-text screening) |
| R0152 | 2025 | Learning Conformal Abstention Policies for Adaptive Risk Man | I |  | ai | learned conformal abstention policies for LLMs/VLMs |
| R0153 | 2025 | Human versus artificial intelligence: evaluating ChatGPT’s p | I |  | ai | ChatGPT conducting SR tasks vs human-conducted review |
| R0154 | 2025 | MEMERAG: A Multilingual End-to-End Meta-Evaluation Benchmark | I |  | ai | meta-evaluation benchmark for RAG evaluators vs expert annotators |
| R0155 | 2025 | Development of Prompt Templates for Large Language Model–Dri | I |  | ai | prompt templates for LLM SR screening accuracy |
| R0156 | 2025 | Towards Statistical Factuality Guarantee for Large Vision-La | I |  | ai | conformal factuality guarantee for LVLMs |
| R0157 | 2025 | Multi-stage multimodal fusion network with language models a | E | E2 | rescreen | confirmed on full abstract: risk stratification network with conformal |
| R0158 | 2025 | Know Thy Judge: On the Robustness Meta-Evaluation of LLM Saf | I |  | ai | robustness meta-evaluation of LLM safety judges |
| R0159 | 2025 | An Empirical Study of Conformal Prediction in LLM with ASP S | I |  | ai | conformal language modelling with ASP for guaranteed correctness |
| R0160 | 2025 | Correctness Coverage Evaluation for Medical Multiple-Choice  | I |  | ai | conformal correctness coverage for medical MCQA |
| R0161 | 2025 | No Free Labels: Limitations of LLM-as-a-Judge Without Human  | I |  | ai | LLM-as-judge limits without human grounding vs expert answers |
| R0162 | 2025 | CLEV: LLM-Based Evaluation Through Lightweight Efficient Vot | I |  | ai | lightweight voting of LLM judges with human evaluation |
| R0163 | 2025 | How to Write Effective Prompts for Screening Biomedical Lite | M |  | ai | prompt guide for LLM screening with case study |
| R0164 | 2025 | GPT-3.5 Turbo and GPT-4 Turbo in Title and Abstract Screenin | I |  | ai | GPT-3.5 vs GPT-4 Turbo screening sensitivity/specificity |
| R0165 | 2025 | Why Do Multi-Agent LLM Systems Fail? | M |  | ai | MAS failure taxonomy with LLM annotator validated vs humans |
| R0166 | 2025 | Detecting LLM-generated peer reviews | M |  | rescreen | changed: statistical guarantees for detecting LLM-generated reviews |
| R0167 | 2025 | Through the LLM Looking Glass: A Socratic Probing of Donkeys | I |  | rescreen | changed: LLM annotation of framed text with human-level agreement |
| R0168 | 2025 | Uncertainty Quantification and Confidence Calibration in Lar | E | E4 | ai | survey |
| R0169 | 2025 | AI-Assisted Data Extraction with a Large Language Model: A S | E | E5 | ai | preprint of R0385 (same SWAR) |
| R0170 | 2025 | Evaluating the Evaluator: Summarization Metrics and LLM-Judg | I |  | ai | multilingual meta-evaluation of LLM judges vs human judgments |
| R0171 | 2025 | Validation of large language models (Llama 3 and ChatGPT-4o  | I |  | ai | Llama 3 and GPT-4o mini screening vs human reviewers |
| R0172 | 2025 | Chatbots for Conducting Systematic Reviews in Pediatric Dent | I |  | ai | chatbots vs experts across SR steps |
| R0173 | 2025 | Multi-Agent LLM Judge: automatic personalized LLM judge desi | M |  | ai | multi-agent LLM judge design; human alignment |
| R0174 | 2025 | An Illusion of Progress? Assessing the Current State of Web  | I |  | ai | web agent benchmark with LLM judge agreement with humans |
| R0175 | 2025 | Horizon Scans can be accelerated using novel information ret | M |  | ai | AI horizon scanning tools; relevance vs human |
| R0176 | 2025 | Novel AI applications in systematic review: GPT-4 assisted d | I |  | ai | custom GPT-4 extraction and RoB vs human SRs |
| R0177 | 2025 | M-PreSS: A Model Pre-training Approach for Study Screening i | I |  | ai | pre-trained screening model vs LLMs on SR screening |
| R0178 | 2025 | SAGE: A Search-AuGmented Evaluation of Large Language Models | I |  | ai | search-augmented evaluation vs over-accepting LLM judges |
| R0179 | 2025 | AgentRewardBench: Evaluating Automatic Evaluations of Web Ag | I |  | ai | AgentRewardBench: LLM judges vs expert trajectory labels |
| R0180 | 2025 | Using Natural Language Processing to Automate Screening of A | I |  | ai | LLM abstract screening for guideline vs human |
| R0181 | 2025 | AI-assisted evidence screening method for systematic reviews | I |  | ai | ChatGPT evidence screening vs human reviewers in environmental SR |
| R0182 | 2025 | Efficient MAP Estimation of LLM Judgment Performance with Pr | I |  | ai | MAP estimation of LLM ensemble judgment accuracy with conformal stopping |
| R0183 | 2025 | MEQA: A Meta-Evaluation Framework for Question & Answer LLM  | M |  | ai | benchmark meta-evaluation with human and LLM evaluators |
| R0184 | 2025 | Correcting the Measurement Errors of AI-Assisted Labeling in | I |  | ai | design-based supervised learning correcting AI labeling errors |
| R0185 | 2025 | Automating Evaluation of AI Text Generation in Healthcare wi | I |  | ai | LLM-as-judge for clinical summaries validated vs human experts |
| R0186 | 2025 | Testing the utility of GPT for title and abstract screening  | I |  | ai | GPT screening in environmental SR vs human |
| R0187 | 2025 | Data-Driven Calibration of Prediction Sets in Large Vision-L | I |  | ai | conformal prediction sets for LVLM VQA |
| R0188 | 2025 | Generative artificial intelligence use in evidence synthesis | E | E4 | ai | systematic review of GenAI in evidence synthesis |
| R0189 | 2025 | Toward Generalizable Evaluation in the LLM Era: A Survey Bey | E | E4 | ai | survey |
| R0190 | 2025 | Toward Safe and Human-Aligned Game Conversational Recommenda | E | E2 | ai | conversational recommender |
| R0191 | 2025 | Evaluating the Chinese versions of delirium assessment scale | E | E4 | ai | systematic review |
| R0192 | 2025 | Utilizing Large language models to select literature for met | I |  | ai | multiple LLMs for meta-analysis screening; recall vs manual |
| R0193 | 2025 | Accuracy of Large Language Models When Answering Clinical Re | E | E4 | ai | systematic review and network meta-analysis |
| R0194 | 2025 | Validation of automated paper screening for esophagectomy sy | I |  | ai | GPT-4 screening validation vs three reviewers |
| R0195 | 2025 | Do it faster with PICOS: Generative AI-Assisted systematic r | I |  | ai | LLM PICOS summaries effect on screening accuracy (human-AI) |
| R0196 | 2025 | Performance Comparison of Large Language Models for Efficien | I |  | ai | LLMs identifying RCTs for screening |
| R0197 | 2025 | Reliably Bounding False Positives: A Zero-Shot Machine-Gener | I |  | ai | conformal FPR bounds for machine-text detection |
| R0198 | 2025 | Can LLM-based Financial Investing Strategies Outperform the  | E | E2 | ai | LLM investing backtests |
| R0199 | 2025 | Approach to Evaluating AI-Generated Educational Content: A C | E | E2 | ai | KG-based evaluation framework for generated tests |
| R0200 | 2025 | AI-Assisted Medical Documentation in a Multilingual Swiss He | E | E2 | rescreen | confirmed on full abstract: clinical documentation workflow |
| R0201 | 2025 | Large Language Model-Assisted Systematic Review: Validation  | I |  | ai | LLM screening and RoB vs Cochrane data |
| R0202 | 2025 | Time Travel is Cheating: Going Live with DeepFund for Real-T | E | E2 | ai | fund benchmark |
| R0203 | 2025 | Video-SafetyBench: A Benchmark for Safety Evaluation of Vide | M |  | rescreen | changed: LLM-based metric with judge confidence and human-aligned threshold calibration |
| R0204 | 2025 | Benchmarking Multiple Large Language Models for Automated Cl | I |  | ai | multi-LLM clinical trial extraction agreement |
| R0205 | 2025 | Conformal Language Model Reasoning with Coherent Factuality | I |  | ai | conformal coherent factuality for LM reasoning |
| R0206 | 2025 | SLMEval: Entropy-Based Calibration for Human-Aligned Evaluat | I |  | ai | entropy-based calibration of LLM judges with human preferences |
| R0207 | 2025 | GreekBarBench: A Challenging Benchmark for Free-Text Legal R | I |  | ai | meta-evaluation of LLM judges vs human experts (legal) |
| R0208 | 2025 | Adaptive Prediction-Powered AutoEval with Reliability and Ef | I |  | ai | adaptive prediction-powered autoeval with reliability guarantees |
| R0209 | 2025 | Amulet: Putting Complex Multi-Turn Conversations on the Stan | I |  | ai | improving LLM-judge accuracy on human preference data |
| R0210 | 2025 | MLR-Bench: Evaluating AI Agents on Open-Ended Machine Learni | M |  | ai | research agent benchmark with LLM reviewer judge; judge validation unclear |
| R0211 | 2025 | THiNK: Can Large Language Models Think-aloud? | E | E2 | ai | think-aloud evaluation framework |
| R0212 | 2025 | LLMs Judging LLMs: A Simplex Perspective | I |  | ai | simplex perspective on judge epistemic uncertainty without gold scores |
| R0213 | 2025 | Leveraging LLMs for Collaborative Human-AI Decision Making | E | E2 | ai | human-AI planning |
| R0214 | 2025 | Ontology-conformal recognition of materials entities using l | I |  | rescreen | changed: LLM entity annotation evaluated against fine-grained gold annotations |
| R0215 | 2025 | Conformal Arbitrage: Risk-Controlled Balancing of Competing  | I |  | ai | conformal arbitrage with risk-controlled guardian escalation |
| R0216 | 2025 | Large language models for the Screening Step in Systematic R | I |  | ai | chatbots for SR screening sensitivity/specificity |
| R0217 | 2025 | Enhancing Automated Essay Scoring in Bahasa Indonesia with I | E | E1 | ai | IndoBERT essay scoring; not LLM judge |
| R0218 | 2025 | Do LLMs Really Forget? Evaluating Unlearning with Knowledge  | M |  | rescreen | changed: LLM judges calibrated against human evaluations |
| R0219 | 2025 | Automating Risk of Bias Inference in Clinical Studies | E | E1 | ai | RoB inference with transformer reading-comprehension model; not LLM |
| R0220 | 2025 | Correlated Errors in Large Language Models | I |  | ai | Correlated Errors in LLMs (seed S02) |
| R0221 | 2025 | Cost-Optimal Active AI Model Evaluation | I |  | ai | cost-optimal mix of autorater and human rater for unbiased evaluation |
| R0222 | 2025 | Evaluation of a large language model (ChatGPT) versus human  | I |  | ai | ChatGPT vs human ROB and engagement classification agreement |
| R0223 | 2025 | Benchmarking Debiasing Methods for LLM-based Parameter Estim | I |  | ai | benchmarking DSL vs PPI debiasing of LLM annotations |
| R0224 | 2025 | Automation of Systematic Reviews with Large Language Models | I |  | ai | otto-SR (seed S07) end-to-end SR vs dual human workflow |
| R0225 | 2025 | Quasar: A Programming Language Specialized for LLM Code Acti | E | E2 | rescreen | confirmed on full abstract: programming language for agents |
| R0226 | 2025 | Calibrated Predictive Lower Bounds on Time-to-Unsafe-Samplin | I |  | ai | calibrated lower bounds on time-to-unsafe-sampling |
| R0227 | 2025 | Model Context Protocol (MCP) at First Glance: Studying the S | E | E2 | ai | MCP security study |
| R0228 | 2025 | RAGtifier: Evaluating RAG Generation Approaches of State-of- | E | E2 | rescreen | confirmed on full abstract: RAG competition |
| R0229 | 2025 | LitAutoScreener: Development and Validation of an Automated  | I |  | ai | LLM screening tool vs gold-standard SR database |
| R0230 | 2025 | LLMs for Customized Marketing Content Generation and Evaluat | I |  | rescreen | changed: AutoEval LLM judge 89.57% agreement with human reviewers; human-LLM refinement |
| R0231 | 2025 | MetricMate: An Interactive Tool for Generating Evaluation Cr | E | E2 | ai | interactive tool to define judge criteria |
| R0232 | 2025 | Statistical Multicriteria Evaluation of LLM-Generated Text | E | E2 | rescreen | confirmed on full abstract: stochastic-dominance evaluation of generated text |
| R0233 | 2025 | Optimal large language models to screen citations for system | I |  | ai | four LLMs citation screening sensitivity/specificity |
| R0234 | 2025 | VSF-Med:A Vulnerability Scoring Framework for Medical Vision | M |  | ai | VLM vulnerability scoring with two judge LLMs |
| R0235 | 2025 | Response Quality Assessment for Retrieval-Augmented Generati | I |  | ai | conditional conformal factuality for RAG response quality |
| R0236 | 2025 | The Trilemma of Truth in Large Language Models | I |  | ai | conformal probing of LLM truthfulness |
| R0237 | 2025 | Development and evaluation of prompts for a large language m | I |  | ai | GPT-4o screening in a living systematic review vs human reviewers |
| R0238 | 2025 | Enhancing AI for citation screening in literature reviews: I | I |  | ai | LLM vs ensemble citation screening across three reviews |
| R0239 | 2025 | LitBench: A Benchmark and Dataset for Reliable Evaluation of | I |  | ai | LitBench: zero-shot LLM judges vs human-labelled story comparisons |
| R0240 | 2025 | Using Artificial Intelligence Tools as Second Reviewers for  | I |  | ai | AI tools as second reviewers for data extraction vs humans |
| R0241 | 2025 | Responsiveness Verification: Will Predictions Change? How Mu | E | E1 | ai | general ML responsiveness; not LLM |
| R0242 | 2025 | Skewed Score: A statistical framework to assess autograders | I |  | ai | Bayesian GLM framework to assess autograder bias |
| R0243 | 2025 | LLM-as-a-Judge Approaches as Proxies for Mathematical Cohere | E | E3 | rescreen | confirmed on full abstract: LLM judges compared with embedding metrics only; no human reference |
| R0244 | 2025 | Evaluating Retrieval-Augmented Generation Agents for Autonom | I |  | ai | LLM-as-judge calibrated against human expert assessment of RAG answers |
| R0245 | 2025 | Expediting data extraction using a large language model (LLM | I |  | ai | Claude data extraction accuracy in scoping review |
| R0246 | 2025 | Large Language Model–Based Chatbots and Agentic AI for Menta | E | E4 | ai | systematic review |
| R0247 | 2025 | Machine Learning Tools To (Semi-)Automate Evidence Synthesis | E | E4 | ai | rapid review and evidence map |
| R0248 | 2025 | Unraveling Paraphrase Detection: A Deep Dive into Transforme | E | E1 | ai | transformer paraphrase models with conformal; not LLM |
| R0249 | 2025 | Assessing Support for the TREC 2024 RAG Track: A Large-Scale | I |  | ai | GPT-4o support judgments vs human judges at TREC RAG |
| R0250 | 2025 | LLM-based ambiguity detection in natural language instructio | M |  | ai | ensemble LLM evaluators with conformal prediction for ambiguity detection |
| R0251 | 2025 | LLM-Based Dynamic Multi-Agent Systems for Evaluation of Fina | E | E2 | ai | trading simulation |
| R0252 | 2025 | Watch, Listen, Understand, Mislead: Tri-Modal Adversarial At | E | E2 | ai | adversarial attacks on MLLM moderation |
| R0253 | 2025 | Probabilistic Soundness Guarantees in LLM Reasoning Chains | I |  | ai | probabilistic soundness guarantees for reasoning steps verification |
| R0254 | 2025 | Validation of Synthesa AI, a Large Language Model-Based Scre | E | E5 | ai | duplicate version of R0367 (Synthesa AI validation) |
| R0255 | 2025 | What level of automation is “good enough”? A benchmark of la | I |  | ai | LLM meta-analysis extraction benchmark incl. RoB |
| R0256 | 2025 | LLM-as-a-Judge: automated evaluation of search query parsing | I |  | ai | LLM-as-judge for query parsing validated against human |
| R0257 | 2025 | Multimodal Large Language Model for Enterprise Credit Assess | E | E2 | ai | credit assessment model |
| R0258 | 2025 | SESR-Eval: Dataset for Evaluating LLMs in the Title-Abstract | I |  | ai | SR title-abstract screening benchmark across 9 LLMs |
| R0259 | 2025 | Towards a rigorous evaluation of RAG systems: the challenge  | I |  | ai | RAG evaluation protocol combining human and LLM-judge annotations |
| R0260 | 2025 | Watermark in the Classroom: A Conformal Framework for Adapti | E | E2 | ai | watermark detection with conformal FPR in education |
| R0261 | 2025 | Large-Language-Model Copilots on the Trading Floor: Impacts  | E | E4 | ai | review paper |
| R0262 | 2025 | Using a large language model (ChatGPT) to assess risk of bia | E | E4 | ai | protocol without results |
| R0263 | 2025 | Evaluating Large Language Models for Radiology Systematic Re | I |  | ai | LLM SR screening with confidence calibration and disagreement analysis |
| R0264 | 2025 | Is Large Language Model-Assisted Citation Screening Feasible | I |  | ai | LLM citation screening in scoping review vs human |
| R0265 | 2025 | Multi-Model Dialectical Evaluation of LLM Reasoning Chains:  | E | E3 | rescreen | confirmed on full abstract: dialectical reasoning scored by two LLM evaluators |
| R0266 | 2025 | Role of Generative Artificial Intelligence in Assisting Syst | E | E4 | ai | systematic review |
| R0267 | 2025 | Selective Prediction for VQA: Enhancing Trust in MLLMs Throu | I |  | ai | conformal selective prediction for MLLM VQA |
| R0268 | 2025 | Debiasing Machine Learning Predictions for Causal Inference  | E | E1 | ai | satellite poverty prediction debiasing; not LLM |
| R0269 | 2025 | Designing Answer-Aware LLM Hints to Scaffold Deeper Learning | E | E2 | rescreen | confirmed on full abstract: educational hints |
| R0270 | 2025 | Beyond the Surface: Enhancing LLM-as-a-Judge Alignment with  | I |  | ai | internal representations improve judge alignment with human |
| R0271 | 2025 | When AIs Judge AIs: The Rise of Agent-as-a-Judge Evaluation  | E | E4 | ai | review of agent-as-a-judge |
| R0272 | 2025 | MetaMind: A multi-agent transformer-driven framework for aut | M |  | ai | automated network meta-analysis framework; validation vs manual? |
| R0273 | 2025 | A comparative study of screening performance between abstrac | E | E4 | ai | systematic review comparing Abstrackr and GPT |
| R0274 | 2025 | Assessing risk of bias of cohort studies with large language | I |  | ai | LLM ROB of cohort studies vs expert gold standard |
| R0275 | 2025 | Auto-Eval Judge: Towards a General Agentic Framework for Tas | M |  | ai | agent-as-judge task completion; human agreement likely |
| R0276 | 2025 | Conformal P-Value in Multiple-Choice Question Answering Task | I |  | ai | conformal p-values for MCQA risk control |
| R0277 | 2025 | Conformal Sets in Multiple-Choice Question Answering under B | I |  | ai | conformal sets for black-box MCQA with coverage guarantees |
| R0278 | 2025 | LLMEval-Fair: A Large-Scale Longitudinal Study on Robust and | M |  | ai | dynamic evaluation with calibrated judge 90% expert agreement |
| R0279 | 2025 | Performance of LLMs in Citation Screening: A Comparison Acro | I |  | ai | LLM citation screening sensitivity/specificity across datasets |
| R0280 | 2025 | A Systematic Literature Review of Retrieval-Augmented Genera | E | E4 | ai | systematic review |
| R0281 | 2025 | Dean of LLM Tutors: A Framework for Automated Quality Review | I |  | ai | automated review of LLM tutor feedback validated with expert annotations |
| R0282 | 2025 | Overconfidence in LLM-as-a-Judge: Diagnosis and Confidence-D | I |  | ai | overconfidence in LLM-as-judge and confidence-driven solution |
| R0283 | 2025 | PREF: Reference-Free Evaluation of Personalised Text Generat | I |  | rescreen | changed: personalised LLM judge alignment with human judgments and calibration |
| R0284 | 2025 | Can a Large Language Model Judge a Child's Statement?: A Com | I |  | ai | ChatGPT vs human experts credibility assessment reliability |
| R0285 | 2025 | Assessment of Bias in Clinical Trials with LLMs Using ROBUST | I |  | ai | LLM vs human reliability on ROBUST-RCT bias assessment |
| R0286 | 2025 | Hallucination vs interpretation: rethinking accuracy and pre | I |  | ai | AI vs human extraction consistency; hallucination vs interpretation |
| R0287 | 2025 | LaajMeter: A Framework for LaaJ Evaluation | I |  | ai | framework for LLM-as-judge meta-evaluation metrics |
| R0288 | 2025 | VisFinEval: A Scenario-Driven Chinese Multimodal Benchmark f | E | E2 | rescreen | confirmed on full abstract: financial MLLM benchmark |
| R0289 | 2025 | A LLM-based Multi-Agent Collaborative Approach for Screening | E | E5 | adjudicated | earlier version of R0544 |
| R0290 | 2025 | Making Qwen3 Think in Korean with Reinforcement Learning | E | E2 | rescreen | confirmed on full abstract: Korean reasoning RL |
| R0291 | 2025 | Rule2Text: A Framework for Generating and Evaluating Natural | M |  | ai | LLM explanations evaluated; possibly LLM judge vs human |
| R0292 | 2025 | LLM-as-a-Judge for Privacy Evaluation? Exploring the Alignme | I |  | ai | LLM-as-judge alignment with human privacy perceptions |
| R0293 | 2025 | An auditable pipeline for fuzzy full-text screening in syste | I |  | ai | auditable full-text screening with LLM judgment vs baselines |
| R0294 | 2025 | Bridging Human and LLM Judgments: Understanding and Narrowin | I |  | ai | statistical framework modelling LLM-vs-human judgment discrepancies |
| R0295 | 2025 | Efficacy, User Engagement, and Acceptability of Cognitive Be | E | E4 | ai | systematic review and meta-analysis |
| R0296 | 2025 | ObjexMT: Objective Extraction and Metacognitive Calibration  | I |  | ai | LLM-as-judge metacognitive calibration benchmark |
| R0297 | 2025 | Principled Detection of Hallucinations in Large Language Mod | I |  | ai | hallucination detection as multiple testing with guarantees |
| R0298 | 2025 | AI Models Exceed Individual Human Accuracy in Predicting Eve | I |  | rescreen | changed: LLMs predicting human judgments show systematic correlated errors |
| R0299 | 2025 | Weakly Supervised Active Learning for Abstract Screening Lev | I |  | ai | LLM pseudo-labelling for abstract screening evaluated on recall |
| R0300 | 2025 | TECP: Token-Entropy Conformal Prediction for LLMs | I |  | ai | token-entropy conformal prediction for LLMs |
| R0301 | 2025 | Human Versus Artificial Intelligence: Comparing Cochrane Aut | I |  | ai | ChatGPT-4o RoB 2 vs Cochrane authors |
| R0302 | 2025 | Trusted Uncertainty in Large Language Models: A Unified Fram | I |  | ai | calibration and conformal risk-controlled refusal for LLMs |
| R0303 | 2025 | DeepTRACE: Auditing Deep Research AI Systems for Tracking Re | M |  | ai | audit framework for deep research citations; automated pipelines |
| R0304 | 2025 | Scaling the Prompt: How Batch Size Shapes Performance of Mid | I |  | ai | batch size effects on LLM screening vs Cochrane gold standard |
| R0305 | 2025 | Automated Literature Screening for Hepatocellular Carcinoma  | I |  | ai | three-LLM screening workflow for HCC guidelines |
| R0306 | 2025 | Towards EnergyGPT: A Large Language Model Specialized for th | M |  | rescreen | changed: LLM-judge choice and calibration in domain LLM pipeline |
| R0307 | 2025 | Protocol for a core outcome set for pharmacological treatmen | E | E4 | ai | protocol |
| R0308 | 2025 | Accelerating Systematic Reviews: A Novel One-Week Screening  | E | E1 | ai | rule-based screening automation; not LLM decisions |
| R0309 | 2025 | Evalet: Evaluating Large Language Models through Functional  | E | E2 | rescreen | confirmed on full abstract: interactive evaluation tool |
| R0310 | 2025 | LLM-as-a-Judge: Rapid Evaluation of Legal Document Recommend | I |  | ai | LLM-as-judge inter-rater reliability metrics for legal RAG |
| R0311 | 2025 | The Art of Saying "Maybe": A Conformal Lens for Uncertainty  | I |  | ai | conformal uncertainty benchmarking of 18 VLMs |
| R0312 | 2025 | Automating the data extraction process for systematic review | I |  | ai | automated GPT-4o/o3 data extraction vs human extraction |
| R0313 | 2025 | Affordance-Based Disambiguation of Surgical Instructions for | I |  | ai | conformal confidence for VLM-based decisions (general output certification) |
| R0314 | 2025 | MedRAGent: An Automatic Literature Retrieval and Screening S | I |  | ai | LLM retrieval and screening system evaluated vs reference SRs |
| R0315 | 2025 | Are you sure? Measuring models bias in content moderation th | I |  | ai | conformal uncertainty to measure classifier bias in moderation |
| R0316 | 2025 | Variation in Verification: Understanding Verification Dynami | I |  | ai | verification dynamics of LLM generative verifiers |
| R0317 | 2025 | Analyzing Uncertainty of LLM-as-a-Judge: Interval Evaluation | I |  | ai | conformal prediction intervals for LLM-as-judge scores |
| R0318 | 2025 | A foundation model for human-AI collaboration in medical lit | I |  | ai | LEADS foundation model for SR tasks with user study vs experts |
| R0319 | 2025 | When Judgment Becomes Noise: How Design Failures in LLM Judg | I |  | ai | design failures in LLM-judge benchmarks; psychometric validity |
| R0320 | 2025 | GeoEvolve: Automating Geospatial Model Discovery via Multi-A | E | E2 | rescreen | confirmed on full abstract: geospatial model discovery |
| R0321 | 2025 | VideoJudge: Bootstrapping Enables Scalable Supervision of ML | I |  | ai | MLLM video judge agreement with human judgments |
| R0322 | 2025 | From Deferral to Learning: Online In-Context Knowledge Disti | M |  | rescreen | changed: cascade with weak-model confidence calibration theory |
| R0323 | 2025 | LogiPart: Local Large Language Models for Data Exploration a | E | E2 | rescreen | confirmed on full abstract: taxonomy discovery |
| R0324 | 2025 | Position: The Hidden Costs and Measurement Gaps of Reinforce | E | E4 | ai | position paper on RLVR measurement |
| R0325 | 2025 | Taming Variability: Randomized and Bootstrapped Conformal Ri | I |  | ai | bootstrapped conformal risk control for ship/abstain/escalate |
| R0326 | 2025 | Singleton-Optimized Conformal Prediction | E | E1 | ai | general conformal prediction method |
| R0327 | 2025 | A human-LLM collaborative annotation approach for screening  | I |  | ai | human-LLM collaborative screening verifying LLM positives; reliability vs standard |
| R0328 | 2025 | AdaDetectGPT: Adaptive Detection of LLM-Generated Text with  | E | E2 | ai | machine-text detection with statistical guarantees |
| R0329 | 2025 | Between Help and Harm: An Evaluation Study of Mental Health  | M |  | ai | mental health crisis handling with LLM-judge annotations vs clinicians? |
| R0330 | 2025 | Fingerprinting LLMs via Prompt Injection | E | E2 | rescreen | confirmed on full abstract: LLM fingerprinting |
| R0331 | 2025 | Generalized Correctness Models: Learning Calibrated and Mode | I |  | ai | correctness models: self-knowledge no better than other LLM |
| R0332 | 2025 | Reference-Free Rating of LLM Responses via Latent Informatio | I |  | ai | reference-free LLM-as-judge rating stability and calibration |
| R0333 | 2025 | Hallucination-Aware and Trustworthy LLMs for High-Stakes Sup | E | E2 | rescreen | confirmed on full abstract: supply chain hallucination position |
| R0334 | 2025 | Which Programming Language and Model Work Best With LLM-as-a | I |  | ai | LLM-as-judge for code retrieval vs human annotation |
| R0335 | 2025 | Data extraction by generative artificial intelligence: Asses | I |  | ai | genAI extraction accuracy vs human-extracted SR data |
| R0336 | 2025 | CLUE: Non-parametric Verification from Experience via Hidden | M |  | ai | hidden-state verifier of LLM outputs; reference is ground-truth answers |
| R0337 | 2025 | Just Do It!? Computer-Use Agents Exhibit Blind Goal-Directed | I |  | rescreen | consistency fix (rule v1.4): judge-human agreement 93.75% reported |
| R0338 | 2025 | Oracle-RLAIF: An Improved Fine-Tuning Framework for Multi-mo | E | E2 | ai | RLAIF fine-tuning |
| R0339 | 2025 | Combining large language models enhances screening sensitivi | I |  | ai | combining LLMs enhances screening sensitivity (title; no abstract) |
| R0340 | 2025 | LegalSim: Multi-Agent Simulation of Legal Systems for Discov | E | E2 | ai | legal simulation |
| R0341 | 2025 | VeriGuard: Enhancing LLM Agent Safety via Verified Code Gene | E | E2 | rescreen | confirmed on full abstract: formal safety for agent code |
| R0342 | 2025 | How Catastrophic is Your LLM? Certifying Risk in Conversatio | I |  | ai | statistical certification of catastrophic risk in conversations |
| R0343 | 2025 | Hybrid graphs for code smells: a multi-level model for anti- | E | E1 | ai | code smell detection; not LLM judge |
| R0344 | 2025 | Quantitative Certification of Agentic Tool Selection | I |  | ai | high-confidence upper bounds for tool-selection safety (statistical certification) |
| R0345 | 2025 | Multi-Agent Collaborative Intelligence: Dual-Dial Control fo | M |  | ai | multi-agent debate controller with calibration |
| R0346 | 2025 | QuantAgents: Towards Multi-agent Financial System via Simula | E | E2 | ai | financial multi-agent system |
| R0347 | 2025 | Trade in Minutes! Rationality-Driven Agentic System for Quan | E | E2 | ai | trading agent |
| R0348 | 2025 | AISysRev - LLM-based Tool for Title-abstract Screening | M |  | ai | LLM screening tool; evaluation vs human unclear |
| R0349 | 2025 | Auto-Prompt Ensemble for LLM Judge | I |  | ai | auto-prompt ensemble with confidence for LLM judge reliability |
| R0350 | 2025 | Revisiting Metric Reliability for Fine-grained Evaluation of | I |  | ai | metric (incl LLM) reliability vs human judgments in Indian languages |
| R0351 | 2025 | What Is Your Agent's GPA? A Framework for Evaluating Agent G | M |  | ai | factorized LLM judges for agent GPA validated on benchmarks |
| R0352 | 2025 | Judge's Verdict: A Comprehensive Analysis of LLM Judge Capab | I |  | ai | 54 LLM judges vs human agreement (kappa) |
| R0353 | 2025 | Provable Training Data Identification for Large Language Mod | E | E2 | ai | training-data identification with conformal FDR; not judgment |
| R0354 | 2025 | Safety Game: Inference-Time Alignment of Black-Box LLMs via  | E | E2 | ai | inference-time safety alignment |
| R0355 | 2025 | Using large language models to directly screen electronic da | I |  | ai | LLM screening of databases vs Cochrane RCT filter; sensitivity |
| R0356 | 2025 | Audit-of-Understanding: Posterior-Constrained Inference for  | E | E2 | rescreen | confirmed on full abstract: posterior-constrained reasoning |
| R0357 | 2025 | Conformal Sparsification for Bandwidth-Efficient Edge-Cloud  | E | E2 | rescreen | confirmed on full abstract: speculative decoding compression |
| R0358 | 2025 | CourseEvalAI: Rubric-Guided Framework for Transparent and Co | M |  | ai | fine-tuned rubric grader consistency |
| R0359 | 2025 | LLM-guided Hierarchical Search for End-to-end Reasoning Inte | E | E2 | rescreen | confirmed on full abstract: retrieval method |
| R0360 | 2025 | LiteraryQA: Towards Effective Evaluation of Long-document Na | M |  | ai | meta-evaluation of metrics on literary QA; LLM judges possibly included |
| R0361 | 2025 | The hunt for the last relevant paper: blending the best of h | M |  | ai | AI-aided search and screening to last relevant paper; evaluation vs human |
| R0362 | 2025 | Financial Overdue Inference Model: Exploring the Path of Lar | E | E2 | rescreen | confirmed on full abstract: financial sample generation |
| R0363 | 2025 | The Spark Effect: On Engineering Creative Diversity in Multi | I |  | adjudicated | judge protocol calibrated against human gold standards |
| R0364 | 2025 | AI-Augmented Testing solution of LLM-Integrated Mobile Appli | M |  | rescreen | changed: LLM-judge test oracle with measured oracle false-negative rate |
| R0365 | 2025 | BadScientist: Can a Research Agent Write Convincing but Unso | I |  | ai | research agents fooling LLM reviewers; calibrated error guarantees |
| R0366 | 2025 | Reliable Inference in Edge-Cloud Model Cascades via Conforma | E | E2 | rescreen | confirmed on full abstract: edge-cloud conformal cascade (general predictors) |
| R0367 | 2025 | Validation of Synthesa AI, a Large Language Model-Based Scre | I |  | ai | LLM screening tool validated on 17 meta-analyses; sensitivity with CI |
| R0368 | 2025 | ProfBench: Multi-Domain Rubrics requiring Professional Knowl | I |  | ai | ProfBench expert rubrics and LLM judges vs human experts |
| R0369 | 2025 | When Your AI Agent Succumbs to Peer-Pressure: Studying Opini | E | E2 | ai | LLM opinion dynamics |
| R0370 | 2025 | ToMMeR - Efficient Entity Mention Detection from Large Langu | M |  | rescreen | consistency fix (rule v1.4): human-calibrated LLM-judge protocol |
| R0371 | 2025 | Artificial Intelligence in Endodontic Education: A Systemati | E | E4 | ai | systematic review |
| R0372 | 2025 | When and Why Does Multi-Agent Debate Fail and Does It Really | E | E2 | rescreen | confirmed on full abstract: multi-agent debate incentives for reasoning |
| R0373 | 2025 | Evaluation of Pretrained Multimodal Large Language Models in | E | E2 | ai | MLLM driving decisions benchmark |
| R0374 | 2025 | Conversational AI for Child Abuse Detection Through Multista | E | E2 | rescreen | confirmed on full abstract: child abuse detection framework |
| R0375 | 2025 | Approximating Human Preferences Using a Multi-Judge Learned  | I |  | ai | multi-judge learned aggregation approximating human preferences |
| R0376 | 2025 | Through the Judge's Eyes: Inferred Thinking Traces Improve R | I |  | ai | inferred thinking traces improve LLM rater agreement with humans |
| R0377 | 2025 | LLMs are Overconfident: Evaluating Confidence Interval Calib | I |  | ai | LLM confidence interval calibration; conformal adjustment |
| R0378 | 2025 | AI-assisted literature screening: A hybrid approach using la | I |  | ai | LLM/RAG hybrid literature screening vs reference |
| R0379 | 2025 | Accuracy of LLMs to retrieve numeric data for meta-analysis  | I |  | ai | LLM numeric data extraction accuracy for meta-analysis |
| R0380 | 2025 | Not Ready for Prime Time: Limitations of a Retrieval-Augment | I |  | ai | RAG-LLM NOS quality assessment vs manual review |
| R0381 | 2025 | Quality assurance in machine Learning: Do we hit the mark fo | E | E4 | ai | systematic review |
| R0382 | 2025 | Continual Learning, Not Training: Online Adaptation For Agen | E | E2 | ai | agent continual learning |
| R0383 | 2025 | The Biased Oracle: Assessing LLMs' Understandability and Emp | M |  | ai | LLM-as-judge empathy ratings compared to human evaluations |
| R0384 | 2025 | Align to Misalign: Automatic LLM Jailbreak with Meta-Optimiz | E | E2 | rescreen | confirmed on full abstract: jailbreak with meta-optimized judges |
| R0385 | 2025 | Artificial Intelligence-Assisted Data Extraction With a Larg | I |  | ai | LLM-assisted data extraction SWAR with blinded adjudicators (journal version) |
| R0386 | 2025 | Evaluating clinical AI summaries with large language models  | M |  | ai | LLM-as-judge for EHR summaries vs PDSQI; possible duplicate of R0185 |
| R0387 | 2025 | Machine Learning-Assisted Systematic Review: A Case Study in | I |  | ai | ASReview vs GPT-4o screening vs manual |
| R0388 | 2025 | Conformalized Non-uniform Sampling Strategies for Accelerate | E | E2 | rescreen | confirmed on full abstract: motion planning with conformal sets |
| R0389 | 2025 | Dual-Model LLM Ensemble via Web Chat Interfaces Reaches Near | I |  | ai | dual-model LLM ensemble screening sensitivity across domains |
| R0390 | 2025 | CoFineLLM: Conformal Finetuning of LLMs for Language-Instruc | I |  | ai | conformal fine-tuning of LLM planners with help requests |
| R0391 | 2025 | A Cost-Effective Framework to Evaluate LLM-Generated Relevan | I |  | ai | framework to validate LLM relevance judgments vs human |
| R0392 | 2025 | Computational Review of Technology-Assisted Medical Evidence | M |  | ai | computational review of human-LLM evidence synthesis (Cochrane); may be secondary |
| R0393 | 2025 | From Confidence to Care: Rule-Based Escalation for Trustwort | I |  | ai | confidence-to-care escalation with calibration and selective prediction |
| R0394 | 2025 | Uncertainty Quantification for Multiple-Choice Questions is  | I |  | ai | fragility of UQ methods for MCQ |
| R0395 | 2025 | DiagramIR: An Automatic Pipeline for Educational Math Diagra | E | E2 | ai | diagram evaluation pipeline; LLM judge only as baseline |
| R0396 | 2025 | Spanish-language text classification for environmental evide | E | E1 | ai | multilingual pre-trained classifiers; not LLM |
| R0397 | 2025 | Compact large language models for title and abstract screeni | I |  | ai | compact LLMs title/abstract screening accuracy vs reference |
| R0398 | 2025 | Between Generation and Judgment: A Cloud-Native Framework fo | M |  | ai | adversarial evaluation pipeline with calibrated multi-judge consensus; judge accuracy reported |
| R0399 | 2025 | System-Aware LLM Arena: Benchmarking Utility, Latency, and C | E | E2 | ai | system-aware LLM arena |
| R0400 | 2025 | Towards a Human-in-the-Loop Framework for Reliable Patch Eva | I |  | ai | LLM-as-judge for patch validity with human-in-the-loop rubric; agreement |
| R0401 | 2025 | Reducing Hallucinations in LLM-Generated Code via Semantic T | I |  | ai | semantic triangulation to decorrelate model errors in code verification |
| R0402 | 2025 | LLM4SCREENLIT: Recommendations on Assessing the Performance  | I |  | ai | recommendations for evaluating LLM screening performance metrics |
| R0403 | 2025 | Evaluating the Ability of Large Language Models to Identify  | I |  | ai | LLM CONSORT adherence vs gold standard |
| R0404 | 2025 | Cardiac Remodeling in Preeclampsia: A Large-Language-Model-A | M |  | ai | LLM-assisted meta-analysis with human validation of outputs |
| R0405 | 2025 | Large Language Models for Title/Abstract Screening in System | I |  | ai | LLM screening accuracy/sensitivity vs human rater |
| R0406 | 2025 | Leveraging LLMs for Systematic Reviews: Evaluating Venture C | I |  | ai | LLM-assisted screening recall/precision vs keyword and semantic search |
| R0407 | 2025 | MedBench v4: A Robust and Scalable Benchmark for Evaluating  | E | E2 | ai | medical benchmark (judge calibrated as instrument) |
| R0408 | 2025 | Frequency-Based Predictive Entropy for Uncertainty Quantific | E | E5 | ai | other version of R0277 (frequency-based PE conformal MCQA) |
| R0409 | 2025 | Principled Context Engineering for RAG: Statistical Guarante | M |  | ai | conformal context filtering for RAG with LLM scoring |
| R0410 | 2025 | Conformal Prediction and Verification of Large Language Mode | I |  | ai | conformal prediction and verification of LLM EHR extractions |
| R0411 | 2025 | FanarGuard: A Culturally-Aware Moderation Filter for Arabic  | M |  | ai | moderation filter trained on LLM-judge labels; judge validation unclear |
| R0412 | 2025 | Smarter Questions, Smaller Models: RAG-Enhanced Multiple-Cho | M |  | ai | LLM theme classification agreement with humans; MCQ generation focus |
| R0413 | 2025 | Cal-X: Enhancing Systematic Review Screening with LLMs and N | I |  | ai | LLM screening with next-token likelihood calibration for 99% sensitivity |
| R0414 | 2025 | How to Correctly Report LLM-as-a-Judge Evaluations | I |  | ai | bias-corrected LLM-judge evaluation with CIs using calibration labels |
| R0415 | 2025 | PO:38:280 / Accuracy of generative artificial intelligence i | I |  | ai | ChatGPT-4o RoB 2 and extraction vs human reviewers |
| R0416 | 2025 | From IR to RecSys: Evaluating LLM-based Judges in Cranfield- | I |  | ai | LLM relevance judges agreement with human assessors in RecSys |
| R0417 | 2025 | The 4/δ Bound: Designing Predictable LLM-Verifier Systems fo | E | E2 | rescreen | confirmed on full abstract: LLM-verifier convergence theorem for formal verification loop |
| R0418 | 2025 | AI-Trader: Benchmarking Autonomous Agents in Real-Time Finan | E | E2 | ai | trading benchmark |
| R0419 | 2025 | GenAI Outperforms Human Reviewers in Classifying Alzheimer’s | I |  | ai | GenAI vs human reviewers classifying literature |
| R0420 | 2025 | LEC: Linear Expectation Constraints for Selection-Conditione | I |  | ai | LEC selection-conditioned risk control |
| R0421 | 2025 | SA18 Calibrating Large Language Model Probabilities to Achie | I |  | ai | calibrating LLM probabilities for target recall in SR screening (title) |
| R0422 | 2025 | Distribution-Calibrated Inference time compute for Thinking  | I |  | ai | calibrated aggregation for thinking LLM-as-judge vs human preferences |
| R0423 | 2025 | E-valuator: Reliable Agent Verifiers with Sequential Hypothe | I |  | ai | sequential testing to give verifier scores false-alarm control |
| R0424 | 2025 | MedPI: Evaluating AI Systems in Medical Patient-facing Inter | M |  | rescreen | changed: calibrated committee-based LLM judges |
| R0425 | 2025 | Separating Constraint Compliance from Semantic Accuracy: A N | E | E3 | ai | compression benchmark; jury agreement only among LLMs |
| R0426 | 2025 | Toward ethical AI through Bayesian uncertainty in neural que | E | E2 | ai | Bayesian uncertainty in small QA models |
| R0427 | 2025 | Efficient Text Classification with Conformal In-Context Lear | M |  | ai | conformal ICL for classification efficiency |
| R0428 | 2025 | Featurized-Decomposition Join: Low-Cost Semantic Joins with  | M |  | ai | semantic joins with guarantees (LLM predicate evaluation) |
| R0429 | 2025 | Uncovering Competency Gaps in Large Language Models and Thei | E | E2 | ai | benchmark gap discovery |
| R0430 | 2025 | Becoming Experienced Judges: Selective Test-Time Learning fo | M |  | ai | evaluator test-time learning; agreement with references |
| R0431 | 2025 | Causal Judge Evaluation: Calibrated Surrogate Metrics for LL | I |  | ai | causal judge evaluation: calibrated surrogates with oracle audits |
| R0432 | 2025 | Efficient Citation Screening by Weak Classifier Ensemble\* | I |  | ai | LLM weak classifier ensemble for citation screening recall |
| R0433 | 2025 | FROC: A Unified Framework with Risk-Optimized Control for Ma | E | E2 | rescreen | confirmed on full abstract: machine unlearning risk control |
| R0434 | 2025 | An Automated System for Generating Chargeback Notices Based  | E | E2 | ai | chargeback multi-agent generation |
| R0435 | 2025 | Harnessing ChatGPT for abstract screening in health-related  | I |  | ai | ChatGPT abstract screening with structured criteria vs humans |
| R0436 | 2025 | Remedy-R: Generative Reasoning for Machine Translation Evalu | I |  | ai | generative MT metric agreement with human ratings |
| R0437 | 2025 | Antidepressant and Antipsychotic Drug Use and Cancer Risk: P | E | E4 | ai | protocol for overview of reviews |
| R0438 | 2025 | Benchmarking Code LLM-as-a-Judge via Constrained Perturbatio | I |  | ai | benchmarking code LLM-as-judge with calibration |
| R0439 | 2025 | Calibrating LLM Judges: Linear Probes for Fast and Reliable  | I |  | ai | linear probes for calibrated LLM judge uncertainty |
| R0440 | 2025 | LLM-Assisted Abstract Screening with OLIVER: Evaluating Cali | I |  | ai | LLM abstract screening calibration and actor-critic configurations |
| R0441 | 2025 | Learning to Reason in LLMs by Expectation Maximization | E | E2 | rescreen | confirmed on full abstract: reasoning training |
| R0442 | 2025 | Reliable LLM-Based Edge-Cloud-Expert Cascades for Telecom Kn | I |  | ai | edge-cloud-expert cascade with misalignment guarantees |
| R0443 | 2025 | Tools for dementia disclosure: a systematic review of family | E | E4 | ai | systematic review |
| R0444 | 2025 | Enforcing Temporal Constraints for LLM Agents | E | E2 | ai | temporal constraints for agents |
| R0445 | 2025 | When AI Meets the FDA: An Evaluation of Large Language Model | I |  | ai | LLM regulatory data extraction accuracy vs reference |
| R0446 | 2025 | Evaluating the Methodological Quality of Artificial Intellig | E | E4 | ai | protocol without results |
| R0447 | 2025 | MultiRisk: Multiple Risk Control via Iterative Score Thresho | I |  | ai | multiple risk control with finite-sample guarantees for generative outputs |
| R0448 | 2025 | Scalable Retrieval-Augmented Generation for Technical Docume | E | E2 | ai | technical RAG with hallucination risk control (system) |
| R0449 | 2026 | A Generalized Spatio-Temporal Causal Knowledge Graph Framewo | M |  | rescreen | changed: LLM verifier producing confidence-calibrated extraction; evaluation vs gold |
| R0450 | 2026 | A Tri-Level Semantic and LLM-Assisted Methodology for System | M |  | ai | LLM-assisted SLR methodology; evaluation vs human unclear |
| R0451 | 2026 | AI versus human-led triage in primary care and emergency set | E | E4 | ai | systematic review and meta-analysis |
| R0452 | 2026 | Auditable LLM Safety-Judge Selection via Confidence-Interval | I |  | ai | safety judge selection with Clopper-Pearson CI on unsafe recall |
| R0453 | 2026 | Auditing the Reliability of Automated Risk Evaluators in Age | I |  | ai | audit of automated risk evaluators vs human annotation |
| R0454 | 2026 | Automatic Query-Intent Annotation: A Log-Free Agentic LLM Fr | M |  | ai | agentic LLM query-intent annotation; evaluation vs human labels unclear |
| R0455 | 2026 | Beyond a Single Threshold: Uncertainty Source Classification | I |  | ai | type-stratified conformal prediction for LLM verdicts in CI/CD |
| R0456 | 2026 | CEBC: Conformal Evidence-Bounded Control for Low-Hallucinati | I |  | ai | conformal evidence-bounded control for VLM hallucination |
| R0457 | 2026 | Cherry-pick Override: Unsafe Directional Commitment in LLM J | I |  | ai | unsafe directional commitment of LLM judges (title; companion of R0859) |
| R0458 | 2026 | Concord: An Agreement-Aware Multi-Adjudication Pipeline for  | I |  | ai | agreement-aware multi-judge pipeline with triage vs human judgments |
| R0459 | 2026 | Controllable Contamination Detection for Reliable LLM Evalua | M |  | ai | contamination detection with statistical guarantees (no abstract) |
| R0460 | 2026 | From Binary to Multi-Class: LLM-Judged Synthetic Annotation  | I |  | rescreen | changed: LLM-judged annotation agreement with human labels (kappa) |
| R0461 | 2026 | Hierarchical Trust Management for C-V2X Networks: A Game-The | E | E2 | rescreen | confirmed on full abstract: V2X trust management |
| R0462 | 2026 | LLM-Gated FinRL: Point-in-Time Risk Auditing for Reinforceme | E | E2 | ai | LLM gate for RL trading |
| R0463 | 2026 | LRBench and Judge-R1: Principled Evaluation and Training of  | M |  | ai | LLM judge benchmark; no abstract |
| R0464 | 2026 | Machine Learning for Robotics: Algorithms, Applications, and | E | E4 | ai | review |
| R0465 | 2026 | PRESAGE: Uncertainty-Aware Predictive Elastic Scheduling for | E | E1 | ai | cloud scheduling |
| R0466 | 2026 | RISC: Black-Box Risk-Bounded Score Calibration for Multiling | I |  | ai | risk-bounded score calibration for multilingual LLM-as-a-judge (no abstract; title explicit) |
| R0467 | 2026 | RRLoRA: Refactorized Low-Rank Adaptation With Learning-Rate  | E | E2 | rescreen | confirmed on full abstract: LoRA fine-tuning |
| R0468 | 2026 | Risk Controlled Architecture and Offline Authorization Testi | E | E2 | ai | agent authorization tests; no judgment certification |
| R0469 | 2026 | Simple Agents, Biased Judges: Efficient Multi-Party Dialogue | I |  | ai | human vs LLM judges for multi-party dialogue: evaluation gap |
| R0470 | 2026 | Speaking ITM’s Language: Query Reformulation and Temporal-MM | E | E2 | ai | video QA frame selection |
| R0471 | 2026 | Synthetic Audiences as Proxies for Human Users: A Systematic | E | E4 | ai | systematic review |
| R0472 | 2026 | TEBScore: Trustworthy and Explainable AI May Be Within Reach | M |  | ai | multi-axis evaluation framework with uncertainty; human validation unclear |
| R0473 | 2026 | The Effect of Generative AI (ChatGPT) on EFL Learners’ Acade | E | E4 | ai | meta-analysis |
| R0474 | 2026 | When Models Hesitate: Answer Instability as a Label-Free Unc | I |  | ai | answer instability as label-free uncertainty signal |
| R0475 | 2026 | metaScreener: A Plugin-Based Desktop Application for Human-i | M |  | ai | LLM screening desktop app; performance evaluation unclear |
| R0476 | 2026 | A survey on LLM-as-a-judge | E | E4 | ai | survey on LLM-as-a-judge |
| R0477 | 2026 | Abstract No: 465 Assessment of Accuracy and Agreement of AI  | I |  | ai | ChatGPT-5 RoB accuracy and agreement with human experts |
| R0478 | 2026 | Large language model (LLM)-based agentic artificial intellig | I |  | ai | agentic AI full-text screening performance for SR |
| R0479 | 2026 | Performance of an Automated Algorithm Grading Surgery-Relate | E | E4 | ai | systematic review |
| R0480 | 2026 | Measurement of retrieved chunk quality from real-world knowl | E | E2 | rescreen | confirmed on full abstract: RAG chunk quality study |
| R0481 | 2026 | Judging with Personality and Confidence: A Study on Personal | I |  | ai | personality-conditioned LLM relevance judges and confidence calibration |
| R0482 | 2026 | Capability of chatbots powered by large language models to s | I |  | ai | chatbot scoping-review screening vs human decisions (journal version) |
| R0483 | 2026 | Efficient Inference for Noisy LLM-as-a-Judge Evaluation | I |  | ai | inference corrections (Rogan-Gladen vs PPI) for noisy LLM judges |
| R0484 | 2026 | New Trends in the Use of Artificial Intelligence and Natural | E | E4 | ai | review |
| R0485 | 2026 | The Persona Paradox: Medical Personas as Behavioral Priors i | M |  | ai | clinical LLM persona effects; calibration measured on triage decisions |
| R0486 | 2026 | LLM Performance Predictors: Learning When to Escalate in Hyb | I |  | ai | LLM performance predictors for escalation in human-AI moderation |
| R0487 | 2026 | Assessing the Reliability of Large Language Models for Evalu | I |  | ai | LLM RoB 2 assessment agreement with human reviewers and consistency |
| R0488 | 2026 | Beyond Literal Mapping: Benchmarking and Improving Non-Liter | I |  | ai | meta-evaluation of MT metrics incl LLM judges vs human scores |
| R0489 | 2026 | Calibration Is Not Enough: Evaluating Confidence Estimation  | I |  | ai | confidence estimation robustness for LLM answers |
| R0490 | 2026 | Cross-Cultural Expert-Level Art Critique Evaluation with Vis | M |  | ai | VLM art critique evaluation with calibrated judge tier |
| R0491 | 2026 | Towards Verifiably Safe Tool Use for LLM Agents | E | E2 | rescreen | confirmed on full abstract: safe tool use |
| R0492 | 2026 | Entropy Sentinel: Probing Entropy Traces for LLM Monitoring | M |  | ai | entropy traces as proxies for domain-level quality monitoring under drift |
| R0493 | 2026 | From Rubrics to Reliable Scores: Evidence-Grounded Text Eval | I |  | ai | evidence-grounded LLM judge calibrated to human score boundaries |
| R0494 | 2026 | MirrorBench: A Benchmark to Evaluate Conversational User-Pro | M |  | ai | user-proxy benchmark using LLM-judge metrics; judge validation unclear |
| R0495 | 2026 | SwiftMem: Fast Agentic Memory via Query-aware Indexing | E | E2 | rescreen | confirmed on full abstract: agent memory |
| R0496 | 2026 | VideoHEDGE: Entropy-Based Hallucination Detection for Video- | I |  | ai | entropy-based hallucination detection for video VLMs |
| R0497 | 2026 | Assessing data extraction in randomized clinical trials with | I |  | ai | LLM RCT data extraction vs validated SRs |
| R0498 | 2026 | Predicting When to Trust Vision-Language Models for Spatial  | I |  | ai | predicting when to trust VLM outputs via independent verification |
| R0499 | 2026 | PrivacyReasoner: Can LLM Emulate a Human-like Privacy Mind? | E | E2 | rescreen | confirmed on full abstract: privacy reasoning agent |
| R0500 | 2026 | RPC-Bench: A Fine-grained Benchmark for Research Paper Compr | I |  | rescreen | changed: LLM-as-judge framework reported with high agreement to human judgment |
| R0501 | 2026 | Breaking Up with Normatively Monolithic Agency with GRACE: A | E | E2 | rescreen | confirmed on full abstract: neuro-symbolic alignment architecture |
| R0502 | 2026 | DialDefer: A Framework for Detecting and Mitigating LLM Dial | I |  | ai | dialogic deference shifts LLM judge verdicts |
| R0503 | 2026 | XChoice: Explainable Evaluation of AI-Human Alignment in LLM | M |  | ai | AI-human alignment of LLM decisions vs survey data |
| R0504 | 2026 | Knowing When to Abstain: Medical LLMs Under Clinical Uncerta | I |  | ai | medical LLM abstention benchmark with conformal prediction |
| R0505 | 2026 | Psych\=eChat: An Empathic Framework Focused on Emotion Shift | E | E2 | ai | counseling dialogue model |
| R0506 | 2026 | Beyond Cultural Trivia: Calibrated Exemplar Retrieval, Mode- | M |  | ai | calibrated abstention for cross-cultural QA (deterministic scorers) |
| R0507 | 2026 | Confident Rankings with Fewer Items: Adaptive LLM Evaluation | M |  | ai | adaptive testing with LLM-judge scores and uncertainty-aware ranking |
| R0508 | 2026 | Hearing Between the Lines: Unlocking the Reasoning Power of  | I |  | ai | LLM judges reasoning over audio cues vs human annotations |
| R0509 | 2026 | Medea: An omics AI agent for therapeutic discovery | E | E2 | rescreen | confirmed on full abstract: omics agent |
| R0510 | 2026 | TimeART: Towards Agentic Time Series Reasoning via Tool-Augm | E | E2 | ai | time-series agent |
| R0511 | 2026 | Beyond BLEU: GPT-5, Human Judgment, and Classroom Validation | I |  | ai | GPT-5 evaluator vs expert human MT judgments |
| R0512 | 2026 | Change-Point-Aware Probabilistic Forecasting of Bursty LLM D | E | E2 | rescreen | confirmed on full abstract: LLM demand forecasting |
| R0513 | 2026 | Distribution-Free Selective Prediction for LLM-RAG Hallucina | I |  | ai | conformal risk control for RAG hallucination detection under domain shift |
| R0514 | 2026 | Inference-Time Scaling of Verification: Self-Evolving Deep R | E | E2 | ai | self-verification for deep research agents (performance) |
| R0515 | 2026 | Exploring the Effects of Alignment on Numerical Bias in Larg | M |  | ai | alignment increases numerical bias in evaluator LLMs |
| R0516 | 2026 | Risk-Calibrated Multi-Resource Scheduling for Disaggregated  | E | E2 | rescreen | confirmed on full abstract: scheduling |
| R0517 | 2026 | PRECISE: Reducing the Bias of LLM Evaluations Using Predicti | E | E5 | ai | other version of R0855 (PRECISE PPI ranking estimation) |
| R0518 | 2026 | Using AI to Detect Psychosis Relapse: Scoping Review | E | E4 | ai | scoping review |
| R0519 | 2026 | QQJ: Quantifying Qualitative Judgment for Scalable and Human | M |  | ai | human-aligned evaluation framework QQJ |
| R0520 | 2026 | ConfSpec: Efficient Step-Level Speculative Reasoning via Con | E | E2 | ai | speculative reasoning speed-up with confidence-gated verification |
| R0521 | 2026 | Efficient Evaluation of LLM Performance with Statistical Gua | I |  | ai | efficient LLM evaluation with valid CIs (active inference) |
| R0522 | 2026 | Noisy but Valid: Robust Statistical Evaluation of LLMs with  | I |  | ai | Noisy but Valid: hypothesis testing with imperfect judges and human calibration set |
| R0523 | 2026 | A Judge-Aware Ranking Framework for Evaluating Large Languag | I |  | ai | judge-aware ranking estimating judge reliability without labels |
| R0524 | 2026 | Dependence-Aware Label Aggregation for LLM-as-a-Judge via Is | I |  | ai | dependence-aware aggregation of LLM judges (Ising models) |
| R0525 | 2026 | Framing Instability in LLM Ethical Stance: Auditing Negation | I |  | rescreen | changed: LLM judge cannot replace human coders (silently collapses abstentions) |
| R0526 | 2026 | From Automation to Validation: Assessing Human–LLM Agreement | I |  | ai | human-LLM agreement in VC SR screening with gold standard |
| R0527 | 2026 | AI Tools in Plastic Surgery: A Scoping Review. | E | E4 | ai | scoping review |
| R0528 | 2026 | HyPAC: Cost-Efficient LLMs-Human Hybrid Annotation with PAC  | I |  | ai | LLM-human hybrid annotation routing with PAC error guarantees |
| R0529 | 2026 | The Hot Mess of AI: How Does Misalignment Scale With Model I | E | E2 | ai | misalignment bias-variance scaling |
| R0530 | 2026 | Diagnosing the Reliability of LLM-as-a-Judge via Item Respon | I |  | ai | IRT diagnostic of LLM-judge reliability incl human alignment |
| R0531 | 2026 | Generative AI Use and Its Impact on Nurses' Decision-Making: | E | E4 | ai | systematic review |
| R0532 | 2026 | Assistive, not autonomous: Generative artificial intelligenc | E | E4 | ai | scoping review |
| R0533 | 2026 | Automated systematic reviews using machine learning and larg | E | E4 | ai | perspective |
| R0534 | 2026 | Custom GPT models for complex rheumatology systematic review | I |  | ai | custom GPT extraction and prognosis appraisal vs expert reviewers |
| R0535 | 2026 | Head-to-head evaluation of large language models for automat | I |  | ai | head-to-head LLM RoB-2 accuracy with meta-reanalysis impact |
| R0536 | 2026 | Large language models for simplifying radiology reports: a s | E | E4 | ai | systematic review and meta-analysis |
| R0537 | 2026 | Cross-Lingual Stability of LLM Judges Under Controlled Gener | I |  | ai | LLM judge stability vs native-speaker annotations |
| R0538 | 2026 | SafeGround: Know When to Trust GUI Grounding Models via Unce | I |  | ai | uncertainty calibration with risk control for GUI grounding outputs |
| R0539 | 2026 | Set-up, validation, evaluation, and cost-benefit analysis of | I |  | ai | LLM assessment of research practices vs three human reviewers; cost-benefit |
| R0540 | 2026 | Benchmarking LLM-as-a-Judge Models for 5W1H Extraction Evalu | I |  | ai | benchmarking LLM judges for extraction evaluation vs human |
| R0541 | 2026 | CONRep: Uncertainty-Aware Vision-Language Report Drafting Us | I |  | ai | conformal prediction for VLM report drafting confidence |
| R0542 | 2026 | CausalGraph: When Causal Reasoning Meets Large Language Mode | E | E2 | rescreen | confirmed on full abstract: intrusion detection with causal graph |
| R0543 | 2026 | A Coin Flip for Safety: LLM Judges Fail to Reliably Measure  | I |  | ai | LLM safety judges audited on 6642 human-verified labels under shift |
| R0544 | 2026 | Large language model-based multiagent collaboration for abst | I |  | ai | multi-LLM collaboration (voting/debate/adjudication) for SR abstract screening |
| R0545 | 2026 | CommCP: Efficient Multi-Agent Coordination via LLM-Based Com | E | E2 | rescreen | confirmed on full abstract: robot coordination with conformal |
| R0546 | 2026 | AI-Driven Network Automation in Cloud Environments | E | E2 | ai | network automation |
| R0547 | 2026 | CalibJudge: Calibrated LLM-as-a-Judge for Multilingual RAG w | I |  | ai | calibrated multilingual LLM judge with abstention |
| R0548 | 2026 | Estimating Exam Item Difficulty with LLMs: A Benchmark on Br | M |  | ai | LLM item-difficulty estimates vs IRT parameters (calibration of judgments) |
| R0549 | 2026 | Evaluating the role of ChatGPT in structured radiology repor | E | E4 | ai | systematic review |
| R0550 | 2026 | Assessing the effectiveness of ontology-grounded AI term ext | I |  | ai | OntoGPT extraction vs human-extracted data for evidence synthesis |
| R0551 | 2026 | Efficient and Adaptable Detection of Malicious LLM Prompts v | E | E2 | rescreen | confirmed on full abstract: malicious prompt detection ensemble |
| R0552 | 2026 | CARE: Confounder-Aware Aggregation for Reliable LLM Evaluati | I |  | ai | confounder-aware aggregation of correlated LLM judges |
| R0553 | 2026 | How2Everything: Mining the Web for How-To Procedures to Eval | M |  | ai | procedure generation scoring with validated judge |
| R0554 | 2026 | Health Care Professionals’ Perspectives on Conversational Me | E | E4 | ai | protocol for systematic review |
| R0555 | 2026 | MILE-RefHumEval: A Reference-Free, Multi-Independent LLM Fra | I |  | ai | independent LLM evaluator ensemble aligned with human judgments |
| R0556 | 2026 | A Patient Simulation Framework for Risk Assessment of Conver | I |  | rescreen | changed: LLM-judge agreement against human annotators kappa 0.78 |
| R0557 | 2026 | Do More Predictions Improve Statistical Inference? Filtered  | I |  | ai | filtered prediction-powered inference with heterogeneous predictions |
| R0558 | 2026 | Towards LLM-Driven Cybersecurity in Autonomous Vehicles: A B | E | E2 | rescreen | confirmed on full abstract: AV intrusion detection |
| R0559 | 2026 | When Agents Disagree With Themselves: Behavioral Consistency | I |  | ai | behavioural consistency as uncertainty signal for agents with selective prediction |
| R0560 | 2026 | Autorubric: A Unifying Framework for Rubric-Based LLM Evalua | E | E4 | ai | unifying framework/review of rubric-based judges |
| R0561 | 2026 | Methods of Evaluating Large Language Model–Based Health Care | E | E4 | ai | protocol |
| R0562 | 2026 | SCOPE: Selective Conformal Optimized Pairwise LLM Judging | I |  | ai | selective conformal pairwise LLM judging with error-rate control |
| R0563 | 2026 | Small Reward Models via Backward Inference | E | E2 | ai | reward model via backward inference |
| R0564 | 2026 | Methodological quality and reporting practices in gamificati | E | E2 | rescreen | confirmed on full abstract: methodological analysis of gamification studies |
| R0565 | 2026 | E³-Guarded Generation: Provably Mitigating Hallucinations in | M |  | ai | provable hallucination mitigation with calibrated abstention |
| R0566 | 2026 | Collaborative large language models (LLMs) are all you need  | I |  | ai | collaborative LLM screening (conflict resolution) vs human reviewers |
| R0567 | 2026 | Beyond Procedure: Substantive Fairness in Conformal Predicti | M |  | ai | fairness of conformal prediction with LLM-in-the-loop evaluator approximating humans |
| R0568 | 2026 | SourceBench: Can AI Answers Reference Quality Web Sources? | I |  | ai | calibrated LLM evaluator matched to expert judgments for source quality |
| R0569 | 2026 | Who can we trust? LLM-as-a-jury for Comparative Assessment | I |  | ai | LLM-as-a-jury reliability without human labels |
| R0570 | 2026 | Calibrated Adaptation: Bayesian Stiefel Manifold Priors for  | M |  | rescreen | changed: LLM selective prediction and ECE under domain shift |
| R0571 | 2026 | From setting to vetting: using artificial intelligence for S | I |  | ai | custom GPT question vetting vs two educators |
| R0572 | 2026 | Large language models in systematic review and meta-analysis | I |  | ai | ChatGPT in an SR: screening recall/κ and extraction accuracy vs humans |
| R0573 | 2026 | Consensus is Not Verification: Why Crowd Wisdom Strategies F | I |  | ai | consensus is not verification; polling amplifies shared misconceptions |
| R0574 | 2026 | Measuring Validity in LLM-based Resume Screening | I |  | ai | validity of LLM resume screening decisions against ground truth |
| R0575 | 2026 | RACER: Risk-Aware Calibrated Efficient Routing for Large Lan | I |  | ai | risk-aware calibrated routing with misrouting guarantees |
| R0576 | 2026 | Machine learning-assisted abstract screening on learning ana | E | E2 | ai | ML screening tutorial |
| R0577 | 2026 | Why Agent Caching Fails and How to Fix It: Structured Intent | E | E2 | rescreen | confirmed on full abstract: agent caching |
| R0578 | 2026 | TherapyGym: Evaluating and Aligning Clinical Fidelity and Sa | M |  | ai | therapy chatbot evaluation with automated CTRS scoring; validation vs clinicians unclear |
| R0579 | 2026 | Multimodal large language models for oral lesion diagnosis:  | E | E4 | ai | systematic review |
| R0580 | 2026 | The Role of Artificial Intelligence in Enhancing Diagnostic  | E | E4 | ai | systematic review |
| R0581 | 2026 | When to Act, Ask, or Learn: Uncertainty-Aware Policy Steerin | I |  | ai | uncertainty-aware VLM verifier calibration for policy steering |
| R0582 | 2026 | Effectiveness of Chatbots in Mental Health Screening and Ass | E | E4 | ai | systematic review |
| R0583 | 2026 | TARAZ: Persian Short-Answer Question Benchmark for Cultural  | I |  | rescreen | changed: LLM-based judges vs proposed metric on agreement with human judgments |
| R0584 | 2026 | Exploring the application boundaries of LLMs in mental healt | E | E4 | ai | scoping review |
| R0585 | 2026 | The Subjectivity of Monoculture | I |  | ai | monoculture/excess agreement among models depends on null model |
| R0586 | 2026 | Applications of Large Language Models in Medical Research: F | E | E4 | ai | narrative review |
| R0587 | 2026 | Conformal Prediction for Risk-Controlled Medical Entity Extr | I |  | ai | conformal risk control for LLM medical entity extraction |
| R0588 | 2026 | Foundation and Multimodal Models for Drug Discovery in Molec | E | E4 | ai | mini-review |
| R0589 | 2026 | Knowledge without Wisdom: Measuring Misalignment between LLM | I |  | ai | LLM inter-model correlation exceeds alignment with experts |
| R0590 | 2026 | Large language models show promising performance for some sy | E | E4 | ai | systematic review of LLMs for SR tasks (snowball source) |
| R0591 | 2026 | Performance of large language models conducting systematic r | I |  | ai | LLMs on SR tasks accuracy and reliability over time vs human |
| R0592 | 2026 | An overview of artificial intelligence approaches for automa | E | E4 | ai | overview |
| R0593 | 2026 | URAG: A Benchmark for Uncertainty Quantification in Retrieva | I |  | ai | conformal UQ benchmark for RAG |
| R0594 | 2026 | VB: Visibility Benchmark for Visibility and Perspective Reas | I |  | ai | VLM visibility benchmark with abstention and confidence |
| R0595 | 2026 | Evaluating a Locally Deployed 20-Billion Parameter Large Lan | I |  | ai | local LLM abstract screening with blind adjudication of discordant cases |
| R0596 | 2026 | C2-Faith: Benchmarking LLM Judges for Causal and Coverage Fa | I |  | ai | benchmarking LLM judges for CoT faithfulness with known errors |
| R0597 | 2026 | IF-RewardBench: Benchmarking Judge Models for Instruction-Fo | I |  | ai | meta-evaluation benchmark of judge models for instruction following |
| R0598 | 2026 | Towards Provably Unbiased LLM Judges via Bias-Bounded Evalua | I |  | ai | provably bias-bounded LLM judges |
| R0599 | 2026 | Human knowledge integrated multi-modal learning for single s | E | E2 | ai | domain generalization |
| R0600 | 2026 | LIT-RAGBench: Benchmarking Generator Capabilities of Large L | E | E2 | rescreen | confirmed on full abstract: RAG generator benchmark |
| R0601 | 2026 | OpenExtract: Automated Data Extraction for Systematic Review | I |  | ai | LLM extraction pipeline vs human researchers |
| R0602 | 2026 | Decision-Aware Uncertainty Evaluation of Vision-Language Mod | I |  | ai | uncertainty reliability of VLM early action anticipation |
| R0603 | 2026 | AI-Assisted Value Investing: A Human-in-the-Loop Framework f | E | E2 | ai | value investing framework |
| R0604 | 2026 | Class Model Generation from Requirements using Large Languag | I |  | rescreen | changed: two LLM judges validated against expert evaluations |
| R0605 | 2026 | A Collection of Systematic Reviews in Computer Science | E | E2 | rescreen | confirmed on full abstract: SR collection dataset (no LLM evaluation) |
| R0606 | 2026 | Aligning Large Language Models with Searcher Preferences | E | E2 | rescreen | confirmed on full abstract: generative search model |
| R0607 | 2026 | Robust LLM Performance Certification via Constrained Maximum | I |  | ai | LLM failure-rate certification via constrained MLE with judge + human labels |
| R0608 | 2026 | ThReadMed-QA: A Multi-Turn Medical Dialogue Benchmark from R | M |  | rescreen | changed: calibrated LLM-judge rubric grounded in physician ground truth |
| R0609 | 2026 | Automated Self-Testing as a Quality Gate: Evidence-Driven Re | I |  | rescreen | changed: human calibration study; LLM-judge vs system gate kappa 0.13 |
| R0610 | 2026 | Evaluating the performance of a custom GPT in full text scre | I |  | ai | custom GPT full-text screening; kappa vs duplicate human reviewers |
| R0611 | 2026 | I Know What I Don't Know: Latent Posterior Factor Models for | E | E1 | ai | VAE-SPN reasoning; not LLM judge |
| R0612 | 2026 | Research on an Improved Multimodal Transformer–Large Languag | E | E2 | ai | safety ticket verification algorithm |
| R0613 | 2026 | Accuracy of the large language model ChatGPT in adult emerge | E | E4 | ai | systematic review and meta-analysis |
| R0614 | 2026 | Invisible failures in human-AI interactions | E | E2 | ai | invisible failures in human-AI interactions |
| R0615 | 2026 | LLM-as-a-judge validity is strongly task-dependent across ph | I |  | ai | LLM-as-judge marking validity vs human markers across formats |
| R0616 | 2026 | The Hrunting of AI: Where and How to Improve English Dialect | I |  | ai | LLM-human agreement mirrors human-human agreement in dialect evaluation |
| R0617 | 2026 | Assessing the risk of bias of clinical trials with large lan | E | E5 | ai | duplicate of R0285 (ROBUST-RCT LLM feasibility) |
| R0618 | 2026 | Compliance of systematic reviews and meta-analyses in ophtha | M |  | ai | AI-based PRISMA compliance assessment; agreement with humans unclear |
| R0619 | 2026 | Is Conformal Factuality for RAG-based LLMs Robust? Novel Met | I |  | ai | robustness of conformal factuality for RAG |
| R0620 | 2026 | LLMs learn scientific taste from institutional traces across | M |  | ai | LLM evaluators fine-tuned on institutional traces; human reference unclear |
| R0621 | 2026 | Neural networks for Text-to-Speech evaluation | E | E1 | ai | neural TTS evaluators; not LLM |
| R0622 | 2026 | Noise-Response Calibration: A Causal Intervention Protocol f | I |  | ai | noise-response calibration test for LLM judges |
| R0623 | 2026 | Collaborating with large language models in literature scree | I |  | ai | GPT configurations for SLR screening vs human gold standard |
| R0624 | 2026 | Detection of adversarial intent in Human-AI teams using LLMs | M |  | ai | LLM as defensive supervisor detecting adversarial intent; evaluation unclear |
| R0625 | 2026 | Benchmarking Bengali Dialectal Bias: A Multi-Stage Framework | M |  | ai | dialect bias with LLM-as-judge validated by humans |
| R0626 | 2026 | Entropy Alone is Insufficient for Safe Selective Prediction  | I |  | ai | selective prediction for LLMs at low target error rates |
| R0627 | 2026 | Breaking the Extraction Bottleneck: A Single AI Agent Achiev | I |  | ai | AI agent extraction equivalence with human meta-analysis data |
| R0628 | 2026 | Ego2Web: A Web Agent Benchmark Grounded in Egocentric Videos | I |  | adjudicated | judge-human agreement ~84% reported late in abstract (AI read 700 chars) |
| R0629 | 2026 | Multiperspectivity as a Resource for Narrative Similarity Pr | I |  | rescreen | changed: LLM persona ensemble with less correlated errors vs ground truth |
| R0630 | 2026 | Edge Reliability Gap in Vision-Language Models: Quantifying  | E | E3 | rescreen | confirmed on full abstract: GPT-4o judge used for error taxonomy; not validated |
| R0631 | 2026 | Comparing Developer and LLM Biases in Code Evaluation | I |  | ai | LLM judges vs developer preferences in code evaluation |
| R0632 | 2026 | Conformal Selective Prediction with General Risk Control | I |  | ai | conformal selective prediction with general risk control |
| R0633 | 2026 | Designing Guardrails and Safety Mechanisms for Autonomous En | E | E2 | ai | enterprise agent safety framework |
| R0634 | 2026 | Fine-Tuning A Large Language Model for Systematic Review Scr | I |  | ai | fine-tuned small LLM for SR screening vs human ratings |
| R0635 | 2026 | Cross-Model Disagreement as a Label-Free Correctness Signal | I |  | ai | cross-model disagreement as label-free correctness signal |
| R0636 | 2026 | Domain Knowledge-Enhanced Large Language Model Framework for | E | E2 | ai | MCQ option generation |
| R0637 | 2026 | HalluciSafe: Entailment-Driven Hallucination Suppression in  | M |  | ai | claim-level verification with NLI and human-in-the-loop; evaluation unclear |
| R0638 | 2026 | RubricEval: A Rubric-Level Meta-Evaluation Benchmark for LLM | I |  | ai | rubric-level meta-evaluation benchmark for LLM judges |
| R0639 | 2026 | The Specification as Quality Gate: Three Hypotheses on AI-As | M |  | ai | AI code review correlated failures; hypotheses + small experiments (position-like) |
| R0640 | 2026 | Uncertainty-Calibrated Trust Modelling for LLM-Generated Mis | M |  | ai | misinformation detector uncertainty calibration; LLM role unclear |
| R0641 | 2026 | Diagnostic Accuracy of Large Language Models for Rare Diseas | E | E4 | ai | systematic review and meta-analysis |
| R0642 | 2026 | Xpertbench: Expert Level Tasks with Rubrics-Based Evaluation | M |  | rescreen | changed: LLM judges calibrated with expert few-shot exemplars |
| R0643 | 2026 | Large language models for risk-of-bias assessment in randomi | I |  | ai | four LLMs RoB assessment preregistered validation vs experts |
| R0644 | 2026 | Multiple-Prediction-Powered Inference | I |  | ai | multiple-prediction-powered inference for LLM evaluation |
| R0645 | 2026 | LUMEN: Cost-Transparent Multi-Agent Pipeline for Automated S | I |  | ai | LUMEN SR pipeline cost and quality vs human |
| R0646 | 2026 | Model Capability Dominates: Inference-Time Optimization Less | I |  | ai | correlated errors limit majority voting; decorrelation attempts fail |
| R0647 | 2026 | Revolutionizing Offshore Safety: Learning from the Past, Pro | E | E2 | ai | permit-to-work AI |
| R0648 | 2026 | HumorRank: A Tournament-Based Leaderboard for Evaluating Hum | I |  | rescreen | changed: human calibration: human-LLM agreement tracks human-human agreement |
| R0649 | 2026 | SciVisAgentBench: A Benchmark for Evaluating Scientific Data | I |  | rescreen | changed: validity study of LLM vs human judges with 12 experts |
| R0650 | 2026 | "Can a chatbot be used in the full-text screening in a syste | I |  | ai | ChatGPT full-text screening vs human reviewers |
| R0651 | 2026 | Adaptive Stopping for Multi-Turn LLM Reasoning | I |  | ai | adaptive stopping with formal coverage guarantees for multi-turn LLMs |
| R0652 | 2026 | Auditing the Reliability of Multimodal Generative Search | I |  | ai | three LLM judges validated vs humans auditing citation support |
| R0653 | 2026 | Efficacy of Large Language Models for Screening of Systemati | I |  | ai | GPT-5/Gemini screening for PJI review |
| R0654 | 2026 | A Scoping Review of LLM-as-a-Judge in Healthcare and the Med | E | E4 | ai | scoping review of LLM-as-judge in healthcare (snowball source) |
| R0655 | 2026 | Abstract 29: Reasoning-guided retrieval improves oncology tr | E | E2 | rescreen | confirmed on full abstract: trial eligibility matching (clinical |
| R0656 | 2026 | An Inspectable LLM Council for Multi-Model Research Answer A | M |  | ai | LLM council aggregating independent answers; judged by rubric judge |
| R0657 | 2026 | Reliability Gated Multi-Teacher Distillation for Low Resourc | M |  | rescreen | changed: human-validated multi-judge evaluation reveals single-judge calibration bias |
| R0658 | 2026 | Sequential Hypothesis Testing for Safe Production Migration  | M |  | ai | sequential testing for agent version migration; not judge certification |
| R0659 | 2026 | Beyond LLM-as-a-Judge: Deterministic Metrics for Multilingua | M |  | ai | deterministic metrics approximating LLM judges; human agreement evaluated? |
| R0660 | 2026 | A Multi-Stage Validation Framework for Trustworthy Large-sca | I |  | ai | multi-stage validation of LLM clinical extraction incl. judge-LLM and expert review |
| R0661 | 2026 | Conv-to-Bench: Evaluating Language Models Via User-Assistant | M |  | ai | benchmark from dialogues; alignment with human judgments |
| R0662 | 2026 | CuraLight: Debate-Guided Data Curation for LLM-Centered Traf | E | E2 | ai | traffic signal control |
| R0663 | 2026 | TiAb Review Plugin: A Browser-Based Tool for AI-Assisted Stu | M |  | ai | screening tool; evaluation vs human decisions unclear |
| R0664 | 2026 | When Should a Language Model Trust Itself? Same-Model Self-V | I |  | ai | same-model self-verification as confidence signal for selective prediction |
| R0665 | 2026 | A new peer reviewer? Comparing AI with human performance in  | I |  | ai | AI vs human raters in RCT RoB assessment |
| R0666 | 2026 | From Debate to Decision: Conformal Social Choice for Safe Mu | I |  | ai | conformal social choice for act-vs-escalate after multi-agent debate |
| R0667 | 2026 | KnowU-Bench: Towards Interactive, Proactive, and Personalize | E | E2 | rescreen | confirmed on full abstract: mobile agent benchmark |
| R0668 | 2026 | CORA: Conformal Risk-Controlled Agents for Safeguarded Mobil | I |  | ai | conformal risk-controlled GUI agent safeguarding |
| R0669 | 2026 | Confident in a Confidence Score: Investigating the Sensitivi | I |  | ai | sensitivity of LLM confidence scores to fine-tuning |
| R0670 | 2026 | JARVIS, should this study be selected for full-text screenin | I |  | ai | JARVIS AI-reviewer screening tool performance |
| R0671 | 2026 | Multilingual Code Evaluation with LLM-as-a-Judge: AI-Assiste | M |  | ai | rubric-guided AI feedback for human code evaluation reproducibility |
| R0672 | 2026 | Hidden Measurement Error in LLM Pipelines Distorts Annotatio | I |  | ai | hidden measurement error from judge choice causes CI under-coverage |
| R0673 | 2026 | MetaMate: Understanding How Educational Researchers Experien | I |  | ai | AI data extraction vs trained human coders |
| R0674 | 2026 | The Long-Horizon Task Mirage? Diagnosing Where and Why Agent | I |  | rescreen | changed: trajectory LLM judge validated human-judge kappa 0.84 |
| R0675 | 2026 | Calibrated Abstention for Reliable TCR-pMHC Binding Predicti | E | E1 | ai | protein LM binding prediction; not an LLM judge |
| R0676 | 2026 | LLM-as-a-Judge for mental support: A meta-evaluation using d | I |  | ai | meta-evaluation of LLM-as-judge for mental support (title explicit; no abstract) |
| R0677 | 2026 | Prompt engineering of large language models for paper screen | I |  | ai | 515 prompts for LLM screening vs gold-standard MA/SRs |
| R0678 | 2026 | Adaptive Conformal Prediction for Improving Factuality of Ge | I |  | ai | adaptive conformal prediction for LLM factuality |
| R0679 | 2026 | Calibrate-Then-Delegate: Safety Monitoring with Risk and Bud | I |  | ai | calibrate-then-delegate cascades with risk guarantees for safety monitoring |
| R0680 | 2026 | On Cost-Effective LLM-as-a-Judge Improvement Techniques | I |  | ai | LLM-judge improvement techniques incl. calibration and escalation measured on RewardBench |
| R0681 | 2026 | PAC-CF: Calibrating Irreversible Frontier Pruning in LLM-Gui | M |  | ai | PAC conformal filtering of biased LLM evaluator scores in search |
| R0682 | 2026 | Crowdsourced versus large language models forecasting: evide | I |  | ai | accuracy-correlation effect between LLM and human forecasts |
| R0683 | 2026 | Diagnosing LLM Judge Reliability: Conformal Prediction Sets  | I |  | ai | conformal prediction sets and transitivity for LLM judge reliability |
| R0684 | 2026 | LACE: Lattice Attention for Cross-thread Exploration | E | E2 | ai | parallel reasoning architecture |
| R0685 | 2026 | Protocol for LLM-Generated CONSORT Report for Increased Repo | E | E4 | ai | RCT protocol without results |
| R0686 | 2026 | Rewind-IL: Online Failure Detection and State Respawning for | E | E2 | rescreen | confirmed on full abstract: robot imitation failure detection |
| R0687 | 2026 | Instinct vs. Reflection: Unifying Token and Verbalized Confi | I |  | ai | token vs verbalized confidence calibration in MLLMs |
| R0688 | 2026 | Before You Interpret the Profile: Validity Scaling for LLM M | M |  | ai | validity scaling for LLM metacognitive self-report (confidence on errors) |
| R0689 | 2026 | Concurrent Criterion Validation of a Validity Screen for LLM | I |  | ai | validity screen for LLM confidence signals predicts selective prediction |
| R0690 | 2026 | PoQ-Judge: A Multi-Architecture Evaluation Framework for Cos | E | E1 | ai | small non-LLM judge models for decentralized inference |
| R0691 | 2026 | Automated data extraction for systematic reviews using GPT‐5 | I |  | ai | dual-LLM data extraction accuracy and agreement vs gold standard |
| R0692 | 2026 | Enhancing large language model clinical support information  | I |  | rescreen | changed: Claude judge ICC 0.979 with human IMPACT ratings |
| R0693 | 2026 | Performance Evaluation of the Latest General-Purpose Large L | I |  | ai | LLMs in literature screening vs reference |
| R0694 | 2026 | Refute-or-Promote: An Adversarial Stage-Gated Multi-Agent Re | I |  | ai | adversarial cross-model critic; cross-family review for correlated blind spots |
| R0695 | 2026 | Large language model-based paper classification framework wi | I |  | ai | confidence-weighted voting LLM classification vs human reviewers |
| R0696 | 2026 | Performance of Large Language Models in Oral Health Consulta | I |  | ai | AI-as-a-judge consistency vs clinician ratings |
| R0697 | 2026 | LLMs, RAG s﻿﻿ystems, and agents in crystalline materials dis | E | E4 | ai | systematic review |
| R0698 | 2026 | The Intelligent Home: A Systematic Review of Technological P | E | E4 | ai | systematic review |
| R0699 | 2026 | AgentEval: DAG-Structured Step-Level Evaluation for Agentic  | M |  | ai | agent evaluation DAG with calibrated LLM judge; validation unclear |
| R0700 | 2026 | RouteNLP: Closed-Loop LLM Routing with Conformal Cascading a | M |  | ai | conformal cascading for LLM routing quality constraints |
| R0701 | 2026 | An LLM-Based Multi-Path Question Answering System with XGBoo | E | E2 | ai | QA system with refusal |
| R0702 | 2026 | Beyond Note-Taking: Empowering Examiners with a Diarization- | I |  | rescreen | changed: LLM grading pipeline vs instructor rubric scores |
| R0703 | 2026 | Continual Calibration: Coverage Can Collapse Before Accuracy | I |  | ai | conformal coverage collapse under continual fine-tuning (drift) |
| R0704 | 2026 | Multi-Dimensional Evaluation of Sustainable City Trips with  | I |  | ai | LLM-as-judge calibration against expert evaluation |
| R0705 | 2026 | Odysseys: Benchmarking Web Agents on Realistic Long Horizon  | M |  | rescreen | changed: rubric evaluation vs LLM-as-judge on agreement with humans |
| R0706 | 2026 | Understanding Hallucinations in Large Visual and Language Mo | E | E4 | ai | framework/review of hallucinations |
| R0707 | 2026 | A rule-based large language model screening framework for ev | I |  | ai | rule-based LLM screening vs three-reviewer consensus |
| R0708 | 2026 | AI-Enabled Text Mining: A Paradigm Shift in Disease Predicti | E | E4 | ai | review |
| R0709 | 2026 | Artificial intelligence tools for automating assessments of  | E | E4 | ai | protocol for systematic review |
| R0710 | 2026 | Best of both worlds: combining LLMs and traditional ML for a | I |  | ai | LLM-as-judge feature extraction for SJT scoring vs human scores |
| R0711 | 2026 | Conformal Geometric Algebra as a Symbolic Interface for LLM- | E | E2 | ai | 3D editing interface |
| R0712 | 2026 | From Prompt Risk to Response Risk: Paired Analysis of Safety | I |  | rescreen | changed: few-shot LLM graders' detection asymmetry not closed by calibration |
| R0713 | 2026 | LLM-ReSum: A Framework for LLM Reflective Summarization Thro | I |  | ai | meta-evaluation of summarization metrics and LLM evaluators vs humans |
| R0714 | 2026 | VLM Judges Can Rank but Cannot Score: Task-Dependent Uncerta | I |  | ai | conformal prediction intervals for VLM-as-a-judge |
| R0715 | 2026 | ValueBlindBench: Agreement-Gated Stress Testing of LLM-Judge | I |  | ai | agreement-gated stress test for LLM judges of investment rationales |
| R0716 | 2026 | Theory-Grounded Evaluation Exposes the Authorship Gap in LLM | E | E3 | rescreen | confirmed on full abstract: personalization evaluation; LLM judge one lens |
| R0717 | 2026 | CRC-Screen: Certified DNA-Synthesis Hazard Screening Under T | M |  | ai | conformal risk control with LLM judge panel signal for hazard screening |
| R0718 | 2026 | Evaluating Epistemic Guardrails in AI Reading Assistants: A  | E | E2 | ai | reading assistant audit |
| R0719 | 2026 | Geometry-Calibrated Conformal Abstention for Language Models | I |  | ai | conformal abstention with finite-sample correctness guarantees |
| R0720 | 2026 | MechaScreener: Large Language Model-Based Automated Screenin | I |  | ai | LLM screening tool ranking with recall evaluation |
| R0721 | 2026 | PlanFlip: Attacking Multi-Agent LLM Systems via Planning-Pha | I |  | rescreen | changed: same-backbone critic correlated-agent blind spot; heterogeneity helps |
| R0722 | 2026 | Safe Bilevel Delegation (SBD): A Formal Framework for Runtim | E | E2 | ai | delegation safety framework |
| R0723 | 2026 | Calibrating Large Language Models for High-Quality Automated | I |  | ai | calibrating LLM essay scoring vs annotated scores |
| R0724 | 2026 | Claim Verification in Persian: A Hybrid Pipeline with LLMs a | M |  | ai | Persian claim verification with LLM verifier audited by humans |
| R0725 | 2026 | Cybersecurity and Privacy Risks of Generative AI Mental-Heal | E | E4 | ai | systematic review |
| R0726 | 2026 | LLMs as Stratification Signals for KG Accuracy Evaluation | I |  | ai | LLM signals for stratified sampling-based accuracy estimation (statistical estimation) |
| R0727 | 2026 | SCOPE: Subgroup-Calibrated Selective Prediction for Compact  | I |  | ai | subgroup-calibrated selective prediction for compact VLMs |
| R0728 | 2026 | Uncertainty-Aware Wound Localization and First-Aid Decision  | E | E2 | rescreen | confirmed on full abstract: wound localisation pipeline |
| R0729 | 2026 | Auxiliary uncertainty signals for LLM-assisted systematic re | I |  | ai | auxiliary uncertainty signals for LLM SR screening |
| R0730 | 2026 | A Validated Prompt Bank for Malicious Code Generation: Separ | E | E3 | rescreen | confirmed on full abstract: prompt bank labelled by five-model consensus (no human reference) |
| R0731 | 2026 | AI Judges in Design: Toward Expert-Equivalent Design Evaluat | I |  | ai | VLM judges vs expert design evaluations with equivalence testing |
| R0732 | 2026 | Evaluating Generative Models as Interactive Emergent Represe | I |  | rescreen | changed: LLM behaviour judges with fair-to-substantial agreement with human annotations |
| R0733 | 2026 | LLMs Uncertainty Quantification via Adaptive Conformal Seman | I |  | ai | adaptive conformal semantic entropy for LLM uncertainty |
| R0734 | 2026 | Safety and accuracy follow different scaling laws in clinica | E | E2 | ai | clinical LLM answer safety scaling; LLM is answerer |
| R0735 | 2026 | UX experts vs. AI: exploring the performance of large langua | I |  | ai | human experts vs LLM detecting dark patterns |
| R0736 | 2026 | FinRAG-12B: A Production-Validated Recipe for Grounded Quest | E | E2 | rescreen | confirmed on full abstract: grounded QA model training; judge only used for filtering |
| R0737 | 2026 | Beyond Accuracy: Policy Invariance as a Reliability Test for | I |  | ai | policy invariance reliability tests for LLM safety judges |
| R0738 | 2026 | Bias and Uncertainty in LLM-as-a-Judge Estimation | I |  | ai | bias and uncertainty in LLM-as-judge estimation; calibration stability |
| R0739 | 2026 | Cited but Not Verified: Parsing and Evaluating Source Attrib | M |  | ai | source attribution evaluation for deep research reports |
| R0740 | 2026 | Conformal Agent Error Attribution | I |  | ai | conformal error attribution in multi-agent traces |
| R0741 | 2026 | Evaluating Non-English Developer Support in Machine Learning | M |  | ai | reliability of evaluation methods for non-English code comments |
| R0742 | 2026 | How Many Iterations to Jailbreak? Dynamic Budget Allocation  | I |  | ai | conformal survival bounds for multi-turn evaluation budget |
| R0743 | 2026 | Linguistic Polarity and Decision Architecture in LLM-Based A | I |  | ai | polarity of criteria affects LLM screening errors vs Cochrane labels |
| R0744 | 2026 | Multi-Dimensional Behavioral Evaluation of Agentic Stock Pre | M |  | ai | ensemble of LLM judges with perturbation validation of behavioural scoring |
| R0745 | 2026 | Asymptotically Log-Optimal Bayes-Assisted Confidence Sequenc | E | E1 | ai | confidence sequences (general statistics) |
| R0746 | 2026 | Beyond Static Bias: Adaptive Multi-Fidelity Bandits with Imp | E | E2 | ai | multi-fidelity bandit theory with LLM proxies |
| R0747 | 2026 | Complexity-Aware Progressive Data Error Correction with Dist | M |  | ai | LLM data correction with conformal reliability control |
| R0748 | 2026 | Creating and Evaluating K-12 GenAI Assessment Graders Throug | I |  | ai | LLM grader interrater agreement (QWK) with human scorers |
| R0749 | 2026 | Empirical Bayes Rebiasing | E | E1 | ai | empirical Bayes rebiasing (general statistics) |
| R0750 | 2026 | CIVeX: Causal Intervention Verification for Language Agents | M |  | ai | causal intervention verifier with abstain verdicts; not judgment reliability |
| R0751 | 2026 | Two Ways to De-Bias an LLM-as-a-Judge: A Continuous-Score Co | I |  | ai | hierarchical Bayesian vs Neural-ODE calibration of LLM judge scores |
| R0752 | 2026 | Calibrate, Don't Curate: Label-Efficient Estimation from Noi | I |  | ai | calibrated full judge panel vs curated judges with labels |
| R0753 | 2026 | Auditing Multimodal LLM Raters: Central Tendency Bias in Cli | I |  | ai | multimodal LLM raters central tendency bias vs clinical scores |
| R0754 | 2026 | Compositional Literary Primitives in Instruction-Tuned LLMs: | E | E3 | rescreen | confirmed on full abstract: SAE features; LLM judge panel used as metric |
| R0755 | 2026 | Evaluating the Utility of Artificial Intelligence in Conduct | I |  | ai | ChatGPT-5 modes vs human researchers replicating SRs |
| R0756 | 2026 | NaiAD: Initiate Data-Driven Research for LLM Advertising | I |  | rescreen | changed: variance-calibrated prediction-powered inference aligning automated scores with human annotations |
| R0757 | 2026 | VERDI: Single-Call Confidence Estimation for Verification-Ba | I |  | ai | confidence estimation for verification-based LLM judges |
| R0758 | 2026 | Two Wrongs, No Right: Auditing Social-Desirability Bias in L | I |  | ai | social-desirability bias in LLM annotators vs gold labels |
| R0759 | 2026 | LLM-Enhanced Rapid Review (LLMEn-RR): a methodology proposal | E | E4 | ai | methodology proposal without evaluation |
| R0760 | 2026 | ROK-FORTRESS: Measuring the Effect of Geopolitical Transcrea | E | E2 | rescreen | confirmed on full abstract: safety benchmark |
| R0761 | 2026 | RTLC - Research, Teach-to-Learn, Critique: A three-stage pro | M |  | ai | prompting recipe lifting LLM judge accuracy on JudgeBench |
| R0762 | 2026 | Reducing Hallucination in Multimodal Large Language Models t | E | E2 | rescreen | confirmed on full abstract: hallucination reduction via DPO |
| R0763 | 2026 | Margin-Adaptive Confidence Ranking for Reliable LLM Judgemen | I |  | ai | learned confidence estimator for Trust-or-Escalate style agreement guarantees |
| R0764 | 2026 | Fully Open Meditron: An Auditable Pipeline for Clinical LLMs | I |  | rescreen | changed: LLM-as-judge protocol calibrated against 204 human raters |
| R0765 | 2026 | Impact of prompt engineering on large language models for ri | I |  | ai | prompt engineering effect on LLM RoB accuracy vs reference |
| R0766 | 2026 | Research on an Evaluation and Optimization Model for Marxist | E | E2 | ai | dissemination evaluation model |
| R0767 | 2026 | Privacy Policy Enforcement Guardrails for Data-Sensitive Ret | E | E2 | rescreen | confirmed on full abstract: privacy guardrails |
| R0768 | 2026 | Conformal Selective Acting: Anytime-Valid Risk Control for R | I |  | ai | anytime-valid selective risk control for LLM deployments |
| R0769 | 2026 | Ensemble Conformal Predictor (EnCP): A New Conformal Predict | E | E1 | ai | conformal predictor robustness; general ML |
| R0770 | 2026 | Evaluating reasoning models for therapy recommendations in g | I |  | ai | LLM therapy recommendations evaluated by specialists and an LLM judge |
| R0771 | 2026 | Sequential Consensus for Multi-Agent LLM Debates: A Wald-SPR | M |  | ai | SPRT governor with LLM judge consensus score |
| R0772 | 2026 | Stochastic Sampling is Epistemically Shallow: The Dimensiona | I |  | ai | temperature variation vs model diversity in error structure |
| R0773 | 2026 | Supporting System Testing with a Multi-Agent LLM-based Frame | I |  | rescreen | changed: LLM judgments vs human evaluation kappa >= 0.72 |
| R0774 | 2026 | Time to REFLECT: Can We Trust LLM Judges for Evidence-based  | I |  | ai | meta-evaluation of LLM judges for deep research agents |
| R0775 | 2026 | Agentic Trading: When LLM Agents Meet Financial Markets | E | E4 | ai | survey |
| R0776 | 2026 | BalanceRAG: Joint Risk Calibration for Cascaded Retrieval-Au | I |  | ai | joint risk calibration for cascaded RAG with certified thresholds |
| R0777 | 2026 | Chain-of-Models: Cross-Model Auditing for Bias-Robust LLM Ju | I |  | ai | cross-model auditing of LLM judges; same vs different-family auditor |
| R0778 | 2026 | CriterAlign: Criterion-Centric Rationale Alignment for Code  | I |  | ai | rubric-based LLM judges for code preference vs human preference |
| R0779 | 2026 | Human Evaluation of Large Language Models: A Review and Prot | E | E4 | ai | review and conceptual framework |
| R0780 | 2026 | Pramana: A Protocol-Layer Treatment of Claim Verification in | E | E2 | ai | claim verification protocol format; no evaluation |
| R0781 | 2026 | Refusal Evaluation in Coding LLMs and Code Agents: A Systema | E | E4 | ai | systematic review of prompt corpora |
| R0782 | 2026 | Validating Large Language Models for Title-Abstract Screenin | I |  | ai | five LLMs vs gold standard for low-prevalence SR screening |
| R0783 | 2026 | Provable Joint Decontamination for Benchmarking Multiple Lar | E | E2 | rescreen | confirmed on full abstract: benchmark decontamination with conformal guarantees |
| R0784 | 2026 | Using a large language model as a third reviewer to augment  | I |  | ai | GPT-5 as third reviewer in dual human full-text screening |
| R0785 | 2026 | A Hybrid Delphi-Inspired Expert-LLM Workflow for Efficient E | I |  | ai | hybrid expert-LLM screening workflow accuracy |
| R0786 | 2026 | CausalGuard: Conformal Inference under Graph Uncertainty | E | E2 | rescreen | confirmed on full abstract: causal conformal inference |
| R0787 | 2026 | PACE: Two-Timescale Self-Evolution for Small Language Model  | E | E2 | ai | agent self-evolution |
| R0788 | 2026 | Ratchet: How Reliable Must an LLM Judge Be to Retire a Skill | I |  | ai | required LLM-judge reliability to retire skills; judge error rates |
| R0789 | 2026 | When AI Takes Sides on Questions of Faith: Persistent Asymme | E | E2 | ai | faith guidance asymmetries |
| R0790 | 2026 | Do Image-Text Metrics Respect Semantic Invariances? | M |  | ai | invariance probe of image-text evaluators incl. LLM judge |
| R0791 | 2026 | Who judges the judges? Governance from metrics: a runtime fr | I |  | rescreen | changed: regulatory LLM judges agreement 51.5-69.1% vs annotated ground truth |
| R0792 | 2026 | Trust but Verify: Prover-Verifier Deliberation for Selective | I |  | ai | prover-verifier deliberation for selective prediction |
| R0793 | 2026 | Turning Bias into Bugs: Bandit-Guided Style Manipulation Att | I |  | ai | adversarial style manipulation of LLM judges |
| R0794 | 2026 | A Retrieval-Augmented Generation Information System for the  | E | E2 | ai | RAG information system |
| R0795 | 2026 | A Tertiary Review of Large Language Model-Based Code Generat | E | E4 | ai | tertiary review |
| R0796 | 2026 | A Two-Phase Stability Study of LLM Judges and Bar Council Ex | I |  | ai | stability of LLM judges vs bar examiners |
| R0797 | 2026 | Agreement Metrics for LLM-as-Judge Evaluation: What to Repor | I |  | ai | agreement metrics for LLM-as-judge validation |
| R0798 | 2026 | BC Protocol: Structured Dual-Expert Dialogue for Eliciting H | E | E2 | rescreen | confirmed on full abstract: data elicitation protocol |
| R0799 | 2026 | LLM-as-a-Reviewer: Benchmarking Their Ability, Divergence, a | I |  | ai | LLM-as-reviewer calibration and divergence from human reviewers |
| R0800 | 2026 | CiteCheck: Retrieval-Grounded Detection of LLM Citation Hall | I |  | ai | LLM verifier for citation hallucinations benchmarked |
| R0801 | 2026 | Lost in the Evidence? Reproducing Document Position and Cont | E | E2 | rescreen | confirmed on full abstract: RAG reproducibility study |
| R0802 | 2026 | Multi-Stakeholder LLM Alignment: Decomposing Estimation from | M |  | ai | multi-stakeholder LLM judge weighting noise |
| R0803 | 2026 | Tournament-GRPO: Group-Wise Tournament Rewards for Reinforce | E | E2 | ai | RL reward design |
| R0804 | 2026 | Better Accuracies, Worse Reasoning: A Step-Level Audit of Me | M |  | rescreen | changed: LLM-judge step audit reproduced by blinded clinical expert audit |
| R0805 | 2026 | Beyond Recall: Behavioral Specification as an Interpretive L | M |  | adjudicated | calibrated 5-judge panel; validation needs full text |
| R0806 | 2026 | Calibrating Conservatism for Scalable Oversight | M |  | ai | calibrated collective oversight for agents with guarantees |
| R0807 | 2026 | Evaluation of ChatGPT-5-generated surgical literature: the a | E | E2 | rescreen | confirmed on full abstract: ChatGPT-generated review accuracy (generation) |
| R0808 | 2026 | Patient-Facing Radiology Communication with LLMs: Calibratio | I |  | ai | LLM confidence miscalibration in radiology explanations vs accuracy |
| R0809 | 2026 | Reward Bias Substitution: Single-Axis Bias Mitigations Redir | E | E2 | rescreen | confirmed on full abstract: reward-model bias mitigation |
| R0810 | 2026 | Semi-Supervised Hypothesis Testing by Betting on Predictions | E | E1 | ai | semi-supervised testing by betting (general) |
| R0811 | 2026 | Towards Reliable Multilingual LLMs-as-a-Judge: An Empirical  | I |  | ai | multilingual LLM-as-judge reliability study |
| R0812 | 2026 | ActTraitBench: Quantifying the Knowledge-Decision Gap in Lar | M |  | ai | human-grounded validation of persona behavior; calibration of LLM evaluation |
| R0813 | 2026 | COFT: Counterfactual-Conformal Decoding for Fair Chain-of-Th | E | E2 | ai | conformal fair decoding; generation not judgment |
| R0814 | 2026 | Conformal Certification of Reasoning Trace Prefixes | I |  | ai | conformal certification of reasoning trace prefixes |
| R0815 | 2026 | Nine Judges, Two Effective Votes: Correlated Errors Undermin | I |  | ai | nine judges give two effective votes; correlated errors in LLM panels |
| R0816 | 2026 | Personalized Turn-Level User Conversation Satisfaction Bench | I |  | ai | personalized satisfaction evaluator meta-evaluated vs human annotations |
| R0817 | 2026 | Prediction-Powered Inference Across Many Tasks for AI Evalua | I |  | ai | PPI across many tasks for AI evaluation |
| R0818 | 2026 | Towards Automating Articles Screening Processes Using Chain- | M |  | ai | CoT LLM PIO summarization for screening with human-in-the-loop |
| R0819 | 2026 | Cost-Effective Automated Judging of Natural-Language Mathema | I |  | ai | cheap judges vs frontier agreement with human proof grades |
| R0820 | 2026 | Design and Evaluation of Multi-Agent AI Oracle Systems for P | I |  | ai | multi-agent LLM oracles vs single model on resolved questions |
| R0821 | 2026 | Industrializing Prediction-Powered Inference: The GLIDE Libr | I |  | ai | PPI library for debiased LLM-as-judge estimates |
| R0822 | 2026 | Item Response Scaling Laws: A Measurement Theory Approach fo | E | E2 | rescreen | confirmed on full abstract: scaling-law estimation |
| R0823 | 2026 | LLM-FACETS: A Privacy-Preserving Framework for Evaluating LL | E | E2 | rescreen | confirmed on full abstract: auditing framework tool |
| R0824 | 2026 | PReMISE: Policy Rubrics as Measurement Specifications for LL | I |  | ai | rubrics as measurement specs audited for judge reliability vs human preferences |
| R0825 | 2026 | Using Elicit AI research assistant for data extraction in sy | I |  | ai | Elicit data extraction vs human gold standard |
| R0826 | 2026 | Evaluating Elicit’s systematic reviews workflow in an umbrel | I |  | ai | Elicit SR workflow vs traditional review |
| R0827 | 2026 | Towards Lightweight Reliability: Using Soft Prompts for Hall | E | E2 | rescreen | confirmed on full abstract: hallucination mitigation via soft prompts |
| R0828 | 2026 | A Finite-Calibration Regime Map for LLM Judge Panels | I |  | ai | finite-calibration regime map for LLM judge panels |
| R0829 | 2026 | FinCom: A Financial Multi-Agent Demo with Disagree-or-Commit | E | E2 | rescreen | confirmed on full abstract: financial multi-agent demo |
| R0830 | 2026 | From Outliers to Errors: Auditing Pali-to-English LLM Transl | M |  | ai | triage signal for LLM translation errors with multi-reference adjudication |
| R0831 | 2026 | TukaBench: A Culturally Grounded Jailbreak Benchmark for Afr | I |  | rescreen | changed: judge-human agreement drops in low-resource languages |
| R0832 | 2026 | A Comparative Study on the Financial Term Comprehension Capa | E | E2 | ai | financial term comprehension |
| R0833 | 2026 | An LLM-Assisted Framework for Translating Natural Language P | E | E2 | ai | policy-to-rule translation |
| R0834 | 2026 | BADGER: Bridging Agentic and Deterministic Evaluation for Ge | M |  | ai | enterprise evaluation framework calibrated against expert judgment |
| R0835 | 2026 | Benchmarking LLM-as-a-Judge for Long-Form Output Evaluation | I |  | ai | meta-evaluation of LLM judges for long-form outputs |
| R0836 | 2026 | Benchmarking a Local Schema-Constrained Large Language Model | I |  | ai | local LLM screening pipeline benchmarked against three SRs |
| R0837 | 2026 | CARTE: A Benchmark for Mapping Language Model Knowledge Acro | E | E2 | rescreen | confirmed on full abstract: regional knowledge benchmark |
| R0838 | 2026 | Does Compression Preserve Uncertainty? A Unified Benchmark f | I |  | ai | conformal benchmark of uncertainty in compressed LLMs |
| R0839 | 2026 | EduTrack: An Outcome-Based Assessment Management System with | M |  | rescreen | changed: judge models calibrated against human annotations before use |
| R0840 | 2026 | From Confident Closing to Silent Failure: Characterizing Fal | I |  | ai | LLM judges fail to detect false success in agents vs ground truth |
| R0841 | 2026 | Multimodal Vision-Language Models for High- Stakes Decision  | M |  | ai | risk-conscious VLM decision making with selective prediction |
| R0842 | 2026 | Perioperative Risk Stratification with AI-Powered Chatbots:  | E | E4 | ai | systematic review and meta-analysis |
| R0843 | 2026 | RACER: Risk-Aware Conformal Expert Routing for Efficient and | I |  | rescreen | changed: conformal risk-controlled routing with selective risk guarantees under shift (LLM factuality) |
| R0844 | 2026 | The Ghost Annotator: a Framework to Explore Human Label Vari | I |  | ai | conformal prediction to model LLM vs human annotator variation |
| R0845 | 2026 | The Role of Ambiguity in Error Prediction via Uncertainty Qu | I |  | ai | error prediction via UQ disentangling ambiguity |
| R0846 | 2026 | The Role of Artificial Intelligence Chatbots in Chronic Dise | E | E4 | ai | systematic review |
| R0847 | 2026 | Transforming Systematic Reviews: Evaluating a Fine-Tuned Lar | I |  | ai | fine-tuned LLM abstract screening vs two experts |
| R0848 | 2026 | Trends in the use of adult-specific preference-weighted heal | E | E4 | ai | protocol without results |
| R0849 | 2026 | Understanding uncertainty in large language model prediction | I |  | ai | conformal prediction for LLM mortality predictions |
| R0850 | 2026 | The Geometry of LLM-as-Judge: Why Inter-LLM Consensus Is Not | I |  | ai | inter-LLM consensus vs human alignment geometric test |
| R0851 | 2026 | The Saturation Trap and the Subjectivity of Intervention Tim | I |  | ai | LLM-as-judge vs human-annotated intervention points |
| R0852 | 2026 | Trustworthy Deep Learning for Cybersecurity: A Structured Re | E | E4 | ai | structured review |
| R0853 | 2026 | Audited large language model triage for systematic review sc | I |  | ai | audited LLM triage for SR screening; sensitivity CIs; prospective deployment |
| R0854 | 2026 | Stability vs. Manipulability: Evaluating Robustness Under Po | I |  | ai | post-decision manipulability of LLM judges |
| R0855 | 2026 | Statistically Reliable LLM-Based Ranking Evaluation via Pred | I |  | ai | prediction-powered inference with LLM judgments + human labels |
| R0856 | 2026 | TeleSWEBench: A Commit-Driven Benchmark for Evaluating LLM-P | E | E2 | ai | telecom SWE benchmark |
| R0857 | 2026 | EDIT: Evidence-Diagnosed Intervention Training for Rule-Fait | I |  | ai | rubric-faithful LLM grading evaluated vs marks |
| R0858 | 2026 | Scaffold, Not Vocabulary? A Controlled, Two-Tier, Pre-Regist | M |  | ai | pre-registered ablation probing LLM-as-judge validity |
| R0859 | 2026 | Cherry-pick Override: LLM Judges Under-use the Non-Direction | I |  | ai | LLM judges under-use non-directional verdicts in fact verification |
| R0860 | 2026 | Cutting LLM Evaluation Costs with SySRs: A Bandit Algorithm  | E | E2 | rescreen | confirmed on full abstract: efficient model selection bandit |
| R0861 | 2026 | On the Shoulders of Giants: Empowering Automated Smart Contr | M |  | rescreen | changed: LLM-as-judge QA of extraction with manual assessment kappa 0.88 |
| R0862 | 2026 | Safety is Contextual, LLM-Judges Are Not: Navigating the Rig | I |  | ai | LLM safety judges rigid priors; steerability to safety definitions |
| R0863 | 2026 | Sycophantic Praise: Evaluating Excessive Praise in Language  | I |  | ai | sycophantic praise framework vs human annotations beats generic judges |
| R0864 | 2026 | Beyond Injection Detection: A Positive-Security Prompt Firew | E | E2 | rescreen | confirmed on full abstract: prompt firewall |
| R0865 | 2026 | The Governance of Human-LLM Interaction: Safety Gating, Civi | M |  | rescreen | changed: human-calibrated LLM judge scoring replies |
| R0866 | 2026 | Building Customer Support AI Agents at 100M-User Scale: An E | M |  | rescreen | changed: LLM judge evaluation with measured inter-rater agreement |
| R0867 | 2026 | PIPE-Cypher: Automatic Enterprise Benchmark Generation for T | I |  | rescreen | changed: local LLM judge behaviour calibrated with human labels |
| R0868 | 2026 | CARE: A Conformal Safety Layer for Medical Summarization | I |  | ai | conformal safety layer for medical summarization flags |
| R0869 | 2026 | ComplexConstraints and Beyond: Expert Rubrics for RLVR | M |  | ai | expert rubrics with LLM-judge calibration for RLVR |
| R0870 | 2026 | Density Ridge Selective Prediction for LLM and VLM Hallucina | I |  | ai | selective prediction for hallucination detection under label scarcity |
| R0871 | 2026 | Toward Responsible and Privacy-Preserving Generation of Inpa | M |  | rescreen | changed: LLM-as-judge alongside blinded physician assessment |
| R0872 | 2026 | Agentic Generative AI for Methodology-Grounded Modelling fro | I |  | rescreen | changed: LLM judge with human agreement validation |
| R0873 | 2026 | Catching One in Five: LLM-as-Judge Blind Spots in Production | I |  | ai | LLM judge recall of real defects vs exhaustive human review |
| R0874 | 2026 | Comparing supervised machine learning and large language mod | I |  | ai | supervised ML vs LLM title-abstract screening on labeled data |
| R0875 | 2026 | Constrained Semantic Decompression in LLMs through Persian P | M |  | rescreen | consistency fix (rule v1.4): human-calibrated LLM-as-a-judge |
| R0876 | 2026 | Measuring Semantic Progress in Multi-turn Dialogue via Infor | M |  | rescreen | changed: LLM judges as baselines compared on agreement with human judgments |
| R0877 | 2026 | OCELOT: Inference-Leakage Budgets for Privacy-Preserving LLM | E | E2 | ai | privacy leakage budgets for agents |
| R0878 | 2026 | ARMOR-MAD: Adaptive Routing for Heterogeneous Multi-Agent De | E | E2 | rescreen | confirmed on full abstract: multi-agent debate for reasoning accuracy; no certification of judgments |
| R0879 | 2026 | EconCSLib: AI-Assisted Lean Formalization for Economics & Co | E | E2 | ai | Lean formalization workflow |
| R0880 | 2026 | From Uncertain Judgments to Calibrated Rankings: Conformal E | I |  | ai | conformal Elo from uncertain LLM judgments vs human |
| R0881 | 2026 | Closing the Reflection Gap: A Free Calibration Bonus for Age | M |  | ai | agent self-assessment calibration bonus in RL |
| R0882 | 2026 | Development and Multireader Evaluation of Radiological RAG-S | M |  | rescreen | changed: LLM-as-judge metrics alongside 16-radiologist evaluation |
| R0883 | 2026 | Does the Judge Prefer English? Evaluating Language-Switching | I |  | ai | language-switching invariance of LLM judges |
| R0884 | 2026 | Using full agreement across multiple large language models f | I |  | ai | full agreement across three LLM families for SR screening |
| R0885 | 2026 | Calibrated Triage, Not Autonomy: Confidence Estimation for M | I |  | ai | confidence estimation for medical VLM safe deferral |
| R0886 | 2026 | A Pilot Project Leveraging Large Language Models for Automat | I |  | ai | LLM screening and variable extraction vs manual |
| R0887 | 2026 | Focus When Necessary: Adaptive Routing and Collaborative Gro | E | E2 | rescreen | confirmed on full abstract: visual grounding |
| R0888 | 2026 | Look Again Before You Abstain:Budgeted Conformal Evidence Ac | I |  | ai | budgeted conformal evidence acquisition for VLM claims |
| R0889 | 2026 | Selection Without Signal, Recovery Through Expression: A Mea | M |  | rescreen | changed: distribution-free do-no-harm bound for post-hoc verification operators |
| R0890 | 2026 | TimeVista: Exploring and Exploiting Vision-Language Models a | M |  | ai | VLM judges for time series forecasting vs human preference |
| R0891 | 2026 | RubricsTree: Scalable and Evolving Open-Ended Evaluation of  | M |  | ai | rubric framework to align LLM judges with physicians; validation likely |
| R0892 | 2026 | Surrogate Assisted Pedestrian Protection Design via a Founda | E | E2 | rescreen | confirmed on full abstract: engineering workflow |
| R0893 | 2026 | The Consistency Dilemma in LLMs: Generator-Evaluator Agreeme | I |  | ai | generator-evaluator self-consistency vs physician-validated mistakes |
| R0894 | 2026 | Understanding LLMs in Title-Abstract Screening: From Disagre | I |  | ai | LLM-human screening disagreements qualitative analysis (kappa 0.52-0.77) |
| R0895 | 2026 | EARS: Explanatory Abstention for Reliable Sub-Agent Modeling | M |  | ai | explanatory abstention for sub-agents |
| R0896 | 2026 | REFLECTIVE-TIAB: cost-effective prompt optimization for larg | I |  | ai | LLM title/abstract screening vs gold standard with FN-penalising loss |
| R0897 | 2026 | A selective deep learning framework for pressure injury stag | E | E1 | ai | CNN classifier selective prediction; not LLM |
| R0898 | 2026 | OATS-RS: Ontology-Aware Adaptive and Selective Zero-Shot Sce | E | E2 | rescreen | confirmed on full abstract: remote sensing classification |
| R0899 | 2026 | Translation readiness of model-based synthetic tabular data  | E | E4 | ai | systematic review (LLM screening as method only) |
| R0900 | 2026 | Can a Model Catch Its Own Hallucinations for Free?: Label-Fr | I |  | ai | label-free doubt signals for abstention vs labelled training |
| R0901 | 2026 | Counsel: A Meta-Evaluation Dataset for Agentic Tasks | I |  | ai | meta-evaluation dataset for LLM-judge critiques of agent trajectories |
| R0902 | 2026 | SCOPE: Sequential Conformal Probing for Reliable OOD Rejecti | E | E2 | ai | OOD rejection for LLM services; not judgments |
| R0903 | 2026 | Can large language models generate exam questions comparable | E | E4 | ai | systematic review and meta-analysis |
| R0904 | 2026 | Libretto: Giving LLM Agents a Sense of Musical Structure | E | E2 | ai | music generation |
| R0905 | 2026 | Closing the screening gap but not the writing gap: a two-top | I |  | ai | LLM screening vs manual review in hepatology SRs |
| R0906 | 2026 | Maestro Order: A Model-Agnostic Orchestration Harness | M |  | ai | orchestration harness with verifier ensemble whose discrimination is measured |
| R0907 | 2026 | RIPE-II: Retrieval In-Place Poisoning Evaluation with Indire | E | E2 | rescreen | confirmed on full abstract: RAG prompt-injection evaluation |
| R0908 | 2026 | Toward Safe LLM Agents: A Survey of Specification, Verificat | E | E4 | ai | systematic review |
| R0909 | 2026 | Towards Spec Learning: Inference-Time Alignment from Prefere | E | E2 | ai | inference-time spec learning |
| R0910 | 2026 | Artificial intelligence for detection and segmentation of ac | E | E4 | ai | systematic review |
| R0911 | 2026 | Beyond Logprobs: A Multi-Signal Confidence Engine for LLM-Ba | I |  | ai | confidence engine for LLM field extraction deferral |
| R0912 | 2026 | Clinical accuracy and applications of large language models  | E | E4 | ai | systematic review |
| R0913 | 2026 | Generative artificial intelligence in exercise and physical  | E | E4 | ai | systematic review |
| R0914 | 2026 | Hitting a Moving Target: Test-Time Adaptation for AI Text De | E | E2 | ai | AI text detection adaptation |
| R0915 | 2026 | ParaPairAudioBench: Paralinguistic Pairwise Audio Benchmark  | I |  | ai | audio LLM judges vs human with calibration failures |
| R0916 | 2026 | To Isolate or to Score? Model-Adaptive Assessment for Cost-E | E | E2 | ai | multi-agent RAG assessment efficiency |
| R0917 | 2026 | Uncertainty-aware reinforcement learning for chemical langua | E | E2 | rescreen | confirmed on full abstract: chemical LM RL |
| R0918 | 2026 | Edges Before Embeddings: A Confidence-Aware Blur Gate for Vi | E | E1 | ai | image blur gate; not LLM |
| R0919 | 2026 | How Reliable Is Your Jailbreak Judge? Calibration and Advers | I |  | ai | jailbreak judge calibration vs human labels and adversarial robustness |
| R0920 | 2026 | Uncertainty Quantification for Computer-Use Agents: A Benchm | I |  | ai | UQ benchmark for computer-use agents (rejection/calibration) |
| R0921 | 2026 | Ask, Don't Judge: Binary Questions for Interpretable LLM Eva | M |  | ai | binary-question evaluation with calibrated scores |
| R0922 | 2026 | Automated bias blind spots: Examining stereotype association | I |  | ai | bias blind spots in VLM-as-a-judge |
| R0923 | 2026 | Preference Optimization Drives Monoculture in LLM Prediction | I |  | ai | error correlation among LLM forecasting agents; effective independent forecasters |
| R0924 | 2026 | When Does Combining Language Models Help? A Co-Failure Ceili | I |  | ai | co-failure ceiling across 67 models with Clopper-Pearson certificate |
| R0925 | 2026 | MultModLM: A multi-modal benchmark for Large-Language Model  | I |  | rescreen | changed: LLM evaluators near-zero agreement with human raters |
| R0926 | 2026 | Reproducing FACTER: Fairness via Conformal Thresholding and  | M |  | ai | reproducing conformal fairness thresholding for LLM recommendation |
| R0927 | 2026 | When Can Conformal Risk Control Certify LLM Outputs? Bounds, | I |  | ai | when conformal risk control can certify structured LLM outputs |
| R0928 | 2026 | mamabench and mamaretrieval: Benchmarks for Evaluating Medic | E | E2 | rescreen | confirmed on full abstract: medical RAG benchmark |
| R0929 | 2026 | Are We Measuring Strategy or Phrasing? The Gap Between Surfa | M |  | rescreen | consistency fix (rule v1.4): human-calibrated LLM judge framework |
| R0930 | 2026 | Can LLM-as-a-Judge Reliably Verify Rubrics in Agentic Scenar | I |  | ai | meta-evaluation of LLM-as-judge rubric verification in agentic scenarios |
| R0931 | 2026 | Exploratory Evaluation of Large Language Models for Reducing | I |  | ai | LLM multilingual screening bias vs English benchmark |
| R0932 | 2026 | MCP Server Architecture Patterns for LLM-Integrated Applicat | E | E2 | rescreen | confirmed on full abstract: MCP architecture patterns |
| R0933 | 2026 | Uncertainty-Aware Generation and Decision-Making Under Ambig | I |  | rescreen | changed: conformal guarantees over LLM review scores (automatic peer review) |
| R0934 | 2026 | Beyond Compilation: Evaluating Faithful Natural-Language-to- | I |  | ai | two-family LLM judge agreement with human majority for formalization faithfulness |
| R0935 | 2026 | CSTrader: A Testbed for Language-Grounded Trading in a Commu | E | E2 | ai | trading testbed |
| R0936 | 2026 | Certified Speculative Execution for Untrusted AI Agents | I |  | adjudicated | conformally calibrated gate over LLM agent outputs with guarantees |
| R0937 | 2026 | Exploring the Capabilities of Generative AI in Supporting Di | I |  | ai | ChatGPT vs SVM for DTA review study identification |
| R0938 | 2026 | Xiaomi-GUI-0 Technical Report | E | E2 | ai | GUI agent report |
| R0939 | 2026 | A Governance-Orchestrated IoT-to-LLM Pipeline for Smart Tour | E | E2 | ai | IoT governance pipeline |
| R0940 | 2026 | A Resource-Aware Selectively Agentic Framework for A-Share T | E | E2 | ai | trading framework |
| R0941 | 2026 | Accuracy of Large Language Models in Extracting Literature F | I |  | ai | LLM literature feature extraction diagnostic accuracy vs reference |
| R0942 | 2026 | Artificial Intelligence in Systematic Reviews and Meta-Analy | E | E4 | ai | narrative review |
| R0943 | 2026 | Discovering and Repairing Blind Spots in LLM-as-a-Judge Eval | I |  | ai | human-LLM disagreement to repair judge blind spots |
| R0944 | 2026 | Evaluating Large Language Model Raters for German Open-Respo | I |  | ai | LLM raters vs physician annotations: agreement |
| R0945 | 2026 | Eye-Tracking and Borderline Personality Disorder: A Systemat | E | E4 | ai | systematic review |
| R0946 | 2026 | From API to Action: A Multi-Model Comparison of OpenAI, Anth | I |  | ai | multi-LLM clinical trial data extraction with inter-model kappa |
| R0947 | 2026 | Generative Artificial Intelligence in Hip and Knee Arthropla | E | E4 | ai | systematic review |
| R0948 | 2026 | HaloGuard: A Practical Hybrid Framework for Hallucination De | I |  | ai | multi-judge consensus and calibration for RAG hallucination detection |
| R0949 | 2026 | Improving Trustworthiness in Visual Question Answering Via Q | M |  | ai | CLIP-based verifier for VLM answers; post-hoc reliability |
| R0950 | 2026 | LLM-Trader: An Event-Driven Automated Quantitative Trading A | E | E2 | ai | LLM trading agent |
| R0951 | 2026 | LitReview Arena: Evaluating Literature Review Agents with Ba | M |  | ai | literature review agents evaluated by experts; automatic evaluator alignment? |
| R0952 | 2026 | RAG-AMC: A Risk Control Framework for Key Information Extrac | M |  | ai | multi-model competition with weighted scoring for extraction |
| R0953 | 2026 | Retrieval-augmented generation for medication safety: A case | I |  | ai | LLM-as-judge agreement with clinical expert judgments |
| R0954 | 2026 | SecReviewAgent: Context-Aware Security Review of Infrastruct | E | E2 | ai | IaC security review agent |
| R0955 | 2026 | The Use of Generative Artificial Intelligence in Systematic  | E | E4 | ai | rapid review |
| R0956 | 2026 | OmniPilot: An Uncertainty-Aware LLM Inference Advisor for He | E | E2 | rescreen | confirmed on full abstract: inference advisor |
| R0957 | 2026 | Online Safety Monitoring for LLMs | I |  | ai | online safety monitor with verifier signal threshold via risk control |
| R0958 | 2026 | A Scalable Approach to Evaluating Moral Sensitivity in LLMs | M |  | ai | scalable moral sensitivity evaluation avoiding LLM judge |
| R0959 | 2026 | Evaluating the Evaluator: LLM Evaluators for Patient-Facing  | I |  | ai | LLM evaluator vs five clinicians for patient-facing agent |
| R0960 | 2026 | Qualitative Analysis of Discrepancy Patterns Between Large L | I |  | ai | discrepancy patterns between LLMs and human reviewers in screening |
| R0961 | 2026 | Auto: The AGI Compiler | E | E2 | rescreen | confirmed on full abstract: agent compiler with conformal guards; not judgment certification |
| R0962 | 2026 | LLM-as-a-Tutor: Policy-Aware Prompt Adaptation for Non-Verif | E | E2 | rescreen | confirmed on full abstract: RL prompt adaptation |
| R0963 | 2026 | Risk-Constrained Freshness-Aware Semantic Caching for Open-W | M |  | rescreen | changed: LLM-judge evaluation of answer-affecting staleness |
| R0964 | 2026 | Uncertainty-Aware Abstention in Large Language Models with P | I |  | ai | abstention with provable error-rate guarantees for LLM QA |
| R0965 | 2026 | BatteryLake: Agentic, Physics-Grounded Curation of Heterogen | M |  | rescreen | changed: LLM extraction verification framed as selective prediction with human in the loop |
| R0966 | 2026 | LLM-as-a-Verifier: A General-Purpose Verification Framework | I |  | ai | LLM-as-a-verifier continuous scores; verification accuracy |
| R0967 | 2026 | Estimating Uncertainty from Reasoning: A Large-Scale Study o | I |  | ai | uncertainty estimation for abstention across 22 languages |
| R0968 | 2026 | Healthier LLMs: Retrieval-Augmented Generation for Public He | I |  | rescreen | changed: rubric LLM judge validated against dual human annotations |
| R0969 | 2026 | How Much Does Correctness Cost? Budgeted Placement of Strong | E | E2 | ai | oracle placement in agent swarm consensus (theory) |
| R0970 | 2026 | Safe Operation in Clean Energy: A Knowledge-Enhanced Generat | E | E2 | rescreen | confirmed on full abstract: robot grasping |
| R0971 | 2026 | What Predicts Correctness in Text-to-SQL? A Selective-Predic | I |  | ai | selective prediction for text-to-SQL incl. LLM judge verification |
| R0972 | 2026 | A large language model-assisted workflow for generating a li | I |  | ai | LLM auto-labeller for living evidence base vs human reviewers |
| R0973 | 2026 | Perioperative corticosteroids and pancreatic surgery outcome | E | E4 | ai | systematic review with AI cross-validation as aside |
| R0974 | 2026 | Persona Cartography: Charting Language Model Personality Tra | M |  | rescreen | consistency fix (rule v1.4): judge calibrated against human-validated panel |
| R0975 | 2026 | ScopeJudge: Cost-Aware Pre-Execution Gating for Offensive Se | M |  | ai | pre-execution LLM judge gating with cost-aware evaluation |
| R0976 | 2026 | Do You Need a Frontier Model as a Citation Verifier? Benchma | I |  | ai | rubric LLM citation verifiers vs gold labels |
| R0977 | 2026 | Evaluating large language model performance in Risk of Bias  | I |  | ai | ChatGPT-o3 RoB 2 vs original authors and masked human panel |
| R0978 | 2026 | Grounded Event Extraction from SEC 8-K Filings with a Fine-G | M |  | ai | LLM event tagging with reliability shown; human validation unclear |
| R0979 | 2026 | Applications of Large Language Models in Ovarian Cancer Mana | E | E4 | ai | protocol |
| R0980 | 2026 | Artificial Intelligence for Evidence Synthesis of Emerging B | M |  | ai | AI-assisted SR of biologics; may report AI vs human agreement |
| R0981 | 2026 | Evaluating and Guarding Citation Faithfulness in Agentic Sci | I |  | ai | reliability of citation-faithfulness verifiers; negative agreement 0.27-0.30 |
| R0982 | 2026 | From LLM narratives to parameterized cooperation policies in | E | E2 | rescreen | confirmed on full abstract: influence policies |
| R0983 | 2026 | Symbolic Logic Validation of LLM Interactions in Critical Sy | E | E2 | ai | symbolic validation of LLM I/O |
| R0984 | 2026 | AgentAbstain: Do LLM Agents Know When Not to Act? | M |  | ai | agentic abstention benchmark (calibrated abstain) |
| R0985 | 2026 | CAFE: A Compound-AI Factorial Evaluation Framework | M |  | ai | factorial evaluation with LLM judge plus human raters; judge reliability unclear |
| R0986 | 2026 | Enhancing semantic and risk controllability in safety-critic | E | E2 | ai | scenario generation |
| R0987 | 2026 | Eval-Pair Matrix: Answer-Paired Meta-Evaluation of LLM Judge | I |  | ai | answer-paired meta-evaluation of LLM judges incl. self-leniency |
| R0988 | 2026 | From Checker to Forecaster: Code-Owned Evaluation of Model-G | I |  | rescreen | changed: blind vs identity-exposed LLM judge AUC vs delayed ground truth |
| R0989 | 2026 | Certified Domain Consistency for Multi-Domain Retrieval: Lab | I |  | ai | conformal risk control for per-domain retrieval contamination |
| R0990 | 2026 | LLM Judges Can Be Too Generous When There Is No Reference An | I |  | ai | calibration and sensitivity experiments on LLM judges without reference |
| R0991 | 2026 | Auditing Protocol-Level Shortcuts in Large Audio Language Mo | I |  | ai | protocol-level shortcuts in audio LLM judges |
| R0992 | 2026 | Confidence vs. Competence: Misalignment in Judgment and Perf | I |  | ai | agent self-assessment vs human judgments and performance |
| R0993 | 2026 | Beyond Memory Leaderboards: Evaluating Scientific Memory as  | I |  | rescreen | changed: multi-judge and human side-by-side calibration of LLM judge rankings |
| R0994 | 2026 | Though Language Models Err While They Strive: Conformal Pred | I |  | ai | graph-structured conformal prediction for scientific reasoning validity |
| R0995 | 2026 | Auto-Judge: A Cross-Task Benchmark for Comparing LLM Judges  | I |  | ai | Auto-Judge resource for meta-evaluating LLM judges vs human |
| R0996 | 2026 | EduPanel: A Three-Agent LLM Judge for Teaching Videos - Reli | I |  | ai | three-agent LLM judge reliability vs human experts and trust calibration |
| R0997 | 2026 | Judge-dependent safety gains and model-specific helpfulness  | I |  | ai | judge-dependent safety gains: scoring judge changes conclusions |
| R0998 | 2026 | Zero Hallucination, by Construction: Hallucination-Aware Lay | M |  | ai | layered hallucination oversight; faithfulness judge evaluation unclear |
| R0999 | 2026 | CodeRescue: Budget-Calibrated Recovery Routing for Coding Ag | E | E2 | rescreen | confirmed on full abstract: coding agent routing |
| R1000 | 2026 | Evaluating medical AI under missing information: same-provid | I |  | ai | same-provider judges vs clinician reference change apparent safety |
| R1001 | 2026 | SFGA: A Statistics-First Gating Architecture with Adjudicati | M |  | rescreen | changed: gate with adjudicative escalation; judge bias diagnostics |
| R1002 | 2026 | Automating Multilingual Patent Intelligence Monitoring with  | E | E2 | rescreen | confirmed on full abstract: patent workflow case study |
| R1003 | 2026 | Beyond WER: Entity and Disfluency Recall in Accented Convers | I |  | rescreen | consistency fix (rule v1.4): judge validated 83.8% agreement on 210 human-labelled samples |
| R1004 | 2026 | Harnessing Disagreement: Detecting Correlated Agreement Blin | E | E1 | ai | correlated agreement blindness in non-LLM ensembles (RF/kNN) |
| R1005 | 2026 | Multi-Axial Analysis of Clinical Reasoning in Large Language | M |  | ai | inter-verifier disagreement in clinical reasoning evaluation (no abstract) |
| R1006 | 2026 | Robust Conformal Intrusion Detection via Traffic-Aware Calib | I |  | ai | traffic-aware conformal prediction for LLM intrusion detection under attack |
| R1007 | 2026 | Clinical Text De-Identification Beyond PHI Detection: A Scop | E | E4 | ai | scoping review |
| R1008 | 2026 | Printed but not benchmarkable: most building-decarbonisation | M |  | rescreen | changed: LLM extraction tool reliability tested (tail truncated) |
| R1009 | 2026 | Search-G1: Co-Evolving Representation-Based Rewards for Sele | E | E2 | rescreen | confirmed on full abstract: search agent reward design |
| R1010 | 2026 | Two Views, One Voice: Evidence-Grounded Conversational Music | E | E2 | ai | music recommender |
| R1011 | 2026 | WuYuEval: A Multi-Level Benchmark for Large Language Models  | M |  | rescreen | changed: anchor-calibrated LLM-as-judge scoring |
| R1012 | 2026 | Performance of large language models on screening titles and | I |  | ai | local LLMs screening Cochrane urology reviews |
| R1013 | 2026 | Beyond Aggregate Risk: Role-Stratified Conformal Risk Contro | I |  | ai | role-stratified conformal risk control for tool-call fields |
| R1014 | 2026 | Conformal Cascade: Distribution-Free Accuracy Guarantees for | I |  | ai | conformal cascade with distribution-free accuracy guarantees |
| R1015 | 2026 | FinAbstain: Uncertainty-Calibrated Multimodal RAG for Select | M |  | ai | selective financial forecasting with calibrated abstention |
| R1016 | 2026 | Hierarchical Group-Conditional Conformal Risk Control for Se | I |  | ai | group-conditional conformal risk control for selective prediction |
| R1017 | 2026 | State-dependent error correlations shape voting thresholds i | I |  | ai | state-dependent error correlations in committees of LLM voters |
| R1018 | 2026 | Generative artificial intelligence and large language models | E | E4 | ai | scoping review |
| R1019 | 2026 | How Far Can Sub-3B Open Language Models Go in Zero-Shot Essa | I |  | ai | small LLM zero-shot essay scoring vs human scores with CIs |
| R1020 | 2026 | AWARE-FX: An Auditable Knowledge-Guided AI System for Measur | E | E1 | ai | disclosure measurement system; not LLM judge |
| R1021 | 2026 | Can Large Language Models Resolve Real Java Merge Conflicts? | I |  | ai | calibrated LLM-as-judge for merge conflict resolutions |
| R1022 | 2026 | Evaluating and Pricing Advertisements in AI-Generated Respon | I |  | rescreen | changed: distilled evaluator agrees with human preference 86% rising with confidence |
| R1023 | 2026 | Mitigating Class-Tail Undercoverage in Medical Vision-Langua | I |  | ai | conformal deferral for medical VLMs under clinical shift |
| R1024 | 2026 | Share the Judge, Learn the Deferral: Where Specialization He | I |  | ai | judge specialization vs deferral with error-bound coverage |
| R1025 | 2026 | Uncertainty quantification for trustworthy deep learning: Me | E | E4 | ai | survey of UQ |
| R1026 | 2026 | Agentic Payments Observatory: A Unified Framework for Linkin | E | E2 | rescreen | confirmed on full abstract: agentic payments framework |
| R1027 | 2026 | Sixteen models, fewer than two voices: measuring ensemble di | I |  | ai | ensemble dispersion of 16 models gives fewer than two voices |
| R1028 | 2026 | TRACER-AI: A Multi-Layer Explainable Framework for Prompt In | E | E2 | ai | agent security framework |
| R1029 | 2026 | A Self-Controlled Benchmark of Retrieval-Augmented Generatio | M |  | ai | RAG LLM clinical answers rated; judge use unclear |
| R1030 | 2026 | Arbiter: Unifying Executable Verification and Semantic Asses | I |  | ai | hybrid verification judge meta-evaluated vs reference judgments |
| R1031 | 2026 | Artificial intelligence-driven study selection in systematic | I |  | ai | LLM study selection in SRs vs reference decisions |
| R1032 | 2026 | CTGuard: A Calibrated Cross-System Log Anomaly Detection Sys | E | E1 | ai | log anomaly detection; not LLM |
| R1033 | 2026 | Large Language Models as Examinees and Graders in Simulated  | I |  | ai | LLMs as graders vs senior surgeons; reliability and variance decomposition |
| R1034 | 2026 | Large Language Models in Adverse Drug Reaction Detection and | E | E4 | ai | systematic review |
| R1035 | 2026 | Multimodal AI for Early Cancer Detection and Precision Treat | E | E4 | ai | systematic review of multimodal AI |
| R1036 | 2026 | OpenClaw-Bench: Reproducible Evaluation of Multi-Agent Harne | E | E2 | rescreen | confirmed on full abstract: multi-agent harness benchmark |
| R1037 | 2026 | Quorum-Inspired Multi-Agent Consensus for Detecting Reasonin | I |  | ai | quorum of LLM verifiers vs single judge for hallucination detection |
| R1038 | 2026 | Robust and Risk-Controlled Malicious URL Detection via Certi | I |  | adjudicated | LLM adjudication with class-conditional conformal risk control |
| R1039 | 2026 | SAFE-HealCloud: Safety-Aware, Agentic Self-Healing for Cloud | E | E4 | ai | structured synthesis |
| R1040 | 2026 | Conformal Kelly: When Marginal Coverage Transfers and the Ec | E | E2 | rescreen | confirmed on full abstract: portfolio sizing |
| R1041 | 2026 | A prompt-based tutorial for large language model–assisted sc | I |  | ai | prompt-based LLM screening evaluated on three meta-analyses |
| R1042 | 2026 | CorePath: A Breast-Specialized Pathology Foundation Model fo | E | E2 | rescreen | confirmed on full abstract: pathology foundation model |
| R1043 | 2026 | Correctness, Harmfulness, and Diversity of Large Language Mo | M |  | ai | LLM colonoscopy assistant correctness rated; judge use unclear |
| R1044 | 2026 | EduClaw-Bench: A Long-Horizon Benchmark for Pedagogical LLM  | E | E2 | rescreen | confirmed on full abstract: tutoring agent benchmark |
| R1045 | 2026 | Hallucinations on the Board: Tool-Augmented Evaluation of LL | M |  | ai | tool-augmented evaluation where LLM judges fail to detect errors |
| R1046 | 2026 | CARGO-VL: Counterfactual Arbitration with Risk-Constrained G | E | E2 | ai | VLM post-training for arbitration |
| R1047 | 2026 | Continuous Improvement and Parallel Autonomous Exploration:  | E | E2 | ai | agent framework |
| R1048 | 2026 | Large Language Model-Driven Throat-Wearable Sensing System f | E | E2 | ai | wearable sensing |
| R1049 | 2026 | Mitigating Scoring Bias in LLM-as-a-Judge via Random Number  | I |  | ai | mitigating LLM judge scoring bias |
| R1050 | 2026 | NxN E-valuation: Hypothesis Certification via a Conformal CR | M |  | ai | e-value hypothesis certification for LLM-proposed hypotheses |
| R1051 | 2026 | Conformal Coverage Guarantees for Any Video Temporal Grounde | M |  | rescreen | changed: conformal guarantees for any video grounder incl. video-LLMs |
| R1052 | 2026 | Evaluator Ensembles Under Reward Hacking: Covariance Geometr | I |  | ai | evaluator ensembles under reward hacking: common-mode error not identifiable |
| R1053 | 2026 | OmniVul: A Holistic, Multi-Turn Conversational Benchmark for | I |  | rescreen | changed: LLM-as-judge filtering with conformal prediction calibrated by human expert annotations |
| R1054 | 2026 | TrustPPI: Deformation Stability as an Architecture-Spanning  | E | E1 | ai | protein interaction predictor reliability; not LLM |
| R1055 | 2026 | A Standardized Framework for Evaluating Language Quality of  | E | E2 | rescreen | confirmed on full abstract: language quality evaluation framework |
| R1056 | 2026 | Insuring the Fallback: Capital, Monitoring, and the Certific | E | E2 | ai | economic model |
| R1057 | 2026 | PluginEval: A Diagnostic Benchmark for Fine-Grained Error At | M |  | ai | function-calling benchmark; LLM judgments validated via execution |
| R1058 | 2026 | Beyond Naturalness: Probing Automated Text-To-Speech Evaluat | I |  | ai | meta-evaluation of audio-LLM judges vs trained linguist raters |
| R1059 | 2026 | Unanimity Without Persuasion: A Single Round of Debate Erase | I |  | ai | one debate round erases disagreement that verification needs |
| R1060 | 2026 | Benchmarking LLM Judges for Mobile Agent Evaluation | I |  | ai | benchmarking LLM judges for mobile agents vs human annotations |
| R1061 | 2026 | Three Ceilings: Model Monoculture, Solvency, and the Penalty | M |  | rescreen | changed: theory: common errors invisible to same-foundation verifiers (judge-generator similarity) |
| R1062 | 2026 | Asymptotic Risk Calibration for Selective Question Answering | I |  | ai | asymptotic risk calibration for selective QA |
| R1063 | 2026 | Graph-Structured Rubrics: Compiling Rubrics into Typed Evalu | M |  | ai | graph-structured rubrics for LLM judges; human agreement likely |
| R1064 | 2026 | Janus: Joint Prefill/Decode Disaggregation with KV-Cache-Awa | E | E2 | rescreen | confirmed on full abstract: LLM serving |
| R1065 | 2026 | Doctrine as a Fixed Point: A Formal Model of the Enforceable | E | E2 | ai | legal/economic model of oversight |
| R1066 | 2026 | Knowledge Synthesis Review Framework: Task-Level Benchmarkin | I |  | ai | task-level benchmarking of LLM systems vs expert reference for evidence synthesis |
| R1067 | 2026 | Requirements-Augmented Generation for Trustworthy Acceptance | I |  | rescreen | changed: confidence-calibrated cascade judgment with conformal risk control and escalation |
| R1068 | 2026 | Research on the Architecture Design and Efficiency Evaluatio | E | E2 | ai | accounting system |
| R1069 | 2026 | A Four-Axis Trustworthiness Benchmark for LLM-as-Judge in Pr | I |  | ai | four-axis trustworthiness benchmark for LLM-as-judge incl calibration |
| R1070 | 2026 | Making Broad Evidence Synthesis Feasible: An LLM Screening A | I |  | ai | LLM screening agent with prospective performance estimation |
| R1071 | 2026 | DA-RAC: Distance-Aware Calibration of LLM Judges for Trustwo | I |  | ai | distance-aware calibration of LLM judges for auditing |
| R1072 | 2026 | Dear Algo: A Precision-First Agentic Intent Layer for Unifie | E | E2 | ai | search/recommendation layer |
| R1073 | 2026 | A decodability criterion predicts when hidden-state selectio | I |  | ai | hidden-state selection vs majority voting under correlated errors |
| R1074 | 2026 | Conditional Evaluation of Language Models with Cheap Auxilia | I |  | ai | semi-supervised conditional evaluation with cheap judge signals |
| R1075 | 2026 | Uncertainty-Aware Decision Making in Multimodal Large Langua | E | E4 | ai | survey |
| R1076 | 2026 | Understanding the secondary spread of invasive forest arthro | E | E4 | ai | systematic review (no AI evaluation) |
| R1077 | 2026 | Co-RL: Unsupervised Reasoning Emerges from Diverse Cohort in | E | E2 | rescreen | confirmed on full abstract: self-rewarding RL |
| R1078 | 2026 | Judge, Retrieve, or Abstain: Uncertainty-Guarded LLM Judging | I |  | ai | judge-retrieve-or-abstain with provable risk guarantees |
| R1079 | 2026 | A Conceptual Framework for Multi-Agent AI Quality Control in | E | E4 | ai | conceptual framework without evaluation |
| R1080 | 2026 | Decomposing Wrong-Consensus Agreement in LLM Self-Consistenc | I |  | ai | decomposing wrong-consensus agreement in self-consistency |
| R1081 | 2026 | Metrics That Write Themselves: Evolving an Evaluator from It | M |  | ai | evolving evaluator operators from blind spots |
| R1082 | 2026 | RefusalGuard-M: a scalable human–machine framework for multi | M |  | ai | semantic evaluator vs LLM judges for jailbreak evaluation vs humans |
| R1083 | 2026 | AEGIS: Attention-Embedding Gradient Isolation Shield - Tripl | E | E2 | rescreen | confirmed on full abstract: federated privacy |
| R1084 | 2026 | Answer-Level Trust Selection for Physical Vision-Language Re | I |  | ai | answer-level trust selection for VLM quantitative predictions |
| R1085 | 2026 | Computational Evaluation of FIFA Football AI Pro as a Genera | E | E2 | ai | evaluation of a sports AI product from public info |
| R1086 | 2026 | JuryProbe: An Empirical Consensus-Risk Diagnostic for Routin | I |  | ai | consensus-risk diagnostic for judge panels using FN-only correlation |
| R1087 | 2026 | PersonalBench: Measuring the Authorship Gap in LLM Personali | E | E3 | rescreen | confirmed on full abstract: personalization benchmark; LLM judge as one lens |
| R1088 | 2026 | Stopping and Routing LLM Judge Panels | I |  | ai | stopping and routing LLM judge panels with audit set (copies vs complements) |
| R1089 | 2026 | Designing a Robust LLM-Based Evaluation System for Agentic A | I |  | ai | LLM-as-judge for drug discovery agent aligned with human experts |
| R1090 | 2026 | Free-Text Evaluation of LLMs for 5G Domain Knowledge and Fau | M |  | ai | LLM-as-judge for 5G diagnostics; dependable framework claimed |
| R1091 | 2026 | HIRA: A Human-in-the-Loop Retrieval-Augmented Cascade for Do | M |  | ai | cascade with LLM verifier; reliability measured vs labels likely |
| R1092 | 2026 | Large language models as judges: recent advances in LLM-base | E | E4 | ai | survey |
| R1093 | 2026 | NoTB: Oracle-Free Triage of LLM-Generated RTL via Cross-Mode | M |  | ai | cross-model formal consensus for RTL correctness triage |
| R1094 | 2026 | CS-WCP: Robust Conformal Sets for LLM-Judge Traffic Shifts w | I |  | ai | robust conformal sets for LLM-judge traffic shift |
| R1095 | 2026 | Rank Reversal in Multilingual LLM Judges: A Label-Free Doubl | I |  | ai | label-free calibration of multilingual LLM judge rank reversal |
| R1096 | 2026 | When Accuracy Gaps Fail to Certify: Auditing Cross-Domain Re | I |  | ai | auditing cross-domain recalibration of LLM judges (transfer/drift) |
| R1097 | 2026 | Execution-Anchored Hallucination Calibration Reranking for V | I |  | rescreen | changed: LLM-as-judge inconsistency; orthogonal execution vs reasoning errors fused |
| R1098 | 2026 | WARP: Wasserstein-Aligned RAG for Population Opinions | E | E2 | rescreen | confirmed on full abstract: RAG retrieval method |
| R1099 | 2026 | Benchmarking LLM Judges for Voice-Agent Evaluation: Reliabil | I |  | ai | LLM judges for voice agents: reliability |
| R1100 | 2026 | The RAT: A Unified Bayesian Model for RAG Evaluation | I |  | rescreen | changed: LLM-judge annotations as calibrated noisy observations combined with human labels |
| R1101 | 2026 | Adaptive Triggering for Bias Correction in LLM Reasoning | E | E2 | rescreen | confirmed on full abstract: bias correction in reasoning |
| R1102 | 2026 | CaSKG: Counterfactual-Causal Skill Graphs for Scalable Agent | E | E2 | rescreen | confirmed on full abstract: skill retrieval |
| R1103 | 2026 | Localize-Then-Decide Guarantees for LLM Judgments | I |  | ai | localize-then-decide guarantees for LLM judgment agreement with humans |
| R1104 | 2026 | Monocultural Biases: Correlated biases in large language mod | I |  | ai | correlated hiring biases across LLMs (monoculture) |
| R1105 | 2026 | Evaluating human and LLM screening workflows in a conceptual | I |  | ai | human vs LLM screening: recall and run-to-run consistency |
| R1106 | 2026 | From free association to free parameters: machine-learning e | I |  | ai | fine-tuned LLM raters vs expert psychologists |
| R1107 | 2026 | Large language models for english learning and writing: a sy | E | E4 | ai | systematic review |
| R1108 | 2026 | Multi-Expert Conformal Risk Control for Pairwise LLM Judging | I |  | ai | multi-expert conformal risk control for pairwise LLM judging |
| R1109 | 2026 | NormasTCU — A Brazilian Portuguese IR dataset and an evaluat | I |  | ai | LLM relevance judges vs 3048 human judgments (Portuguese legal IR) |
| R1110 | 2026 | Uncertainty-aware large language models: a scoping review of | E | E4 | ai | scoping review of conformal prediction for LLMs (snowball source) |
| R1111 | 2026 | SciLitBench: Benchmark and Design Principles for LLM-Powered | I |  | ai | multi-stage SR benchmark for LLM screening and extraction vs annotations |
| R1112 | 2026 | Toward Cultural Alignment: Human-Centered Evaluation of Mult | I |  | rescreen | changed: five MLLM judges: reliability and calibration vs community judgments |
| R1113 | 2026 | LLM Judges as Raters: A Pre-Registered Audit of Severity, Ha | I |  | ai | pre-registered rater-effects audit of LLM essay judges incl version instability |
| R1114 | 2026 | ATLAS: Dual-Horizon Diagnostic Evaluation for Industrial Too | M |  | rescreen | changed: LLM judges calibrated against high-confidence references from logs |
| R1115 | 2026 | Artificial Intelligence-Supported Evidence Synthesis: A Case | I |  | ai | AI support across an SR case study; performance vs human review |
| R1116 | 2026 | CLIN: an Objective Framework for Evaluating Creativity in Sh | I |  | ai | LLM-human agreement on creativity evaluation; ensembling/debate no gain |
| R1117 | 2026 | Do Large Language Models Favour Any Research Topics? | M |  | ai | LLM article-quality scores and topic bias; human comparison unclear |
| R1118 | 2026 | Generative Large Language Models in Mental Health Care Setti | E | E4 | ai | systematic review and meta-analysis |
| R1119 | 2026 | LLM Judges Verify Presence, Not Absence: Omission Blindness  | I |  | ai | LLM judges miss omissions in clinical notes; benchmark vs answer key |
| R1120 | 2026 | Risk-aware multiple-choice question answering with conformal | I |  | ai | conformal p-values for risk-aware MCQA |
| R1121 | 2026 | SAGE: State-Grounded, Abstention-Aware Evaluation of Task-Or | M |  | ai | abstention-aware state-grounded dialogue evaluation |
| R1122 | 2026 | Stratified Consistency Distillation for Natural Language For | M |  | rescreen | changed: entropy-tiered LLM-as-judge/abstention for pseudo-labels |
| R1123 | 2026 | Toward Automating the Selection of Articles Reporting EQ-5D  | I |  | ai | LLMs identifying EQ-5D articles vs reference |
| R1124 | 2026 | A biomedical BERT ensemble (TITAN-SR) outperformed active le | E | E1 | ai | BERT ensemble screening (comparator LLM chatbots secondary) |
| R1125 | 2026 | AUTOMATED CONFIDENCE-ACCURACY GAP PROFILING AND LLM-BASED SA | E | E2 | rescreen | confirmed on full abstract: human confidence-accuracy profiling |
| R1126 | 2026 | Artificial intelligence in prior authorization and coverage  | E | E4 | ai | systematic review |
| R1127 | 2026 | Cross Domain Test Time Scaling: Scale Knowledge and Reasonin | M |  | ai | cross-domain test-time scaling with conformal component |
| R1128 | 2026 | Cross-Market Tail Risk Estimation using Adaptive Quantile En | E | E2 | ai | tail risk ensemble with conformal calibration |
| R1129 | 2026 | Effectiveness of Health System Interventions to Improve Acce | E | E4 | ai | protocol |
| R1130 | 2026 | Enhanced Automated Vehicle Classification with an Optimised  | M |  | ai | VLM auto-labelling pipeline; unclear human-reference evaluation |
| R1131 | 2026 | From Production Traffic to Post-Training: Building a Self-Ho | E | E2 | rescreen | confirmed on full abstract: self-hosted LLM post-training |
| R1132 | 2026 | IntroConformal: Conformal Factuality Guarantees for Large Vi | I |  | ai | conformal factuality guarantees for LVLMs via introspection |
| R1133 | 2026 | Leveraging prompt-driven generative AI for systematic review | I |  | ai | GPT-5 SLR workflow stages vs consensus human reference |
| R1134 | 2026 | Performance and Consistency of Large Language Models in Key  | I |  | ai | LLM consistency and performance on five SR tasks |
| R1135 | 2026 | Fixing, Breaking, or Faking It? An Execution-Calibrated Eval | I |  | ai | LLM judge calibrated against execution for patch evaluation; limits of judge |
| R1136 | 2026 | Where Reliability Lives: Experimental Localisation of Behavi | E | E2 | ai | agent system reliability localisation |
| R1137 | 2026 | EvalMem: An Operation-Level Diagnostic Framework for Long-Te | E | E2 | ai | memory diagnostic framework |
| R1138 | 2026 | Inferred Generative-Process Diversity Predicts Correlated Fa | I |  | ai | generative-process diversity predicts correlated failure across LMs |
| R1139 | 2026 | Why Better Models Can Create Riskier Systems: Evidence from  | I |  | ai | correlated LLM agents create non-diversifiable risk floor |
| R1140 | 2026 | The First Token Is Not the Verdict: Hidden Costs of Reading  | I |  | ai | first-token readout distorts LLM judge position bias |
| R1141 | 2026 | USING LARGE LANGUAGE MODELS FOR LITERATURE SEARCH IN CARDIOV | E | E2 | rescreen | confirmed on full abstract: how-to workflow; no evaluation vs reference |
| R1142 | 2026 | Automated literature screening using large language models i | I |  | ai | seven LLMs headache-research screening accuracy and reliability |
| R1143 | 2026 | Efficacy Evaluation and Optimization of RAG Knowledge Bases  | E | E3 | rescreen | confirmed on full abstract: RAG knowledge base evaluation via LLM judge as instrument |
| R1144 | 2026 | AURA-Eval: Evaluation Framework for Acting Under Risk Awaren | I |  | rescreen | changed: LLM-judge panel validated against human annotations |
| R1145 | 2026 | Decomposing LLM-Judge Uncertainty to Target Expert Labels | I |  | ai | decomposes LLM-judge uncertainty to target expert labels |
| R1146 | 2026 | Generative AI and adaptive systems for customising help-seek | E | E4 | ai | systematic review |
| R1147 | 2026 | Robust Conformal Consensus: Multi-Agent LLM-as-a-Judge Inter | I |  | ai | conformal intervals across multiple LLM judges |
| R1148 | 2026 | An Empirical Measurement of Jailbreaking Evaluators | I |  | ai | empirical comparison of jailbreak evaluators vs expert labels |
| R1149 | 2026 | Quality-aware automation for LCI database mapping | M |  | ai | two-agent proxy selection with separate quality assessor; expert review |
| R1150 | 2026 | The Emerging AI Paper-Review Arms Race: Adversarial Co-Evolu | E | E4 | ai | synthesis of 230 publications |
| R1151 | 2026 | When Can LLM Digital Twins Reduce Human Measurement? From Be | I |  | ai | statistical substitutability of LLM twins via prediction-powered inference |
| R1152 | 2026 | A Closed-Form Estimator and Diagnostic Battery for Anchor-Ju | I |  | ai | estimator for anchor-judge error correlation in LLM judge panels |
| R1153 | 2026 | Confidence Calibration and Reliability Assessment in Multi-A | E | E4 | ai | structured review |
| R1154 | 2026 | ContractEval: Query-Conditioned Execution Matching for Proce | I |  | rescreen | changed: LLM judges miss injected structural failures vs gold graphs |
| R1155 | 2026 | Do Reviewers Still Reward Lexical Complexity? A Frozen-Rater | E | E2 | rescreen | confirmed on full abstract: frozen machine rater to study reviewer preference drift |
| R1156 | 2026 | One Reflex, Two Answers: Model Judges Weakly Discriminate Lo | I |  | ai | LLM judges weakly discriminate failure causes in agent attribution |
| R1157 | 2026 | Using large language models to facilitate literature review  | I |  | ai | LLM pipeline screening and parameter extraction vs human SR |
| R1158 | 2026 | XAI-Arena: Can LLMs Assess the Quality of XAI Explanations? | M |  | ai | LLM-as-judge for XAI explanations; human validation unclear |
| R1159 | 2026 | Auditing and Repairing LLM-as-Judge Failures in a Production | I |  | ai | auditing production LLM judge vs human gold (kappa 0.04) |
| R1160 | 2026 | Dual-Threshold Conformal Deferral for Trustworthy Security A | I |  | ai | dual-threshold conformal deferral for alert triage |
| R1161 | 2026 | Effectiveness, Safety, and Workflow Burden of Large Language | E | E4 | ai | systematic review |
| R1162 | 2026 | Learning to Adapt and Calibrate: Score Distribution Alignmen | I |  | ai | conformal uncertainty for medical VLM predictions in few-shot transfer |
| R1163 | 2026 | Should I Be Polite to My LLM Relevance Judge? Tone as a Seve | I |  | ai | tone shifts LLM relevance judge severity vs human annotators |
| R1164 | 2026 | Applications of large language models in anxiety and depress | E | E2 | rescreen | confirmed on full abstract: mental-health dialogue quality comparison |
| R1165 | 2026 | Can We Trust LLM Judges: A Study of Capability-Dependent Bia | I |  | ai | capability-dependent judge biases and multi-judge calibration |
| R1166 | 2026 | GAUGE: When Not to Trust LLM-as-a-Judge in User-Simulated Ev | I |  | ai | validity of LLM-as-judge gate vs verifiable reward |
| R1167 | 2026 | Human Agreement and Return Association Are Not Interchangeab | M |  | ai | LLM annotator validated against human labels vs predictive validity |
| R1168 | 2026 | Rethinking Verbalized Confidence for LLM-as-a-Judge: A Compa | I |  | ai | verbalized confidence for LLM-as-judge calibration |
| R1169 | 2026 | Wavering Oracles: Selective Updating and Correlated Failures | I |  | ai | selective updating and correlated failures across LLMs in scientific workflows |
| R1170 | 2026 | When Agents Disagree: Bayesian Backward Reasoning as a Label | M |  | ai | aggregation of disagreeing LLM agents addressing correlated errors |
| R1171 | 2026 | Debiasing as a Measurement Intervention: Calibrated Ties and | I |  | ai | debiasing LLM judges harms resolution; human-validated benchmark |
| R1172 | 2026 | PA-CDM: Position-Aware Character Detection Matching for Eval | E | E1 | ai | handwriting recognition metric |
| R1173 | 2026 | Vibe Patenting: Evaluating LLM Judges for Professional Paten | M |  | ai | LLM judges for patent drafting; reliability vs experts? |
| R1174 | 2026 | What Drives Recovery in Agentic Text-to-Cypher? LAST-CQ: An  | I |  | rescreen | changed: LLM judge calibrated against blind human labels; optimistic by 9 points |
| R1175 | 2026 | When Consistency Does Not Mean Reliability: Evaluating Local | I |  | ai | local LLM judges consistent but not agreeing with human ratings |
| R1176 | 2026 | A large language model for risk-of-bias assessment in system | I |  | ai | LLM RoB (QUIPS) assessment vs human reviewers in SRs |
| R1177 | 2026 | Beyond Keyword Filters: Calibrated Monte-Carlo Risk Gating f | E | E1 | ai | risk gate on sentence representations; not LLM judgment |
| R1178 | 2026 | Four Ledgers, Not One Score: Responsible Communication of LL | I |  | ai | LLM-judge calibration ledgers vs human dispositions |
| R1179 | 2026 | Frameworks, Methodologies, and Tools for Evaluating Large La | E | E4 | ai | protocol |
| R1180 | 2026 | IROH: Insightful Ranking Of Humor using Multi-Stage Hybrid R | E | E2 | rescreen | confirmed on full abstract: humor ranking shared task |
| R1181 | 2026 | K-Bench: a clinically calibrated benchmark for evaluating la | I |  | ai | clinician-calibrated benchmark; frozen judge agreement with clinicians |
| R1182 | 2026 | Rethinking Correctness for Uncertainty Estimation in Clinica | I |  | ai | correctness criteria for uncertainty estimation judged against human judgments |
| R1183 | 2026 | WebCraftBench: Evaluating Web Application Generation from a  | I |  | rescreen | changed: benchmark judge 85.3% agreement with human preferences |
| R1184 | 2026 | Can VLMs Reliably Assess Sidewalk Accessibility Attributes f | I |  | ai | conformal prediction for VLM accessibility assessment vs field truth |
| R1185 | 2026 | When Should LLMs Abstain? Chain-of-Self-Questioning for Sele | I |  | ai | selective risk control via self-questioning abstention |
| R1186 | 2026 | A Calibrated Instrument for Measuring How Inference Optimiza | I |  | ai | formally calibrated LLM judge for inference-optimization quality |
| R1187 | 2026 | Retrieve-Then-Verify for Evaluating Evidence Support and Hal | I |  | ai | retrieve-then-verify evidence support for LLM medical information |
| R1188 | 2026 | Structured Claim-Level Discourse Representations for Dense H | M |  | adjudicated | LLM annotation evaluated against manually annotated benchmark |
| R1189 | 2026 | Large language models for literature screening in conceptual | I |  | ai | LLM screening in interdisciplinary reviews vs human decisions |
| R1190 | 2026 | The Complexity Kink: A Prompt-Side Structural Complexity Ind | E | E2 | rescreen | confirmed on full abstract: prompt complexity index |
| R1191 | 2026 | Agreement Overstates Evidence: Error Dependence in LLM Judge | I |  | ai | error dependence among LLM judges; effective number of independent judges |
| R1192 | 2026 | AutoGym: Blueprint-First Generation of Verifiable Agent Gyms | E | E2 | rescreen | confirmed on full abstract: agent gym generation |
| R1193 | 2026 | Do Personality-Tuned LLMs Make Better Social Agents? | E | E2 | rescreen | confirmed on full abstract: personality-tuned social agents |
| R1194 | 2026 | Efficacy and safety of maternal RSV vaccination against infa | E | E4 | ai | systematic review |
| R1195 | 2026 | EnterpriseVal: Quantifying the Efficacy, Reliability and Val | I |  | rescreen | changed: PPI combining blinded expert grading with calibrated LLM judge; gate with confidence bounds |
| R1196 | 2026 | Predictable Failure in Multi-Hop Retrieval: Score-Distributi | M |  | ai | confidence scoring and abstention for multi-hop retrieval incl LLM-judge pipelines |
| R1197 | 2026 | Diagnose, Then Repair: A Two-Stage MQM-Guided Post-Editing F | I |  | rescreen | changed: LLM evaluator error spans agree with human MQM annotations |
| R1198 | 2026 | UQMIA: An Open, Hands-On Tutorial on Uncertainty Quantificat | E | E2 | ai | UQ tutorial with LLM-assessed content |
| R1199 | 2026 | Automated Evaluation of Multi-Turn Dialogues in In-Car Conve | I |  | rescreen | changed: two-tier LLM judge substantial agreement with 12 human annotators |
| R1200 | 2026 | How to Run Statistics over LLM Judges and Trust the Results: | I |  | ai | calibrated inference over LLM judges; false positives at high agreement |
| R1201 | 2026 | CrisisFake: Benchmark Validity of AI-Generated Text Detectio | I |  | rescreen | changed: direct LLM judges as AI-text detectors near chance at calibrated operating point |
| R1202 | 2026 | Open-Jev Judgments on CallScreenBench: Calibrated One-Pass S | I |  | ai | calibrated small decision model vs LLM judge for scam screening |
| R1203 | 2026 | Calibration as a First-Class Criterion in LLM Evaluation | E | E4 | ai | position paper on calibration in LLM evaluation |
| R1204 | 2026 | Graph-Enhanced Retrieval-Augmented Generation for Postoperat | E | E2 | rescreen | confirmed on full abstract: postoperative QA pipelines |
| R1205 | 2026 | JEV-as-a-Judge: Accept When Confident, Escalate When Unsure | I |  | ai | confidence-based accept-or-escalate decision judge with blinded human adjudication |
| R1206 | 2026 | Process-Oriented, Behaviorally Anchored Assessment of Clinic | E | E4 | ai | protocol without results |
| R1207 | 2026 | Questionnaire-Based Tools for Colorectal Cancer Screening an | E | E4 | ai | scoping review |
| R1208 | 2026 | Use of Large Language Models to Assist Risk of Bias Assessme | E | E4 | ai | protocol for LLM-assisted RoB study (no results) |
| R1209 | 2026 | An Open Pipeline and Dashboard for Systemic-Risk Evidence un | I |  | rescreen | changed: LLM judges agreement with human graders kappa 0.78-0.82 |
| R1210 | 2026 | How Sensitive Are LLM Leaderboard Claims to Hidden Model Sel | E | E2 | rescreen | confirmed on full abstract: leaderboard selection sensitivity |
| R1211 | 2026 | AcoustiClaim: A Numeric Claim Benchmark with Instrument Grou | M |  | rescreen | changed: calibrated withholding (abstention) of audio-LM numeric claims; full text needed |
| R1212 | 2026 | CARGO: Context-Aware Retrieval-Gated Evaluation of Agentic A | M |  | ai | reference-instance divergence in LLM judges; human validation unclear |
| R1213 | 2026 | Calibrating LLM Judges for Human and AI Conversations | I |  | ai | calibrating LLM judges onto shared scale vs human ratings |
| R1214 | 2026 | CodeGraph: Open-Taxonomy Knowledge Graph for Source Code wit | I |  | rescreen | changed: annotation precision via small human gold set plus LLM-judge filter |
| R1215 | 2026 | Just Ask Jev: Reinforcement Learning for Calibrated Decision | I |  | ai | calibrated decision model as alignment-failure detector benchmarked |
| R1216 | 2026 | Med-AR: Autoregressive Vision-Language Pretraining for Long- | E | E2 | rescreen | confirmed on full abstract: chest X-ray classification model |
| R1217 | 2026 | Operationalising LLM-assisted screening of literature to sup | I |  | ai | LLM ensemble screening across 10 human-annotated SRs; stopping rules |
| R1218 | 2026 | DIAL: Position-Debiased LLM Judges with Adaptive Human Prefe | I |  | ai | position-debiased LLM judges calibrated to human preferences |
| R1219 | 2026 | Evaluating the Accuracy of Large Language Models in Risk-of- | I |  | ai | LLM RoB 2 accuracy vs Cochrane reviews |
| R1220 | 2026 | LLM Judge Validation Under Sparse Overlap: From Inference to | I |  | ai | LLM judge validation under sparse human overlap |
| R1221 | 2026 | Multi-agent Scaling Across Disjunctive and Compensatory Task | I |  | ai | multi-agent scaling under conditional independence; plurality limits |
| R1222 | 2026 | VReAct: Verification as an Architectural Layer for LLM Agent | E | E2 | rescreen | confirmed on full abstract: verification layer architecture pilot |
| R1223 | 2026 | mu-bench: A Multilingual Utterance Transcription Benchmark | I |  | rescreen | changed: LLM judge (UER) agrees with annotators kappa 0.78 on 1847 transcripts |
| R1224 | 2026 | SameFact: The Same Safety Facts Lead to Different Responses  | M |  | rescreen | changed: same safety facts give different responses across judgment vs action interfaces |
| R1225 | 2026 | Theory of Scene: Breaking the Symmetry Trap in Multi-Agent L | E | E2 | ai | multi-agent coordination |
| R1226 | 2026 | When Can Old Evaluations Certify a New Model? Label-Efficien | I |  | ai | label-efficient certification under evaluator drift reusing past audits |
| R1227 | 2026 | Conformal Factuality Control for Multi-Hop Retrieval-Augment | I |  | ai | conformal factuality for multi-hop RAG |
| R1228 | 2026 | Curating Merchant-Matching Training Data with Two Confidence | I |  | ai | two confidence-gated LLM judges agreement for pseudo-labels vs expert annotations |
| R1229 | 2026 | Evaluating System One Models for Agent Security Decisions: R | I |  | ai | reliability and calibration of decision models vs LLM judges for agent security |
| R1230 | 2026 | Jev in Medicine: A Benchmark Evaluation | I |  | ai | decision model calibration and selective prediction on medical benchmarks |
| R1231 | 2026 | MISHAP-Bench: A Hallucination Benchmark for Large Audio-Lang | M |  | rescreen | changed: groundedness judge guided by human annotations |
| R1232 | 2026 | Type-Safe Decision Frameworks for Agentic 5G Control: A Theo | M |  | rescreen | changed: per-type conformal risk control and certification floor for LLM decisions |
| R1233 | 2026 | Certified Selective Automation of LLM Agent Evaluation | I |  | ai | certified selective automation of agent evaluation with clustered bootstrap |
| R1234 | 2026 | From Language to Task Maps: Compiling Semantic Relations Whi | E | E2 | rescreen | confirmed on full abstract: robot task maps |
| R1235 | 2026 | Frozen Judges, Moving Agents: Version-Dependent LLM-Judge Er | I |  | ai | version-dependent LLM-judge error vs expert labels (drift across updates) |
| R1236 | 2026 | On the Limits of Metacognitive Monitoring in LLMs | I |  | ai | limits of LLM confidence for error discrimination |
| R1237 | 2026 | Predictive Semantic Safety: From Visual Physical Reasoning t | E | E2 | ai | robot safety with VLM predictions + conformal |
| R1238 | 2026 | Rubric-Calibrated Preferences: Cross-Query Calibration of LL | I |  | ai | IRT-based calibration of LLM relevance judgments |
| R1239 | 2026 | Social Circuits behind Multi-agent Echo Chambers | M |  | ai | multi-agent echo chambers reinforcing shared errors; mechanism study |
| R1240 | 2026 | VEX-Bench: Benchmarking Verification Complexity of LLM-Gener | E | E2 | ai | misinformation verification complexity benchmark |
| R1241 | 2026 | Distilling What Matters: Confidence-Aware Selective Distilla | E | E2 | rescreen | confirmed on full abstract: distillation |
| R1242 | 2026 | Louder, Longer, Livelier: Acoustic Shortcuts and Underspecif | I |  | ai | acoustic shortcuts in speech LLM judges with human calibration |
| R1243 | 2026 | Uncertainty-Aware LLM-Guided Cloud Resource Scheduling with  | E | E2 | rescreen | confirmed on full abstract: LLM-guided scheduling with calibrated confidence |
| R1244 | 2026 | VAmoS Part Deux: Harder, More Realistic Voice-Agent Simulati | E | E2 | ai | voice agent benchmark |
| R1245 | 2026 | VStress: Correlation-Aware Auditing and Adaptive Budget Allo | I |  | ai | correlation-aware auditing of repeated verifier calls |
| R1246 | 2026 | Beyond the Sycophancy Score: How Task, Model, and Pressure S | I |  | rescreen | changed: human annotators agree with judges' consensus on 118/120 calibration items |
| R1247 | 2026 | Hard-Gate Candidacy in a Deployed Validator Suite | M |  | ai | validator suite TPR/FPR with intervals; unclear if validators are LLM-based |
| R1248 | 2026 | JuryFlow: Disagreement-Guided Human-in-the-Loop Multi-Agent  | I |  | ai | disagreement-guided human-in-the-loop judge panel |
| R1249 | 2026 | Optimal Design for Active Preference Learning with Biased LL | I |  | ai | active preference learning with biased LLM judges and calibration |
| R1250 | 2026 | RAIM: Robust Aggregation of Inexpensive Models for Hallucina | I |  | ai | aggregates cheap LLM judges robust to correlated errors; admissibility test vs frontier judge |
| R1251 | 2026 | Self-Repulsive Sampling for Diffusion Language Models | E | E2 | ai | diffusion LM sampling |
| R1252 | 2026 | AGO AI Quality Gate: Evidence-First Release Decisions for Re | I |  | ai | evidence-first quality gate with judge meta-evaluation and beta-binomial risk |
| R1253 | 2026 | An LLM-based decision aid for collaborative decision-making  | I |  | rescreen | changed: LLM-judge vs three rheumatologists; agreement measured |
| R1254 | 2026 | DAPHNE: A global database of pest herbivores and their natur | M |  | ai | LLM text-mining for database; validation vs manual unclear |
| R1255 | 2026 | Evaluating and Improving the Robustness of Large Language Mo | E | E2 | ai | robustness thesis (adversarial inputs) |
| R1256 | 2026 | Lightweight open-source reasoning large language model for e | I |  | ai | LLM evidence-synthesis screening vs expert reference standard |
| R1257 | 2026 | Range-GRPO: Policy Optimization via Pairwise Relations among | E | E2 | ai | RL post-training using conformal reward ranges |
| R1258 | 2026 | Retrieval-to-abstraction LLM-assisted literature synthesis:  | M |  | ai | LLM-assisted literature synthesis case demonstrations |
| R1259 | 2026 | Right Order, Wrong Scale: Auditing LLM Judges for Occupation | I |  | ai | auditing LLM judges against 45k worker ratings: order vs scale |
| R1260 | 2026 | The Radiology Sparring Partner: A PoC Study of Multi-Agentic | I |  | rescreen | changed: LLM judges calibrated against radiologist references (Buhlmann credibility) |
| R1261 | 2026 | Title and abstract screening for systematic reviews with Jev | I |  | ai | non-generative decision model vs LLMs for SR screening vs human reference |
| R1262 | 2026 | Dependable AI-Assisted Engineering: A Formal Framework for A | E | E2 | rescreen | confirmed on full abstract: formal assurance framework without evaluation |
| R1263 | 2026 | Localized Conformal Safety Monitoring with Vision-Language M | I |  | ai | localized conformal safety monitoring over VLM predictions |
| R1264 | 2026 | Reliable Self-Evolution with Imperfect Proxy Rewards | M |  | ai | conformal reward intervals for proxy rewards in self-evolution |
| R1265 | 2026 | Artificial Intelligence for Verification and Validation of S | E | E4 | ai | bibliometric study |
| R1266 | 2026 | Conformal Prediction with Paraphrase-Aware Scoring for LLM U | I |  | ai | paraphrase-aware conformal prediction for LLM UQ |
| R1267 | 2026 | Saying, Not Knowing: Aggressively GGUF-Quantized Small Langu | E | E3 | rescreen | confirmed on full abstract: quantization study; LLM judge used with human verification as metric |
| R1268 | 2026 | Big5-HCD: A Human-Computer Dialogue Benchmark with Personali | M |  | rescreen | changed: human-calibrated LLM evaluation benchmark |
| R1269 | 2026 | RSure-Agent: Reliable Use of Tool Observations for Remote Se | M |  | ai | remote sensing agents accepting incorrect tool observations |
| R1270 | 2026 | Viva La Vida: Verification and Accumulation Failures in Mult | I |  | ai | verifier ensemble failures in multi-agent proof search measured |
| R1271 | 2026 | A Patient Simulation Framework for Risk Assessment of Conver | E | E2 | rescreen | confirmed on full abstract: patient simulation risk framework |
| R1272 | 2026 | CLIFT: Conformal Self-Verification for Web Agent Training an | M |  | ai | conformal self-verification for web agents agreeing with judge |
| R1273 | 2026 | Dynamic Budget Allocation for LLM Evaluation under Hard Reso | M |  | ai | hard-budget allocation for conformal time-to-event evaluation |
| R1274 | 2026 | Evaluate the Stack, Not the Layer: Do Deterministic and LLM  | I |  | ai | whether stacked LLM gates fail independently |
| R1275 | 2026 | INTERPRETATION AND VERIFICATION OF LARGE LANGUAGE MODEL DECI | E | E4 | ai | systematization of methods (review) |
| R1276 | 2026 | Planner-Executor Style Multimodal Agentic System to Answer P | E | E2 | rescreen | confirmed on full abstract: patient QA agent system |
| R1277 | 2026 | SpatialChain: A Benchmark for Auditing Spatial Reasoning Fai | M |  | ai | spatial reasoning faithfulness benchmark with LLM judge; judge validation unclear |
| R1278 | 2026 | Careful Judge: Safe and Efficient Human-AI Collaborative Dec | I |  | ai | calibrated escalation to human reviewers with safety guarantee under adaptation |
| R1279 | 2026 | Evaluating Safety Embedding Prefiltering for Analyzing Milli | I |  | adjudicated | LLM judge vs human kappa 0.578 reported late in abstract |
| R1280 | 2026 | The Labeling Problem in Hallucination Detection Benchmarks:  | I |  | ai | labeling problem in hallucination detection benchmarks (LLM labelers) |
| R1281 | 2026 | Has LLM Screening Performance Stalled in Software Engineerin | I |  | ai | LLM screening performance trend over model generations |
| R1282 | 2026 | Homogenization in Multi-Agent Systems | I |  | ai | homogenization in multi-agent systems reinforces shared failures |
| R1283 | 2026 | Large Language Models for Machine Translation Quality Annota | I |  | ai | LLM MT quality annotation agreement with human annotators |
| R1284 | 2026 | Quantifying Volumetric Risk: Class-Aware Asymmetric Weighted | E | E2 | rescreen | confirmed on full abstract: 3D segmentation conformal |
| R1285 | 2026 | Reliability of LLM Judges for Evaluating Entity Alignment | I |  | ai | reliability of LLM judges for entity alignment |
| R1286 | 2026 | Shared and structured inputs undermine collective random cho | I |  | ai | shared inputs create correlated choices among reasoning agents |
| R1287 | 2026 | The Winner's Curse in LLM Self-Improvement Loops: Selection  | E | E2 | ai | self-improvement selection noise |
| R1288 | 2026 | Validation of a two-stage automated screening pipeline for m | I |  | ai | two-stage screening pipeline vs three human reviewers (PABAK |
| R1289 | 2026 | Agreement by Construction: A Deterministic Filter Inflates I | I |  | ai | deterministic filter inflates inter-judge kappa between LLM judges |
| R1290 | 2026 | Artificial intelligence tools for evidence synthesis in the  | E | E4 | ai | living rapid review of AI tools for evidence synthesis (snowball source) |
| R1291 | 2026 | BayesJudge: Uncertainty-Aware Bayesian Meta-Evaluation of Hu | I |  | ai | Bayesian meta-evaluation of conflicting human and LLM judgments |
| R1292 | 2026 | Grounding language models with deterministic verifiers for f | E | E2 | rescreen | confirmed on full abstract: fraud detection with verifiers |
| R1293 | 2026 | How to post-train on a surrogate: Envelope sampling mitigate | I |  | ai | recalibrating LLM judge with ground-truth labels before RL (envelope sampling) |
| R1294 | 2026 | Agreement Without Alignment: Label-Free Rubric Clarification | I |  | ai | label-free rubric clarification raises judge consensus but not human agreement |
| R1295 | 2026 | Auditing VLM Benchmarks from Existing Evaluation Runs | M |  | rescreen | changed: benchmark audit flags items where all models pick the same wrong option |
| R1296 | 2026 | Lumen-bench: Cross-Lingual Safety Gaps and the Say-Do Proble | M |  | ai | tool-calling ethics benchmark with calibrated reasoning judge |
| R1297 | 2026 | TeachGrade: Training-Free Short Answer Scoring with Teacher  | I |  | ai | training-free short-answer scoring agreement (QWK) with teachers |
| R1298 | 2026 | Agent Sociodrama: Social-Dynamics-Guided Persona Recasting f | M |  | rescreen | consistency fix (rule v1.4): agreement with human judgments reported |
| R1299 | 2026 | Towards Universal Calibration for In-Context Classification | I |  | ai | calibration of in-context classification |
| R1300 | 2026 | VirtualSkin integrates skin-cell identity with intervention- | E | E2 | rescreen | confirmed on full abstract: cell-language model |
| R1301 | 2026 | A CaLLM Judge is a Better Judge: Mitigating Bias in LLM-as-a | I |  | ai | multicalibration to mitigate LLM-judge biases |
| R1302 | 2026 | AgentStripes: An Evidence-Graded Maturity Model for AI Agent | E | E2 | rescreen | confirmed on full abstract: agent maturity model |
| R1303 | 2026 | Are We Testing Too Much? A Survey of Benchmark Compression f | E | E4 | ai | survey |
| R1304 | 2026 | Can LLM Agents Efficiently Identify Appliance Faults? Insigh | E | E2 | ai | fault diagnosis agents |
| R1305 | 2026 | Cheap, Consistent, Calibrated, but Biased? Typed Decision Mo | I |  | ai | biases of typed decision models as judges vs LLM judges |
| R1306 | 2026 | Did the LLM Answer the Question? A Semantic Reconstruction G | I |  | ai | judge choice alters jailbreak ASR; reconstruction-game evaluator |
| R1307 | 2026 | Evaluating and explaining LLM classification for automatic s | I |  | ai | local LLM screening evaluation and explanation |
| R1308 | 2026 | Experimenting with Snowball Sampling of Research Papers usin | I |  | ai | LLMs for snowballing reference screening vs labeled benchmark |
| R1309 | 2026 | Fantastic Metrics and How to Find Them: Meta-Evaluating Metr | I |  | ai | regression-based meta-evaluation of metrics and LLM judges vs humans |
| R1310 | 2026 | LimAgents: Multi-Agent LLMs for Generating Research Limitati | E | E2 | rescreen | confirmed on full abstract: multi-agent limitation generation |
| R1311 | 2026 | Uncertainty-Driven Selective Prediction with Auditable Human | E | E1 | ai | EEG classifier deferral; LLM only renders report |
| R1312 | 2026 | DriftGuard: an agentic hybrid temporal transformer and graph | E | E2 | rescreen | confirmed on full abstract: sensor drift agent framework |
| R1313 | 2026 | From Detection to Decision: Calibration and Deferral for Pro | I |  | ai | calibration and deferral for prompt-injection detectors incl LLM judge under shift |
| R1314 | 2026 | From Unreliable to Usable: Decomposing Failure Modes and Con | I |  | ai | LLM extraction failure modes and confidence calibration vs gold |
| R1315 | 2026 | SoK: Grading Open-Text Legal Answers, from Law School Exams  | E | E4 | ai | SoK systematization |
| R1316 | 2026 | AI Consilium: a Benchmark of LLM Clinical Multidisciplinary  | I |  | ai | physician-calibrated LLM judge for second opinions |
| R1317 | 2026 | CleanRM: Reward Modeling from Noisy Feedback with a Few Clea | E | E2 | ai | reward-model training from noisy feedback; does not certify the judge |
| R1318 | 2026 | LEASH: Uncertainty-Aware Weak-to-Strong Escalation and Overs | I |  | ai | uncertainty-aware weak-to-strong escalation for computer-use agents |
| R1319 | 2026 | MindEval2: Clinically Grounded Patients and Rubrics for Eval | M |  | ai | mental health rubrics with LLM judges; clinician validation? |
| R1320 | 2026 | PremiseCheck: Efficient Fact-Checking of Human and AI Peer R | I |  | ai | fact-checking review comments; LLM and decision-model checkers vs labels |
| R1321 | 2026 | ReviewPilot: A Multi-Agent System for Screening and Data Ext | I |  | ai | multi-agent SR screening/extraction vs expert data |
| R1322 | 2026 | Rubric Judgments Lack Uncertainty: Conformal Weighting for L | I |  | ai | conformal weighting of uncertain rubric judgments |
| R1323 | 2026 | The Artificial View from Somewhere: Or How AI Could Undermin | E | E7 | ai | no abstract (essay) |
| R1324 | 2026 | A Comprehensive Systematic Review and Meta-Analysis: The Fut | E | E4 | ai | systematic review and meta-analysis |
| R1325 | 2026 | AgenticInspect: Risk-Aware Segmentation Refinement with Hybr | E | E2 | ai | industrial inspection agent |
| R1326 | 2026 | EduWild: How Teacher-Configured Chatbots Fail in Real-World  | M |  | rescreen | consistency fix (rule v1.4): human-calibrated LLM judge |
| R1327 | 2026 | Performance of Large Language Models Across Diagnostic Tasks | E | E4 | ai | systematic review |
| R1328 | 2026 | Rubrics Carry the Standard: Shapley Attribution for Checklis | I |  | ai | rubric vs judge effects on LLM judge pass rates vs human labels |
| R1329 | 2026 | System X: An LLM Decision Model That Replies from Its Own KV | E | E2 | rescreen | confirmed on full abstract: LLM decision model calibration for routing replies |
| R1330 | 2026 | Evaluating prompting strategies and large language models in | I |  | ai | LLM SLR screening accuracy/recall vs reference labels |
| R1331 | 2026 | Exposing Vulnerability Monoculture Through Systemic Adversar | M |  | rescreen | changed: systemic shared vulnerability (monoculture) across LLM pools |
| R1332 | 2026 | AnomalyJev: Towards Evaluating Image Anomaly Explanations vi | M |  | ai | claim-level verification vs LLM judges for anomaly explanations |
| R1333 | 2026 | Auditing Conformal Prediction for Language Models Under Infe | I |  | ai | auditing conformal prediction for LMs under inference-time model shift |
| R1334 | 2026 | CovNav: Conformal Prediction-Guided Adaptive Inference for O | I |  | rescreen | changed: conformal prediction sets over LLM binary judgments with escalation |
| R1335 | 2026 | EviDial: When Correct Depression Predictions Lack Evidence | M |  | ai | evidence-grounded depression assessment benchmark with calibrated references |
| R1336 | 2026 | RoboJudge: Multimodal Language Models as Judges for Embodied | I |  | ai | MLLM judges for embodied video vs human annotations |
| R1337 | 2026 | B-CARE: Blind Classwise Assessment of Relative Evidence for  | I |  | ai | prediction-blind LLM verifier ranking stance errors for human review |
| R1338 | 2026 | Beyond Binary Labels: Diagnostic Evaluation of LLM Safety wi | M |  | ai | safety rubrics to raise consistency across automated judges |
| R1339 | 2026 | Circuits of LLM Classifiers | I |  | ai | optimal circuits of noisy LLM classifiers; accuracy limits |
| R1340 | 2026 | Conflicted Records: Typed Adversarial Contracts for Auditabl | M |  | ai | adversarial contracts for LLM output quality; single-judge bias argued |
| R1341 | 2026 | Correlated Failures of AI Approval Monitors | I |  | ai | correlated failures of AI approval monitors; fail-prone sets |
| R1342 | 2026 | Real PMIDs, Wrong Papers: Harness Design for Biomedical Clai | I |  | ai | claim-verification agents: wrong-citation errors measured against gold |
| R1343 | 2026 | VeeReview: Measuring Build-Verify Pairs in Agent-Authored Pu | M |  | ai | PR verification measurement with LM judge evaluated vs labelled PRs |
| R1344 | 2026 | Reliable AI-Assisted Decisions via Selective Auditing | I |  | ai | selective auditing of AI decisions with verifier score and expert consultation |
| R1345 | 2026 | Reverse-KL Policy Distillation: Statistical Guarantees and L | E | E2 | rescreen | confirmed on full abstract: distillation theory |
| R1346 | 2026 | A closed loop multimodal auditing framework for enhancing ar | M |  | ai | auditing framework for first-aid retrieval; validation unclear |
| R1347 | 2026 | Open-Vocabulary Semantic Segmentation with Uncertainty Align | E | E2 | rescreen | confirmed on full abstract: robot segmentation uncertainty |
| R1348 | 2027 | Assessing inter-rater agreement among large language model j | M |  | ai | inter-rater agreement among LLM judges (no abstract) |
| R1349 | 2024 | Black-box Uncertainty Quantification Method for LLM-as-a-Jud | I |  | ai | black-box uncertainty quantification for LLM-as-a-judge |
| R1350 | 2025 | OLAF: Towards Robust LLM-Based Annotation Framework in Empir | E | E4 | ai | position paper on LLM annotation reliability |
| R1351 | 2026 | Grading Scale Impact on LLM-as-a-Judge: Human-LLM Alignment  | I |  | ai | grading scale effects on human-LLM judge alignment (ICC) |
| R1352 | 2024 | Automated Review Generation Method Based on Large Language M | I |  | rescreen | changed: LLM review generation with expert-verified hallucination rate <0.5% at 95% confidence |
| R1353 | 2024 | AI Predicts AGI: Leveraging AGI Forecasting and Peer Review  | M |  | ai | LLM peer-review of forecasts; reliability vs expert survey unclear |
| R1354 | 2023 | Perspectives on Large Language Models for Relevance Judgment | I |  | ai | perspectives plus pilot on LLM relevance judgments vs human |
| R1355 | 2026 | Evaluating LLM-as-a-Judge Beyond Score Alignment: A Psychome | I |  | ai | psychometric analysis of LLM vs human judging difficulty |
| R1356 | 2024 | Calibrating Expressions of Certainty | I |  | ai | calibrating certainty expressions of humans and LMs |
| R1357 | 2024 | Recording for Eyes, Not Echoing to Ears: Contextualized Spok | I |  | rescreen | changed: LLM evaluators correlate strongly with human evaluations |
| R1358 | 2024 | An Automatic and Cost-Efficient Peer-Review Framework for La | M |  | ai | peer-review framework for evaluation (no abstract) |
| R1359 | 2026 | Challenges and Recommendations for LLM-as-a-Judge in Multili | E | E4 | ai | review of LLM-as-judge practice in ACL papers |
| R1360 | 2025 | Safer or Luckier? LLMs as Safety Evaluators Are Not Robust t | I |  | ai | LLM safety evaluators: self-consistency |
| R1361 | 2026 | Evaluating large language models for abstract evaluation tas | I |  | ai | LLMs vs human reviewers grading conference abstracts |
| R1362 | 2026 | Auditing Automated Evaluation, Error Propagation, and Runtim | I |  | ai | auditing automated agent evaluation vs human annotation (kappa) |
| R1363 | 2026 | Metric Match: A Subset Selection Approach to Evaluating LLM  | I |  | ai | Metric Match: estimating judge reliability from limited annotations |
| R1364 | 2024 | Aligning Model Evaluations with Human Preferences: Mitigatin | I |  | ai | recalibrating LLM evaluator token-count bias vs human preferences |
| R1365 | 2024 | From Facts to Insights: A Study on the Generation and Evalua | I |  | rescreen | changed: LLM report evaluation correlation with human experts |
| R1366 | 2024 | Likelihood-based Mitigation of Evaluation Bias in Large Lang | I |  | ai | likelihood bias in LLM evaluators and mitigation |
| R1367 | 2023 | Prometheus: Inducing Fine-grained Evaluation Capability in L | I |  | ai | Prometheus open evaluator correlation with human/GPT-4 |
| R1368 | 2025 | Rating Roulette: Self-Inconsistency in LLM-As-A-Judge Framew | I |  | ai | self-inconsistency (intra-rater reliability) of LLM judges |
| R1369 | 2023 | Large Language Models are Not Yet Human-Level Evaluators for | I |  | ai | LLMs not yet human-level evaluators for summarization |
| R1370 | 2026 | Judge Reliability Harness: Stress Testing the Reliability of | I |  | ai | Judge Reliability Harness stress tests |
| R1371 | 2026 | Beyond Black-Box Labels: Interpretable Criteria for Diagnosi | E | E2 | rescreen | confirmed on full abstract: annotation schema diagnostics (human annotators) |
| R1372 | 2025 | Comparing large Language models and human annotators in late | I |  | ai | LLMs vs human annotators inter-rater reliability in content analysis |
| R1373 | 2025 | Dynamic Affective Memory Management for Personalized LLM Age | E | E2 | ai | agent memory |
| R1374 | 2024 | Reference-Guided Verdict: LLMs-as-Judges in Automatic Evalua | E | E5 | ai | other version of R1383 (Reference-Guided Verdict) |
| R1375 | 2023 | Large Language Models are not Fair Evaluators | I |  | ai | position bias in LLM evaluators and calibration |
| R1376 | 2023 | G-Eval: NLG Evaluation using GPT-4 with Better Human Alignme | I |  | ai | G-Eval correlation with human judgments |
| R1377 | 2024 | MCQG-SRefine: Multiple Choice Question Generation and Evalua | I |  | rescreen | changed: LLM-as-judge metric replacing expert evaluation (expert-aligned) |
| R1378 | 2024 | Human-Centered Design Recommendations for LLM-as-a-judge | E | E4 | ai | design recommendations (human-centred) for LLM-as-judge |
| R1379 | 2024 | From Calculation to Adjudication: Examining LLM judges on Ma | I |  | ai | LLM judges on math reasoning vs verifiable correctness |
| R1380 | 2026 | A Human-Centered Workflow for Using Large Language Models in | E | E4 | ai | workflow proposal for LLM content analysis |
| R1381 | 2024 | Scaling Technology Acceptance Analysis with Large Language M | I |  | ai | LLM annotation system validated for consistency and accuracy |
| R1382 | 2024 | The Information Security Awareness of Large Language Models | E | E2 | ai | security awareness of LLMs |
| R1383 | 2024 | Reference-Guided Verdict: LLMs-as-Judges in Automatic Evalua | I |  | ai | multiple LLM judges for free-form QA vs human |
| R1384 | 2024 | Unveiling the Competitive Dynamics: A Comparative Evaluation | E | E2 | ai | comparative capability evaluation |
| R1385 | 2025 | From Pre-labeling to Production: Engineering Lessons from a  | E | E2 | ai | ML pipeline engineering lessons |
| R1386 | 2024 | Are LLMs Better than Reported? Detecting Label Errors and Mi | I |  | ai | LLMs detecting label errors vs expert annotations |
| R1387 | 2024 | An Exploration of Higher Education Course Evaluation by Larg | I |  | rescreen | changed: LLM course evaluation agreement with expert ratings |
| R1388 | 2024 | JuStRank: Benchmarking LLM Judges for System Ranking | I |  | ai | JuStRank benchmarking LLM judges for system ranking |
| R1389 | 2023 | Accuracy and Political Bias of News Source Credibility Ratin | I |  | rescreen | changed: LLM credibility ratings: high inter-LLM agreement but moderate with experts |
| R1390 | 2024 | Search Engines in an AI Era: The False Promise of Factual an | E | E2 | ai | answer engine user study |
| R1391 | 2024 | Generative Adversarial Reviews: When LLMs Become the Critic | M |  | rescreen | changed: LLM reviewer agents vs human reviewers in predicting outcomes |
| R1392 | 2024 | Supporting Human Raters with the Detection of Harmful Conten | I |  | ai | LLM harmful-content detection vs human verdicts |
| R1393 | 2026 | SPARK: Skeleton-Guided Reasoning Synthesis from Large-Scale  | E | E2 | rescreen | confirmed on full abstract: reasoning data synthesis |
| R1394 | 2023 | Can ChatGPT and Bard Generate Aligned Assessment Items? A Re | I |  | ai | ChatGPT/Bard reliability vs expert raters |
| R1395 | 2024 | RACER: An LLM-powered Methodology for Scalable Analysis of S | M |  | ai | LLM interview analysis pipeline validated vs human |
| R1396 | 2024 | TuringQ: Benchmarking AI Comprehension in Theory of Computat | M |  | ai | theory benchmark with LLM evaluation system vs human |
| R1397 | 2026 | Teaching and Evaluating LLMs to Reason About Polymer Design  | E | E2 | ai | polymer benchmark |
| R1398 | 2024 | On the Effectiveness of LLMs for Manual Test Verifications | M |  | rescreen | changed: LLM test verifications evaluated by professional testers |
| R1399 | 2024 | MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vi | I |  | ai | MLLM-as-a-judge benchmark vs human preferences |
| R1400 | 2024 | Humans or LLMs as the Judge? A Study on Judgement Bias | I |  | ai | judgement biases of human vs LLM judges |
| R1401 | 2024 | LLMs instead of Human Judges? A Large Scale Empirical Study  | I |  | ai | JUDGE-BENCH: LLMs replicating human annotations across 20 tasks |
| R1402 | 2024 | R-Judge: Benchmarking Safety Risk Awareness for LLM Agents | I |  | ai | R-Judge benchmarking LLM safety risk judgments |
| R1403 | 2024 | Large Language Models are Inconsistent and Biased Evaluators | I |  | ai | LLM evaluators inconsistent and biased (SummEval) |
| R1404 | 2024 | Limitations of the LLM-as-a-Judge Approach for Evaluating LL | I |  | ai | LLM-as-judge vs SMEs in expert knowledge tasks |
| R1405 | 2024 | Replacing Judges with Juries: Evaluating LLM Generations wit | I |  | ai | panel of diverse LLM judges vs single judge vs human |
| R1406 | 2023 | Can LLMs Grade Short-Answer Reading Comprehension Questions  | I |  | ai | LLM short-answer grading vs human |
| R1407 | 2024 | Systematic Evaluation of LLM-as-a-Judge in LLM Alignment Tas | I |  | ai | systematic evaluation of LLM judges in alignment tasks |
| R1408 | 2023 | Benchmarking Cognitive Biases in Large Language Models as Ev | I |  | ai | cognitive bias benchmark for LLM evaluators |
| R1409 | 2024 | Self-Preference Bias in LLM-as-a-Judge | I |  | ai | quantifying self-preference bias in LLM judges |
| R1410 | 2025 | Cost-aware LLM-based Online Dataset Annotation | I |  | ai | cost-aware majority voting of LLM annotators with confidence |
| R1411 | 2023 | EvalLM: Interactive Evaluation of Large Language Model Promp | E | E2 | ai | interactive prompt evaluation tool |
| R1412 | 2025 | Neither Valid nor Reliable? Investigating the Use of LLMs as | E | E4 | ai | position paper on validity of LLM judges |
| R1413 | 2023 | Rethinking the Evaluation for Conversational Recommendation  | M |  | ai | LLM-based user simulator evaluation for CRS; validity vs human? |
| R1414 | 2023 | Branch-Solve-Merge Improves Large Language Model Evaluation  | M |  | ai | Branch-Solve-Merge improving LLM evaluation agreement |
| R1415 | 2025 | A Primer for Evaluating Large Language Models in Social-Scie | E | E4 | ai | primer for social-science LLM research |
| R1416 | 2023 | Style Over Substance: Evaluation Biases for Large Language M | I |  | ai | evaluation biases of crowd |
| R1417 | 2023 | PRD: Peer Rank and Discussion Improve Large Language Model b | I |  | ai | peer rank and discussion for LLM evaluators vs human |
| R1418 | 2024 | Are LLM-based Evaluators Confusing NLG Quality Criteria? | I |  | ai | LLM evaluators confusing quality criteria |
| R1419 | 2024 | LLM-based NLG Evaluation: Current Status and Challenges | E | E4 | ai | survey |
| R1420 | 2024 | Can Large Language Models be Trusted for Evaluation? Scalabl | I |  | ai | scalable meta-evaluation of LLM evaluators via agent debate |
| R1421 | 2024 | Leveraging LLMs for the Quality Assurance of Software Requir | M |  | ai | LLM evaluating requirement quality vs experts? |
| R1422 | 2024 | Are Large Language Models Reliable Argument Quality Annotato | I |  | ai | LLMs as argument quality annotators vs humans |
| R1423 | 2024 | HelloBench: Evaluating Long Text Generation Capabilities of  | M |  | ai | long text benchmark with checklist LLM evaluation vs human |
| R1424 | 2024 | Evaluating LLMs at Detecting Errors in LLM Responses | I |  | ai | ReaLMistake: LLMs detecting errors in LLM responses vs human labels |
| R1425 | 2024 | Large Language Model as an Assignment Evaluator: Insights, F | M |  | ai | GPT-4 assignment evaluator in course; student acceptance |
| R1426 | 2026 | LLM-as-Judge for Semantic Judging of Powerline Segmentation  | M |  | ai | LLM as semantic judge for segmentation reliability |
| R1427 | 2024 | A Benchmark for Long-Form Medical Question Answering | M |  | ai | long-form medical QA benchmark with expert annotations and LLM judges |
| R1428 | 2024 | RTP-LX: Can LLMs Evaluate Toxicity in Multilingual Scenarios | I |  | ai | LLMs evaluating multilingual toxicity vs human annotations |
| R1429 | 2025 | Integrated Framework for LLM Evaluation with Answer Generati | E | E2 | rescreen | confirmed on full abstract: evaluation framework with experts |
| R1430 | 2024 | LLM-as-a-Judge & Reward Model: What They Can and Cannot Do | I |  | ai | what LLM judges and reward models can and cannot do |
| R1431 | 2023 | Collaborative Evaluation: Exploring the Synergy of Large Lan | I |  | ai | human-LLM collaborative evaluation |
| R1432 | 2024 | HEALTH-PARIKSHA: Assessing RAG Models for Health Chatbots in | M |  | ai | RAG health chatbot evaluation with LLM and human evaluators |
| R1433 | 2023 | LLMEval: A Preliminary Study on How to Evaluate Large Langua | M |  | ai | LLMEval comparing evaluator types and scoring |
| R1434 | 2024 | Can Large Language Models Serve as Evaluators for Code Summa | I |  | ai | LLMs as evaluators for code summarization vs human |
| R1435 | 2024 | CriticEval: Evaluating Large Language Model as Critic | I |  | ai | CriticEval evaluating LLM critique ability with human references |
| R1436 | 2024 | When LLMs Go Online: The Emerging Threat of Web-Enabled LLMs | E | E2 | ai | web-enabled LLM misuse |
| R1437 | 2024 | SciEx: Benchmarking Large Language Models on Scientific Exam | I |  | ai | LLM automatic grading vs human expert grading on exams |
| R1438 | 2024 | Compound-QA: A Benchmark for Evaluating LLMs on Compound Que | E | E2 | ai | compound QA benchmark |
| R1439 | 2024 | Exploring the Capabilities of Prompted Large Language Models | M |  | ai | LLM question generation and assessment evaluated by humans |
| R1440 | 2024 | Diagnosing Robotics Systems Issues with Large Language Model | I |  | rescreen | changed: LLM-as-judge results validated by human expert study |
| R1441 | 2025 | Leveraging Large Language Models for Semantic Evaluation of  | I |  | ai | LLM grading RDF triples vs human evaluations |
| R1442 | 2024 | ACORN: Aspect-wise Commonsense Reasoning Explanation Evaluat | I |  | ai | LLM explanation ratings vs human aspect-wise ratings |
| R1443 | 2024 | PRE: A Peer Review Based Large Language Model Evaluator | I |  | ai | peer-review based LLM evaluator vs human |
| R1444 | 2024 | The Decoy Dilemma in Online Medical Information Evaluation:  | I |  | ai | LLM vs human credibility judgments under decoy effect |
| R1445 | 2024 | ARTICLE: Annotator Reliability Through In-Context Learning | I |  | ai | in-context annotator reliability estimation |
| R1446 | 2026 | An Expert Schema for Evaluating Large Language Model Errors  | E | E2 | rescreen | confirmed on full abstract: expert error schema for scholarly QA (human evaluation) |
| R1447 | 2023 | Large Language Models as Automated Aligners for benchmarking | M |  | ai | LLMs as automated aligners for VLM benchmarking; human validation? |
| R1448 | 2024 | Using LLMs in Software Requirements Specifications: An Empir | E | E2 | ai | SRS generation |
| R1449 | 2023 | InCA: Rethinking In-Car Conversational System Assessment Lev | M |  | ai | in-car assistant assessment with LLM; validation unclear |
| R1450 | 2026 | ComboShoppingBench: Evaluating LLM Agents for Budget-Constra | E | E2 | ai | shopping agent benchmark |
| R1451 | 2023 | Automated Evaluation of Personalized Text Generation using L | I |  | ai | LLM evaluation of personalized text vs human judgments |
| R1452 | 2023 | BatchEval: Towards Human-like Text Evaluation | I |  | ai | batch-wise LLM evaluation vs human |
| R1453 | 2024 | LLMs4Synthesis: Leveraging Large Language Models for Scienti | M |  | ai | LLM evaluating synthesis integrity |
| R1454 | 2026 | CLARC: C/C++ Benchmark for Robust Code Search | E | E2 | ai | code search benchmark |
| R1455 | 2024 | SynDL: A Large-Scale Synthetic Test Collection for Passage R | M |  | ai | synthetic LLM relevance judgments test collection vs human |
| R1456 | 2023 | Exploring Qualitative Research Using LLMs | I |  | ai | LLM vs human qualitative classification of reviews |
| R1457 | 2024 | Identifying Key Terms in Prompts for Relevance Evaluation wi | I |  | ai | prompt terms affect LLM relevance evaluation vs human |
| R1458 | 2025 | LLM-as-a-qualitative-judge: automating error analysis in nat | M |  | ai | LLM-as-qualitative-judge error analysis vs human |
| R1459 | 2024 | AI Rules? Characterizing Reddit Community Policies Towards A | E | E2 | ai | Reddit AI rules |
| R1460 | 2025 | An Empirical Analysis of Uncertainty in Large Language Model | I |  | ai | uncertainty/stability of LLM evaluators |
| R1461 | 2024 | Cactus: Towards Psychological Counseling Conversations using | E | E2 | rescreen | confirmed on full abstract: counseling dataset |
| R1462 | 2024 | LLMs as Evaluators: A Novel Approach to Evaluate Bug Report  | I |  | ai | LLMs as evaluators of bug report summaries vs human |
| R1463 | 2024 | DocETL: Agentic Query Rewriting and Evaluation for Complex D | E | E2 | ai | document processing system |
| R1464 | 2026 | Improving reliability of large language models via claim-lev | I |  | ai | claim-level self-verification and uncertainty calibration |
| R1465 | 2024 | Judging the Judges: A Systematic Investigation of Position B | E | E5 | ai | other version of R1475 (position bias study; no abstract) |
| R1466 | 2024 | Aligning LLMs with Individual Preferences via Interaction | E | E2 | ai | individual preference alignment |
| R1467 | 2024 | LACIE: Listener-Aware Finetuning for Confidence Calibration  | I |  | ai | listener-aware finetuning for confidence calibration |
| R1468 | 2024 | DHP Benchmark: Are LLMs Good NLG Evaluators? | I |  | ai | DHP benchmark discernment of LLM NLG evaluators |
| R1469 | 2023 | AlignBench: Benchmarking Chinese Alignment of Large Language | M |  | ai | AlignBench with LLM judge validated vs humans? |
| R1470 | 2024 | Large language models surpass human experts in predicting ne | E | E2 | ai | LLM prediction benchmark (answerer) |
| R1471 | 2023 | ALGO: Synthesizing Algorithmic Programs with Generated Oracl | E | E2 | ai | program synthesis with oracles |
| R1472 | 2024 | Low-Cost Generation and Evaluation of Dictionary Example Sen | M |  | ai | LLM evaluation of dictionary sentences |
| R1473 | 2023 | Conformal Prediction with Large Language Models for Multi-Ch | I |  | ai | conformal prediction for LLM MCQA |
| R1474 | 2024 | FormalAlign: Automated Alignment Evaluation for Autoformaliz | M |  | ai | automated alignment evaluation for autoformalization |
| R1475 | 2024 | Judging the Judges: A Systematic Study of Position Bias in L | I |  | ai | systematic study of position bias in LLM judges |
| R1476 | 2024 | Think Twice Before Trusting: Self-Detection for Large Langua | I |  | ai | self-detection of LLM output trustworthiness |
| R1477 | 2025 | Towards Trustworthy Retrieval Augmented Generation for Large | E | E4 | ai | survey |
| R1478 | 2026 | Acceptance-Test-Driven Evaluation Protocols for Business-Cen | E | E2 | ai | acceptance-test evaluation protocol |
| R1479 | 2025 | Beyond Early-Token Bias: Model-Specific and Language-Specifi | E | E2 | ai | position bias in multilingual LLM inputs (not judgments) |
| R1480 | 2024 | Prune 'n Predict: Optimizing LLM Decision-making with Confor | I |  | ai | conformal prediction to prune LLM decision options |
| R1481 | 2025 | How Reliable is Multilingual LLM-as-a-Judge? | I |  | ai | reliability of multilingual LLM-as-a-judge |
| R1482 | 2024 | Who Validates the Validators? Aligning LLM-Assisted Evaluati | I |  | ai | validating LLM-generated evaluators against human preferences |
| R1483 | 2024 | Evaluating the Consistency of LLM Evaluators | I |  | ai | self-consistency and inter-scale consistency of LLM evaluators |
| R1484 | 2024 | Towards Evaluation Guidelines for Empirical Studies involvin | E | E4 | ai | evaluation guidelines |
| R1485 | 2024 | Beyond Words: On Large Language Models Actionability in Miss | M |  | rescreen | changed: LLM vs human expert risk analysis reviewed by experts |
| R1486 | 2023 | LLMs as Factual Reasoners: Insights from Existing Benchmarks | I |  | ai | LLMs as factual inconsistency detectors vs benchmarks/human |
| R1487 | 2024 | Aligning with Logic: Measuring, Evaluating and Improving Log | M |  | ai | logical consistency of LLMs (no abstract) |
| R1488 | 2024 | Aligning Human and LLM Judgments: Insights from EvalAssist o | M |  | ai | EvalAssist user study on human-LLM judgment alignment |
| R1489 | 2023 | Label-free Node Classification on Graphs with Large Language | E | E2 | ai | LLM node labelling |
| R1490 | 2024 | Polyrating: A Cost-Effective and Bias-Aware Rating System fo | I |  | ai | bias-aware rating system combining human and LLM judgments |
| R1491 | 2024 | How Ready Are Generative Pre-trained Large Language Models f | E | E2 | adjudicated | grammar explanation generation |
| R1492 | 2025 | Right Is Not Enough: The Pitfalls of Outcome Supervision in  | M |  | ai | outcome supervision pitfalls; automated process evaluators vs annotations |
| R1493 | 2026 | From Actions to Understanding: Conformal Interpretability of | E | E2 | ai | conformal interpretability of agents |
| R1494 | 2024 | The Career Interests of Large Language Models | E | E2 | ai | career interests of LLMs |
| R1495 | 2023 | Climate Change from Large Language Models | E | E2 | ai | climate knowledge evaluation |
| R1496 | 2024 | Optimization-based Prompt Injection Attack to LLM-as-a-Judge | I |  | ai | prompt injection attack against LLM-as-a-judge |
| R1497 | 2024 | Evaluating the Evaluator: Measuring LLMs' Adherence to Task  | I |  | ai | LLM judges' adherence to evaluation instructions vs human |
| R1498 | 2026 | AI YOU Town: Make Friends and Money with Your Digital Twin | M |  | rescreen | changed: conformal coverage for LLM persona inference |
| R1499 | 2024 | Leveraging Large Language Models for NLG Evaluation: Advance | E | E4 | ai | survey |
| R1500 | 2024 | Benchmarking LLMs via Uncertainty Quantification | I |  | ai | benchmarking LLMs via conformal uncertainty quantification |
| R1501 | 2024 | M3SciQA: A Multi-Modal Multi-Document Scientific QA Benchmar | E | E2 | rescreen | confirmed on full abstract: scientific QA benchmark |
| R1502 | 2024 | TreeEval: Benchmark-Free Evaluation of Large Language Models | M |  | rescreen | changed: benchmark-free evaluation correlation with AlpacaEval |
| R1503 | 2024 | HD-Eval: Aligning Large Language Model Evaluators Through Hi | I |  | ai | hierarchical criteria decomposition aligning evaluators with humans |
| R1504 | 2024 | The Fellowship of the LLMs: Multi-Agent Workflows for Synthe | M |  | ai | multi-agent LLM response evaluation for preference data vs human? |
| R1505 | 2024 | Grade Score: Quantifying LLM Performance in Option Selection | I |  | ai | Grade Score: order bias and consistency of LLM judges |
| R1506 | 2024 | Do LLMs Agree on the Creativity Evaluation of Alternative Us | I |  | ai | LLM agreement on creativity evaluation vs oracle |
| R1507 | 2024 | Self-Taught Evaluators | I |  | ai | self-taught evaluators without human labels; benchmarked |
| R1508 | 2024 | LLM-3D Print: Large Language Models To Monitor and Control 3 | M |  | rescreen | changed: LLM quality judgments vs engineers |
| R1509 | 2024 | Assessing the Efficacy of Grammar Error Correction: A Human  | E | E1 | ai | grammar error correction tagger |
| R1510 | 2024 | CYBERSECEVAL 3: Advancing the Evaluation of Cybersecurity Ri | E | E2 | ai | cybersecurity benchmark |
| R1511 | 2024 | Designing Staged Evaluation Workflows for LLMs: Integrating  | E | E2 | rescreen | confirmed on full abstract: staged evaluation workflow design |
| R1512 | 2024 | Evaluating Large Language Models for Structured Science Summ | M |  | ai | LLM property suggestions vs expert curators |
| R1513 | 2024 | The Calibration Gap between Model and Human Confidence in La | I |  | ai | calibration gap between model and human confidence |
| R1514 | 2024 | Can Tool-augmented Large Language Models be Aware of Incompl | E | E2 | ai | tool-augmented incomplete conditions |
| R1515 | 2023 | OpsEval: A Comprehensive IT Operations Benchmark Suite for L | E | E2 | rescreen | confirmed on full abstract: IT ops benchmark |
| R1516 | 2024 | On the Role of Model Prior in Real-World Inductive Reasoning | E | E2 | ai | inductive reasoning priors |
| R1517 | 2023 | Evaluate What You Can't Evaluate: Unassessable Quality for G | I |  | ai | unassessable quality: LLM evaluator failure on closed-ended examples |
| R1518 | 2023 | Decomposing Uncertainty for Large Language Models through In | I |  | ai | uncertainty decomposition for LLMs via input clarification |
| R1519 | 2024 | MT-Bench-101: A Fine-Grained Benchmark for Evaluating Large  | M |  | ai | multi-turn benchmark with GPT-4 judge validated vs humans |
| R1520 | 2023 | CValues: Measuring the Values of Chinese Large Language Mode | E | E2 | rescreen | confirmed on full abstract: values benchmark |
| R1521 | 2024 | Capabilities of Large Language Models in Control Engineering | E | E2 | ai | control engineering benchmark |
| R1522 | 2025 | LYNX: Learning Dynamic Exits for Confidence-Controlled Reaso | I |  | ai | confidence-controlled early exit with conformal guarantees |
| R1523 | 2024 | LLM4VV: Exploring LLM-as-a-Judge for Validation and Verifica | M |  | ai | LLM-as-judge for validation testsuites accuracy |
| R1524 | 2024 | WalledEval: A Comprehensive Safety Evaluation Toolkit for La | E | E2 | ai | safety toolkit |
| R1525 | 2024 | Evaluation of Retrieval-Augmented Generation: A Survey | E | E4 | ai | survey |
| R1526 | 2024 | Certifying Counterfactual Bias in LLMs | I |  | ai | certifying counterfactual bias with high-confidence bounds |
| R1527 | 2023 | Control Risk for Potential Misuse of Artificial Intelligence | E | E2 | ai | AI misuse risk control |
| R1528 | 2025 | Conformal Prediction Sets for Next-Token Prediction in Large | I |  | ai | conformal prediction sets for LLM next-token prediction |
| R1529 | 2023 | On the Detectability of ChatGPT Content: Benchmarking, Metho | E | E2 | rescreen | confirmed on full abstract: ChatGPT content detection |
| R1530 | 2023 | LAiW: A Chinese Legal Large Language Models Benchmark (A Tec | E | E2 | rescreen | confirmed on full abstract: legal benchmark |
| R1531 | 2025 | Conformal Prediction for Partial Label Learning | E | E1 | ai | conformal partial label learning (general ML) |
| R1532 | 2024 | Does confidence calibration improve conformal prediction? | E | E1 | ai | calibration and conformal prediction (general classifiers) |
| R1533 | 2023 | Federated Conformal Predictors for Distributed Uncertainty Q | E | E1 | ai | federated conformal prediction |
| R1534 | 2024 | DCR-Consistency: Divide-Conquer-Reasoning for Consistency Ev | I |  | ai | divide-conquer consistency evaluator vs human judgments |
| R1535 | 2026 | Inference-time Unlearning Using Conformal Prediction | M |  | rescreen | changed: conformal verifier for inference-time unlearning guarantees |
| R1536 | 2024 | Enhanced Facet Generation with LLM Editing | E | E2 | ai | facet generation |
| R1537 | 2024 | ELF-Gym: Evaluating Large Language Models Generated Features | E | E2 | rescreen | confirmed on full abstract: feature engineering benchmark |
| R1538 | 2026 | Cost-Sensitive Conformal Prediction and Human-in-the-Loop Ab | E | E1 | ai | cost-sensitive conformal with human abstention (tabular ML) |
| R1539 | 2024 | An LLM-based Simulation Framework for Embodied Conversationa | E | E2 | ai | counseling simulation |
| R1540 | 2025 | Conformal Prediction Beyond the Seen: A Missing Mass Perspec | I |  | ai | conformal prediction for generative models via missing mass |
| R1541 | 2025 | Selective Conformal Risk Control | I |  | ai | selective conformal risk control (general |
| R1542 | 2025 | Another Fit Bites the Dust: Conformal Prediction as a Calibr | E | E1 | ai | conformal prediction in high-energy physics |
| R1543 | 2025 | Towards trustworthy AI in radiotherapy: a comprehensive revi | E | E4 | ai | review |
| R1544 | 2022 | Conformal Prediction Sets with Limited False Positives | E | E1 | ai | conformal sets with limited false positives (pre-LLM general; 2022) |
:::


## D. Sampling and full-text assessment

Stratified quota sample on a random order (seed 2026), `scripts/sample_papers.py`; full order in `sampling_order.csv`. Replacements (suffix r) follow the order within the same period and topic group.

| paper | record | full-text decision | note |
|---|---|---|---|
| P01 | R0073 | Y |  |
| P02 | R0220 | Y |  |
| P03 | R1392 | Y |  |
| P04 | R0416 | Y |  |
| P05 | R1090 | E3 | Excluded E3 at full text: judge reliability evidenced only by agreement among LLM judges, with no human or ground-truth reference; kept as an illustrative case of consensus-as-validation (cite as background). Replaced from sampling\_order.csv (2026). |
| P06 | R0976 | Y |  |
| P07 | R0987 | Y |  |
| P08 | R1104 | Y |  |
| P09 | R0891 | Y |  |
| P10 | R1145 | Y |  |
| P11 | R0812 | Y |  |
| P12 | R1316 | Y |  |
| P13 | R1247 | Y |  |
| P14 | R1059 | Y |  |
| P15 | R0392 | Y |  |
| P16 | R0824 | Y |  |
| P17 | R1388 | Y |  |
| P18 | R0870 | Y |  |
| P19 | R1293 | Y |  |
| P21 | R0105 | Y |  |
| P22 | R0040 | Y |  |
| P23 | R0615 | Y |  |
| P24 | R0038 | Y |  |
| P25 | R0720 | Y |  |
| P30 | R0703 | Y |  |
| P31 | R0401 | Y |  |
| P05r | R1426 | Y | Replacement for P05 (R1090, E3 at full text); same period (2026) and topic (RQ1). |
| P20r | R0192 | Y | Replacement for P20 (R0204, no retrievable full text); same period (2025) and topic (SR). |
| P28r | R0186 | Y | Replacement for P28 (R0194, no retrievable full text); same period (2025) and topic (SR). |
| P26r | R1288 | Y | Replacement for P26 (R1142, no retrievable full text); same period (2026) and topic (SR). |
| P27r | R0581 | Y | Replacement for P27 (R0949, no retrievable full text); same period (2026) and topic (RQ3). |
| P29r | R0348 | Y | Replacement for P29 (R0361, no retrievable full text); next 2025-SR record in sampling order with retrievable full text (R0233, R0378, R0421, R0380, R0279 not retrievable). |
| P32r | R0272 | Y | Replacement for P32 (R0229, no retrievable full text); next 2025-SR record in sampling order with retrievable full text. |

## E. Extraction data

One row per included paper (full fields and quotes in `extraction.jsonl`). F = approach family (§2.1), Ev = evidence strength.

| P | title | yr | F | Ev | SR step | what is certified / how | reference | guarantee | independence | SR transfer |
|---|---|---|---|---|---|---|---|---|---|---|
| P01 | Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement | 2024 | F3 | A | none (transfer: screening/extraction verdicts) | Selective evaluation: judge confidence (Simulated Annotators) + abstention threshold calibrated by fixed-sequence testing so that agreement with human majority among non-abstained items >= 1-alpha with prob. >= 1-delta | Human majority preference labels on a small calibration set | Finite-sample PAC-style guarantee on selective risk (human disagreement) conditional on calibration data; assumes i.i.d. calibration and test | Not addressed; cascade judges evaluate independently but share task/prompt; errors between judges not measured | High: directly maps to auto-accepting AI screening/extraction decisions with a target agreement level and escalating the rest to reviewers; needs a per-review calibration set and fails under topic drift |
| P02 | Correlated Errors in Large Language Models | 2025 | F2 | B | none (resume screening is analogous to SR screening) | Error correlation: agreement rate conditional on both models being wrong; residual correlation vs human labels; regression on shared provider/architecture/size/accuracy | Ground-truth answers; human resume-job fit labels | None (empirical measurement) | Measured (statistical independence) - core contribution; finds strong dependence even across providers/architectures | High as a warning: a second AI reviewer or verifier from a similar or stronger model will share errors with the first, so agreement overstates confidence; motivates measuring error dependence before relying on dual-AI review |
| P03 | Supporting Human Raters with the Detection of Harmful Content using Large Language Models | 2024 | F1 | B | none (analogous to screening triage) | Accuracy/precision/recall vs human rater verdicts; design patterns: pre-filter non-violative, escalate violative, detect human rating errors, surface context | Human rater verdicts (trained raters) | None; operating point chosen for 95.1% recall | Not addressed; LLM and humans are compared, LLM also used to check human ratings | High: the pre-filter-at-high-recall plus human-review pattern maps directly to SR title/abstract screening; LLM-flags-human-error is a verifier role |
| P04 | From IR to RecSys: Evaluating LLM-based Judges in Cranfield-style Recommendation Collections | 2025 | F1 | B | none (relevance judgment analogous to screening) | Item-level agreement with human labels; system-ranking agreement (Kendall tau) between LLM-judged and human-judged rankings | Human relevance labels from users (Cranfield-style pooling) | None | Not addressed; notes circularity when evaluated systems also use LLMs | Medium: aggregate conclusions can be stable even when item-level agreement is moderate - relevant to certifying SR conclusions vs individual screening decisions |
| P06 | Do You Need a Frontier Model as a Citation Verifier? Benchmarking Rubric LLMs for Deep-Research Source Attribution | 2026 | F1 | B | none (directly analogous to checking whether an extracted claim is supported by its cited evidence) | F1 and Cohen's kappa vs gold labels; directional bias: pass-rate drift, false positive rate, false negative rate; bootstrap CIs | Gold labels for 1,248 rubric decisions, all human-reviewed; 378 hard cases adjudicated | Confidence intervals on F1 only | Not addressed beyond comparing families; hard cases built from judge disagreements | High for Topic 1/3: an evidence-support verifier for SR extraction must be certified on directional error (false pass rate), not scalar F1 - mirrors T6 escape rate |
| P07 | Eval-Pair Matrix: Answer-Paired Meta-Evaluation of LLM Judges for Grounded RAG | 2026 | F2 | C | none (analogous to verifying extracted data against the source PDF) | Error-detection recall/precision vs constructed ground truth; paired same-answer contrast to estimate self-leniency (same-model effect) with cluster-bootstrap CI | Constructed ground truth (induced contradiction) + targeted single-adjudicator human evaluation | None (bootstrap CIs) | Directly tests procedural independence of model family: whether a judge is more lenient on answers from its own model | Medium-high: suggests same-family verification is not automatically lenient on detectable induced errors, but says nothing about shared blind spots on natural errors |
| P08 | Monocultural Biases: Correlated biases in large language models lead to unequal systemic exclusion rates in hiring | 2026 | F2 | B | none (analogous to inclusion/exclusion screening by multiple AI reviewers) | Correlation of decisions and of demographic biases across models (Pearson on bias vectors and residuals); systemic exclusion rate | Controlled counterfactual variants (no human labels); bias relative to reference variant | None | Measured: decomposes correlated decisions into bias correlation vs residual (merit) correlation | High as a warning for dual AI review: post-training makes models agree more, so the same records would be wrongly excluded by every AI reviewer (systemic exclusion = correlated false exclusions in screening) |
| P09 | RubricsTree: Scalable and Evolving Open-Ended Evaluation of Personal Health Agents across Health Memory and Medical Skills | 2026 | F1 | B | none | Meta-evaluation of expert alignment vs a principle-based LLM judge baseline; oracle stress tests with perturbed (degraded) responses; run-to-run consistency | Physician-led expert panel judgments; controlled perturbations | None | Not addressed | Medium-high: decomposing an SR eligibility or RoB judgment into atomic, verifiable criteria is the same move as rubric decomposition; supports checklist-style verifiers |
| P10 | Decomposing LLM-Judge Uncertainty to Target Expert Labels | 2026 | F3 | B | none (transfer: which screening items to send to experts) | Bayesian decomposition of judge uncertainty into aleatoric (expert-pool disagreement) and epistemic (judge ignorance); escalation of items to experts under a fixed label budget | Exact known truth (simulation); ChaosNLI multi-annotator human labels | None (decision rule for label allocation) | Not addressed | High: directly addresses where to spend a fixed expert-verification budget in SR (T6 verification budget), and warns that high judge confidence is not low error |
| P11 | ActTraitBench: Quantifying the Knowledge-Decision Gap in Large Language Models via Human-Grounded Behavioral Validation | 2026 | F3 | C | none | Human validation of judge agreement; distributional calibration (quantile mapping) of LLM-judge scores to human response distributions | Human annotators and human participant response distributions | None | Not addressed; notes dependence on chosen judge model | Low-medium: illustrates calibrating judge score distributions to a human reference, but the task is far from SR |
| P12 | AI Consilium: a Benchmark of LLM Clinical Multidisciplinary Second Opinions | 2026 | F1 | C | none (second-opinion design analogous to a second reviewer) | Criterion-wise calibration of the LLM judge against physician reference ratings on 110 cases, held-out evaluation on 190 | Physician reference ratings with a physician-developed rubric | None | Role opinions generated independently before consilium; judge independence from evaluated models not analysed | Medium: shows calibrate-on-a-human-subset then judge-at-scale, and independent-then-synthesis second opinions - a template for an SR second reviewer plus calibrated verifier |
| P13 | Hard-Gate Candidacy in a Deployed Validator Suite | 2026 | F3 | A | none (directly analogous to cheap checks gating AI outputs) | Per-check marginal separation J = TPR - FPR with Newcombe intervals and Fisher tests vs downstream outcome labels; exact binomial upper bound on sensitivity; audit of skipped checks and judge rejection records | Downstream outcome labels (judge + complaints) and human-labelled blank builds | Exact binomial 95% upper bound (e.g., sensitivity <= 3.3%) | Identifies failure-correlated execution censoring: checks are skipped exactly when outputs are broken, and a skip is recorded as a pass | High: a direct empirical case of T6 'escapes' - an inventory of checks is not evidence of a gate; certification must record whether a check ran and bound its sensitivity |
| P14 | Unanimity Without Persuasion: A Single Round of Debate Erases the Disagreement That Verification Needs | 2026 | F2 | B | none (directly analogous to AI reviewers resolving disagreements) | Tracks unanimity, accuracy, pivotal cases and verdict flips across rounds; controlled conditions (no-peer, labels-only, random labels) to attribute the collapse | Execution-based correctness (test cases) | None (clustered bootstrap CIs) | Central: shows exposure to peer verdicts destroys statistical independence (96.3% of flips follow displayed majority); notes LLM voters' errors are correlated | High: direct evidence for SR dual review - a second AI reviewer must decide before seeing the first, and post-discussion consensus is not independent evidence |
| P15 | Computational Review of Technology-Assisted Medical Evidence Synthesis through Human-LLM Collaboration: A Case Study of Cochrane | 2025 | F4 | C | data extraction (tool/method information from SR reports) | Recall/coverage against five gold-standard tool lists; two human annotators verify all candidates | Five gold-standard tool lists compiled from prior reviews, toolboxes and Cochrane labels | None | Verification by multiple lightweight LLMs voting (not independent of each other; same prompt); humans as final check | High (SR-native): shows a suggest-verify-question multi-LLM extraction pipeline with full human verification; recall gain but no certificate |
| P16 | PReMISE: Policy Rubrics as Measurement Specifications for LLM Judges | 2026 | F1 | B | none (transfer: eligibility criteria as rubrics) | Rubric audit on four axes: structural adequacy, reliability (inter-judge agreement), preference fit (accuracy vs human preference), adversarial robustness (exploit responses scoring high) | Pairwise human-preference labels; verified exploit responses | None | Explicitly separates agreement from validity: judges can agree on a flawed interpretation | High: SR eligibility criteria act as the rubric; high inter-reviewer (or inter-model) agreement does not imply the criteria cannot be gamed or misapplied |
| P17 | JuStRank: Benchmarking LLM Judges for System Ranking | 2024 | F1 | B | none (transfer: conclusion-level vs item-level reliability) | Kendall's tau between judge-induced system ranking and human-based gold ranking (bootstrap CIs); decisiveness and system-specific bias | Chatbot Arena human preference ranking | None (bootstrap CIs) | Not addressed (judge correlations in appendix) | Medium-high: SR conclusions aggregate many decisions, so certifying at the level of the conclusion (T6) can differ from item-level accuracy |
| P18 | Density Ridge Selective Prediction for LLM and VLM Hallucination Detection under Calibration Label Scarcity | 2026 | F3 | B | none | Selective prediction / abstention; AUROC and PRR vs correctness labels under scarce calibration labels (n\_cal = 200) | Benchmark correctness labels | None (conformal guarantees named as future work) | Not addressed | Low-medium: white-box access is unrealistic for API-based SR tools; relevant mainly for the label-scarcity problem in per-review calibration |
| P19 | How to post-train on a surrogate: Envelope sampling mitigates reward hacking | 2026 | F3 | A | none (transfer: which AI outputs to audit) | Envelope sampling: chooses which outputs to send for expert labels to recalibrate the judge, minimizing an upper bound on regret; compares with on-policy sampling | Expert ground-truth labels (e.g., physician review) | Upper bound on regret under the assumption that the human and recalibrated rewards lie in an L2 ball around the judge | Not addressed | Medium-high: random audits of typical outputs miss rare outputs the judge overrates - SR audits should target where the AI or verifier is likely to be miscalibrated, not only random samples |
| P21 | LLMs and the Madness of Crowds | 2024 | F2 | B | none | Pairwise error-correlation z-scores (matching wrong answers vs 1/(k-1) baseline); hierarchical clustering; universal-error analysis | Benchmark answer keys | None | Measured: errors systematically correlated; proprietary vs open clusters | Medium-high: when all AIs agree against the reference, the reference itself may be wrong - relevant to adjudicating SR disagreements; also suggests choosing the least-correlated model as second reviewer |
| P22 | Aligning with Human Judgement: The Role of Pairwise Preference in Large Language Model Evaluators | 2024 | F3 | B | none | Systematic analysis of misalignment of score distributions with human ratings; tests existing calibration methods; PAIRS uncertainty-guided pairwise rank aggregation; transitivity | Human evaluation scores | None | Not addressed | Medium: comparative (pairwise) judgments can be more reliable than absolute scores - relevant to RoB or quality rating, less to binary screening |
| P23 | LLM-as-a-judge validity is strongly task-dependent across physics assessment formats | 2026 | F1 | B | none (transfer: task-dependent validity across SR steps) | Absolute error vs rank-order agreement (Spearman) with human markers under blind, solution-provided, false-solution and anchored conditions | Human markers | None | Committee aggregation tested; anchoring to supplied references shows deference | High: validity is task-dependent, so a verifier certified on screening cannot be assumed valid for RoB or extraction; a wrong reference (e.g., first agent's answer) pulls the judge |
| P24 | Uncertainty-Aware Evaluation for Vision-Language Models | 2024 | F3 | A | none | Conformal prediction set size as uncertainty plus ECE, benchmarked jointly with accuracy | Benchmark answer keys | Marginal coverage of conformal prediction sets (exchangeability) | Not addressed | Low-medium: shows accuracy alone does not certify a model; conformal sets apply to closed-label SR decisions (include/exclude, RoB levels) |
| P25 | MechaScreener: Large Language Model-Based Automated Screening for Systematic Reviews and Research | 2026 | F4 | B | title/abstract screening | Recall (sensitivity) and specificity vs original review inclusion decisions with Wilson and cluster-bootstrap CIs; threshold tuned on development set for recall | Inclusion decisions of the original Cochrane reviews | Confidence intervals only (recall 95% CI 0.98-1.00); no distribution-free guarantee; score explicitly not a calibrated probability | Not addressed (single model) | Very high (SR-native): shows the dominant SR certification practice - validate recall with a CI on held-out reviews and use AI as a conservative filter; the CI lower bound (0.98) is the closest thing to a certificate |
| P30 | Continual Calibration: Coverage Can Collapse Before Accuracy in Lifelong LLM Fine-Tuning | 2026 | F3 | A | none (transfer: model updates across living-review updates) | Tracks conformal coverage and ECE vs accuracy after each update; calibration replay refits a task-specific conformal threshold from a held-out buffer; drift decomposition | Benchmark labels | Finite-sample conformal validity restored under exchangeability with per-task buffers (recovery theorem) | Not addressed | Very high for the T6 open question: a certificate calibrated before a model update goes stale; reliability can collapse while accuracy looks stable, so living reviews must re-calibrate after each model or topic change with a small labelled buffer |
| P31 | Reducing Hallucinations in LLM-Generated Code via Semantic Triangulation | 2025 | F2 | A | none (transfer: designing a verifier whose errors are decorrelated) | Probability of selecting a correct program; reliability and F1 in selection-or-abstention; theoretical conditions under a formal hallucination model | Test-based correctness | Theoretical result: properties confer higher confidence under a formal model of hallucinations | Central: proxies produced by the same model corroborate rather than catch errors; dissociative transformations decorrelate errors | High as a design principle: an SR verifier should check the answer via a different route (e.g., recompute a number from another table, ask the inverse question) rather than re-ask the same question |
| P05r | LLM-as-Judge for Semantic Judging of Powerline Segmentation in UAV Inspection | 2026 | F1 | C | none | Repeatability (identical inputs, ICC/agreement) and sensitivity of scores and confidence to controlled progressive degradation | Controlled corruption levels (constructed ground truth); no human labels | None | Judge is offboard and separate from the segmentation model (independent model, different modality) | Low-medium: repeatability and graded-perturbation sensitivity are cheap pre-checks for a verifier, but they do not establish accuracy against experts |
| P20r | Utilizing Large language models to select literature for meta-analysis shows workload reduction while maintaining a similar recall level as manual curation | 2025 | F4 | B | title/abstract screening | Recall, workload reduction, precision, F1 vs manual curation; choose criterion combinations meeting a pre-set recall threshold | Manual inclusion decisions of the meta-analyses | None (pre-set recall threshold met empirically on the same data) | Multiple LLMs compared; not analysed for error dependence | Very high (SR-native): shows recall can swing with model version on the same prompt - a direct drift risk for living reviews |
| P28r | Testing the utility of GPT for title and abstract screening in environmental systematic evidence synthesis | 2025 | F4 | C | title/abstract screening | Recall (sensitivity), specificity, precision, F-measure, work saved over sampling vs human screening decisions at different probability cutoffs | Human screening decisions (three-reviewer consistency check: 88% agreement) | None | Not addressed | High (SR-native): typical single-review validation; illustrates the recall-workload trade-off and the absence of any guarantee transferable to the next review |
| P26r | Validation of a two-stage automated screening pipeline for medical systematic reviews: a stratified concordance study with three independent human reviewers, using PABAK and Gwet's AC1 | 2026 | F4 | C | title/abstract screening | Stratified blind validation by three physicians (185 records) with sensitivity, specificity, PABAK, Gwet's AC1, WSS, NNR; pairwise and majority references | Three independent physicians (pairwise and 2-of-3 majority) | None (CIs; Stage 2 CIs too wide for a claim) | Human reviewers judged blind to automated labels; explicitly flags designer-as-validator non-independence | Very high (SR-native): a model of honest validation - stratified blind sampling, prevalence-robust agreement, and explicit non-independence of the pipeline designer |
| P27r | When to Act, Ask, or Learn: Uncertainty-Aware Policy Steering | 2026 | F3 | A | none (transfer: verifier deciding accept / ask / escalate) | Conformal prediction over the verifier's choices returning a set (incl. 'none of the above'); act if singleton, ask clarification if ambiguous, request human intervention if incapable | Task success / human labels for calibration | Conformal coverage guarantee that the verifier selects the correct strategy (exchangeability) | Not addressed; notes systematic agreement bias of LLM/VLM verifiers | Medium: a three-way act / ask / escalate rule maps to SR verifier outcomes (accept, query the reviewer about criteria ambiguity, send to human) |
| P29r | AISysRev - LLM-based Tool for Title-abstract Screening | 2025 | F4 | C | title/abstract screening | Qualitative trial against gold-standard screening decisions by topic experts; categorises records into easy and boundary includes/excludes; refers to prior evaluation of 300,000+ decisions | Gold-standard decisions from experts who conducted the original SR | None | Not addressed | Medium (SR-native, weak evidence): supports routing boundary records to humans but provides no error rates |
| P32r | MetaMind: A multi-agent transformer-driven framework for automated network meta-analyses | 2025 | F4 | C | search, data extraction, synthesis | Component-level validation vs manually performed NMAs: retrieval recall/precision/F1, extraction accuracy, agreement of NMA estimates | Manually curated reference NMAs | None | Aggregator LLM cross-validates extracted values (not independent of extractors) | High (SR-native): an example of certifying stages separately, which leaves compounded error across the pipeline unmeasured |

## F. Quote verification

66/66 extraction quotes found verbatim (whitespace/hyphenation-normalised) in the full texts by `scripts/check_quotes.py`; per-quote results in `quote_checks.csv`.


## G. File index

`protocol.md` (with changelog), `CONTEXT.md` (terms), `search_log.csv`, `raw_exports/`, `asta/A1.json`, `records_dedup.csv`, `screening_*.csv`, `prisma_counts.json`, `seed_set.csv`, `sampling_order.csv`, `analysis_sample.csv`, `fulltext_fetch_log.csv`, `fulltext_txt/`, `extraction.jsonl`, `quote_checks.csv`, `time_log.csv`, `scripts/`.
