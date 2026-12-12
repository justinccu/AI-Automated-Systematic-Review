# T11 final paper: outline (ACL long paper)

## Format

- ACL style (`acl.sty`, ACL Rolling Review template).
- 8 pages of main content. References, the required **Limitations** section and an optional **Ethics** statement do
  not count. Appendices follow the references.
- Must be self-contained for readers outside the class (C11.3).

## Working title

**Certifying an AI Second Screener Before It Screens: Zero-Label Bounds on Error, Shared Misses and Independence for
Systematic-Review Screening**

## Criteria map

| Criterion | Where it is answered |
|---|---|
| C11.1 Improvement (at least one full iteration) | §7: the T10 findings lead to T11 changes A–E (three-part certificate, rescue ratio, loss size); bank tailoring rounds 1–2 (idea → pre-registration → evaluation → revision); safeguards |
| C11.2 Conclusions and what is not guaranteed | §8 Conclusion, Limitations, and Table 5 "guaranteed / not guaranteed" |
| C11.3 Self-contained 8-page paper with related work and limitations | the whole paper; §2 Related Work draws on T7 |
| C11.4 Reproducibility | §5.4 and Appendix A (models, prompt hashes, split hashes, costs, code, cache) |

## Professor feedback addressed

| Feedback | Where |
|---|---|
| T7 C2.2 (in-review audits) | §1, §3: zero labels on the new review |
| T8 C8.1 (certify independence and individual errors) | §4.2 |
| T8 C8.3 (exchangeability is an assumption; bank construction) | §3.3, §7 |
| T10 point 2 (range of pairs) | §6.1 |
| T10 point 3 (argue the design; ratio not raw rescue; within-review shuffle) | §4.2, §6.3 |
| T10 point 4 (test exchangeability directly; the 76% warning) | §6.2, §7.4 |
| T10 point 5 (find X; weighted/conditional conformal; per-study modelling) | §7.1–7.2; Limitations |
| T10 point 6 (loss size) | §6.4 |
| T10 point 7 (focus on the certifier; certify both targets) | §1 scope, §6.4 |
| 12/02 (behaviour profiles; test-equating anchors) | §7.1, §7.3 |
| 12/09 (skill features, X → Y, the GPA analogy; three references) | §7.2, §2, §7.5 |

---

## Abstract (≈ 200 words; draft)

- **Problem.** AI agents can screen titles and abstracts for systematic reviews, but a second AI screener is
  trusted only if its errors are rare and independent of the first's.
- **What we build.** A certifier that, before a screening pair works on a new review, bounds:
  - each agent's error;
  - the pair's shared misses (escape: eligible studies both agents exclude, which are lost for good);
  - the second agent's independence, as a rescue ratio.
- **How.** Split-conformal and risk-control bounds over a bank of completed Cochrane reviews. No labels are needed
  from the new review.
- **Evaluation.** 80 held-out CLEF TAR reviews and 13 real and simulated pairs.
  - The certifier decides correctly on 89.9% of 2,180 decisions; all real pairs are rejected.
  - Its bound holds on 98% of later reviews, where an independence baseline holds on 67% and certifies 11 unsafe
    reviews.
- **What it finds about current pairs.** No pair is safe at 5%. Blind cross-family agents share misses 8.2 times
  more than independence predicts, and the second agent rescues 0.32 of what an independent one would.
- **Tailoring the bank.** Two pre-registered rounds of label-free features fail to find bank reviews with similar
  escape. Matching on a score fitted to the bank's own escapes breaks coverage, and cross-fitting restores it.
- **Safeguards.** A few known anchor studies and adaptive conformal inference partly address per-review shift.
- **What remains unguaranteed.** The guarantee holds over reviews, not for any one review.

---

## 1 Introduction (≈ 0.9 page)

- **Motivation.**
  - AI screening is fast, but trust is the bottleneck (T7 quote).
  - Cochrane requires two independent reviewers (MECIR C39).
  - LLMs make correlated errors (Kim et al., 2025).
  - An excluded study never reaches full text, so a shared miss is permanent.
- **Gap (from the T7 survey of 32 studies):**
  - finite-sample guarantees are estimated inside the review they certify, which needs per-review expert audits;
  - none corrects for dependence between checkers.
- **Question (Problem B).** Before a second screener is put to work on a new review, can we certify its error rate
  and its independence from the first, with no labels from that review?
- **Idea.** Dependence and error are properties of the agent pair, so they can be measured on many completed
  reviews and transferred with a review-level exchangeability argument.
- **Contributions:**
  1. A three-part certificate: per-agent error bounds U₁ and U₂ (Bonferroni), a pair escape bound U, and a
     rescue ratio R with a lower bound and no fixed threshold. Expected escape is bounded by conformal risk
     control.
  2. A pre-registered evaluation on 80 held-out reviews and 13 pairs of known quality, showing that the certifier
     admits good pairs and rejects bad ones (89.9% correct) and that its bound transfers to later reviews (98%).
  3. Evidence on why current pairs fail: shared input, not shared model; 91% of shared misses trace to information
     outside the abstract.
  4. An improvement study of bank tailoring:
     - label-free features (agent profiles; 16 title/abstract/metadata features) do not identify reviews with
       similar escape;
     - learned matching must be cross-fitted to stay valid;
     - three label-free error estimators from the literature fail for rare-class escape, and ATC's
       identifiability result explains why.
  5. Two safeguards for per-review shift (anchor studies, adaptive conformal inference), and an explicit list of
     what remains unguaranteed.
- **Figure 1:** the pipeline. The bank feeds three bounds and a decision; the new review is screened; completed
  reviews feed back into the bank.

## 2 Related Work (≈ 0.7 page)

- **LLM screening for systematic reviews and SR-native validation.**
  - Retrospective recall and work-saved studies against completed reviews (Cai et al., 2025; Nykvist et al., 2025;
    Forbes et al., 2026; Pirani et al., 2026; Huotala et al., 2025).
  - otto-SR (Cao et al., 2025).
  - They validate a tool on past reviews but give no guarantee for a new one.
- **Stopping and recall certificates for technology-assisted review.**
  - Callaghan and Müller-Hansen (2020): hypergeometric stopping test.
  - Lewis et al. (2021, CIKM): QBCB recall certification.
  - Wang et al. (2024, ECIR): thresholds.
  - All need a random labelled sample from the review itself, or give no guarantee, and all cover a single screener.
  - CLEF TAR (Kanoulas et al., 2017–2019).
- **LLM judges with guarantees.**
  - Trust or Escalate (Jung et al., 2025): PAC agreement at item level, with labels from the same distribution and
    no dependence correction.
  - Conformal sets for LLM outputs; continual calibration collapses (Shihab et al., 2026).
- **Correlated errors.**
  - Kim et al. (2025); Bradley (2024); Bone et al. (2026).
  - Debate erases disagreement (Yang, 2026).
  - Measured, but never fed into a corrected guarantee (the T7 gap).
- **Conformal prediction and risk control.**
  - Split conformal (Vovk et al., 2005; Lei et al., 2018).
  - Conformal risk control (Angelopoulos et al., 2024).
  - Covariate-shift weighting (Tibshirani et al., 2019).
  - Limits of conditional coverage (Foygel Barber et al., 2021).
  - Jackknife+ (Barber et al., 2021).
  - Adaptive conformal inference (Gibbs and Candès, 2021).
- **Label-free performance estimation under shift.**
  - ATC (Garg et al., 2022); GDE (Jiang et al., 2022); agreement-on-the-line (Baek et al., 2022). Discussed and
    tested in §7.5.
- **Table 1** (from T8 slide 9): closest prior work, comparing guarantee, labels needed on the new review,
  dependence handling, and what is certified.

## 3 Problem Setup (≈ 0.7 page)

### 3.1 Screening pair and escape

- **Records.** A review has criteria c and candidate records; the expert label y is final inclusion (CLEF content
  qrels).
- **Pair rule.** A record reaches full text if either agent includes it (the OR rule).
- **Quantities per review k:**
  - e₁ₖ and e₂ₖ: the share of included studies each agent excludes;
  - escape rₖ: the share that **both** exclude;
  - rescues: the first agent's misses that the second includes.
- **Why escape and not error.** False inclusions cost only reading time; escapes are lost.
- **Two targets, reported side by side (T10 point 7):**
  - all included studies (primary);
  - abstract-answerable studies (secondary; post hoc).

### 3.2 What a certificate states

- **Policy parameters, set before seeing results:**
  - τ, the per-review tolerance (5%);
  - α, the share of reviews allowed to exceed it (0.1).
- **Statement.** P(r_new ≤ U) ≥ 1 − α over reviews. The certificate is issued if U ≤ τ.

### 3.3 Assumption

- **Exchangeability of reviews:** the new review and the bank reviews are drawn from the same population of reviews.
  It is stated as an assumption, not a guarantee (T8 C8.3).
- **Why it cannot be checked without labels.** By Garg et al. (2022, Prop. 1), accuracy on a new distribution is
  identifiable from unlabeled data only if p(y | x) is. Here y also depends on how a review team applies its
  criteria, which is not in x.

## 4 Method: the Certifier (≈ 1.0 page)

### 4.1 Bank rules

- **R1 Same agents.** Same model, version, prompt (checked by prompt hash) and temperature.
- **R2 Same label definition.** Same task and label definition.
- **R3 Largest eligible bank.** Use every review meeting R1–R2, with K ≥ 30. Do not select by similarity (§7).
  - Coverage given a bank follows Beta(k, K − k + 1). P(coverage < 80%) is 10.7% at K = 10 and 0.6% at K = 79.
- **R4 Feedback.** Completed reviews join the bank, and coverage is monitored.

### 4.2 Three-part certificate (answers T8 C8.1 and T10 point 3)

1. **Pair bound:** U = the ⌈(K+1)(1−α)⌉-th smallest rₖ (split conformal).
2. **Per-agent bounds:** U₁ and U₂ at α/2 each (Bonferroni). A single-agent certificate says one agent suffices,
   which halves cost and avoids the union's false inclusions.
3. **Independence: rescue ratio** R = Σ(x₁ₖ − bothₖ) / Σ x₁ₖ(1 − e₂ₖ).
   - Expected rescues are computed within each review, so hard reviews do not mimic dependence.
   - The 95% lower bound comes from a review bootstrap.
   - No pass/fail threshold is set: the review team applies its own (T10 point 3).
   - The raw rescue share is not used, because it also depends on the second agent's accuracy.
   - Relation to lift: lift = P(both) / (e₁e₂), through the identity P(both wrong) = (e₁ + e₂ − D)/2.
- **Decision.** Pair safe if U ≤ τ; one agent suffices if U₁ or U₂ ≤ τ; otherwise no certificate. The certificate
  is issued **before** the new review is screened.

### 4.3 How much is lost (T10 point 6)

- **Conformal risk control:** E[r_new] ≤ (Σrₖ + 1)/(K + 1) (Angelopoulos et al., 2024, Thm. 1).
- **Exceedance bound:** P(r_new > τ) ≤ (#{rₖ > τ} + 1)/(K + 1), the same theorem with an indicator loss.
- **Severity:** r − U on failing reviews.

### 4.4 Safeguards (developed in §7)

- **Anchor check.** k studies the team already knows must be included. If any is missed, the review is flagged and
  sent to humans. A Mondrian certificate is computed over unflagged reviews.
- **Adaptive conformal inference.** α is updated after each completed review.

## 5 Experimental Setup (≈ 0.8 page)

### 5.1 Data

- **Source:** CLEF TAR 2017–2019, 120 Cochrane reviews.
- **The 80 held-out units:**
  - 45 DTA and 35 Intervention;
  - 10 development reviews and other types are excluded;
  - one review per overlap group (Jaccard ≥ 0.5 or ≥ 10 shared eligible studies).
- **Criteria:** the review's own abstract (OBJECTIVES + SELECTION CRITERIA).
- **Records:**
  - all 1,896 finally included studies;
  - 50 random candidates per review, for label-free features;
  - 5,889 records in total.

### 5.2 Agents and pairs

- **Agents:**
  - first: DeepSeek (`deepseek-flash`, T = 0);
  - c1: DeepSeek at T = 0.6;
  - c2: Kimi (`kimi-k3`), blind;
  - c3: Kimi verify, which sees the first decision.
- **Prompt.** One screening prompt with an "include if plausible" instruction.
- **Real pairs (5).** C2 is primary (DeepSeek → Kimi); also Kimi → DeepSeek, DeepSeek-2 pairs, and an OR pair.
- **Simulated pairs (8).** The second reviewer excludes with probability q where the first missed and s elsewhere;
  there are also stronger first agents (each miss kept with probability 0.3). Echo is q = 1, s = 0.

### 5.3 Protocol, splits, baselines and metrics

- **Protocol.** Pre-registered before any test call (T10) and before each T11 round; all deviations logged.
- **Splits (frozen, sha256):**
  - time: 37 earlier → 43 later;
  - type: 45 DTA → 35 Intervention;
  - within-type time;
  - 200 random splits;
  - leave one review out (T11).
- **Baselines (T10):**
  - always deploy; κ rule;
  - independence product e₁·e₂;
  - pooled item-level CI;
  - Dawid–Skene;
  - 60-label in-review audit.
- **Metrics:**
  - coverage (Clopper–Pearson CI);
  - unsafe certificates issued;
  - median U;
  - admit/reject accuracy against held-out truth (truly admissible = ≥ 90% of test reviews meet the certified
    quantity at τ);
  - R, with positive and negative controls;
  - CRC and severity.

### 5.4 Reproducibility (C11.4; details in Appendix A)

- **Caching.** Every call is cached with its prompt hash; prompt hashes have been re-verified for all 5,889 × 3
  calls.
- **Splits.** Frozen with a hash.
- **Cost.** About $16 per 80-review bank (Kimi about $15, DeepSeek about $1); about 17k calls.
- **Code.** Repository link.

## 6 Results: does the certifier work? (≈ 2.0 pages)

### 6.1 The certifier admits good pairs and rejects bad ones (T10 point 2)

- **Table 2** (13 pairs, by split): truly admissible against admitted.
  - Overall: 741 correct admits, 52 wrong admits, 169 wrong rejects, 1,218 correct rejects → 89.9% correct.
  - Wrong admits are 6.6% of admits; wrong rejects are 18.6% of admissible cases.
  - Errors fall on borderline pairs.
  - Real pairs are rejected in 259 of 260 runs.
  - Dependent, strongly dependent and echo pairs are rejected 100%.

### 6.2 The bound transfers to later reviews, unlike the baselines (T10)

- **Table 3** (time and type splits, C2):

  | Method | Time split | Type split |
  |---|---|---|
  | Ours | 42/43 = 98% [88, 100], U 23.5%, 0 unsafe certificates | 34/35 = 97%, U 22.2% |
  | Independence product | 29/43 = 67%; certifies all 43, 11 unsafe | 69%, 9 unsafe |
  | Dawid–Skene | 67%; certifies 11 unsafe | — |
  | Pooled CI | 74%, no certificate | — |
  | κ rule | trusts 39/43, 9 unsafe | — |
  | 60-label audit | U 95%, never certifies | — |

- **Exchangeability tested directly (T10 point 4):**
  - escape distributions do not differ (KS p ≥ 0.38; low power);
  - profiles do separate the sides (type AUC 0.97, time 0.75);
  - coverage with all 80 reviews in the bank, leave one out: 90.0%.

### 6.3 Every real pair is dependent, and why

- **Figure 2:** a Venn diagram over the 1,896 included studies.
  - DeepSeek only 1.9% (36), both 5.5% (105), Kimi only 3.6% (68).
  - Independence predicts 0.68% shared misses → lift 8.16.
  - The identity checks exactly: (7.44 + 9.12 − 5.49)/2 = 5.54%.
- **Rescue ratio:**
  - C2 0.32 [0.21, 0.42] (lower bound 0.23); C1 (same model) 0.22; C3 (verify) 0.12; Kimi → DeepSeek 0.46.
  - Controls: simulated independent pairs 1.01, echo 0, within-review shuffle 1.00.
- **Error analysis of the 105 shared misses** (AI-assisted, post hoc; disclosed):

  | Cause | Count |
  |---|---|
  | Evidence only in the full text | 50 |
  | Review broader than its stated criteria | 26 |
  | Companion report of an included trial | 20 |
  | Genuine agent error | 6 |
  | No abstract | 3 |

  - All 105 passed Cochrane's human title/abstract screening, so the agents are stricter than human screeners.
  - The misses cluster: 105 escapes in 30 of 80 reviews; the top 5 reviews hold 52%.
- **Insight.** Dependence comes from the shared input, not the shared model: same-model R 0.22 against
  cross-family 0.32.

### 6.4 How much is lost

- **Expected escape.** The CRC bound is 7.8% against 4.4% observed (time split), and it holds on every fixed split.
- **Severity.** The only time-split failure (CD007868) exceeds U by 9.8 points, about 0.3 study (1 of 3 included).
- **Study-level pooled escape.** It fails: 7.3% against a naive bound of 5.4% and a cluster bootstrap of 5.9%. A
  study-level guarantee needs cluster-aware bounds.
- **Exceedance.** P(r_new > 5%) ≤ 25.9%: about one review in four loses more than 5%.
- **Secondary, abstract-answerable target.** U 0%, coverage 91%. Reported beside the primary target, never in its
  place (T10 point 7).
- **U against α.** α 0.05 → 23.5%, 0.1 → 17.3%, 0.2 → 9.1%, 0.3 → 4.0%: what a team would have to accept to
  certify C2.

## 7 Improvement: can the bank be tailored to a new review? (≈ 1.2 pages; C11.1)

### 7.1 Iteration 1: agent-behaviour profiles (pre-registered; 12/02)

- **Features.** 14 label-free features from 3 blind agents on 50 random candidates.
- **Result.** Profile distance against escape: ρ −0.06 (p 0.33). The profile-nearest-19 bank misses 4 of 43
  reviews, against 1 for the full bank.
- **Blind spot.** Unanimity is 95.5% on hard reviews against 95.6% on safe ones.

### 7.2 Iteration 2: title/abstract skill features and learned matching (pre-registered; 12/09)

- **Features.** 16 features over complete records (titles, abstract style, results reported, secondary-report
  wording, publication types, year, type, size).
- **Methods.** Single-feature matching, and ridge on rank(r) with leave-one-out matching (K = 30).
- **Result.** No signal:
  - leave-one-out ρ −0.18 (p 0.82); λ hits its maximum in all folds;
  - no feature is closer than random banks after Holm.
- **Finding: matching on a score fitted to the bank's own escapes breaks validity.**
  - In-sample ρ +0.33 against out-of-sample −0.18.
  - The low-risk half gets U 10.5% but coverage 80%.
  - Cross-fitting restores coverage (90.0%; halves 87.5% and 92.5%) with no gain in U (17.3%).
- **Lesson.** A tailored bank is valid only when matched out of sample, and useful only when X predicts escape.

### 7.3 Safeguard 1: anchor studies (test-equating anchors; 12/02)

- **Results (exploratory; random anchors):**

  | k | Sensitivity | False alarms | Unflagged coverage | U, unflagged vs all-bank |
  |---|---|---|---|---|
  | 5 | 43% | 12% | 91% | 16.7% vs 18.1% |
  | 10 | 64% | 20% | 92% | 11.1% vs 18.0% |

- **Why it works.** Escapes cluster within reviews, and a missed anchor reveals the team's practice.
- **Pre-stated usefulness criterion** (sensitivity ≥ 50% at k = 5): not met.

### 7.4 Safeguard 2: adaptive conformal inference over time

- **All reviews in time order:** fixed α already misses 10.0%, and ACI adds nothing.
- **Intervention stream:** fixed α misses 20% (random orders reach this 4.2% of the time, so drift is confirmed;
  this resolves the T10 "76%" warning). ACI with γ = 0.1 misses 12%, withholding 12% of certificates.
- **Caveat.** The guarantee is loose at these lengths (±0.40 over 25 reviews).

### 7.5 Label-free error estimation from the literature (12/09 references)

- **GDE fails.** Disagreement over error is 0.24 [0.19, 0.30], against 0.7–1.3 in Jiang et al.
- **The identity holds.** It explains lift.
- **ALine works only pooled.** Pooled error 0.43 against 1.17 for the no-shift baseline; one review at a time 8.59
  against 6.98.
- **ATC cannot run** (no confidence scores). Its Prop. 1 explains the blind spot.
- **The common obstacle.** Escape is a rare class: on random candidates, DeepSeek makes 367 false inclusions
  against 9 escapes.

## 8 Discussion and Conclusion (≈ 0.5 page; C11.2)

- **Answer to Problem B.**
  - Yes, a certifier can bound per-agent error, shared misses and independence before screening, with zero labels
    on the new review, and it decides correctly on ~90% of pairs of known quality.
  - No, current LLM pairs cannot be certified at 5%, and the certifier says so correctly.
- **Table 5: guaranteed against not guaranteed.**

  | Guaranteed (under exchangeability) | Not guaranteed |
  |---|---|
  | Coverage over reviews | Any single review |
  | Expected escape | Exchangeability itself (only monitored) |
  | Calibrated independence measure | Non-Cochrane reviews, reviews after 2018, new agent versions |
  | | Single-agent certificate behaviour (never triggered) |
  | | Full-text-only studies |

- **Implications.** A second LLM is not a second check, so certify before trusting dual-AI screening. Bank size
  matters more than similarity; matching must be out of sample.

## Limitations (required; does not count toward the 8 pages)

- One collection (CLEF TAR, Cochrane, ≤ 2018); 80 reviews; low power (only strong signals detectable, ρ ≳ 0.28).
- The error-analysis categories are AI-assisted judgments from titles, reasons and abstract length.
- The anchor, ACI and cross-fit analyses are exploratory and post hoc; anchors were random.
- Agent drift: the providers' models may change under the same name, so a drift gate is needed before reuse.
- No human second reviewer was tested.
- T10 point 5 is only partly done: exclusion-reason shares and per-study modelling remain.
- A Spearman tie-handling error in T10 was corrected (+0.27 → +0.14).

## Ethics statement (short)

- Public data only; no personal data.
- Cost and energy are reported.
- The risk is misplaced trust in automated screening, which the certificate is meant to reduce.

## Appendix (after the references)

- **A. Reproducibility:**
  - model IDs and endpoints; full prompts; prompt sha256; parameters;
  - split files and sha256; cache layout;
  - per-agent calls, tokens and dollars;
  - script → table map; runtime; commands.
- **B. Pre-registration and deviation log:** summaries of PROTOCOL, PROTOCOL_T11 and PROTOCOL_T11_round2.
- **C. Error-analysis rules and examples.**
- **D. Full 13-pair table by split.**
- **E. Round 2 feature definitions, distributions and per-feature results.**
- **F. Label-free estimator checks** (GDE table, ALine details).
- **G. Proofs or derivations:** the identity; the Beta coverage; the CRC exceedance bound.

## Figures and tables

| Item | Content | Source |
|---|---|---|
| Fig. 1 | Pipeline | new |
| Fig. 2 | Venn diagram + strip of r with U and τ | progress deck slide 1 |
| Fig. 3 | Coverage strips: large other-type bank against small same-type bank; Beta risk by K | progress deck slide 3 (reworded per T10 point 4) |
| Tab. 1 | Closest prior work | T8 slide 9 |
| Tab. 2 | 13 pairs: admit against admissible | `t11_A_pairs_3part.md` |
| Tab. 3 | Certificate against baselines | `results_t10_baselines.md` |
| Tab. 4 | Improvement iterations and safeguards | T11 outputs |
| Tab. 5 | Guaranteed against not guaranteed | §8 |

## References to verify before final

- Kanoulas et al.: CLEF TAR overviews 2017, 2018 and 2019.
- Lewis et al. 2021 (CIKM, QBCB); Callaghan and Müller-Hansen 2020 (Systematic Reviews); Wang et al. 2024 (ECIR).
- Cochrane MECIR C39.
- Vovk et al. 2005; Lei et al. 2018.
