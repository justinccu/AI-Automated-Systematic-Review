# T10 main results (ticket 06): four-part certificate, bank = all calibration units

80 units, included-level escape, alpha = 0.1, rho* = 0.5, tau = 5%.

## Independence (pair property, all 80 units)

| Pair | first-agent misses | rescue rho [rho_L] | lift [95% CI] | verdict | shuffled control: pass rate (mean rho; expected if independent) |
|---|---|---|---|---|---|
| C1 | 141 | 18.4% [12.9%] | 10.89 [8.05, 16.07] | fail | 100.0% (84.1%; 84.1%) |
| C2 | 141 | 25.5% [17.6%] | 8.16 [6.15, 11.65] | fail | 100.0% (81.0%; 81.0%) |
| C3 | 141 | 9.9% [5.6%] | n/a | fail | n/a (verifier) |

## Certificate from all 80 units

| Pair | U1 | U2 | U | U_pac | decision |
|---|---|---|---|---|---|
| C1 | 20.0% | 22.1% | 17.3% | 23.5% | none |
| C2 | 20.0% | 26.3% | 17.3% | 23.5% | none |
| C3 | 20.0% | n/a | 17.6% | 23.5% | none |

## Fixed splits: coverage on held-out units (two-sided 95% CI)

| Split | Pair | K | U1 | U2 | U | U_pac | coverage U1 | coverage U2 | coverage U | coverage U_pac | rho_L | decision | cert-safe / cert-unsafe / withheld-safe / withheld-unsafe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| time | C1 | 37 | 23.5% | 30.0% | 23.5% | 33.3% | 40/43 = 93% [81%, 99%] | 42/43 = 98% [88%, 100%] | 42/43 = 98% [88%, 100%] | 43/43 = 100% [92%, 100%] | 11.8% | none | 0 / 0 / 28 / 15 |
| time | C2 | 37 | 23.5% | 40.4% | 23.5% | 66.7% | 40/43 = 93% [81%, 99%] | 43/43 = 100% [92%, 100%] | 42/43 = 98% [88%, 100%] | 43/43 = 100% [92%, 100%] | 14.5% | none | 0 / 0 / 32 / 11 |
| time | C3 | 37 | 23.5% | n/a | 23.5% | 66.7% | 40/43 = 93% [81%, 99%] | n/a | 42/43 = 98% [88%, 100%] | 43/43 = 100% [92%, 100%] | 6.8% | none | 0 / 0 / 29 / 14 |
| type | C1 | 45 | 23.5% | 27.7% | 22.2% | 33.3% | 33/35 = 94% [81%, 99%] | 34/35 = 97% [85%, 100%] | 34/35 = 97% [85%, 100%] | 35/35 = 100% [90%, 100%] | 10.2% | none | 0 / 0 / 23 / 12 |
| type | C2 | 45 | 23.5% | 37.5% | 22.2% | 66.7% | 33/35 = 94% [81%, 99%] | 35/35 = 100% [90%, 100%] | 34/35 = 97% [85%, 100%] | 35/35 = 100% [90%, 100%] | 15.6% | none | 0 / 0 / 26 / 9 |
| type | C3 | 45 | 23.5% | n/a | 22.7% | 66.7% | 33/35 = 94% [81%, 99%] | n/a | 34/35 = 97% [85%, 100%] | 35/35 = 100% [90%, 100%] | 4.7% | none | 0 / 0 / 24 / 11 |
| time_dta | C1 | 35 | 23.5% | 30.0% | 23.5% | 33.3% | 9/10 = 90% [55%, 100%] | 10/10 = 100% [69%, 100%] | 10/10 = 100% [69%, 100%] | 10/10 = 100% [69%, 100%] | 9.5% | none | 0 / 0 / 7 / 3 |
| time_dta | C2 | 35 | 23.5% | 40.4% | 23.5% | 66.7% | 9/10 = 90% [55%, 100%] | 10/10 = 100% [69%, 100%] | 10/10 = 100% [69%, 100%] | 10/10 = 100% [69%, 100%] | 11.9% | none | 0 / 0 / 8 / 2 |
| time_dta | C3 | 35 | 23.5% | n/a | 23.5% | 66.7% | 9/10 = 90% [55%, 100%] | n/a | 10/10 = 100% [69%, 100%] | 10/10 = 100% [69%, 100%] | 6.2% | none | 0 / 0 / 7 / 3 |
| time_intervention | C1 | 10 | 16.0% | 11.1% | 11.1% | n/a | 21/25 = 84% [64%, 95%] | 19/25 = 76% [55%, 91%] | 20/25 = 80% [59%, 93%] | n/a | 16.7% | none | 0 / 0 / 15 / 10 |
| time_intervention | C2 | 10 | 16.0% | 20.0% | 10.0% | n/a | 21/25 = 84% [64%, 95%] | 20/25 = 80% [59%, 93%] | 19/25 = 76% [55%, 91%] | n/a | 16.7% | none | 0 / 0 / 18 / 7 |
| time_intervention | C3 | 10 | 16.0% | n/a | 11.1% | n/a | 21/25 = 84% [64%, 95%] | n/a | 21/25 = 84% [64%, 95%] | n/a | 6.2% | none | 0 / 0 / 16 / 9 |

## Random splits (200 x 50/50)

| Pair | coverage U1 mean [2.5-97.5%] | coverage U2 | coverage U | splits with U coverage >= 90% | U median [range] | decisions | independence pass/fail |
|---|---|---|---|---|---|---|---|
| C1 | 89.9% [75%, 98%] | 90.1% [72%, 100%] | 89.9% [72%, 100%] | 64% | 17.3% [8.3%, 23.5%] | {'none': 200} | 0/200 |
| C2 | 89.9% [75%, 98%] | 90.3% [75%, 100%] | 90.1% [77%, 100%] | 69% | 17.3% [8.3%, 23.5%] | {'none': 200} | 0/200 |
| C3 | 89.9% [75%, 98%] | n/a | 89.8% [75%, 100%] | 66% | 17.6% [10.0%, 23.5%] | {'none': 200} | 0/200 |

## Threshold sensitivity (all 80 units; primary = rho* 0.5, tau 5%)

| Pair | rho*=0.3,tau=0.05 | rho*=0.3,tau=0.1 | rho*=0.5,tau=0.05 | rho*=0.5,tau=0.1 | rho*=0.7,tau=0.05 | rho*=0.7,tau=0.1 |
|---|---|---|---|---|---|---|
| C1 | none | none | none | none | none | none |
| C2 | none | none | none | none | none | none |
| C3 | none | none | none | none | none | none |

## Spread of the combined escape r across units (C2)

min 0.0%, median 0.0%, 90th pct 17.0%, max 66.7%; units with r = 0: 50 of 80; units with r <= 5%: 60
