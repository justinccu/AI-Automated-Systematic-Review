# T11: does GDE hold on the bank? (Jiang et al., ICLR 2022)

GDE: disagreement between two runs = their mean error. Label = final inclusion. Ratio = D / mean error; Jiang et al. report GDE within y = (1 +/- 0.3)x, i.e. ratio 0.7-1.3. CI = 95% review bootstrap.

| Pair | Records | reviews | n | error a / b | D | ratio D / mean error (95% CI) | within 0.7-1.3? | Spearman(D, error) across reviews |
|---|---|---|---|---|---|---|---|---|
| DeepSeek t=0 vs DeepSeek t=0.6 | random candidates (overall error) | 80 | 3993 | 9.4% / 9.2% | 2.2% | 0.24 (0.19-0.30) | no | +0.56 |
| DeepSeek t=0 vs DeepSeek t=0.6 | included studies (escape) | 80 | 1896 | 7.4% / 7.5% | 2.8% | 0.37 (0.29-0.45) | no | +0.63 |
| DeepSeek vs Kimi (different models) | random candidates (overall error) | 80 | 3993 | 9.4% / 6.9% | 3.2% | 0.39 (0.32-0.46) | no | +0.64 |
| DeepSeek vs Kimi (different models) | included studies (escape) | 80 | 1896 | 7.4% / 9.1% | 5.5% | 0.66 (0.55-0.79) | undetermined | +0.83 |
