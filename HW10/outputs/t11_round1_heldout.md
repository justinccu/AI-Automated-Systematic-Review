# T11 round 1, held-out evaluation of the frozen profile bank (S2-S4)

Covered = r <= U; certified = decision dual/single at tau 5%. Bank sizes: profile19 = 19 profile-nearest calibration reviews; embed19 = T10 embedding-nearest 19.

## C2

| Bank | time | type | time_dta | time_intervention |
|---|---|---|---|---|
| profile19 | 39/43 = 91% [78%, 97%]; U 17.0%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD011977, CD012233 | 33/35 = 94% [81%, 99%]; U 22.2%; abst 0; cert 0 (0 unsafe); fails CD007868, CD011977 | 8/10 = 80% [44%, 97%]; U 20.3%; abst 0; cert 0 (0 unsafe); fails CD008874, CD012233 | 19/25 = 76% [55%, 91%]; U 10.0%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011436, CD011977 |
| profile29 | 37/43 = 86% [72%, 95%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD008874, CD010753, CD011977, CD012233 | 32/35 = 91% [77%, 98%]; U 22.2%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD011977 | 8/10 = 80% [44%, 97%]; U 17.0%; abst 0; cert 0 (0 unsafe); fails CD008874, CD012233 | 19/25 = 76% [55%, 91%]; U 10.0%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011436, CD011977 |
| profile_weighted | 43/43 = 100% [92%, 100%]; U 66.7%; abst 0; cert 0 (0 unsafe) | 34/35 = 97% [85%, 100%]; U 25.0%; abst 0; cert 0 (0 unsafe); fails CD007868 | 10/10 = 100% [69%, 100%]; U 45.8%; abst 0; cert 0 (0 unsafe) | 25/25 = 100% [86%, 100%]; U 100.0%; abst 0; cert 0 (0 unsafe) |
| profile19_guard | 36/39 = 92% [79%, 98%]; U 23.5%; abst 4; cert 0 (0 unsafe); fails CD005139, CD007868, CD012233 | 27/28 = 96% [82%, 100%]; U 22.2%; abst 7; cert 0 (0 unsafe); fails CD007868 | 6/8 = 75% [35%, 97%]; U 23.5%; abst 2; cert 0 (0 unsafe); fails CD008874, CD012233 | 18/24 = 75% [53%, 90%]; U 10.0%; abst 1; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011436, CD011977 |
| all | 42/43 = 98% [88%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD007868 | 34/35 = 97% [85%, 100%]; U 22.2%; abst 0; cert 0 (0 unsafe); fails CD007868 | 10/10 = 100% [69%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe) | 19/25 = 76% [55%, 91%]; U 10.0%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011436, CD011977 |
| type | 10/10 = 100% [69%, 100%]; U 23.5%; abst 33; cert 0 (0 unsafe) | abstain all (35) | 10/10 = 100% [69%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe) | 19/25 = 76% [55%, 91%]; U 10.0%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011436, CD011977 |
| embed19 | 41/43 = 95% [84%, 99%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD007868, CD011977 | 34/35 = 97% [85%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD007868 | 10/10 = 100% [69%, 100%]; U 20.3%; abst 0; cert 0 (0 unsafe) | 19/25 = 76% [55%, 91%]; U 10.0%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011436, CD011977 |

Random splits (first 50): profile19 89.2% [73%, 99%], U 17.3%; all 90.1% [78%, 100%], U 17.5%; embed19 89.3% [78%, 100%], U 17.6%

## C1

| Bank | time | type | time_dta | time_intervention |
|---|---|---|---|---|
| profile19 | 39/43 = 91% [78%, 97%]; U 17.0%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD011977, CD012233 | 33/35 = 94% [81%, 99%]; U 22.2%; abst 0; cert 0 (0 unsafe); fails CD007868, CD011977 | 8/10 = 80% [44%, 97%]; U 20.3%; abst 0; cert 0 (0 unsafe); fails CD008874, CD012233 | 20/25 = 80% [59%, 93%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011977 |
| profile29 | 38/43 = 88% [75%, 96%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD007868, CD008874, CD010753, CD011977, CD012233 | 33/35 = 94% [81%, 99%]; U 22.2%; abst 0; cert 0 (0 unsafe); fails CD007868, CD011977 | 8/10 = 80% [44%, 97%]; U 17.0%; abst 0; cert 0 (0 unsafe); fails CD008874, CD012233 | 20/25 = 80% [59%, 93%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011977 |
| profile_weighted | 43/43 = 100% [92%, 100%]; U 33.3%; abst 0; cert 0 (0 unsafe) | 34/35 = 97% [85%, 100%]; U 25.0%; abst 0; cert 0 (0 unsafe); fails CD007868 | 10/10 = 100% [69%, 100%]; U 29.2%; abst 0; cert 0 (0 unsafe) | 25/25 = 100% [86%, 100%]; U 100.0%; abst 0; cert 0 (0 unsafe) |
| profile19_guard | 36/39 = 92% [79%, 98%]; U 23.5%; abst 4; cert 0 (0 unsafe); fails CD005139, CD007868, CD012233 | 27/28 = 96% [82%, 100%]; U 22.2%; abst 7; cert 0 (0 unsafe); fails CD007868 | 6/8 = 75% [35%, 97%]; U 23.5%; abst 2; cert 0 (0 unsafe); fails CD008874, CD012233 | 19/24 = 79% [58%, 93%]; U 11.1%; abst 1; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011977 |
| all | 42/43 = 98% [88%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD007868 | 34/35 = 97% [85%, 100%]; U 22.2%; abst 0; cert 0 (0 unsafe); fails CD007868 | 10/10 = 100% [69%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe) | 20/25 = 80% [59%, 93%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011977 |
| type | 10/10 = 100% [69%, 100%]; U 23.5%; abst 33; cert 0 (0 unsafe) | abstain all (35) | 10/10 = 100% [69%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe) | 20/25 = 80% [59%, 93%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011977 |
| embed19 | 41/43 = 95% [84%, 99%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD007868, CD011977 | 34/35 = 97% [85%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD007868 | 10/10 = 100% [69%, 100%]; U 21.8%; abst 0; cert 0 (0 unsafe) | 20/25 = 80% [59%, 93%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD007868, CD010355, CD010753, CD011977 |

Random splits (first 50): profile19 89.1% [76%, 99%], U 17.3%; all 90.5% [78%, 100%], U 20.0%; embed19 91.1% [80%, 100%], U 20.0%

## C3

| Bank | time | type | time_dta | time_intervention |
|---|---|---|---|---|
| profile19 | 41/43 = 95% [84%, 99%]; U 20.0%; abst 0; cert 0 (0 unsafe); fails CD011977, CD012233 | 34/35 = 97% [85%, 100%]; U 22.2%; abst 0; cert 0 (0 unsafe); fails CD011977 | 8/10 = 80% [44%, 97%]; U 21.8%; abst 0; cert 0 (0 unsafe); fails CD008874, CD012233 | 21/25 = 84% [64%, 95%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD010355, CD010753, CD011977 |
| profile29 | 40/43 = 93% [81%, 99%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD008874, CD011977, CD012233 | 34/35 = 97% [85%, 100%]; U 22.7%; abst 0; cert 0 (0 unsafe); fails CD011977 | 8/10 = 80% [44%, 97%]; U 20.0%; abst 0; cert 0 (0 unsafe); fails CD008874, CD012233 | 21/25 = 84% [64%, 95%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD010355, CD010753, CD011977 |
| profile_weighted | 43/43 = 100% [92%, 100%]; U 66.7%; abst 0; cert 0 (0 unsafe) | 35/35 = 100% [90%, 100%]; U 25.0%; abst 0; cert 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; U 45.8%; abst 0; cert 0 (0 unsafe) | 25/25 = 100% [86%, 100%]; U 100.0%; abst 0; cert 0 (0 unsafe) |
| profile19_guard | 38/39 = 97% [87%, 100%]; U 23.5%; abst 4; cert 0 (0 unsafe); fails CD012233 | 28/28 = 100% [88%, 100%]; U 22.5%; abst 7; cert 0 (0 unsafe) | 6/8 = 75% [35%, 97%]; U 23.5%; abst 2; cert 0 (0 unsafe); fails CD008874, CD012233 | 20/24 = 83% [63%, 95%]; U 11.1%; abst 1; cert 0 (0 unsafe); fails CD005139, CD010355, CD010753, CD011977 |
| all | 42/43 = 98% [88%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD011977 | 34/35 = 97% [85%, 100%]; U 22.7%; abst 0; cert 0 (0 unsafe); fails CD011977 | 10/10 = 100% [69%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe) | 21/25 = 84% [64%, 95%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD010355, CD010753, CD011977 |
| type | 10/10 = 100% [69%, 100%]; U 23.5%; abst 33; cert 0 (0 unsafe) | abstain all (35) | 10/10 = 100% [69%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe) | 21/25 = 84% [64%, 95%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD010355, CD010753, CD011977 |
| embed19 | 42/43 = 98% [88%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD011977 | 34/35 = 97% [85%, 100%]; U 23.5%; abst 0; cert 0 (0 unsafe); fails CD011977 | 10/10 = 100% [69%, 100%]; U 21.8%; abst 0; cert 0 (0 unsafe) | 21/25 = 84% [64%, 95%]; U 11.1%; abst 0; cert 0 (0 unsafe); fails CD005139, CD010355, CD010753, CD011977 |

Random splits (first 50): profile19 87.9% [75%, 99%], U 17.2%; all 89.0% [78%, 100%], U 17.6%; embed19 90.0% [80%, 100%], U 22.2%

## Guard (C2, time split)

Abstained: CD008170, CD008201, CD011977, CD012768; profile19 failures: CD005139, CD007868, CD011977, CD012233; failures among abstained: CD011977

## Blind-spot analysis (all 80 units, C2)

Spearman(probe-set unanimity of 3 agents, r) = -0.14; Spearman(first-vs-Kimi disagreement, r) = +0.14
Mean unanimity: reviews with r > 5% (20) 95.5% vs r <= 5% (60) 95.6%

## Criteria (C2, time split)

- S2_coverage_ge_90: MET
- S3_median_U_below_all: MET
- S3_any_certificate_none_unsafe: NOT met
