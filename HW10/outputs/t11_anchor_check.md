# T11: simulated anchor-study check (k random included studies known to the team)

Unsafe = escape on the non-anchor included studies > 5%. Rule (a): any anchor missed. Rule (b): anchor misses >= c, the smallest count with binomial tail <= 10% under the leave-one-out pooled bank escape. Detection over 1000 draws; Mondrian certificate over 200 draws.

| k | reviews (n >= k+1) | unsafe (mean) | rule | sensitivity | false alarm | PPV | share flagged | unflagged: coverage | unflagged: median U | all-bank median U (same reviews) |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 68 | 17.0 | (a) any miss | 29% | 5% | 64% | 12% | 91.1% | 14.3% | 17.6% |
| 3 | 68 | 17.1 | (b) >= 2 misses | 3% | 1% | 63% | 1% | 91.2% | 17.6% | 17.6% |
| 5 | 61 | 16.0 | (a) any miss | 43% | 12% | 57% | 19% | 91.0% | 16.7% | 18.1% |
| 5 | 61 | 16.0 | (b) >= 2 misses | 8% | 2% | 59% | 3% | 91.1% | 18.8% | 18.1% |
| 10 | 40 | 12.2 | (a) any miss | 64% | 20% | 59% | 34% | 92.2% | 11.1% | 18.0% |
| 10 | 40 | 12.2 | (b) >= 3 misses | 22% | 1% | 91% | 8% | 92.1% | 19.0% | 17.2% |
