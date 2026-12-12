# T10 baselines (ticket 07): bound on the combined escape r, same held-out units as the certificate

Covered = r <= bound; certified = bound <= 5%; unsafe = r > 5%.

## Split: time

| Method | C1 | C2 | C3 |
|---|---|---|---|
| ours_U | 42/43 = 98% [88%, 100%]; bound 23.5%; certified 0 (0 unsafe) | 42/43 = 98% [88%, 100%]; bound 23.5%; certified 0 (0 unsafe) | 42/43 = 98% [88%, 100%]; bound 23.5%; certified 0 (0 unsafe) |
| B0_always_deploy | deploy all 43 (15 unsafe) | deploy all 43 (11 unsafe) | deploy all 43 (14 unsafe) |
| B0_kappa_rule | trusted 41/43 (15 unsafe) | trusted 39/43 (9 unsafe) | n/a |
| B1_independence | 25/43 = 58% [42%, 73%]; bound 0.5%; certified 43 (15 unsafe) | 29/43 = 67% [51%, 81%]; bound 0.6%; certified 43 (11 unsafe) | n/a |
| B2_pooled_item_ci | 30/43 = 70% [54%, 83%]; bound 5.6%; certified 0 (0 unsafe) | 32/43 = 74% [59%, 86%]; bound 5.4%; certified 0 (0 unsafe) | 30/43 = 70% [54%, 83%]; bound 6.0%; certified 0 (0 unsafe) |
| B3_dawid_skene | 25/43 = 58% [42%, 73%]; bound 0.0%; certified 43 (15 unsafe) | 29/43 = 67% [51%, 81%]; bound 0.0%; certified 43 (11 unsafe) | n/a |
| B4_audit_60 | 100%; bound 95.0%; P(certify) 0% | 100%; bound 95.0%; P(certify) 0% | 100%; bound 95.0%; P(certify) 0% |

## Split: type

| Method | C1 | C2 | C3 |
|---|---|---|---|
| ours_U | 34/35 = 97% [85%, 100%]; bound 22.2%; certified 0 (0 unsafe) | 34/35 = 97% [85%, 100%]; bound 22.2%; certified 0 (0 unsafe) | 34/35 = 97% [85%, 100%]; bound 22.7%; certified 0 (0 unsafe) |
| B0_always_deploy | deploy all 35 (12 unsafe) | deploy all 35 (9 unsafe) | deploy all 35 (11 unsafe) |
| B0_kappa_rule | trusted 33/35 (12 unsafe) | trusted 32/35 (7 unsafe) | n/a |
| B1_independence | 21/35 = 60% [42%, 76%]; bound 0.8%; certified 35 (12 unsafe) | 24/35 = 69% [51%, 83%]; bound 0.9%; certified 35 (9 unsafe) | n/a |
| B2_pooled_item_ci | 25/35 = 71% [54%, 85%]; bound 7.2%; certified 0 (0 unsafe) | 27/35 = 77% [60%, 90%]; bound 6.8%; certified 0 (0 unsafe) | 26/35 = 74% [57%, 88%]; bound 7.9%; certified 0 (0 unsafe) |
| B3_dawid_skene | 21/35 = 60% [42%, 76%]; bound 0.0%; certified 35 (12 unsafe) | 24/35 = 69% [51%, 83%]; bound 0.0%; certified 35 (9 unsafe) | n/a |
| B4_audit_60 | 100%; bound 95.0%; P(certify) 0% | 100%; bound 95.0%; P(certify) 0% | 100%; bound 95.0%; P(certify) 0% |

## Split: time_dta

| Method | C1 | C2 | C3 |
|---|---|---|---|
| ours_U | 10/10 = 100% [69%, 100%]; bound 23.5%; certified 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; bound 23.5%; certified 0 (0 unsafe) | 10/10 = 100% [69%, 100%]; bound 23.5%; certified 0 (0 unsafe) |
| B0_always_deploy | deploy all 10 (3 unsafe) | deploy all 10 (2 unsafe) | deploy all 10 (3 unsafe) |
| B0_kappa_rule | trusted 10/10 (3 unsafe) | trusted 9/10 (2 unsafe) | n/a |
| B1_independence | 5/10 = 50% [19%, 81%]; bound 0.6%; certified 10 (3 unsafe) | 6/10 = 60% [26%, 88%]; bound 0.7%; certified 10 (2 unsafe) | n/a |
| B2_pooled_item_ci | 7/10 = 70% [35%, 93%]; bound 6.0%; certified 0 (0 unsafe) | 8/10 = 80% [44%, 97%]; bound 5.8%; certified 0 (0 unsafe) | 7/10 = 70% [35%, 93%]; bound 6.3%; certified 0 (0 unsafe) |
| B3_dawid_skene | 5/10 = 50% [19%, 81%]; bound 0.0%; certified 10 (3 unsafe) | 6/10 = 60% [26%, 88%]; bound 0.0%; certified 10 (2 unsafe) | n/a |
| B4_audit_60 | 100%; bound 95.0%; P(certify) 0% | 100%; bound 95.0%; P(certify) 0% | 100%; bound 95.0%; P(certify) 0% |

## Split: time_intervention

| Method | C1 | C2 | C3 |
|---|---|---|---|
| ours_U | 20/25 = 80% [59%, 93%]; bound 11.1%; certified 0 (0 unsafe) | 19/25 = 76% [55%, 91%]; bound 10.0%; certified 0 (0 unsafe) | 21/25 = 84% [64%, 95%]; bound 11.1%; certified 0 (0 unsafe) |
| B0_always_deploy | deploy all 25 (10 unsafe) | deploy all 25 (7 unsafe) | deploy all 25 (9 unsafe) |
| B0_kappa_rule | trusted 23/25 (10 unsafe) | trusted 24/25 (6 unsafe) | n/a |
| B1_independence | 15/25 = 60% [39%, 79%]; bound 0.6%; certified 25 (10 unsafe) | 18/25 = 72% [51%, 88%]; bound 0.8%; certified 25 (7 unsafe) | n/a |
| B2_pooled_item_ci | 17/25 = 68% [46%, 85%]; bound 6.7%; certified 0 (0 unsafe) | 18/25 = 72% [51%, 88%]; bound 5.6%; certified 0 (0 unsafe) | 17/25 = 68% [46%, 85%]; bound 7.2%; certified 0 (0 unsafe) |
| B3_dawid_skene | 15/25 = 60% [39%, 79%]; bound 0.0%; certified 25 (10 unsafe) | 18/25 = 72% [51%, 88%]; bound 0.0%; certified 25 (7 unsafe) | n/a |
| B4_audit_60 | 100%; bound 100.0%; P(certify) 0% | 100%; bound 96.2%; P(certify) 0% | 100%; bound 97.9%; P(certify) 0% |

## Random splits (200 x 50/50): mean coverage [2.5-97.5%]

| Method | C1 | C2 | C3 |
|---|---|---|---|
| ours_U | 89.9% [72%, 100%] | 90.1% [77%, 100%] | 89.8% [75%, 100%] |
| B0_always_deploy | n/a | n/a | n/a |
| B0_kappa_rule | n/a | n/a | n/a |
| B1_independence | 55.5% [45%, 65%] | 63.1% [55%, 73%] | n/a |
| B2_pooled_item_ci | 74.8% [62%, 88%] | 76.8% [67%, 88%] | 75.7% [62%, 90%] |
| B3_dawid_skene | 55.4% [45%, 65%] | 62.8% [55%, 72%] | n/a |
| B4_audit_60 | 100.0% [100%, 100%] | 100.0% [100%, 100%] | 100.0% [100%, 100%] |

## In-review audit: labels versus bound (all 80 units, 200 draws each)

| Pair | labels n | expert hours (30 s each) | median included drawn | coverage | median bound | P(bound <= 5%) |
|---|---|---|---|---|---|---|
| C1 | 60 | 0.5 | 0 | 100% | 100.0% | 0% |
| C1 | 300 | 2.5 | 3 | 100% | 75.1% | 0% |
| C1 | 1000 | 8.3 | 6 | 100% | 45.1% | 0% |
| C1 | 3000 | 25.0 | 10 | 100% | 31.4% | 0% |
| C2 | 60 | 0.5 | 0 | 100% | 100.0% | 0% |
| C2 | 300 | 2.5 | 3 | 100% | 76.4% | 0% |
| C2 | 1000 | 8.3 | 6 | 100% | 45.1% | 0% |
| C2 | 3000 | 25.0 | 10 | 100% | 31.2% | 1% |
| C3 | 60 | 0.5 | 0 | 100% | 100.0% | 0% |
| C3 | 300 | 2.5 | 3 | 100% | 71.7% | 0% |
| C3 | 1000 | 8.3 | 7 | 100% | 45.1% | 0% |
| C3 | 3000 | 25.0 | 10 | 100% | 31.4% | 0% |

Labels an audit needs for a 5% bound with zero misses (59 included studies drawn): median 6,041 [IQR 2,290-20,413], i.e. 50 expert hours per review.

## Cost of one bank run (80 units), from the cache

| Agent | calls | prompt tokens | completion tokens |
|---|---|---|---|
| first | 5,777 | 3,576,755 | 290,960 |
| c1_second | 5,777 | 3,576,755 | 292,242 |
| c2_second | 5,777 | 3,881,384 | 342,737 |
| c3_verify | 141 | 121,492 | 9,014 |
