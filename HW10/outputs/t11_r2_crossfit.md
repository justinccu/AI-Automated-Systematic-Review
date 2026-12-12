# T11 round 2, cross-fitted matching (K = 30: 6 per fold x 5 folds)

Out-of-fold Spearman(score, r) within the bank, median over 80 banks: -0.14; held-out review score vs its r: -0.19

| Held-out set | n | closeness | random | p | Spearman(r, matched mean) | random | p | coverage (95% CI) | median U | KS p |
|---|---|---|---|---|---|---|---|---|---|---|
| all reviews | 80 | 6.3% | 6.5% | 0.081 | +0.11 | -0.06 | 0.069 | 90.0% (81.2%-95.6%) | 17.3% | 0.66 |
| >= 10 included | 44 | 5.0% | 5.2% | 0.089 | +0.09 | -0.05 | 0.160 | 90.9% (78.3%-97.5%) | 17.5% | 0.05 |

| Predicted half | n | actual mean r | matched-bank mean r | median U | coverage |
|---|---|---|---|---|---|
| low | 40 | 6.6% | 5.7% | 17.6% | 87.5% (35/40) |
| high | 40 | 3.1% | 4.1% | 17.0% | 92.5% (37/40) |
