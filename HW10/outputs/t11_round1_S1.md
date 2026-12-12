# T11 round 1, S1: does profile distance track escape? (37 time-split calibration reviews only)

666 review pairs. Spearman(distance, |r_i - r_j|), C2; one-sided permutation p (10,000), negative = closer reviews have closer escape.

| Distance | Spearman | one-sided p |
|---|---|---|
| Profile (14 features, z-scored) | -0.060 | 0.3325 |
| Embedding (T10, title + objectives + criteria) | -0.014 | 0.4857 |

S1 met: NO

## Each feature against r (descriptive)

| Feature | Spearman with r |
|---|---|
| P1 include rate first | -0.29 |
| P2 include rate c1_second | -0.28 |
| P3 include rate c2_second | -0.30 |
| P4 disagree first-c2 | -0.25 |
| P5 disagree first-c1 | -0.21 |
| P6 not unanimous (3 agents) | -0.27 |
| P7 first excl & c2 incl | -0.14 |
| P8 first incl & c2 excl | -0.20 |
| P9 reason: accuracy/outcome not mentioned | -0.28 |
| P10 reason: study design | -0.30 |
| P11 reason: not primary study | +0.13 |
| P12 reason: population | +0.42 |
| P13 reason: index test/intervention | +0.30 |
| P14 no abstract | -0.20 |

## Worked example: CD007427 (r = 0.0%), its 19 profile-nearest bank reviews

| # | Review | distance | r |
|---|---|---|---|
| 1 | CD007394 | 1.42 | 4.4% |
| 2 | CD009647 | 1.43 | 23.5% |
| 3 | CD012083 | 1.97 | 0.0% |
| 4 | CD009323 | 2.14 | 0.0% |
| 5 | CD008691 | 2.27 | 0.0% |
| 6 | CD008122 | 2.39 | 0.0% |
| 7 | CD009786 | 2.47 | 0.0% |
| 8 | CD010632 | 2.54 | 7.1% |
| 9 | CD008686 | 2.74 | 66.7% |
| 10 | CD009519 | 3.03 | 8.7% |
| 11 | CD011515 | 3.15 | 0.0% |
| 12 | CD012165 | 3.56 | 17.0% |
| 13 | CD009372 | 3.66 | 0.0% |
| 14 | CD010657 | 3.72 | 2.9% |
| 15 | CD009591 | 3.75 | 0.0% |
| 16 | CD010502 | 3.90 | 2.8% |
| 17 | CD011134 | 3.91 | 8.3% |
| 18 | CD008054 | 4.13 | 10.0% |
| 19 | CD008782 | 4.17 | 2.9% |

U from these 19 (18th smallest): 23.5%; U from all other 36: 23.5%

## Worked example: CD009647 (r = 23.5%), its 19 profile-nearest bank reviews

| # | Review | distance | r |
|---|---|---|---|
| 1 | CD007427 | 1.43 | 0.0% |
| 2 | CD007394 | 2.02 | 4.4% |
| 3 | CD009323 | 2.11 | 0.0% |
| 4 | CD009786 | 2.27 | 0.0% |
| 5 | CD010632 | 2.46 | 7.1% |
| 6 | CD012083 | 2.47 | 0.0% |
| 7 | CD008122 | 2.54 | 0.0% |
| 8 | CD008691 | 2.59 | 0.0% |
| 9 | CD008686 | 2.82 | 66.7% |
| 10 | CD009519 | 3.01 | 8.7% |
| 11 | CD011515 | 3.07 | 0.0% |
| 12 | CD009372 | 3.52 | 0.0% |
| 13 | CD008054 | 3.57 | 10.0% |
| 14 | CD010502 | 3.70 | 2.8% |
| 15 | CD009591 | 3.81 | 0.0% |
| 16 | CD010657 | 3.82 | 2.9% |
| 17 | CD011134 | 3.96 | 8.3% |
| 18 | CD011602 | 4.04 | 0.0% |
| 19 | CD012165 | 4.14 | 17.0% |

U from these 19 (18th smallest): 17.0%; U from all other 36: 17.0%
