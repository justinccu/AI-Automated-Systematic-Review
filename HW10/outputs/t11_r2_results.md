# T11 round 2 results (PROTOCOL_T11_round2.md, amendment v4)

80 reviews, leave one out, matched bank K = 30; features frozen (sha256 e4b823a7cbc2...).

## S1: do the features predict escape? (method B, ridge on rank r)

- Leave-one-out Spearman(predicted, r) = -0.177; permutation p (refit, 1000) = 0.823; S1 met: NO
- Secondary: AUC for r > 5% = 0.361; lambda chosen: {'0.1': 0, '1.0': 0, '10.0': 0, '100.0': 80}

## Matched banks (method B) against random 30-review banks

| Held-out set | n | closeness abs(r - matched mean r) | random | p | pooled-escape closeness | Spearman(r, matched mean) | random | p | coverage (95% CI) | median U | KS p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all reviews | 80 | 7.1% | 6.5% | 1.000 | 7.1% | -0.28 | -0.06 | 0.975 | 87.5% (78.2%-93.8%) | 17.3% | 0.78 |
| reviews with >= 10 included | 44 | 5.9% | 5.2% | 0.995 | 5.7% | -0.31 | -0.05 | 0.945 | 88.6% (75.4%-96.2%) | 17.3% | 0.02 |
| size matcher (needs labels) | 80 | 6.4% | 6.5% | 0.156 | 6.4% | -0.16 | -0.06 | 0.786 | 88.8% (79.7%-94.7%) | 17.3% | 0.22 |

All-bank leave-one-out reference (K = 79): coverage 90.0%, median U 17.3%.
S3b, lower half of predicted risk (40 reviews): median U matched 10.5% vs all-bank 17.3%; coverage matched low 80.0%, high 95.0%.

## Method A: one feature at a time (all 80 held out)

| Feature | closeness | random | p | Holm p | Spearman(r, matched mean) | p | coverage |
|---|---|---|---|---|---|---|---|
| F1 median title length (words) | 6.8% | 6.5% | 0.903 | 1.000 | +0.04 | 0.186 | 90.0% |
| F2 share of titles with a colon | 6.5% | 6.5% | 0.448 | 1.000 | -0.28 | 0.974 | 87.5% |
| F3 share of titles with a trial acronym | 6.6% | 6.5% | 0.713 | 1.000 | -0.29 | 0.981 | 91.2% |
| F4 share of titles signalling a secondary report | 6.5% | 6.5% | 0.336 | 1.000 | +0.02 | 0.242 | 92.5% |
| F5 median abstract length (words) | 6.6% | 6.5% | 0.594 | 1.000 | -0.12 | 0.668 | 90.0% |
| F6 share of structured abstracts | 6.3% | 6.5% | 0.068 | 1.000 | -0.04 | 0.411 | 88.8% |
| F7 share reporting results in the abstract | 6.8% | 6.5% | 0.935 | 1.000 | -0.16 | 0.795 | 90.0% |
| F8 share stating a design | 7.0% | 6.5% | 0.997 | 1.000 | -0.09 | 0.594 | 91.2% |
| F9 share with secondary-report wording in the abstract | 6.7% | 6.5% | 0.870 | 1.000 | -0.31 | 0.983 | 90.0% |
| F10 share of non-primary publication types | 6.6% | 6.5% | 0.661 | 1.000 | -0.09 | 0.593 | 88.8% |
| F11 share of trial publication types | 6.6% | 6.5% | 0.628 | 1.000 | -0.30 | 0.982 | 90.0% |
| F12 median review year - paper year | 6.6% | 6.5% | 0.630 | 1.000 | -0.09 | 0.573 | 90.0% |
| F13 share of probe records complete | 6.3% | 6.5% | 0.112 | 1.000 | -0.13 | 0.688 | 87.5% |
| F14 review year | 6.5% | 6.5% | 0.482 | 1.000 | -0.26 | 0.962 | 90.0% |
| F15 review type (DTA = 1) | 6.6% | 6.5% | 0.562 | 1.000 | -0.16 | 0.795 | 90.0% |
| F16 log number of candidates | 6.6% | 6.5% | 0.668 | 1.000 | -0.13 | 0.689 | 90.0% |

## Held-out splits (method B fitted on the bank side) and round-1 comparison

- time: Spearman on test -0.335; AUC r > 5% 0.395 (lambda 10.0)
- type: Spearman on test -0.231; AUC r > 5% 0.385 (lambda 100.0)
- Round-1 profile features through method B: leave-one-out Spearman +0.046
