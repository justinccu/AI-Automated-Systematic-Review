# T11 step E: how much is lost

U = split-conformal bound (alpha 0.1) from the split's bank. CRC = conformal risk control bound on expected escape, (sum r + 1)/(K + 1). Pooled = study-level escape weighted by included studies.

## C2 all included (primary)

| Split | U | coverage | failures: review (r, excess over U, studies lost beyond U) | CRC bound on E[r] | mean r of test | pooled escape: bank / naive CP / cluster bootstrap / test |
|---|---|---|---|---|---|---|
| time | 23.5% | 98% | CD007868 (33.3%, +9.8%, 0.3) | 7.8% | 4.4% (holds) | 4.2% / 5.4% / 5.9% / 7.3% |
| type | 22.2% | 97% | CD007868 (33.3%, +11.1%, 0.3) | 7.4% | 4.1% (holds) | 5.5% / 6.8% / 8.2% / 5.6% |
| time_dta | 23.5% | 100% | none | 8.1% | 4.8% (holds) | 4.4% / 5.8% / 6.6% / 8.8% |
| time_intervention | 10.0% | 76% | CD005139 (17.6%, +7.6%, 5.2); CD007868 (33.3%, +23.3%, 0.7); CD010355 (16.7%, +6.7%, 0.4); CD010753 (15.0%, +5.0%, 1.0); CD011436 (10.5%, +0.5%, 0.1); CD011977 (18.9%, +8.9%, 3.3) | 11.3% | 4.8% (holds) | 3.8% / 5.6% / 4.9% / 8.0% |

200 random splits: U coverage 90.1%; mean excess on failures 12.4%; CRC bound mean 7.2% vs test mean r 4.8%, held in 87% of splits; pooled bound held: naive CP 76%, cluster bootstrap 86%

## C2 abstract-answerable (secondary, post hoc)

| Split | U | coverage | failures: review (r, excess over U, studies lost beyond U) | CRC bound on E[r] | mean r of test | pooled escape: bank / naive CP / cluster bootstrap / test |
|---|---|---|---|---|---|---|
| time | 0.0% | 91% | CD008170 (1.2%, +1.2%, 1.0); CD008759 (2.4%, +2.4%, 1.0); CD008874 (1.8%, +1.8%, 2.0); CD011977 (2.7%, +2.7%, 1.0) | 2.7% | 0.2% (holds) | 0.4% / 0.8% / 0.8% / 0.6% |
| type | 0.0% | 91% | CD008170 (1.2%, +1.2%, 1.0); CD011977 (2.7%, +2.7%, 1.0); CD012069 (1.6%, +1.6%, 4.0) | 2.3% | 0.2% (holds) | 0.3% / 0.7% / 0.6% / 0.8% |
| time_dta | 0.0% | 80% | CD008759 (2.4%, +2.4%, 1.0); CD008874 (1.8%, +1.8%, 2.0) | 2.8% | 0.4% (holds) | 0.0% / 0.4% / 0.0% / 1.1% |
| time_intervention | 1.6% | 96% | CD011977 (2.7%, +1.1%, 0.4) | 9.4% | 0.1% (holds) | 1.1% / 2.3% / 1.4% / 0.3% |

200 random splits: U coverage 93.7%; mean excess on failures 1.8%; CRC bound mean 2.6% vs test mean r 0.1%, held in 100% of splits; pooled bound held: naive CP 92%, cluster bootstrap 80%

## C1 all included

| Split | U | coverage | failures: review (r, excess over U, studies lost beyond U) | CRC bound on E[r] | mean r of test | pooled escape: bank / naive CP / cluster bootstrap / test |
|---|---|---|---|---|---|---|
| time | 23.5% | 98% | CD007868 (33.3%, +9.8%, 0.3) | 7.5% | 5.1% (holds) | 4.4% / 5.6% / 6.1% / 8.3% |
| type | 22.2% | 97% | CD007868 (33.3%, +11.1%, 0.3) | 7.3% | 4.8% (holds) | 5.9% / 7.2% / 8.4% / 6.4% |
| time_dta | 23.5% | 100% | none | 7.8% | 5.5% (holds) | 4.7% / 6.0% / 6.9% / 9.5% |
| time_intervention | 11.1% | 80% | CD005139 (16.2%, +5.1%, 3.4); CD007868 (33.3%, +22.2%, 0.7); CD010355 (16.7%, +5.6%, 0.3); CD010753 (15.0%, +3.9%, 0.8); CD011977 (21.6%, +10.5%, 3.9) | 11.7% | 5.5% (holds) | 4.7% / 6.7% / 7.9% / 8.6% |

200 random splits: U coverage 89.9%; mean excess on failures 6.9%; CRC bound mean 7.4% vs test mean r 5.0%, held in 93% of splits; pooled bound held: naive CP 75%, cluster bootstrap 86%

## C3 all included

| Split | U | coverage | failures: review (r, excess over U, studies lost beyond U) | CRC bound on E[r] | mean r of test | pooled escape: bank / naive CP / cluster bootstrap / test |
|---|---|---|---|---|---|---|
| time | 23.5% | 98% | CD011977 (24.3%, +0.8%, 0.3) | 8.5% | 4.7% (holds) | 4.8% / 6.0% / 6.4% / 9.2% |
| type | 22.7% | 97% | CD011977 (24.3%, +1.6%, 0.6) | 8.3% | 4.1% (holds) | 6.6% / 7.9% / 9.9% / 6.9% |
| time_dta | 23.5% | 100% | none | 8.9% | 6.1% (holds) | 4.9% / 6.3% / 7.1% / 11.7% |
| time_intervention | 11.1% | 84% | CD005139 (17.6%, +6.5%, 4.4); CD010355 (16.7%, +5.6%, 0.3); CD010753 (15.0%, +3.9%, 0.8); CD011977 (24.3%, +13.2%, 4.9) | 11.8% | 4.6% (holds) | 5.1% / 7.2% / 7.9% / 9.2% |

200 random splits: U coverage 89.8%; mean excess on failures 10.2%; CRC bound mean 7.6% vs test mean r 5.3%, held in 85% of splits; pooled bound held: naive CP 72%, cluster bootstrap 81%

