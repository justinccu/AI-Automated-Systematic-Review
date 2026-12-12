# T11: agreement-on-the-line (ALine-S) on our agents

Accuracy against final inclusion on each review's 50 random candidates. 'First excluded' = candidates the first agent excluded (chosen label-free); accuracy there = 1 - false omission rate. Error = |predicted - true| in percentage points; baseline = bank accuracy (assume no shift).

## all candidates

| Shift | agent | bank acc | true new acc | ALine-S pred | baseline error | ALine error | fit residual |
|---|---|---|---|---|---|---|---|
| time | DeepSeek t=0 | 89.68% | 91.37% | 91.23% | 1.69 | 0.13 | 0.009 |
| time | DeepSeek t=0.6 | 90.11% | 91.41% | 91.66% | 1.31 | 0.24 | 0.009 |
| time | Kimi | 92.81% | 93.33% | 94.24% | 0.52 | 0.91 | 0.009 |
| type | DeepSeek t=0 | 89.02% | 92.60% | 87.14% | 3.58 | 5.46 | 0.021 |
| type | DeepSeek t=0.6 | 89.38% | 92.66% | 87.64% | 3.28 | 5.01 | 0.021 |
| type | Kimi | 91.96% | 94.55% | 91.23% | 2.59 | 3.32 | 0.021 |

Leave-one-review-out (80 reviews, mean over 3 agents): mean error baseline 6.39 pts, ALine-S 8.76 pts; ALine better on 41% of reviews. Built-in check: Spearman(fit residual, ALine error) = +0.26; ALine error on the 20% of reviews with the largest residual 8.66 pts vs the rest 8.80 pts.

## first excluded

| Shift | agent | bank acc | true new acc | ALine-S pred | baseline error | ALine error | fit residual |
|---|---|---|---|---|---|---|---|
| time | DeepSeek t=0 | 100.00% | 99.53% | 99.82% | 0.47 | 0.29 | 0.008 |
| time | DeepSeek t=0.6 | 98.77% | 98.63% | 98.92% | 0.14 | 0.29 | 0.008 |
| time | Kimi | 99.75% | 99.37% | 99.52% | 0.39 | 0.16 | 0.008 |
| type | DeepSeek t=0 | 99.95% | 99.49% | 99.65% | 0.46 | 0.16 | 0.020 |
| type | DeepSeek t=0.6 | 98.72% | 98.66% | 98.82% | 0.07 | 0.16 | 0.020 |
| type | Kimi | 99.74% | 99.30% | 99.38% | 0.45 | 0.08 | 0.020 |

Leave-one-review-out (80 reviews, mean over 3 agents): mean error baseline 1.00 pts, ALine-S 1.12 pts; ALine better on 11% of reviews. Built-in check: Spearman(fit residual, ALine error) = -0.00; ALine error on the 20% of reviews with the largest residual 1.31 pts vs the rest 1.07 pts.

On random candidates the first agent excluded 3523 records, of which 9 were finally included (in 5 of 80 reviews): the escape signal ALine would have to recover per review.
