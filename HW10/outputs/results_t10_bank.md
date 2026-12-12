# T10 bank construction, features and ablations (ticket 08)

Bound on the combined escape r; alpha = 0.1; certified = U <= 5%.

## Banks, no guard

### C1

| Split | all | type | near | weighted |
|---|---|---|---|---|
| time | 42/43 = 98% [88%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 33; cert 0 (0 unsafe) | 41/43 = 95% [84%, 99%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 43/43 = 100% [92%, 100%]; U 33.3%; abstain 0; cert 0 (0 unsafe) |
| type | 34/35 = 97% [85%, 100%]; U 22.2%; abstain 0; cert 0 (0 unsafe) | abstain all (35) | 34/35 = 97% [85%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 34/35 = 97% [85%, 100%]; U 25.0%; abstain 0; cert 0 (0 unsafe) |
| time_dta | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 21.8%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 25.0%; abstain 0; cert 0 (0 unsafe) |
| time_intervention | 20/25 = 80% [59%, 93%]; U 11.1%; abstain 0; cert 0 (0 unsafe) | 20/25 = 80% [59%, 93%]; U 11.1%; abstain 0; cert 0 (0 unsafe) | 20/25 = 80% [59%, 93%]; U 11.1%; abstain 0; cert 0 (0 unsafe) | 25/25 = 100% [86%, 100%]; U 100.0%; abstain 0; cert 0 (0 unsafe) |
| random (50 splits): mean coverage [2.5-97.5%]; median U | 90.5% [78%, 100%]; 20.0% | 92.7% [81%, 100%]; 22.9% | 91.1% [80%, 100%]; 20.0% | 95.8% [86%, 100%]; 25.0% |

### C2

| Split | all | type | near | weighted |
|---|---|---|---|---|
| time | 42/43 = 98% [88%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 33; cert 0 (0 unsafe) | 41/43 = 95% [84%, 99%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 43/43 = 100% [92%, 100%]; U 66.7%; abstain 0; cert 0 (0 unsafe) |
| type | 34/35 = 97% [85%, 100%]; U 22.2%; abstain 0; cert 0 (0 unsafe) | abstain all (35) | 34/35 = 97% [85%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 34/35 = 97% [85%, 100%]; U 25.0%; abstain 0; cert 0 (0 unsafe) |
| time_dta | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 20.3%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 25.0%; abstain 0; cert 0 (0 unsafe) |
| time_intervention | 19/25 = 76% [55%, 91%]; U 10.0%; abstain 0; cert 0 (0 unsafe) | 19/25 = 76% [55%, 91%]; U 10.0%; abstain 0; cert 0 (0 unsafe) | 19/25 = 76% [55%, 91%]; U 10.0%; abstain 0; cert 0 (0 unsafe) | 25/25 = 100% [86%, 100%]; U 100.0%; abstain 0; cert 0 (0 unsafe) |
| random (50 splits): mean coverage [2.5-97.5%]; median U | 90.1% [78%, 100%]; 17.5% | 92.6% [81%, 100%]; 22.9% | 89.3% [78%, 100%]; 17.6% | 95.8% [86%, 100%]; 25.0% |

### C3

| Split | all | type | near | weighted |
|---|---|---|---|---|
| time | 42/43 = 98% [88%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 33; cert 0 (0 unsafe) | 42/43 = 98% [88%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 43/43 = 100% [92%, 100%]; U 66.7%; abstain 0; cert 0 (0 unsafe) |
| type | 34/35 = 97% [85%, 100%]; U 22.7%; abstain 0; cert 0 (0 unsafe) | abstain all (35) | 34/35 = 97% [85%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 35/35 = 100% [90%, 100%]; U 25.0%; abstain 0; cert 0 (0 unsafe) |
| time_dta | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 21.8%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 25.0%; abstain 0; cert 0 (0 unsafe) |
| time_intervention | 21/25 = 84% [64%, 95%]; U 11.1%; abstain 0; cert 0 (0 unsafe) | 21/25 = 84% [64%, 95%]; U 11.1%; abstain 0; cert 0 (0 unsafe) | 21/25 = 84% [64%, 95%]; U 11.1%; abstain 0; cert 0 (0 unsafe) | 25/25 = 100% [86%, 100%]; U 100.0%; abstain 0; cert 0 (0 unsafe) |
| random (50 splits): mean coverage [2.5-97.5%]; median U | 89.0% [78%, 100%]; 17.6% | 92.1% [82%, 100%]; 22.7% | 90.0% [80%, 100%]; 22.2% | 95.7% [86%, 100%]; 24.3% |

## Banks with the guard (C2)

### C2

| Split | all | type | near | weighted |
|---|---|---|---|---|
| time | 30/31 = 97% [83%, 100%]; U 23.5%; abstain 12; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 33; cert 0 (0 unsafe) | 30/31 = 97% [83%, 100%]; U 23.5%; abstain 12; cert 0 (0 unsafe) | 31/31 = 100% [89%, 100%]; U 66.7%; abstain 12; cert 0 (0 unsafe) |
| type | 4/4 = 100% [40%, 100%]; U 22.2%; abstain 31; cert 0 (0 unsafe) | abstain all (35) | 4/4 = 100% [40%, 100%]; U 20.3%; abstain 31; cert 0 (0 unsafe) | 4/4 = 100% [40%, 100%]; U 25.0%; abstain 31; cert 0 (0 unsafe) |
| time_dta | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 23.5%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 20.3%; abstain 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 25.0%; abstain 0; cert 0 (0 unsafe) |
| time_intervention | 15/18 = 83% [59%, 96%]; U 10.0%; abstain 7; cert 0 (0 unsafe) | 15/18 = 83% [59%, 96%]; U 10.0%; abstain 7; cert 0 (0 unsafe) | 15/18 = 83% [59%, 96%]; U 10.0%; abstain 7; cert 0 (0 unsafe) | 18/18 = 100% [81%, 100%]; U 100.0%; abstain 7; cert 0 (0 unsafe) |
| random (50 splits): mean coverage [2.5-97.5%]; median U | 89.9% [78%, 100%]; 17.5% | 92.5% [80%, 100%]; 23.5% | 89.1% [78%, 100%]; 17.6% | 95.8% [84%, 100%]; 25.0% |

## Guard: abstentions versus all-bank coverage failures

| Pair | Split | test | all-bank failures | abstained | failures among abstained |
|---|---|---|---|---|---|
| C1 | time | 43 | 1 | 12 | 0 |
| C1 | type | 35 | 1 | 31 | 1 |
| C1 | time_dta | 10 | 0 | 0 | 0 |
| C1 | time_intervention | 25 | 5 | 7 | 2 |
| C2 | time | 43 | 1 | 12 | 0 |
| C2 | type | 35 | 1 | 31 | 1 |
| C2 | time_dta | 10 | 0 | 0 | 0 |
| C2 | time_intervention | 25 | 6 | 7 | 3 |
| C3 | time | 43 | 1 | 12 | 1 |
| C3 | type | 35 | 1 | 31 | 1 |
| C3 | time_dta | 10 | 0 | 0 | 0 |
| C3 | time_intervention | 25 | 4 | 7 | 1 |

## What predicts C2 r (80 units, label-free features)

| Feature | Spearman | p | Holm p |
|---|---|---|---|
| review type (Intervention = 1) | -0.08 | 0.486 | 1.000 |
| search year | -0.06 | 0.585 | 1.000 |
| criteria length (words) | +0.07 | 0.523 | 1.000 |
| log candidates | +0.12 | 0.288 | 1.000 |
| share of random sample without abstract | -0.09 | 0.425 | 1.000 |
| first-agent exclusion rate, random sample | -0.11 | 0.329 | 1.000 |
| C2 disagreement rate, random sample | +0.14 | 0.222 | 1.000 |
| max cosine to other units | -0.04 | 0.725 | 1.000 |

Leave-one-out MAE: predict mean 6.5 pts; 5-nearest on features 6.3 pts; ridge on features 7.1 pts

## What predicts e1 (80 units, label-free features)

| Feature | Spearman | p | Holm p |
|---|---|---|---|
| review type (Intervention = 1) | -0.05 | 0.675 | 1.000 |
| search year | -0.03 | 0.785 | 1.000 |
| criteria length (words) | +0.11 | 0.338 | 1.000 |
| log candidates | +0.17 | 0.137 | 1.000 |
| share of random sample without abstract | -0.03 | 0.783 | 1.000 |
| first-agent exclusion rate, random sample | -0.15 | 0.176 | 1.000 |
| C2 disagreement rate, random sample | +0.16 | 0.166 | 1.000 |
| max cosine to other units | -0.02 | 0.823 | 1.000 |

Leave-one-out MAE: predict mean 7.5 pts; 5-nearest on features 6.8 pts; ridge on features 8.1 pts

## Ablations

**C1** K: K=10: cov 91.0%, U 21.6%; K=20: cov 91.0%, U 21.6%; K=30: cov 90.0%, U 20.0%; K=all: cov 89.9%, U 17.3%
**C1** alpha: 0.05: random cov 95.1% U 23.5%, time U 33.3% cov 100%; 0.1: random cov 89.9% U 17.3%, time U 23.5% cov 98%; 0.2: random cov 80.9% U 10.0%, time U 10.0% cov 81%
**C1** >= 5 included (66 units): random cov 90.6% U 17.3%; time U 20.0% cov 94% (n = 36)

**C2** K: K=10: cov 90.8%, U 18.9%; K=20: cov 91.5%, U 18.9%; K=30: cov 90.1%, U 17.3%; K=all: cov 90.1%, U 17.3%
**C2** alpha: 0.05: random cov 95.1% U 23.5%, time U 66.7% cov 100%; 0.1: random cov 90.1% U 17.3%, time U 23.5% cov 98%; 0.2: random cov 81.2% U 10.0%, time U 8.7% cov 77%
**C2** >= 5 included (66 units): random cov 91.1% U 17.3%; time U 17.0% cov 89% (n = 36)

**C3** K: K=10: cov 91.0%, U 22.2%; K=20: cov 91.0%, U 20.0%; K=30: cov 89.8%, U 17.6%; K=all: cov 89.8%, U 17.6%
**C3** alpha: 0.05: random cov 94.8% U 23.5%, time U 66.7% cov 100%; 0.1: random cov 89.8% U 17.6%, time U 23.5% cov 98%; 0.2: random cov 81.1% U 10.0%, time U 10.0% cov 81%
**C3** >= 5 included (66 units): random cov 90.8% U 20.0%; time U 20.0% cov 92% (n = 36)

