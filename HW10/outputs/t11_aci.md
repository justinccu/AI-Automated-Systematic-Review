# T11: adaptive conformal inference on time-ordered reviews (C2, target miscoverage 10%)

## all 80 (burn-in 20): 60 test reviews

| Method | time order: miscoverage | second half | median U | trivial U | random orders: miscoverage | median U | trivial U |
|---|---|---|---|---|---|---|---|
| fixed, growing bank | 10.0% | 13.3% | 17.3% | 0% | 8.9% | 18.1% | 0% |
| fixed, last 30 reviews | 10.0% | 13.3% | 17.3% | 0% | 9.2% | 18.2% | 0% |
| ACI gamma 0.01 | 10.0% | 13.3% | 17.0% | 0% | 9.1% | 17.9% | 0% |
| ACI gamma 0.05 | 11.7% | 13.3% | 18.3% | 0% | 9.7% | 17.8% | 2% |
| ACI gamma 0.1 | 11.7% | 13.3% | 22.2% | 7% | 9.9% | 18.1% | 8% |

ACI guarantee: abs(miscoverage - 10%) <= 1.52 (gamma 0.01), 0.32 (gamma 0.05), 0.17 (gamma 0.1)

## Intervention 35 (burn-in 10): 25 test reviews

| Method | time order: miscoverage | second half | median U | trivial U | random orders: miscoverage | median U | trivial U |
|---|---|---|---|---|---|---|---|
| fixed, growing bank | 20.0% | 15.4% | 16.7% | 0% | 8.0% | 17.8% | 0% |
| ACI gamma 0.01 | 20.0% | 15.4% | 16.7% | 0% | 8.1% | 17.9% | 0% |
| ACI gamma 0.05 | 16.0% | 7.7% | 17.6% | 24% | 8.9% | 18.7% | 5% |
| ACI gamma 0.1 | 12.0% | 7.7% | 16.7% | 12% | 9.5% | 20.4% | 12% |

ACI guarantee: abs(miscoverage - 10%) <= 3.64 (gamma 0.01), 0.76 (gamma 0.05), 0.40 (gamma 0.1)

