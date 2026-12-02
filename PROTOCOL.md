# T10 pre-registered evaluation protocol

Status: **APPROVED (2026-11-30).** Gate 0 runs on the current Kimi balance; the full run (step 2) waits for a top-up sized from the price Gate 0 measures. Drafted 2026-11-29; on 2026-11-30 the user
approved the decisions below and added the shuffled-pair control, the within-type time splits, the sensitivity
table for the thresholds, and the Intervention smoke test (Gate 0b). Nothing below changes after the first T10 test call; any change is logged under
"Deviations" with its date and reason.

Problem B, refined to title/abstract (TA) screening of Cochrane reviews. Before an agent pair screens a new review,
certify (i) each agent's escape rate, (ii) the pair's independence, (iii) the pair's combined escape rate, using only
completed reviews and no expert label from the new review. Responds to the T9 feedback: implement the four-part
certificate, and make bank construction the research question, tested forward in time.

## 1. Data and units (frozen in `data/units_t10.json`, `data/splits_t10.json`)

Source: CLEF TAR 2017-19 Task 2 (github.com/CLEF-TAR/tar, commit dbc13d0), 120 Cochrane reviews.
Built by `scripts/build_bank_t10.py`, frozen by `scripts/freeze_splits.py` (uses no agent decision).

| Step | Reviews removed | Remaining |
|---|---|---|
| CLEF TAR 2017-19 | | 120 |
| T9 dev reviews (kept as dev only, never tested) | 10 | 110 |
| Prognosis (1) and Qualitative (2): too few to study | 3 | 107 |
| No SELECTION CRITERIA in any PubMed version | 8 | 99 |
| Criteria only from a version newer than the CLEF year (CD008643, CD009551, CD009593, CD011420) | 4 | 95 |
| No included study (escape undefined) | 5 | **90 eligible reviews** |
| Overlap groups (Jaccard >= 0.5 or >= 10 shared eligible); groups containing a dev review dropped whole; one representative per group (seed 2026) | 10 members | **80 units: 45 DTA, 35 Intervention** |

- **Unit = one review per overlap group.** Every split keeps units whole; no unit shares studies with dev.
- **Records screened per unit:** every finally included study (content qrels; 1,896 in total, median 10.5 per unit,
  14 units have < 5) plus 50 random candidates (workload and label-free features). 5,777 records in total.
- **Label level:** escape = an included study that the agent (pair) excludes. TA-level labels are not re-run; T9
  already reported them as noisy (26.8% vs 2.6%).
- **Review date:** the publication year of the 95th-percentile candidate PMID (a label-free proxy for the search
  date). DTA units span 2006-2017; Intervention units are mostly 2015-2018.

## 2. Agents (frozen from T9)

| Agent | Model | Setting | Runs on |
|---|---|---|---|
| first | deepseek-flash | temperature 0, thinking disabled | all records |
| c1_second | deepseek-flash | same prompt, temperature 0.6 | all records |
| c2_second | kimi-k3 | blind, fixed temperature 0.6 | all records |
| c3_verify | kimi-k3 | sees the first agent's decision and reason | only included studies the first agent excluded |

Pairs: C1 = first + c1_second, C2 = first + c2_second, C3 = first + c3_verify. A record is
excluded only if both agents exclude it. C3 is run only where it can change the combined escape; C3's own e2 and
workload are therefore not reported.

**Prompt.** The DTA prompt is byte-identical to T9 (dev prompt hashes reproduce 200/200). For Intervention reviews, the
one phrase "a Cochrane systematic review of diagnostic test accuracy" becomes "a Cochrane systematic review of
interventions"; nothing else changes. A failed or unparsable call is excluded from every rate and counted.

**Gate 0 (before any test call): drift and price check.** We rerun 100 fixed dev records (seed 2026) with `first` and
`c2_second`, and compare the results against the T9 cache.
- `first` must agree with its cached decisions on >= 95 of 100. T9 test-retest was 198/200. If it fails, `first` is
  treated as a new version and dev is rerun.
- `c2_second` agreement is reported. Below 85/100, c2 on dev is rerun.
- Kimi balance is read before the check and again 10 minutes after it. If the cost exceeds $0.005 per call, twice the
  T9 estimate, we stop and ask before continuing.

**Gate 0b: Intervention smoke test** (added 2026-11-30). Dev holds only DTA reviews, so the Intervention prompt has
never been run. It is checked on the three Intervention reviews that were excluded for having no included study:
CD011140, CD012342 and CD012120. They can never be test units, so no test unit is spent.

Their records are 50 random candidates each, plus every TA-eligible record (4, 6 and 7), about 165 records, screened by
`first` and `c2_second`. The smoke test checks mechanics only:
- parse success >= 98%
- an include rate on the random candidates that is neither near 0% nor near 100%
- 10 stated reasons read to confirm the agent treats the review as an intervention review

A failure may only fix formatting or code; the prompt is never rewritten for accuracy, and any fix is logged under
Deviations.

## 3. The certificate (per pair, per bank of K units, alpha = 0.1, delta = 0.05)

Per unit k: e1_k, e2_k (share of its included studies each agent excludes), r_k (share both exclude).

| Part | Definition | Guarantee |
|---|---|---|
| U1 | the ceil((K+1)(1-alpha))-th smallest e1_k | P(e1_new <= U1) >= 90% if the new review is exchangeable with the bank |
| U2 | same on e2_k (C1, C2 only) | same |
| Rescue rate rho | 1 - sum(both) / sum(first-agent misses), pooled over bank units; one-sided 95% lower bound rho_L by unit bootstrap (2,000) | population-level property of the pair, not a per-review guarantee |
| U | same order statistic on r_k | P(r_new <= U) >= 90% under exchangeability |

PAC (training-conditional) bounds are also reported when K >= 29.

**Decision rule:**
- **Dual-screening certificate**: issued only if rho_L >= rho\* = 0.5 (independence passes) and U <= tau = 5%
  (recall >= 95%).
- **Single-screener certificate**: issued if independence fails but U1 <= 5%.
- **Not certified**: in every other case.

Lift P(e2|e1) / P(e2) is reported with a 95% bootstrap CI for comparison with T9. Independence cannot be proven,
only bounded: a pass certifies "rescue rate >= 0.5", never "the agents are independent".

**Why tau = 5%.** Recall >= 95% is the usual target in automated citation screening. WSS@95, the work saved at 95%
recall, comes from Cohen et al. 2006 (JAMIA), the same line of work as our data. The page reference will be checked
before the report.

**Why rho\* = 0.5.** The threshold sits between two reference points:
- 0: the second agent repeats every miss.
- 1 - e2, about 0.7-0.8 at the dev e2 values: the second agent misses records at random, independent of the first.

At 0.5, the second agent at least halves the first agent's escape: r = e1(1 - rho) <= e1/2. The threshold must stay
below the independent value, or no pair could pass; the shuffled-pair control checks this.

**Controls for the independence test.**

| Control | Known answer | Test must say | Shows |
|---|---|---|---|
| C3, verifier that sees the first decision (echo positive control) | dependent | fail | the test detects dependence |
| Shuffled pair (negative control for echo) | independent within each review | pass | the test does not fail independent pairs |

The shuffled pair is built from existing decisions, with no API call. Within each review, the second agent's exclude
labels are randomly reassigned among that review's included studies, then paired with the first agent. This keeps the
second agent's e2 in every review, and so keeps review difficulty, but breaks any link between where the two agents
err. Over 1,000 shuffles, the same rho_L >= 0.5 test gives a pass rate, which is the test's power.
- Pass rate >= 80%: a fail for a real pair is evidence of dependence.
- Lower: a fail is uninformative (too few first-agent misses), and is reported as such.

The number of pooled first-agent misses is reported with it.

**Sensitivity (secondary).** Every decision is also tabulated at rho\* in {0.3, 0.7} and tau in {5%, 10%}. The
primary decision uses only rho\* = 0.5 and tau = 5%.

## 4. Splits (frozen; sha256 of splits_t10.json: eb31891c…6917)

| Split | Calibration (bank) | Test | Question |
|---|---|---|---|
| Random | 200 random 50/50 splits of the 80 units | the other half | does the bound hold for a review drawn from the same population? |
| Time | search year <= 2014: 37 units (35 DTA, 2 Int.) | 2015-2018: 43 units (10 DTA, 33 Int.) | do earlier reviews certify later ones? |
| Type | 45 DTA | 35 Intervention | does a bound transfer across review types? |
| Time within DTA (secondary) | DTA <= 2014: 35 | DTA 2015-2017: 10 | time effect with type held fixed |
| Time within Intervention (secondary) | Intervention <= 2015: 10 | Intervention 2016-2018: 25 | same; K = 10 makes U the largest r_k |

Time and type are confounded in the main time split (later reviews are mostly Intervention). The two within-type time
splits separate them:
- Coverage holds within each type but drops in the main time split: the review type is the cause.
- Coverage drops within types too: time itself makes new reviews harder.

The within-type splits have few test units, so their CIs are wide, and they are reported as secondary.
All CLEF reviews predate the agents' training cutoff, so this protocol cannot test post-cutoff reviews (a limitation
and a T11 item).

## 5. Bank construction (the research question)

For each test review, the bank is drawn from that split's calibration units:

| Bank | Rule |
|---|---|
| B-all | all calibration units |
| B-type | calibration units of the same review type (Mondrian conformal) |
| B-near | the 19 calibration units most similar to the new review (cosine on a bge-small-en-v1.5 embedding of title + objectives + criteria, as in the T9 pilot); U is the 18th smallest |
| B-weighted | weighted split conformal with weights w_k = exp(-(1 - cos_k) / h), where h is the median of (1 - cos) over calibration pairs and the new review gets weight 1 |

**Guard (abstain).** Abstain if the new review's maximum cosine to the bank is below the 5th percentile of the bank
units' leave-one-out maximum cosine.

**What drives escape.** Label-free features per unit:
- review type, date year, criteria length (words), log number of candidates
- share of random-sample records with no abstract
- first-agent exclusion rate and C2 disagreement rate on the random sample
- maximum cosine to the other units

Each feature gets a Spearman correlation with r_k (C2) and e1_k, using a 10,000-permutation p-value with Holm
correction. Leave-one-unit-out prediction of r_k (5-nearest by features, and ridge regression) is compared against
predicting the mean.

## 6. Baselines (bounds on the combined escape r, same calibration and test units)

| # | Baseline | Bound |
|---|---|---|
| B0 | No certifier | deploy always; also the common rule "trust if kappa >= 0.6", with kappa computed on the random sample |
| B1 | Independence product | CP95 upper(pooled e1) x CP95 upper(pooled e2) on the bank |
| B2 | Pooled item-level CI (MechaScreener-style) | CP95 upper of pooled both-exclude over all bank included studies |
| B3 | Dawid-Skene, label-free | EM over first, c1, c2 on the new review's screened records; its estimate of r is used as the bound. Optimistic, because the sample is enriched with included studies |
| B4 | In-review audit, n = 60 expert labels | draw 60 random candidates of the new review; CP95 upper of misses among the included studies drawn (bound = 1 if none drawn); 200 draws per review. Exact, because every included study is screened |

## 7. Metrics

- **Coverage:** share of test units with r <= bound. On the time and type splits, a Clopper-Pearson 95% CI over test
  units; on random splits, the mean and 2.5-97.5 percentile over 200 splits.
- **Width:** median bound, and median of (bound - r).
- **Abstention rate.**
- **Decision table at tau = 5%:** certified and safe, certified and unsafe (unjustified trust), withheld and safe,
  withheld and unsafe.
- **Independence:** rho with rho_L, lift with 95% CI, and pass/fail per pair.
- **Cost:** tokens and dollars per bank run (from the cache); expert labels on the new review, which is 0 for our
  method and n for B4. Labels needed for B4 to reach a bound <= 5% are computed for n in {60, 300, 1000, 3000}.
  Human time is converted from labels at a published per-abstract rate, sourced before the report.

## 8. Ablations and error analysis

- **Bank size:** K in {10, 20, 30, all} by random subsampling of the calibration units.
- **alpha** in {0.05, 0.1, 0.2}.
- **Minimum included studies:** >= 5 vs >= 1.
- **Bank strategy** (Section 5).
- **Error analysis:** every included study that C2 excludes (both agents) gets one reason code from a fixed list:
  - not a primary study (a review or protocol)
  - population mismatch
  - index test or intervention mismatch
  - outcome or accuracy data not mentioned
  - study design
  - no or very short abstract
  - other

  Codes are first assigned from the agents' stated reasons, then checked by the author with AI assistance (disclosed).

## 9. Success criteria (fixed now; failure is reported as a negative result)

| # | Criterion | Target |
|---|---|---|
| S1 | Validity | B-all U coverage >= 90% on the time-split test (CI reported) and on average over random splits |
| S2 | Baselines fail | at least one of B1-B3 covers < 90% on the same tests |
| S3 | Bank | a property-based bank keeps coverage >= 90% with a smaller median U than B-all, or its abstentions fall on reviews that B-all fails to cover, more often than chance |
| S4 | Independence | pass/fail reported for every pair; echo positive control: C3 rescue rate < C2 rescue rate; shuffled-pair negative control passes in >= 80% of 1,000 shuffles |
| S5 | Usefulness | U <= 5% for at least one pair, with 0 expert labels on the new review |

## 10. Budget and run order

| Step | Calls | Estimate |
|---|---|---|
| Gate 0 + 0b smoke test | about 530 (about 265 DeepSeek + 265 Kimi) | about $0.7 |
| first + c1_second (DeepSeek) | 11,554 | about $0.9 |
| c2_second (Kimi) | 5,777 | about $14.4 |
| c3_verify (Kimi) | about 200 | about $0.5 |
| **Total** | | **Kimi about $15, DeepSeek about $1** |

The current Kimi balance is $4.16, so it needs a top-up of about $15-20 first. We stop and ask if Kimi spend passes
$20. Every call is cached with its prompt hash and the model version returned. Order of work:

1. Gate 0
2. Screening
3. All analyses, in the order of Sections 3-8
4. Slides

No prompt, threshold or split changes after the first test call.

## Deviations

- 2026-11-30, Gate 0 and 0b run (no deviation). Results are in `outputs/gate0_report.md`; balances are in
  `outputs/gate0_balances.txt`.
  - **Drift:** `first` agrees with the T9 cache on 100/100, and `c2_second` on 94/100 (6 flips, 3 in each direction).
    This is the first test-retest figure for Kimi at its fixed temperature 0.6.
  - **Smoke test:**
    - Parse success: 328/328.
    - Include rate on random candidates: 3/150 for `first` and 3/150 for `c2_second`. This is above the reviews'
      TA-eligible prevalence of 0.6%, as expected for inclusive screening.
    - All 10 sampled reasons argue from intervention criteria (RCT or quasi-RCT, population, intervention).
  - **Price:** Kimi went from $4.15689 to $3.45276, which is $0.704 for 264 calls, or $0.00267 per call (below the
    $0.005 stop rule). DeepSeek went from 41.65 to 41.25 CNY, which is 0.40 CNY for 264 calls, or 0.0015 CNY per call.
  - **Note:** the smoke criterion "include rate neither near 0% nor near 100%" was judged against each review's
    TA-eligible prevalence. CD012342 has 0/50 for both agents, which is expected at a prevalence of 6/2,353.
- 2026-11-30, preflight before the full run (ticket 05).
  - **Objectives patch (deviation).** Two DTA units, CD009263 and CD010276, label their objectives PRIMARY/SECONDARY
    OBJECTIVE(S), and the T9 extraction reads only OBJECTIVES, so their prompts carried an empty OBJECTIVES line.
    `scripts/patch_objectives.py` fills empty objectives from the same PubMed record's NLM-category OBJECTIVE
    sections. Neither unit had been screened; dev prompts (1,848 hashes) and the split hash are unchanged. The other
    78 units have exactly OBJECTIVES + SELECTION CRITERIA (all 80 criteria records re-fetched and checked).
  - **Checked, no change.**
    - All 5,777 user prompts contain the full title, objectives, criteria and abstract.
    - The longest prompt is 4,759 tokens.
    - Every cached call so far finished with `stop`; the longest completion is 131 tokens against the 300 cap.
    - Returned models are deepseek-flash and kimi-k3 throughout.
    - Abstracts match PubMed character for character. 18 end mid-sentence in PubMed itself.
    - A few records carry PubMed's appended translated abstract (e.g., 4 in Chinese), as in T9; kept for
      consistency.
    - 82 of 1,896 included studies have no abstract and are screened on the title alone.
  - **Spend guard.** The Kimi balance updates with a delay (unchanged right after the tracer), so spend is capped by
    call count (`--max-new-calls`) instead of by balance.
- 2026-11-30, full run (ticket 05), 02:23-03:10.
  - 5,552 new calls for each of `first`, `c1_second` and `c2_second`, and 138 for `c3_verify`. `c3_verify` covers all
    141 included studies that the first agent excluded, with 0 failures.
  - One `c1_second` call returned a truncated `{"` (parse error) and was retried once (CD010753/23650468, now
    include), as T9 retried failed calls. Final state: 0 failed or missing calls for every pair.
  - Spend: Kimi $14.68 for this run and $15.95 for all of T10 (Gate 0 $0.70, tracer $0.56); DeepSeek 13.52 CNY for
    all of T10. Under the $20 cap.
- 2026-11-30, analysis (tickets 06-09). Every registered analysis ran as specified. Two additions, both labelled as
  added after the results:
  1. **Error analysis.** Each C2 loss also received a judgment of whether its abstract supports the exclusion:
     companion report / full text only / review broader than its criteria / no abstract / genuine error. It was
     AI-assisted, from abstracts only, not checked against full texts.
  2. **Exploratory bounds** (`outputs/exploratory_label_granularity.json`) recomputed the C2 bound after removing
     losses by judgment. They are not part of any success criterion.

