# T11 pre-registered protocol: agent-behaviour profiles for choosing the bank

Status: **APPROVED (2026-12-04).** Nothing below changes after the first T11 result is computed. Any
change is logged under "Deviations" with its date and reason.

## 1. Question and motivation

T10 showed that the review-level certificate is valid but too wide (U 17-24%). Two of its findings set up T11:
- No bank built from topic similarity (embeddings), review type or other metadata narrowed U.
- The pair's shared misses are invisible to agreement statistics.

On 2026-12-02 the professor argued that topical similarity is the wrong notion of exchangeability (HW11 notes). For
our purpose, two reviews are "similar" if the agent pair behaves alike on them. The two agents can be run on any review
without labels, so their behaviour is a label-free signal. This mirrors common-person test equating, where the same
examinees take two test forms to put the forms on one scale.

**Hypothesis H.** Reviews on which the agents produce similar behaviour profiles have similar combined escape r.
Building the bank from the profile-nearest reviews therefore gives a certificate that stays valid and is narrower
for reviews that resemble easy bank reviews.

**Known risk, stated in advance.** A profile sees where the agents disagree. It cannot see where they are wrong
together, and shared misses are exactly what r counts (T10, slide 7). H can hold only if visible behaviour co-varies
with the invisible shared misses across reviews. T11 tests whether it does, and a negative result is reportable.

## 2. What stays fixed from T10

- **Data:** the 80 units and record samples (`data/units_t10.json`), and the frozen splits (sha256 eb31891c).
- **Agents, prompts and cached decisions:** no new screening in round 1.
- **Target:** included-level combined escape r.
- **Certificate:** split-conformal U, U1, U2 and rescue lower bound rho_L, with alpha = 0.1, tau = 5% and
  rho\* = 0.5; the same decision rule (dual / single / none).
- **Comparators:** all-reviews bank, same-type bank, embedding-nearest-19 bank (T10), and baselines B0/B1/audit as
  reported in T10.
- **Primary pair:** C2 (DeepSeek first, blind Kimi second). C1 and C3 are reported as secondary.

T11 changes only **which bank reviews are used to compute the certificate** for a new review.

## 3. Round 1: profile from existing data (no API cost)

### 3.1 Probe set

The probe set is each review's 50 random candidates (`random_sample`). They were drawn without labels and screened by
every blind agent in T10. Whether a probe record is included is never used.

### 3.2 Agents in the profile

Three blind agents: `first` (DeepSeek, T = 0), `c1_second` (DeepSeek, T = 0.6) and `c2_second` (Kimi, blind).
`c3_verify` is not used: it sees the first decision and never ran on the probe set.

### 3.3 Profile: 14 label-free numbers per review, computed on the probe set

| # | Feature |
|---|---|
| P1-P3 | include rate of first, c1_second and c2_second |
| P4 | disagreement rate, first vs c2_second |
| P5 | disagreement rate, first vs c1_second |
| P6 | share of probe records where the three agents are not unanimous |
| P7 | share where first excludes and c2_second includes (visible rescue) |
| P8 | share where first includes and c2_second excludes |
| P9-P13 | among first-agent exclusions, the share whose stated reason falls in each category: accuracy/outcome data not mentioned; study design; not a primary study; population; index test or intervention. Categories come from the T10 keyword rules applied to the reason text only |
| P14 | share of probe records without an abstract |

Missing values (for example, no first-agent exclusions) are set to the bank median.

### 3.4 Distance and bank

- **Standardisation:** z-scores, using the mean and SD of the **calibration units of the split**.
- **Distance:** Euclidean distance between z-scored profiles.
- **Profile bank (primary):** the 19 calibration units nearest to the new review, giving U = 18th smallest r. This is
  the same K as T10's embedding-nearest bank, so the two are directly comparable.
- **Sensitivity:** K = 29, and a distance-weighted bank with the same weighting as T10.
- **Guard:** abstain if the new review's mean distance to its 19 neighbours exceeds the 95th percentile of the same
  quantity for calibration units (computed leave-one-out).

### 3.5 Step S1: signal check on the bank only

Uses the 37 calibration units of the time split (search year <= 2014). No test unit is touched.
- Spearman correlation between pairwise profile distance and |r_i - r_j| (C2), with a one-sided permutation p-value:
  10,000 permutations of unit labels, H1: negative correlation.
- The same statistic for the T10 embedding distance, on the same 37 units, as the comparator.
- Descriptive: Spearman of each profile feature with r, within the 37 units.

### 3.6 Step S2-S4: held-out evaluation

The profile definition in 3.3-3.4 is frozen before this step, whatever S1 shows. Each held-out review gets a
certificate from its profile bank:
- **Primary:** the time split (37 calibration, 43 test).
- **Secondary:** the type split (45 DTA certify 35 Intervention), and the first 50 of the 200 random splits (as in
  T10 for per-review banks).

## 4. Round 2: improve the profile (contingent; needs a budget decision)

Round 2 runs if round 1 does not meet S1, or meets S1 but not S3.

The pre-registered improvement is a **harder probe set**: for each review, the 50 candidates most similar to the
review's title, objectives and criteria (BM25 over title and abstract; no labels), screened by the three blind
agents. The profile, distance, bank, S1 and S2-S4 are then repeated unchanged on this probe set.

The cost estimate and go/no-go are decided with the user after round 1. Any additional or alternative change (for
example, a third agent given different information) is logged as a deviation before it is run.

## 5. Success criteria (fixed now)

| # | Criterion | Condition | Where |
|---|---|---|---|
| S1 | Signal | Spearman(profile distance, abs r difference) < 0, with one-sided permutation p < 0.05; reported beside the embedding value | 37 time-split calibration units |
| S2 | Valid | profile-bank coverage of the 43 later reviews >= 90% (Clopper-Pearson CI reported); random-split mean coverage reported | held-out |
| S3 | Useful | median U of the profile bank < 23.5% (the T10 all-reviews value on the time split), **or** at least one certificate issued with 0 certified-unsafe | held-out |
| S4 | Abstains well | the coverage-failure rate among abstained reviews exceeds the rate among accepted ones (descriptive; failures are few) | held-out |

H is supported if S1, S2 and S3 all hold. If S1 fails in both rounds, T11 reports that agent behaviour on unlabeled
records does not reveal shared-miss risk in this data, with the blind-spot analysis.

## 6. What is analysed and reported regardless of outcome

- **Coverage, median U, abstentions and the decision table** for the profile bank against the T10 banks, on every
  split.
- **The blind-spot analysis:** on reviews with high r, whether the agents agree more on the probe set than on
  low-r reviews. In the four example reviews inspected while designing this protocol, agreement was higher on the
  harder reviews.
- **Cost:** tokens, money and expert labels; round 1 adds none.

## 7. Disclosure of what was seen before freezing

- T10's feature analysis used all 80 units, test units included. It found the C2 disagreement rate on the probe set
  correlates +0.27 with r (p = 0.13).
- While designing this protocol, the profiles and r of four units were inspected: CD001261, CD012233, CD008874 and
  CD005139. The reason-category features (P9-P13) were chosen from T10's error-analysis categories, not tuned on
  these units.
- S1 uses only time-split calibration units, so its test is not affected by the inspected units. The S2-S4 test set
  contains some of them.

## Deviations

- 2026-12-04, round 1 results (no deviation). Results are in `outputs/t11_round1_S1.md` and
  `outputs/t11_round1_heldout.md`.
  - **S1 not met:** profile Spearman -0.050 (p 0.287), embedding -0.020 (p 0.471).
  - **On the time split, C2:** the profile-19 bank covers 39/43 = 91% (CI 78-97%) with median U 17.0%, against
    42/43 and 23.5% for all reviews. Its failures rise from 1 to 4, and on 50 random splits it gives no gain
    (89.2%, U 17.3% against 90.1%, 17.5%).
  - **S3 and S4:** S3 is met on median U only; no certificate is issued. S4 is met descriptively (1 of 4 abstained
    reviews failed, against 3 of 39 accepted).
  - **Blind spot:** probe-set unanimity is 95.5% on reviews with r > 5% and 95.6% on the rest.
  - **H is not supported.** Round 2 is triggered.

- 2026-12-04, **PROPOSED, not yet approved or run: direction B, a profile metric learned on the bank.**
  - **Reason.** In round 1, the 14 features enter the distance with equal weight. Within the bank, single features
    correlate with r at up to +0.44 (P12, population reasons) and about -0.25 (include rates), while others are
    near 0. Equal weights may drown the informative ones. Direction B learns from the bank's labels which
    behaviours matter, and still needs no label from the new review. It is the professor's "similar for the
    purpose" made explicit.
  - **Model.** Ridge regression of r (C2) on the 14 z-scored features, with lambda in {0.1, 1, 10, 100} chosen by
    leave-one-out within the calibration units.
  - **Gate B-S1** (calibration units only; B stops here if it fails):
    - leave-one-out MAE below the MAE of predicting the calibration mean, **and**
    - Spearman(leave-one-out predicted r, r) > 0 with one-sided permutation p < 0.05 (10,000).
  - **Bank.** The 19 calibration units whose predicted difficulty r-hat is nearest to the new review's r-hat.
    Calibration r-hat are leave-one-out (cross-fitted) predictions; the new review's r-hat comes from the model fit
    on all calibration units.
  - **Evaluation.** S2-S4 exactly as round 1: time split primary, then type split and the first 50 random splits.
    Compared with round 1 and the T10 banks.
  - **Option needing separate approval.** Add the 8 T9 dev reviews dated <= 2014 to the training set for the weights
    only, not to any bank, to reduce overfitting. Their probe set is the T9 guard sample (50 random candidates,
    screened by the same three agents). Reported with and without.
  - **Cost:** none (cached data only).

- 2026-12-04, **PARKED (not scheduled): the user's criterion-checklist idea.**
  - **What it is.** Both agents judge each eligibility criterion as met, not met, or not reported in the abstract,
    with evidence. A record is excluded only if both agents exclude it and name the same failed criterion;
    anything else goes to full text.
  - **Why it may help.** "Not reported" separates missing information from failure. That is the largest T10 loss
    class: 50 of 105 C2 losses need the full text. Criterion-level disagreement also gives a richer label-free
    profile.
  - **What it cannot fix.** Losses where the review applied its criteria more broadly than stated (26 of 105), which
    both agents would exclude for the same, literally correct reason.
  - **Requirements if taken up:** a new agent pair, so a full bank rerun; prompt development on the 10 dev reviews
    only; workload reported beside escape.

- 2026-12-08, **revised T11 plan after the professor's T10 grade feedback (approved by the user).**
  - **Rationale.** The professor's feedback (C10.1 lowered to OK) says Problem B is about the certifier, not about
    making pairs pass. T11 therefore tests and improves the certifier. Superseded and moved to future work: the round-2
    harder probe set, direction B as a separate step (folded into E-D below), synthetic anchors (D), a
    different-information third agent, the targeted human audit (C) and the user's criterion checklist; all change
    the pair or need labels. Round 1 (profile bank, S1 not met) stands as the first iteration. Every step below uses
    cached decisions only, with no new API call.

  - **A. A range of pairs, including ones the certifier should admit** (feedback point 2).
    - **Real pairs from cached blind agents:**
      - DeepSeek -> Kimi (C2, reference)
      - Kimi -> DeepSeek
      - DeepSeek-2 -> Kimi
      - Kimi -> DeepSeek-2
      - a stronger first agent, OR(DeepSeek, Kimi) -> DeepSeek-2
    - **Simulated pairs**, with the real DeepSeek first agent and a simulated second reviewer on each review's
      included studies:
      - It excludes with probability q where the first agent missed, and with probability s elsewhere; independence
        means q = s.
      - Grid (q, s): independent (0.03, 0.03), (0.10, 0.10), (0.30, 0.30); dependent (0.50, 0.03), (0.90, 0.03);
        echo (1.0, 0.0).
      - Plus a simulated stronger first agent that keeps each real DeepSeek miss with probability 0.3, paired with
        independent (0.10, 0.10) and with echo.
      - 20 seeded replicates per simulated pair.
    - **Certifier:** unchanged from T10: alpha 0.1, tau 5%, rho\* 0.5, dual / single / none.
    - **Scoring.** A pair is truly admissible on a split if at least 90% of its held-out reviews meet the certified
      quantity at 5%: r for a dual certificate, e1 for a single one. On the time split (primary), the type split and
      the first 50 random splits, report:
      - the certifier's admit/reject decisions against that truth, wrong admits and wrong rejections
      - per-review certified-unsafe counts
      - U, U1 and the raw rescue rate of each pair
  - **B. Independence as a degree, not pass/fail** (point 3).
    - Report the rescue ratio: observed rescues divided by the rescues expected if the second agent's errors were
      independent of the first within each review (sum of x1_k * (1 - e2_k)).
    - Give its one-sided 95% lower bound by review bootstrap. The shuffle is within each review.
    - Keep the T10 rule for continuity, and argue the design (a dependent pair with U1 <= 5% gets a single
      certificate).
  - **C. Direct tests of exchangeability** (point 4).
    - KS and rank-sum tests of r, bank against test, for every split.
    - A classifier two-sample test on label-free profiles (cross-validated AUC with a permutation p).
    - The within-Intervention time split: r distributions <= 2015 against >= 2016.
  - **E-D. Label-free predictors X of escape** (point 5).
    - Add "secondary analysis" and "not an RCT" exclusion shares to the profile.
    - Model escape per included study (1,896 studies, review-clustered).
    - If some X predicts, apply a weighted conformal bank on X, validated across review type and time.
  - **E. How much is lost** (point 6).
    - Severity of failures (excess r - U).
    - A conformal risk-control bound on expected escape: (sum of r_k + 1) / (K + 1). Citation to be verified before
      use.
    - A study-level pooled escape bound weighted by included studies.
    - Both targets certified side by side (all included studies, and the abstract-answerable subset as secondary),
      never one replacing the other.

- 2026-12-08, step A done (`outputs/t11_A_pairs.{md,json}`, `scripts/pair_range.py`).
  - **Real pairs.** All five are rejected and none is admissible: 74-78% of held-out reviews are safe. This holds for
    different first agents and for the stronger OR(DeepSeek, Kimi) first agent.
  - **Simulated pairs.**
    - Independent strong (0.03) and medium (0.10) second reviewers, and a stronger first agent with an independent
      second, are admitted in 95-100% of runs.
    - Dependent (0.50, 0.90) and echo pairs are rejected in 100% of runs.
    - Errors concentrate on borderline pairs (independent weak 0.30; strong first + echo), whose share of safe
      reviews sits near 90%.
  - **Over all runs**, the certifier is correct 89.8% of the time. Wrong admits are 52 of 791 admits (6.6%); wrong
    rejects are 170 of 909 admissible runs (18.7%).
  - **Caveat.** Simulated second reviewers have constant miss rates across reviews, so they are more homogeneous than
    real agents.

- 2026-12-08, step B done (`outputs/t11_B_rescue.{md,json}`, `scripts/rescue_ratio.py`).
  - **Rescue ratio R**, with expected rescues computed within each review. On all 80 reviews:
    - C2: R = 0.32 (95% CI 0.21-0.42; one-sided lower bound 0.23)
    - C1: R = 0.22 (lower bound 0.15)
    - C3: R = 0.12 (lower bound 0.07; e2 from blind Kimi)
    - Kimi -> DeepSeek: R = 0.46 (lower bound 0.39)
  - **Validation.** Simulated independent second reviewers give R = 1.01 whatever their accuracy: raw rescue is 98%,
    92% and 71%. Dependent q = 0.5 gives R = 0.58; echo gives 0. The within-review shuffled control gives R = 1.00
    (5-95%: 0.95-1.06).
  - **Decision-rule check.** Against the A runs, the alternative "safety first" rule was compared with the T10 rule:
    admit if U <= tau, label independence by R, single if U1 <= tau. It changes 2 of 2,180 decisions, so in these
    pairs no safe pair was rejected for dependence. The T10 rule is kept for continuity. The report presents
    independence as the R lower bound (no 0.5 threshold) and separates it from safety.

- 2026-12-08, **three-part certificate adopted** (user-approved; T10 feedback point 3a; `scripts/certify_t11.py`).
  - **The rule:**
    - pair safe if U <= 5%
    - else single safe if U1 or U2 <= 5%, each at alpha/2 (Bonferroni), so both agents take a turn as the sole
      screener
    - the rescue ratio R and its lower bound are always reported, with no threshold
  - **Rerun of step A** (`outputs/t11_A_pairs_3part.{md,json}`): correct 89.9% (741 + 1,218 of 2,180), wrong admits
    52 of 793, wrong rejects 169 of 910.
    - The only change from the T10 rule is one run of OR(DeepSeek, Kimi) -> DeepSeek-2 (random split): now admitted
      as pair safe although only 77% of its test reviews are safe. That is one extra wrong admit, reported as such.
    - With Bonferroni, no single certificate is issued.

- 2026-12-08, step C done (`outputs/t11_C_exchangeability.{md,json}`, `scripts/exchangeability.py`).
  - **Escape distributions.** No difference between bank and test was detected on any split or pair (permutation
    KS p 0.38-0.99; rank-sum p 0.49-1.00). With 10-45 reviews per side and most r = 0, these tests have little power.
  - **Profiles.** Label-free profiles do separate the sides: time AUC 0.75 (p 0.005), type 0.97 (p 0.005), within
    DTA 0.65 (p 0.08), within Intervention 0.53 (p 0.31). So agent behaviour shifts, mostly by review type, while
    escape shows no detectable shift.
  - **Within Intervention**, earlier reviews certifying later ones cover 76% for C2, against a mean of 91.2% over
    random 10/25 splits of the same reviews (share of random splits <= 76%: 0.10). Later Intervention reviews escape
    more (mean r 4.8% against 2.4%; r > 5% in 28% against 20%). This is a weak signal of drift, not significant.
- 2026-12-08, step E done (`outputs/t11_E_loss.{md,json}`, `scripts/loss_size.py`). Citation verified: Angelopoulos
  et al., ICLR 2024, arXiv:2208.02814, Sec. 1.1 eq. (4) and Sec. 2.1 Theorem 1.
  - **Severity, time split, C2.** The one failure (CD007868) is +9.8 points but 0.3 studies beyond U. Within
    Intervention, 6 failures lose about 10.7 studies beyond U in all. On random splits the mean excess on failures
    is 12.4 points.
  - **Expected-escape bound (CRC)**, C2: 7.8% on the time split against a test mean of 4.4%; it holds on every fixed
    split. On random splits it averages 7.2% against a test mean of 4.8%.
  - **Study-level pooled escape.** The time-split test pools 7.3%, above both the naive CP bound (5.4%) and the
    cluster-bootstrap bound (5.9%). On random splits these bounds hold in 76% and 86% of splits.
  - **Abstract-answerable target** (secondary, post hoc, AI-judged): U 0.0%, coverage 91%, CRC bound 2.7%.

- 2026-12-09, **bug fix (rank ties).**
  - **The bug.** Spearman correlations used ordinal ranks that broke ties by input order. Many r values tie at 0, so
    the statistic depended on row order.
  - **The fix.** Average ranks are now used in `bank_study.py` and `profile_bank.py`, and the T10 bank study, T11 S1
    and the T11 held-out evaluation were rerun.
  - **Conclusions unchanged:** no feature significant; S1 not met.
  - **Corrected numbers:**
    - C2 disagreement against r: +0.14 (p 0.22), not +0.27, so the T10 slide 5 "strongest 0.27" is wrong.
    - T11 S1 profile: -0.060 (p 0.33); embedding: -0.014.
    - Within the bank, profile features against r: P12 population reasons +0.42, P13 index-test reasons +0.30;
      include rates and disagreement features are about -0.2 to -0.3, now negative.
    - Blind spot (all 80): unanimity against r -0.14; unanimity 95.5% against 95.6%, unchanged.
- 2026-12-09, **the professor's three references** (Garg et al. ICLR 2022; Jiang et al. ICLR 2022; Baek et al.
  NeurIPS 2022) were read and checked on cached data, with no new calls. Assessment is in
  `HW11/references/三篇論文評估.md`. Checks on the 80 random samples:
  - Positives (finally included) are 112 of 3,993 records (2.8%).
  - DeepSeek's errors there are 367 false includes against 9 false excludes.
  - Disagreement between the two DeepSeek runs (2.2%) underestimates DeepSeek's error (9.4%) by a factor of about
    4.
  - DeepSeek-vs-Kimi disagreement does not track escape across reviews (Spearman +0.14, n.s.).

- 2026-12-09, **GDE check on the bank** (`scripts/gde_check.py` → `outputs/t11_gde_check.md`; cached decisions only).
  The label is final inclusion. Ratio = disagreement D / mean error, with a 95% review-bootstrap CI.
  - **DeepSeek t=0 vs t=0.6:**
    - Random candidates: 0.24 (0.19–0.30).
    - Included studies: 0.37 (0.29–0.45).
    - Both are outside Jiang et al.'s 0.7–1.3 band, so GDE fails for the closest pair to "two runs".
  - **DeepSeek vs Kimi** (GDE is not claimed for different models): included studies 0.66 (0.55–0.79).
  - **Across reviews,** D ranks reviews by error (Spearman +0.56 to +0.83), but this error is overall or
    included-set error, not escape. Label-free D against C2 escape is +0.14.
  - **Coverage of the retest pair.** The t=0 retest is cached for 200 records, none of them in these sets.
  - **Lift equals the independence ratio.** C2 lift (8.16) = P(both wrong)/(e1·e2) from the disagreement
    identity, on included studies.
- 2026-12-09, **agreement-on-the-line check** (`scripts/agl_check.py` → `outputs/t11_agl_check.md`; ALine-S
  with 3 agents and 3 pairs; random candidates; cached only). Errors below are in percentage points.
  - **Pooled time split, overall accuracy:** ALine error 0.13–0.91 against the no-shift baseline 0.52–1.69.
  - **Type split:** ALine is worse (3.3–5.5 against 2.6–3.6). It predicted a drop where accuracy rose. Its fit
    residual is larger (0.021 against 0.009).
  - **Leave one review out:** ALine is worse than the baseline (8.76 against 6.39) and better on only 41% of
    reviews. The fit residual does not flag bad reviews (Spearman +0.26).
  - **Per predicted class** (records the first agent excluded, so accuracy = 1 − false omission rate):
    - Pooled errors are under 0.5.
    - Leave one review out: ALine 1.12 against the baseline 1.00; better on 11% of reviews; residual uninformative.
    - Only 9 of 3,523 excluded random candidates were included, in 5 reviews.
  - **Why:**
    - The agents' agreement (96–98%) sits far above their accuracy (89–93%) because their errors are shared, so
      the 3-point line is extrapolated.
    - 50 records per review make the agreement noisy.
- 2026-12-09, **label definition, recorded.**
  - **What y is.** It is final inclusion (CLEF content qrels: 1,896 studies in the 80 units) everywhere: r, U,
    lift, rescue, and the ATC, GDE and AGL checks.
  - **The other label.** CLEF also gives title/abstract eligibility (abstract qrels: 5,594). Every included study
    is TA-eligible (0 exceptions), so all 105 C2 escapes were passed by Cochrane's human screeners from the title
    and abstract.
  - **Correction.** This qualifies the "abstract-answerable" framing: "evidence only in full text" means the agents
    were stricter than human TA screeners, not that the abstract gave no reason to keep the study.
  - **Random candidates against the TA label.** DeepSeek has 298 false includes and 49 false excludes, against 367
    and 9 against the final label.
  - **Coverage of the TA-eligible set.** Decisions are cached for 2,005 of the 5,594 TA-eligible studies, so a
    TA-level certificate would need new calls.
- 2026-12-09, **agreement-on-the-line in the deployment setting.** The bank is the 37 earlier reviews; the 43 later
  reviews are scored one at a time.
  - **All candidates:** ALine error 8.59 points against the no-shift baseline 6.98; ALine is better on 53% of
    reviews.
  - **First-excluded records:** ALine 1.15 against 1.04; better on 19% of reviews.
  - **Pooled versus per review.** The pooled time-split gain (0.13–0.91 points) is an average over the 43-review
    batch. It does not carry over to single reviews.
- 2026-12-09, **exploratory check: do labels that arrive naturally track escape?**
  - **Hypothesis.** In deployment, humans read the full text of the records the pair passed, which reveals the
    pair's precision. Precision might reflect how broadly the team applies its criteria.
  - **Estimate.** Precision is computed from the included set plus the scaled random candidates; median 14.8%.
  - **Result.** Spearman(precision, C2 r) = −0.03 (permutation p 0.77). Reviews with r > 5% are 22% of the
    high-precision half against 28% of the low-precision half.
  - **Conclusion.** No signal.
- 2026-12-09, **bank-use rules, revised.** This supersedes the "same review type with at least 9 reviews" rule
  recommended after step C, which the data do not support.
  - **The evidence against it:**
    - A DTA-only bank certified the Intervention reviews: type split U 22.2%, coverage 97%.
    - The same-type within-Intervention bank (K = 10) gave U 10.0% and coverage 76%.
  - **Why bank size matters.** Coverage given the bank follows Beta(k, K − k + 1). P(coverage < 80%) is 10.7% at
    K = 10, 8.3% at K = 19, 1.3% at K = 37 and 0.6% at K = 79.
  - **The rules:**
    - **R1 (necessary):** same agents, models and prompts.
    - **R2 (necessary):** the same task and label definition: TA screening of database-search candidates, y =
      final inclusion, and criteria from the review's own abstract.
    - **R3:** the largest bank meeting R1 and R2, with K ≥ 9 required for alpha 0.1 (in practice K ≥ 30). Review
      type is reported, not used to split.
    - **R4:** completed reviews are added to the bank, and pooled monitoring flags drift.
  - **Not used:** similarity selection (embedding, profile, precision) and the novelty gate. Neither tracked escape
    or caught failures.
- 2026-12-10, **round 2 drafted, then revised to v2.**
  - **File:** `PROTOCOL_T11_round2.md`.
  - **v2 change.** The features are title/abstract properties of each review's 50 random candidates, standing for
    the screening demands of the review: no abstract, abstract length, results reported, secondary reports, and
    structured abstracts. They replace v1's criteria-text features, at the user's direction following the 12/09
    discussion: the professor suggested review skill requirements as features and finding X that predicts Y.
  - **Status.** No new calls. Awaiting approval; no feature has been computed.
- 2026-12-10, **round 2 revised to v3 (user's specification).**
  - **Records.** Only records with a complete title and abstract.
  - **Features.** Each review is described by its papers' title, abstract and publication features plus its own
    metadata (year, type, candidates; optionally journal and review team via PubMed).
  - **Method.** A ridge-logistic model of P(y | x), with y = r > 5%, is learned on the bank. The matched bank is the
    K = 30 bank reviews closest in predicted risk.
  - **Criteria.** S1 is the out-of-sample AUC with a refit permutation p; S2 is matched-bank coverage; S3 asks
    whether matched reviews have closer r and a lower U.
  - **Status.** Awaiting approval; no feature has been computed.
- 2026-12-10, **round 2 features computed, label-free** (`scripts/paper_features.py` →
  `outputs/t11_r2_features.json`; no label, included study, agent decision or r read).
  - **Coverage.** Complete records per review: median 46 of 50, minimum 31. No review is below 20.
  - **Degeneracy rule.** No feature was dropped. F4 is sparse: 33 reviews differ from the mode of 0.
  - **Collinearity.** Label-free correlations reach |0.69|: F8–F11, F11–F15, F6–F8, F14–F15, F5–F7.
  - **Interpretation notes, with the rules frozen:**
    - F9's pattern also matches ordinary "follow-up" wording, so F9 measures longitudinal wording more than
      companion reports.
    - F3 also counts disease and gene abbreviations.
  - **Status.** Awaiting the user's go-ahead to freeze and evaluate.
- 2026-12-10, **round 2 v3.1: "related" defined before any y is read.** A matched bank is related to a new review
  if the new review's r behaves like one more draw from the bank's escapes. Checks: R1 rank positions are uniform
  (randomised PIT, KS) with coverage ≥ 90%; R2 Spearman(r_new, mean r of the matched bank) > 0; R3 matched banks
  are closer than random banks; R4 predicted risk is calibrated. In deployment only a support check (the new review
  inside the bank's feature range) and the risk band are possible.
- 2026-12-10, **round 2 features frozen** (`outputs/t11_r2_features.json`, sha256 e4b823a7cbc2...; rules unchanged after
  inspection). Evaluation not yet run; sample size under discussion with the user before running.
- 2026-12-10, **pre-run checks and amendment v4.**
  - **Prompt hashes.** The hashes rebuilt from the current `screen.py` equal the cached `prompt_sha256` for every
    cached record:
    - 80 units: 5,889 records × 3 agents;
    - dev reviews: 154 × 3.
  - **Model names.** All units report `deepseek-flash` and `kimi-k3`.
  - **Dates.** Dev decisions are from 2026-11-13; unit decisions are from 2026-11-30, after Gate 0 found no drift
    (DeepSeek 100/100, Kimi 94/100).
  - **Features file.** The sha256 is unchanged (e4b823a7cbc2...).
  - **Amendment v4,** written before any y is read:
    - leave-one-out matching, K = 30;
    - method A (single features) and method B (ridge on rank r, primary);
    - closeness measured with the mean r of the matched bank;
    - size controls.
  - **Scope.** Round 2 runs on the 80 units first (user: option 1). CLEF expansion to 114 (dev 10 + overlap-group
    24) is approved in principle, pending this check and a drift check before new calls.
- 2026-12-10, **round 2 results** (`scripts/round2_eval.py` → `outputs/t11_r2_results.{json,md}`; 80 reviews,
  leave one out, K = 30).
  - **S1 not met; round 2 is negative.** Method B leave-one-out Spearman(predicted, r) = −0.18 (refit permutation p
    0.82); AUC for r > 5% = 0.36.
    - The inner leave-one-out chose λ = 100, the largest value, in all 80 folds, so the model shrinks to the bank
      mean.
    - A leave-one-out prediction that is close to the mean of the other 79 is mechanically anti-correlated with the
      held-out r. The negative ρ is therefore the signature of no signal, not of a reversed one.
  - **Held-out splits,** fitted on the bank side: time Spearman −0.34 and type −0.23.
  - **R3 / R2.** Matched banks are no closer than random 30-review banks:
    - method B: 7.1% against 6.5%, p 1.00;
    - method A: no feature passes after Holm (smallest raw p 0.07, F6, structured abstracts);
    - the label-needing size matcher: p 0.16.
  - **Coverage.**
    - Method B: 87.5%, CI 78–94%. The all-bank leave-one-out reference: 90.0%.
    - Among reviews with ≥ 10 included studies, the KS test rejects uniform rank positions (p 0.02).
  - **S3b.** In the low predicted-risk half, the matched U is lower (10.5% against 17.3%), but coverage drops to 80%
    (the high half is 95%). Matching on a feature without signal narrows U by breaking validity.
  - **Round-1 profiles through method B:** Spearman +0.05.
  - **Conclusion.** Within 80 reviews and the power stated in section 4 (only strong signals detectable), neither
    the 16 title/abstract/metadata features nor the round-1 profiles find bank reviews with similar escape. The
    all-eligible bank stays the rule.
- 2026-12-10, **round 2 diagnostic: why matched U shrinks while coverage drops** (post hoc, descriptive).
  - **The in-sample fit tracks the bank's own escape.** Spearman(fitted score, own r) has a median of +0.33 over the
    80 fits, while the out-of-sample Spearman is −0.18.
  - **The halves invert.**
    - Low predicted half: the reviews' actual mean r is 6.5%, but their matched banks' mean r is 3.1%; U 10.5%;
      coverage 32/40.
    - High predicted half: actual 3.2% against matched 6.6%; U 18.9%; coverage 38/40.
  - **Cause.** Matching on scores that were fitted with the bank's own labels selects bank reviews by their r. This
    breaks exchangeability between the new review, whose score is out of sample, and its matched bank.
  - **Remedy.** A valid version needs separate banks: one fits P(y|x), the other computes U.
- 2026-12-10, **round 2 cross-fitted matching: specified before running** (user request; post hoc to the round 2
  result, so descriptive).
  - **Folds.** For each held-out review i, the 79-review bank is split into 5 random folds (seed 2026 + i).
  - **Scoring.** For each fold, ridge on rank(r) (λ by inner leave-one-out) is fitted on the other 4 folds. It
    scores that fold's members and review i, neither of which it has seen.
  - **Matched bank.** The 6 fold members nearest to i's score under that fold's model, from each of the 5 folds:
    30 in all.
  - **Certificate and measures.** U = 28th smallest r. Coverage, closeness and Spearman against random 30-review
    banks, KS of rank positions, and the low/high predicted halves, as in amendment v4.
  - **Expectation stated in advance.** Coverage near 90% (the leakage removed) and no gain in U or closeness over
    random banks, because the features carry no out-of-sample signal.
- 2026-12-10, **cross-fitted matching results** (`scripts/round2_crossfit.py` → `outputs/t11_r2_crossfit.{json,md}`).
  The result matches the stated expectation.
  - **Coverage restored.** Coverage is 90.0% (CI 81–96%) and the KS p is 0.66.
    - Halves: low 87.5%, high 92.5%, against 80% and 95% with leakage.
    - The matched-bank mean r is no longer inverted: 5.7% for the low half against an actual 6.6%; 4.1% for the
      high half against 3.1%.
  - **No gain.** Median U is 17.3%, the same as the all-bank U.
  - **No signal.** The out-of-fold Spearman inside the bank is −0.14, and the held-out score against r is −0.19.
  - **Closeness and Spearman are not significant.** Closeness is 6.3% against 6.5% for random banks (p 0.08);
    Spearman(r, matched mean) is +0.11 against −0.06 (p 0.07). Both are post hoc and are not claimed.
- 2026-12-10, **anchor (seed) study check, simulated: specified before running** (user request; exploratory,
  descriptive).
  - **Idea.** Teams often know a few studies that must be included, the "anchor items" of the professor's
    test-equating analogy. If the pair misses an anchor, that is direct, label-light evidence that this review is
    harder than the bank.
  - **Simulation.**
    - For each review with at least k + 1 included studies and k ∈ {3, 5, 10}, draw k included studies at random as
      anchors (1,000 draws).
    - Anchor misses are the anchors both agents exclude.
    - The target is computed on the **non-anchor** included studies: r_rest, and unsafe = r_rest > 5%.
  - **Flag rules:**
    - (a) any anchor missed;
    - (b) calibrated: anchor misses ≥ the smallest c with binomial tail ≤ 0.10 under the leave-one-out pooled bank
      escape p0.
  - **Detection measures.** Sensitivity P(flag | unsafe), false-alarm rate P(flag | safe), and PPV, averaged over
    draws.
  - **Use in the certificate (Mondrian by flag, 200 draws).**
    - In each draw, every review gets anchors and a flag by the same rule.
    - For an unflagged held-out review, U is the 90% conformal bound from the unflagged bank reviews' r_rest (leave
      one out). Flagged reviews go to human screening.
    - Reported: coverage among unflagged reviews, median U against the all-bank U on the same eligible set, and the
      share flagged.
  - **Useful if:** at k = 5, rule (a) has sensitivity ≥ 50% with false alarms ≤ 20%, and unflagged coverage ≥ 90%
    with a lower U.
  - **Stated caveats:**
    - Random anchors stand in for real ones, which may be easier to find.
    - Eligibility (n ≥ k + 1) removes small reviews.
- 2026-12-10, **anchor check results** (`scripts/anchor_check.py` → `outputs/t11_anchor_check.{json,md}`).
  - **Rule (a), any anchor missed:**

    | k | Eligible reviews | Sensitivity | False alarms | Flagged | Unflagged coverage | Median U, unflagged vs all-bank |
    |---|---|---|---|---|---|---|
    | 3 | 68 | 29% | 5% | 12% | 91.1% | 14.3% vs 17.6% |
    | 5 | 61 | 43% | 12% | 19% | 91.0% | 16.7% vs 18.1% |
    | 10 | 40 | 64% | 20% | 34% | 92.2% | 11.1% vs 18.0% |

  - **Rule (b), the binomial threshold,** is too strict: sensitivity 3–22%.
  - **Pre-stated usefulness at k = 5: not met.** Sensitivity is 43%, below 50%, although false alarms (12%) and
    coverage (91%) meet their targets and U is slightly lower.
  - **Contrast with label-free features.** Anchors do carry per-review signal, which no label-free feature did,
    because escapes cluster within reviews. Mondrian coverage holds at every k.
  - **Caveats.** Anchors here are random included studies; real anchors may be easier to find. Small reviews are
    ineligible.
- 2026-12-10, **adaptive conformal inference (ACI), simulated: specified before running** (user request;
  exploratory, descriptive).
  - **Method.** Gibbs and Candès, "Adaptive Conformal Inference Under Distribution Shift", NeurIPS 2021. After each
    review, α_{t+1} = α_t + γ(α − err_t), with err_t = 1 if r_t > U_t. U_t uses α_t on all earlier reviews.
    - If α_t ≤ 1/(K+1), U = 100%, a trivial bound. If α_t ≥ 1, U = 0.
  - **Streams** (order: date_pmid, label-free):
    - (1) all 80 reviews, burn-in 20, then 60 test reviews;
    - (2) Intervention only, burn-in 10, then 25, where the fixed time split gave 76%.
  - **Compared:**
    - fixed α = 0.1 with a growing bank;
    - fixed α = 0.1 with a sliding window of the last 30 reviews (stream 1 only);
    - ACI with γ ∈ {0.01, 0.05, 0.1}.
  - **Reference.** The same methods over 1,000 random orders, where reviews are exchangeable by construction.
  - **Measures.** Miscoverage rate (target 10%), median U, share of trivial bounds, and the theoretical ACI
    deviation bound (max(α₁, 1 − α₁) + γ)/(γT).
  - **Stated in advance.** With T = 25–60 the bound is loose (about 0.16–0.6), so ACI's long-run guarantee is weak
    at this length.
- 2026-12-10, **ACI results** (`scripts/aci_sim.py` → `outputs/t11_aci.{json,md}`).
  - **All 80 in time order (60 test reviews):** no drift is visible.
    - Fixed α already gives 10.0% miscoverage, with U 17.3%.
    - ACI gives no gain. At γ = 0.1 it gives 11.7% miscoverage, a higher median U (22.2%) and 7% trivial bounds.
  - **Intervention only (25 test reviews):** drift is confirmed with a growing bank.
    - Fixed α misses 20% (5/25). Only 4.2% of 5,000 random orders do as badly, against 8% expected under
      exchangeability.
    - ACI γ = 0.1 cuts miscoverage to 12% (3/25; second half 7.7%), which is typical of random orders (42.8%). The
      cost is 12% trivial bounds (U = 100%, no certificate).
    - γ = 0.05 gives 16% miscoverage with 24% trivial bounds.
  - **The theoretical ACI bounds are loose at these lengths:** 0.17–0.32 (T = 60) and 0.40–0.76 (T = 25).
  - **Reading.** ACI repairs drift-driven under-coverage empirically by widening or withholding bounds, but its
    guarantee is long-run and weak for streams of tens of reviews.
- 2026-12-11, **final paper drafted.**
  - **Files.** `HW11/paper/main.tex`, compiled to `main.pdf`: ACL style, 10 pages in all, with the main text ending on
    page 7 and Limitations starting on page 8.
  - **Figures.** Drawn from the cache by `HW10/scripts/paper_figures.py`.
  - **Numbers.** All are taken from the T10/T11 outputs listed in Appendix A of the paper.
  - **Still to fill.** Author name and email are placeholders. The bibliography author lists of Kim et al. 2025,
    Cao et al. 2025 and some T7 preprints need checking.
