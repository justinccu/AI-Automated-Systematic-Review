# T11 step A: the certifier on a range of pairs (three-part certificate)

Admissible = >= 90% of held-out reviews meet the certified quantity at 5%. Real pairs: 1 run per split; simulated: 20 replicates (random splits: 4 replicates x 50 splits).

| Pair | split | decisions | median U | median U1 | median rescue (T10 rule: raw; three-part: ratio R) | median share of test reviews safe | admit rate | truly admissible | correct | wrong admits | wrong rejects | certified-unsafe reviews |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek -> Kimi (C2) | time | none 1 | 23.5% | 66.7% | 27.4% | 74.4% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek -> Kimi (C2) | type | none 1 | 22.2% | 25.0% | 30.2% | 74.3% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek -> Kimi (C2) | random50 | none 50 | 17.5% | 25.0% | 29.9% | 75.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek | time | none 1 | 23.5% | 100.0% | 54.4% | 74.4% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek | type | none 1 | 22.2% | 41.2% | 47.6% | 74.3% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek | random50 | none 50 | 17.5% | 40.4% | 47.8% | 75.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek-2 -> Kimi | time | none 1 | 25.5% | 66.7% | 26.8% | 76.7% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek-2 -> Kimi | type | none 1 | 25.0% | 35.3% | 27.9% | 77.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek-2 -> Kimi | random50 | none 50 | 20.0% | 33.3% | 30.5% | 77.5% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek-2 | time | none 1 | 25.5% | 100.0% | 47.8% | 76.7% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek-2 | type | none 1 | 25.0% | 41.2% | 43.6% | 77.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek-2 | random50 | none 50 | 20.0% | 40.4% | 46.3% | 77.5% | 0% | 0% | 100% | 0 | 0 | 0 |
| OR(DeepSeek, Kimi) -> DeepSeek-2 | time | none 1 | 23.5% | 66.7% | 13.0% | 76.7% | 0% | 0% | 100% | 0 | 0 | 0 |
| OR(DeepSeek, Kimi) -> DeepSeek-2 | type | none 1 | 22.2% | 25.0% | 14.2% | 77.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| OR(DeepSeek, Kimi) -> DeepSeek-2 | random50 | none 49, pair safe 1 | 16.2% | 25.0% | 15.3% | 77.5% | 2% | 0% | 98% | 1 | 0 | 15 |
| sim independent strong (q=s=0.03) | time | pair safe 20 | 0.0% | 66.7% | 101.6% | 100.0% | 100% | 100% | 100% | 0 | 0 | 8 |
| sim independent strong (q=s=0.03) | type | pair safe 20 | 0.0% | 25.0% | 101.0% | 100.0% | 100% | 100% | 100% | 0 | 0 | 5 |
| sim independent strong (q=s=0.03) | random50 | pair safe 200 | 0.0% | 25.0% | 100.7% | 100.0% | 100% | 100% | 100% | 0 | 0 | 95 |
| sim independent medium (q=s=0.10) | time | none 1, pair safe 19 | 2.2% | 66.7% | 100.8% | 95.3% | 95% | 100% | 95% | 0 | 1 | 32 |
| sim independent medium (q=s=0.10) | type | pair safe 20 | 2.7% | 25.0% | 100.7% | 97.1% | 100% | 95% | 95% | 1 | 0 | 29 |
| sim independent medium (q=s=0.10) | random50 | none 4, pair safe 196 | 1.7% | 25.0% | 101.8% | 97.5% | 98% | 100% | 98% | 0 | 4 | 224 |
| sim independent weak (q=s=0.30) | time | none 18, pair safe 2 | 8.5% | 66.7% | 99.9% | 86.0% | 10% | 15% | 75% | 2 | 3 | 12 |
| sim independent weak (q=s=0.30) | type | none 18, pair safe 2 | 8.3% | 25.0% | 102.0% | 88.6% | 10% | 20% | 70% | 2 | 4 | 10 |
| sim independent weak (q=s=0.30) | random50 | none 148, pair safe 52 | 6.4% | 25.0% | 102.7% | 90.0% | 26% | 53% | 48% | 25 | 79 | 244 |
| sim dependent (q=0.50, s=0.03) | time | none 20 | 12.1% | 66.7% | 56.1% | 79.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim dependent (q=0.50, s=0.03) | type | none 20 | 11.4% | 25.0% | 58.1% | 80.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim dependent (q=0.50, s=0.03) | random50 | none 200 | 10.0% | 25.0% | 59.8% | 82.5% | 0% | 4% | 96% | 0 | 7 | 0 |
| sim strongly dependent (q=0.90, s=0.03) | time | none 20 | 23.5% | 66.7% | 10.9% | 65.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim strongly dependent (q=0.90, s=0.03) | type | none 20 | 22.0% | 25.0% | 13.8% | 62.9% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim strongly dependent (q=0.90, s=0.03) | random50 | none 200 | 19.6% | 25.0% | 12.8% | 67.5% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim echo (q=1, s=0) | time | none 20 | 23.5% | 66.7% | 0.0% | 62.8% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim echo (q=1, s=0) | type | none 20 | 23.5% | 25.0% | 0.0% | 62.9% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim echo (q=1, s=0) | random50 | none 200 | 20.0% | 25.0% | 0.0% | 65.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim strong first + independent (q=s=0.10) | time | pair safe 20 | 0.0% | 26.7% | 103.0% | 100.0% | 100% | 100% | 100% | 0 | 0 | 10 |
| sim strong first + independent (q=s=0.10) | type | pair safe 20 | 0.0% | 11.1% | 102.8% | 100.0% | 100% | 100% | 100% | 0 | 0 | 7 |
| sim strong first + independent (q=s=0.10) | random50 | pair safe 200 | 0.0% | 11.1% | 104.2% | 100.0% | 100% | 100% | 100% | 0 | 0 | 89 |
| sim strong first + echo | time | none 17, pair safe 3 | 7.7% | 26.7% | 0.0% | 86.0% | 15% | 5% | 80% | 3 | 1 | 21 |
| sim strong first + echo | type | none 18, pair safe 2 | 8.3% | 11.1% | 0.0% | 87.1% | 10% | 15% | 75% | 2 | 3 | 12 |
| sim strong first + echo | random50 | none 184, pair safe 16 | 8.3% | 11.1% | 0.0% | 87.5% | 8% | 34% | 58% | 16 | 67 | 121 |

All runs, all pairs and splits: admit & admissible 741, admit & not admissible 52, reject & admissible 169, reject & not admissible 1218
