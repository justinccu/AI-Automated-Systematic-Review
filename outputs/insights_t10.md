# T10 insights and T11 ideas (ticket 10, draft for the user's review)

Every number comes from `results_t10_main.md`, `results_t10_baselines.md`, `results_t10_bank.md` and
`results_t10_errors.md`, except the exploratory bound, which is post hoc.

## Insights (C10.4)

### 1. The certificate is valid, but this pair is not certifiable at 5%, and more data or better banks cannot fix that.

**Evidence.**
- U covers 42/43 later reviews on the time split (98%, CI 88-100%) and 34/35 Intervention reviews on the type split.
- Over the 200 random splits, mean coverage is 90.1%.
- U is 17-24%, and so is never issued.
- 20 of 80 reviews have r > 5%. A 90% review-level bound can sit at 5% only if at least 90% of reviews do.
- Growing K from 10 to 80 moves U only from 19% to 17%. Nearest, same-type and weighted banks do not narrow it.

**Why.** U is set by the tail of the review population, not by the sample size or the choice of bank.

### 2. A blind, cross-family second reviewer is far from independent.

**Evidence.**
- C2 rescues 25.5% of the first agent's misses (95% lower bound 17.6%). If its errors were independent, it would
  rescue 81%; the shuffled control gets exactly that and passes the rescue >= 50% test in 100% of 1,000 shuffles.
- Lift is 8.16 [6.15, 11.65].
- The same-model pair rescues 18.4%. The verifier that sees the first decision rescues 9.9%, with 28 echo flips
  against 6 reverse flips.

All three pairs fail independence decisively, and the test has power.

### 3. The shared misses come from what the abstract does not say, not from model similarity.

**Evidence.** Reading all 105 C2 losses:
- 50 need the full text.
- 26 are cases where the review applied its criteria more broadly than it states them.
- 20 are companion reports of an included trial.
- 3 have no abstract.
- 6 are genuine agent errors.

**Why.** Any agent that reads the same abstract and criteria excludes the first 96. Changing the model family
cannot decorrelate errors that the input itself causes.

**Exploratory, post hoc.** Counting only abstract-answerable losses, U falls from 17.3% to 0%.

### 4. Nothing known before labeling predicts which review will be hard.

**Evidence.**
- None of 8 label-free features correlates with r (all Holm p = 1.0).
- Feature-based prediction does no better than the mean (MAE 6.3 vs 6.5 points).
- The guard's abstentions do not fall on the coverage failures.
- 65% of losses come from 10% of reviews: CD008874 (airway tests) has 19, and CD005139 (anti-VEGF trials) has 12.

**Why.** Exchangeability cannot be engineered from review metadata or text similarity; the T9 embedding pilot is
confirmed at 8 times the sample.

### 5. Baselines that look trustworthy are the unsafe ones; the labeled alternative is unaffordable.

**Evidence.**
- The independence product and Dawid-Skene give bounds of 0-0.6% and certify every time-split review, but cover only
  58-67%; 11-15 certified reviews are unsafe.
- The kappa rule trusts 39 of 43 reviews.
- A 60-label in-review audit draws a median of 0 included studies.
- Reaching a 5% audit bound needs a median of 6,041 labels, about 50 expert hours per review, and is impossible short
  of full manual screening in 73 of 80 reviews (fewer than 59 included studies).

## Ideas for T11 (C10.5), ranked

| # | Idea | T10 evidence | How to evaluate |
|---|---|---|---|
| 1 | Certify a TA-appropriate target: study-level, abstract-answerable escape. Link companion reports to their study (trial IDs, Cochrane study records), and separate losses that only the full text can settle | 96 of 105 losses are not answerable from the abstract; exploratory U 17.3% -> 0% | A human spot-check of the AI judgments (30 items); rerun the certificate on the frozen splits |
| 2 | Decorrelate by information, not by model: a second agent that reads different evidence (trial registry record, full-text methods section) | Same abstract means shared misses; rescue 25.5%, lift 8.2 | Same independence test: rescue lower bound >= 0.5; the shuffled control shows the test has power |
| 3 | A tail-aware hybrid: the bank bound plus a small targeted audit of exclusions flagged as secondary analyses or with "no accuracy data in the abstract" | 65% of losses sit in 10% of reviews; random audits find nothing | Labels needed to bring U to <= 5%, against 6,041 for a random audit |
| 4 | A test set after the training cutoff (2024-26 Cochrane reviews), and more Intervention reviews | All CLEF reviews predate the cutoff; within-Intervention time coverage is 76-84% with K = 10 | Coverage on post-cutoff reviews with the frozen certificate |
