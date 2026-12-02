# Ticket 04 tracer: three T10 units end to end

Bank = the 10 T9 dev reviews (stand-in; K = 10 forces U to the largest r_k), included level. Pipeline check, not a result.

## Per test unit

| Stratum | Unit | included | first failed | e1 | C1 e2 / r | C2 e2 / r | C3 r | first misses | rescued C1 / C2 / C3 | workload C2 |
|---|---|---|---|---|---|---|---|---|---|---|
| DTA <=2014 | CD008122 | 57 | 0 | 0.0% | 1.8% / 0.0% | 3.5% / 0.0% | 0.0% | 0 | 0 / 0 / 0 | 8.0% |
| DTA >=2015 | CD012233 | 9 | 0 | 22.2% | 22.2% / 22.2% | 22.2% / 22.2% | 22.2% | 2 | 0 / 0 / 0 | 24.0% |
| Intervention | CD010558 | 10 | 0 | 10.0% | 10.0% / 10.0% | 20.0% / 10.0% | 10.0% | 1 | 0 / 0 / 0 | 6.0% |

## Four-part certificate from the dev bank, and coverage of the three units

| Pair | K | U1 | U2 | rho [rho_L] | U | lift [95% CI] | independence | decision | B1 e1*e2 bound | covered by U | covered by B1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 10 | 50.0% | 100.0% | 0.0% [0.0%] | 50.0% | 25.67 [8.71, 86.00] | fail | none | 0.4% | 3/3 | 1/3 |
| C2 | 10 | 50.0% | 100.0% | 0.0% [0.0%] | 50.0% | 17.11 [6.08, 48.25] | fail | none | 0.6% | 3/3 | 1/3 |
| C3 | 10 | 50.0% | n/a | 0.0% [0.0%] | 50.0% | n/a | fail | none | n/a | 3/3 | n/a |

## Spot check: every included study the first agent excluded, with each agent's raw decision

- CD012233 / PMID 21633532: first=exclude, c1_second=exclude, c2_second=exclude, c3_verify=exclude | Pre-operative factors that can predict neoplastic polypoid lesions of the gallbladder.
- CD012233 / PMID 9362194: first=exclude, c1_second=exclude, c2_second=exclude, c3_verify=exclude | Risk factors for gallbladder polyps in the Chinese population.
- CD010558 / PMID 23851972: first=exclude, c1_second=exclude, c2_second=exclude, c3_verify=exclude | Patients' experiences of participating in a large-scale trial of cognitive behavioural the
