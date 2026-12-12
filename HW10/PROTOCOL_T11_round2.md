# T11 round 2 pre-registration: learn P(y | x) from paper features and pick the bank by it

**Status:** FEATURES FROZEN 2026-12-10 (outputs/t11_r2_features.json, sha256 e4b823a7cbc2...); evaluation not run. Text below is v3.1; analysis plan frozen except for amendments made before any y is read.

**Changes:**
- **v2:** title/abstract features replaced criteria features.
- **v3 (user's specification):**
  - Only records with a complete title and abstract are used.
  - Each review is described by its papers' features and its own metadata (paper titles, abstract style,
    tables/numbers, publication types, and publication time; optionally the publishing journal and the review team).
  - A model of P(y | x) is learned on the bank, so that a new review without labels gets the bank reviews whose
    escape is expected to be like its own. U and r are then computed from that bank.

## 1. Question and why

- **The question.** For a new review with no labels, can we find, from label-free features x, the bank reviews whose
  escape r is like the new review's, and compute U from them, so that the certificate fits the new review?
- **Formally.** Estimate P(y | x) on the bank, where y = the review is unsafe (r > τ) and x = label-free review
  features. The new review is then exchangeable with its matched bank given x.
- **Professor, 12/09 discussion.** Describe each review by the skills that screening it requires (reading numbers
  or tables, combining sections); "the problem becomes building a classifier"; "find the X that predicts Y".
  Source: `HW11/教授回饋_1209.md`.
- **T10 feedback, point 5.** Find X that predicts Y, then match or weight the bank on X (weighted or conditional
  conformal). Validate on held-out periods and types.
- **What this assumes.** Matching on x works only if the relation of y to x is the same in the bank and in new
  reviews: covariate shift (Garg et al., 2022, Prop. 1; Tibshirani et al., 2019, weighted conformal).
- **What it can give.** Exact conditional coverage for every x is impossible without assumptions (Foygel Barber,
  Candès, Ramdas and Tibshirani, 2021). The target is coverage within the matched bank, checked empirically.

**How this differs from round 1:**
- Round 1 used equal-weight distance on agent-behaviour features.
- Round 2 uses (a) paper text and publication features, independent of the agents, and (b) a **learned** model of
  P(y | x), so features that do not predict escape do not drive the matching.

**Known risks, stated in advance:**
- **Scale.** Only 80 reviews, 20 unsafe (r > 5%) and 30 with any escape. A model with about 15 features may
  overfit, and ridge penalties and leave-one-out evaluation only partly guard against it.
- **The probe set.** The probe is the 50 random candidates, about 97% of them finally excluded, so their features
  may describe the search more than the eligible studies.
- **What x cannot see.** Most escapes trace to review-team practice, which x may not reveal. A negative result is
  reportable: these features fail; it does not show that banks cannot be tuned.

## 2. What stays fixed

- **Data:** the 80 T10 units, their 50 random candidates each (drawn without labels), and the frozen splits.
- **Paper data:** title, abstract, year and publication types from `data/abstracts.json` (T10).
- **Optional F17–F18** need one PubMed fetch of public metadata (section 3.3). No LLM calls.
- **Labels and target:**
  - y_review = 1 if C2 escape r > 5% (20 of 80), else 0; r is reported alongside.
  - C1 and C3 are secondary.
- **Certificate:** split conformal with α = 0.1 and τ = 5%.
- **Never used in x:** labels, included studies, agent decisions or reasons (round 1).

## 3. Features

### 3.1 Complete records

- **Definition.** A probe record is complete if its title is non-empty and its abstract has at least 50 words.
- **Where features come from.** Paper features (F1–F11) are computed on complete records only.
- **Low-coverage flag.** A review with fewer than 20 complete records is flagged, and its paper features are still
  computed.

### 3.2 Features from cached data

| # | Group | Feature (per review) | Stands for |
|---|---|---|---|
| F1 | Title | Median title length in words | Title informativeness |
| F2 | Title | Share of titles with a colon (subtitle) | Title style |
| F3 | Title | Share of titles with a trial acronym: a token of 3 or more capitals, digits allowed, excluding a stop list of common abbreviations (`HIV`, `DNA`, `RNA`, `MRI`, `CT`, `PET`, `COPD`, `USA`, `UK`, `ICU`, `RCT`) | Named trials, hence companion reports |
| F4 | Title | Share of titles that signal a secondary report: `secondary analys\|post[- ]hoc\|subgroup\|sub-?study\|ancillary\|follow[- ]up\|long[- ]term\|extension\|pooled analys\|re-?analys\|exploratory analys` | Companion reports |
| F5 | Abstract | Median abstract length in words | Information available |
| F6 | Abstract | Share of structured abstracts: two or more of `background\|objectives?\|methods?\|results?\|conclusions?\|purpose\|design\|setting\|participants\|interventions?\|measurements` followed by `:` | Abstract style |
| F7 | Abstract | Share reporting results in the abstract: `\d+(\.\d+)? ?%\|\bp ?[<=>] ?0?\.\d\|95 ?% ?ci\|confidence interval\|sensitivity\|specificity\|odds ratio\|hazard ratio\|relative risk\|risk ratio\|mean difference` | Whether numbers/tables are needed from the full text |
| F8 | Abstract | Share stating a design: `randomi[sz]ed\|cohort\|case[- ]control\|cross[- ]sectional\|prospective\|retrospective\|consecutive` | Design visible in the abstract |
| F9 | Abstract | Share with secondary-report wording in the abstract (F4 pattern) | Companion reports |
| F10 | Publication | Share of non-primary publication types (Review, Editorial, Comment, Letter, Guideline) | Pool composition |
| F11 | Publication | Share of trial publication types (Randomized Controlled Trial, Clinical Trial) | Pool composition |
| F12 | Publication | Median (review year − paper year) | Age of the evidence |
| F13 | Review | Share of probe records that are complete (before the restriction) | Abstract availability |
| F14 | Review | Review year (`date_year`) | Publication time |
| F15 | Review | Review type (DTA = 1) | Topic family |
| F16 | Review | log number of candidates | Search breadth |

Because F14 and F15 are features, the time and type splits become descriptive. Leave-one-out and random splits are
the primary evaluation.

### 3.3 Optional, needs one PubMed fetch (free, public metadata; included only if approved)

- **F17 journal mix of the candidates:** the share of complete records from the five most frequent journals of that
  review's probe set, as a concentration measure.
- **F18 review team:** used as a similarity, not as a feature. Two reviews share a team if they share at least two
  authors (PubMed author lists of the review records). A sensitivity analysis gives teammates' reviews priority in
  the matched bank.

### 3.4 Fixed before looking at y

- **Degeneracy rule.** All features are computed and inspected **without y or r**. A feature on which fewer than 8
  reviews differ from the most common value is dropped, and the drop is recorded.
- **No rule changes afterwards.** Rules are not edited after this inspection.
- **Standardisation.** Features are z-scored on the bank of each fit.

## 4. Method

1. **Model of P(y | x).** Ridge-penalised logistic regression of y on F1–F16, fitted on the bank only, with λ from
   {0.1, 1, 10, 100} chosen by inner leave-one-out log-loss. This is the "classifier" in the professor's sense.
2. **Matched bank.** For a new review, compute its predicted risk p̂(x). The matched bank is the K = 30 bank reviews
   with the closest p̂, which gives U = 28th smallest r.
   - K = 30 follows the bank-size result: P(coverage < 80%) ≈ 1% at K ≥ 30.
3. **Certificate.** U from the matched bank, compared with τ = 5%. r of the new review is revealed only for
   evaluation.

## 4b. What "related" means (v3.1, added 2026-12-10 after features were computed, before any y is read)

**Definition.** A matched bank is **related** to a new review if the new review's escape r behaves like one more
draw from the bank's escapes. That is exchangeability given x. Similar x is only the means; related is about y.

**Checks.** With one r per review, relatedness cannot be checked for a single review. It is checked over many
held-out reviews, with leave one out and random splits.

| Check | What it measures | Related if |
|---|---|---|
| R1 Rank position | For each held-out review, the share of its matched bank with r below it, with ties split at random (randomised PIT). Under exchangeability these positions are uniform on [0, 1] | KS test against uniform p > 0.05, and at most 10% of positions above the 90% mark (= coverage ≥ 90%). Reported with a histogram; non-rejection is not proof |
| R2 Informative | Spearman(r of the held-out review, mean r of its matched bank) across held-out reviews | ρ > 0 with permutation p < 0.05: the matched bank carries information about the new review's escape |
| R3 Closer than chance | Mean abs(r_new − median r of the matched bank) against random 30-review banks (1,000) | Smaller, permutation p < 0.05 (this is S3a) |
| R4 Calibrated risk | Predicted P(y = 1 \| x) against observed y in thirds of predicted risk; Brier score against the base-rate Brier | Observed rate rises across thirds, and Brier is below base rate |

**In deployment** (no label for the new review), only label-free checks are possible:
- **Support check.** Each feature of the new review lies within the bank's 2.5–97.5 percentile range, or its
  Mahalanobis distance to the bank is within the bank's own 95th percentile. If not, the review is flagged as
  outside the bank, and the all-eligible bank is used.
- **Risk band.** The spread of predicted risk within the 30 matched reviews is reported.

**Decision use.**
- R1 and R2 are added to S2 and S3:
  - S2 requires R1 (coverage ≥ 90% and no KS rejection);
  - S3 requires R2 and R3.
- R4 is descriptive.

## 4c. Amendment v4 (2026-12-10, agreed with the user before any y is read; supersedes 4 and 5 where they differ)

**The user's question.** Pick one of the 80 reviews as the new review. Do label-free features find the bank
reviews whose escape is closest to its escape? Every review serves once as the new review (leave one out; the bank
is the other 79). The matched bank is always K = 30.

**Two ways to match:**
- **Method A, one feature at a time.** Match on the 30 bank reviews nearest in that feature, with random
  tie-breaking (seed 2026). All 16 features are tried; Holm across them.
- **Method B, combination (primary).** Ridge regression of rank(r) on z-scored F1–F16, fitted on the bank. λ is
  chosen in {0.1, 1, 10, 100} by inner leave-one-out (closed form). Match on the 30 bank reviews nearest in
  predicted rank.
  - y is **continuous r** (ranks), not r > 5%.
  - The binary AUC for r > 5% is reported as secondary.

**Measures** (mean r is used, not the median: with 50 of 80 reviews at r = 0, a 30-review median is almost always
0):

| ID | Measure | Criterion |
|---|---|---|
| **S1** (method B) | Leave-one-out Spearman(predicted rank, r) over 80. Permutation p: r permuted and the whole leave-one-out refit, λ selection included (1,000) | ρ > 0, p < 0.05 |
| **R3** (closer than chance) | Mean over held-out reviews of abs(r_i − mean r of the matched 30), against random 30-review banks (1,000 draws per review set). Method B is primary; method A per feature with Holm | p < 0.05 |
| **R2** (informative) | Spearman(r_i, mean r of the matched 30) over 80, against the same random banks | p < 0.05 |
| **S2 / R1** (valid) | U = 28th smallest r of the matched 30. Coverage over 80, with a Clopper-Pearson CI. Randomised conformal rank positions, KS against uniform | coverage ≥ 90%, KS p > 0.05 |
| S3b | Reviews in the lower half of predicted rank: median matched-bank U against the all-bank leave-one-out U, and their coverage | lower U with coverage ≥ 90% |

**Size controls (section B of the user's discussion):**
1. **Restricted held-out set.** Every measure is repeated with held-out reviews limited to those with at least 10
   included studies (the bank is unchanged).
2. **Size matcher.** Matching on n_included is reported as a reference. It is not deployable, because it needs
   labels; it shows how much closeness reflects review size alone.
3. **Study-level closeness.** abs(r_i − pooled escape of the matched 30), where pooled escape = sum of misses ÷ sum
   of included studies, as for R3.

**Changes to section 5:**
- The 50 random 40/40 splits are dropped: K = 30 of a 40-review bank is nearly the whole bank.
- Time and type splits report only method B's held-out Spearman, fitted on the bank side.
- Round-1 comparison (S5): method B with the 14 round-1 profile features.

**Decision rule.** Unchanged. If S1 is not met, round 2 is negative for method B; method A results are descriptive
unless a feature passes R3 after Holm.

## 5. Evaluation and success criteria

All fits use only the bank of each evaluation, so the evaluated review is never in its own model.

| ID | Question | Analysis | Criterion |
|---|---|---|---|
| **S1** (primary) | Does x predict y out of sample? | Leave one review out: fit on 79, predict the held-out review. AUC of p̂ for y. Permutation p: refit with y permuted (1,000) | AUC > 0.5 and p < 0.05 |
| S1b | Also on r | Spearman(LOO p̂, r) | descriptive |
| S1c | Which features | Coefficients of the full-80 fit, with bootstrap sign stability | descriptive, never used for selection |
| **S2** (valid) | Does the matched bank keep coverage? | LOO: matched-bank U for each review; coverage over 80, Clopper-Pearson CI. Also 50 random 40/40 splits (K = 30 within the 40-review bank): mean coverage | LOO coverage ≥ 90% and random-split mean ≥ 90% |
| **S3** (useful) | Are matched reviews like the new review? | (a) Mean abs(r_new − median r of the matched bank) against random 30-review banks, permutation p. (b) For reviews with p̂ below the bank median: median U of the matched bank against the all-bank LOO U, with coverage in that group | (a) p < 0.05 and (b) lower U with coverage ≥ 90% in the low-risk group |
| S4 | Held-out time and type | Time split (37 → 43) and type split (45 → 35): S1–S3 with the bank as the training set; F14 and F15 are confounded here | descriptive |
| S5 | Round-1 comparison | The same pipeline with round 1's 14 profile features | descriptive |

### Decision

| Outcome | What happens |
|---|---|
| **S1 not met** | Round 2 is negative. No new features are tried, and the result is reported as "these paper and metadata features do not predict escape". The all-eligible-bank rule stays. |
| **S1 met, S2 not met** | Report that x predicts y but matching breaks coverage. |
| **S1–S3 met** | The learned-risk matched bank is reported as a candidate design for exchangeability given x. It is untested beyond these 80 reviews: the features were chosen with T10's error categories in view. |

## 6. Disclosure

- **Overlap with round 1.** F13 equals round 1's P14 inverted; its round-1 correlation with r within the 37-review
  bank was +0.20 in this orientation.
- **Prior knowledge.**
  - The other feature ideas come from T10's error categories (full text 50, broader than stated 26, companion
    reports 20) and the 12/09 discussion.
  - F14–F16 overlap T10's bank-study features (search year, review type, log candidates), none of which was
    significant there.
  - No other feature value has been computed.

## 7. Outputs

- `scripts/paper_features.py` → `outputs/t11_r2_features.json`, written first, with no labels.
- `scripts/round2_eval.py` → `outputs/t11_r2_results.{json,md}`.

**References:**
- Garg et al., ICLR 2022 (arXiv 2201.04234).
- Tibshirani, Barber, Candès and Ramdas, "Conformal Prediction Under Covariate Shift", NeurIPS 2019.
- Foygel Barber, Candès, Ramdas and Tibshirani, "The limits of distribution-free conditional predictive inference",
  Information and Inference, 2021.
