# T11 step A: the certifier on a range of pairs

Admissible = >= 90% of held-out reviews meet the certified quantity at 5%. Real pairs: 1 run per split; simulated: 20 replicates (random splits: 4 replicates x 50 splits).

| Pair | split | decisions (dual/single/none) | median U | median U1 | median rescue | median share of test reviews safe | admit rate | truly admissible | correct | wrong admits | wrong rejects | certified-unsafe reviews |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek -> Kimi (C2) | time | 0/0/1 | 23.5% | 23.5% | 22.0% | 74.4% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek -> Kimi (C2) | type | 0/0/1 | 22.2% | 23.5% | 23.8% | 74.3% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek -> Kimi (C2) | random50 | 0/0/50 | 17.5% | 20.0% | 24.1% | 75.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek | time | 0/0/1 | 23.5% | 40.4% | 47.1% | 74.4% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek | type | 0/0/1 | 22.2% | 37.5% | 39.6% | 74.3% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek | random50 | 0/0/50 | 17.5% | 30.9% | 40.8% | 75.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek-2 -> Kimi | time | 0/0/1 | 25.5% | 30.0% | 21.2% | 76.7% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek-2 -> Kimi | type | 0/0/1 | 25.0% | 27.7% | 21.7% | 77.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| DeepSeek-2 -> Kimi | random50 | 0/0/50 | 20.0% | 22.2% | 24.0% | 77.5% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek-2 | time | 0/0/1 | 25.5% | 40.4% | 40.2% | 76.7% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek-2 | type | 0/0/1 | 25.0% | 37.5% | 35.6% | 77.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| Kimi -> DeepSeek-2 | random50 | 0/0/50 | 20.0% | 30.9% | 38.6% | 77.5% | 0% | 0% | 100% | 0 | 0 | 0 |
| OR(DeepSeek, Kimi) -> DeepSeek-2 | time | 0/0/1 | 23.5% | 23.5% | 10.9% | 76.7% | 0% | 0% | 100% | 0 | 0 | 0 |
| OR(DeepSeek, Kimi) -> DeepSeek-2 | type | 0/0/1 | 22.2% | 22.2% | 11.5% | 77.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| OR(DeepSeek, Kimi) -> DeepSeek-2 | random50 | 0/0/50 | 16.2% | 17.5% | 12.5% | 77.5% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim independent strong (q=s=0.03) | time | 20/0/0 | 0.0% | 23.5% | 98.3% | 100.0% | 100% | 100% | 100% | 0 | 0 | 8 |
| sim independent strong (q=s=0.03) | type | 20/0/0 | 0.0% | 23.5% | 97.5% | 100.0% | 100% | 100% | 100% | 0 | 0 | 5 |
| sim independent strong (q=s=0.03) | random50 | 200/0/0 | 0.0% | 20.0% | 97.5% | 100.0% | 100% | 100% | 100% | 0 | 0 | 95 |
| sim independent medium (q=s=0.10) | time | 19/0/1 | 2.2% | 23.5% | 90.7% | 95.3% | 95% | 100% | 95% | 0 | 1 | 32 |
| sim independent medium (q=s=0.10) | type | 20/0/0 | 2.7% | 23.5% | 90.6% | 97.1% | 100% | 95% | 95% | 1 | 0 | 29 |
| sim independent medium (q=s=0.10) | random50 | 196/0/4 | 1.7% | 20.0% | 91.3% | 97.5% | 98% | 100% | 98% | 0 | 4 | 224 |
| sim independent weak (q=s=0.30) | time | 2/0/18 | 8.5% | 23.5% | 72.0% | 86.0% | 10% | 15% | 75% | 2 | 3 | 12 |
| sim independent weak (q=s=0.30) | type | 2/0/18 | 8.3% | 23.5% | 71.2% | 88.6% | 10% | 20% | 70% | 2 | 4 | 10 |
| sim independent weak (q=s=0.30) | random50 | 52/0/148 | 6.4% | 20.0% | 73.2% | 90.0% | 26% | 53% | 48% | 25 | 79 | 244 |
| sim dependent (q=0.50, s=0.03) | time | 0/0/20 | 12.1% | 23.5% | 50.8% | 79.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim dependent (q=0.50, s=0.03) | type | 0/0/20 | 11.4% | 23.5% | 51.2% | 80.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim dependent (q=0.50, s=0.03) | random50 | 0/0/200 | 10.0% | 20.0% | 53.5% | 82.5% | 0% | 4% | 96% | 0 | 7 | 0 |
| sim strongly dependent (q=0.90, s=0.03) | time | 0/0/20 | 23.5% | 23.5% | 9.3% | 65.1% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim strongly dependent (q=0.90, s=0.03) | type | 0/0/20 | 22.0% | 23.5% | 11.3% | 62.9% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim strongly dependent (q=0.90, s=0.03) | random50 | 0/0/200 | 19.6% | 20.0% | 10.7% | 67.5% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim echo (q=1, s=0) | time | 0/0/20 | 23.5% | 23.5% | 0.0% | 62.8% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim echo (q=1, s=0) | type | 0/0/20 | 23.5% | 23.5% | 0.0% | 62.9% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim echo (q=1, s=0) | random50 | 0/0/200 | 20.0% | 20.0% | 0.0% | 65.0% | 0% | 0% | 100% | 0 | 0 | 0 |
| sim strong first + independent (q=s=0.10) | time | 19/1/0 | 0.0% | 7.7% | 92.0% | 100.0% | 100% | 95% | 95% | 1 | 0 | 16 |
| sim strong first + independent (q=s=0.10) | type | 20/0/0 | 0.0% | 8.3% | 92.3% | 100.0% | 100% | 100% | 100% | 0 | 0 | 7 |
| sim strong first + independent (q=s=0.10) | random50 | 199/0/1 | 0.0% | 8.3% | 93.9% | 100.0% | 100% | 100% | 100% | 0 | 1 | 89 |
| sim strong first + echo | time | 0/3/17 | 7.7% | 7.7% | 0.0% | 86.0% | 15% | 5% | 80% | 3 | 1 | 21 |
| sim strong first + echo | type | 0/2/18 | 8.3% | 8.3% | 0.0% | 87.1% | 10% | 15% | 75% | 2 | 3 | 12 |
| sim strong first + echo | random50 | 0/16/184 | 8.3% | 8.3% | 0.0% | 87.5% | 8% | 34% | 58% | 16 | 67 | 121 |

All runs, all pairs and splits: admit & admissible 739, admit & not admissible 52, reject & admissible 170, reject & not admissible 1219
