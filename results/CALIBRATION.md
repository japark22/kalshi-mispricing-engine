# Is Kalshi calibrated? Daily S&P 500 range contracts, two hours before the close

_Generated 2027-01-02 19:24 UTC by `python -m kme calibrate`. Quotes are the last one-minute candle closed at or before 120 minutes before each market's close; outcomes are Kalshi's settlement records. Hypotheses, bins and trades were fixed before any outcome was read (`src/kme/calibration.py`). Standard errors are clustered by event._

- Events: 472 (2025-02-13 to 2026-12-31); contracts with a quote at the decision time: 13,778 of 14,190.
- Mean sum of mids per event: 1.391 (1.000 would be a market with no overround).

- Contracts with no posted bid (quoted 0.00 / ask): 11,353; 19 of them settled YES (0.17%). They are excluded from H1 and H2 because their mid is set by the one-cent tick, not by a view.
- H1/H2 sample: 2,412 contracts with a posted bid and offer.

## H1 Calibration by price

| Quoted mid | Contracts | Events | Mean mid | Realised frequency | Gap (realised − mid) | t |
|---|---:|---:|---:|---:|---:|---:|
| 0.00-0.02 | 81 | 66 | 0.015 | 0.000 | -0.015 | n/a |
| 0.02-0.05 | 624 | 336 | 0.031 | 0.019 | -0.012 | -2.14 |
| 0.05-0.10 | 388 | 282 | 0.070 | 0.059 | -0.011 | -0.89 |
| 0.10-0.20 | 446 | 287 | 0.145 | 0.143 | -0.002 | -0.11 |
| 0.20-0.35 | 424 | 311 | 0.269 | 0.264 | -0.004 | -0.23 |
| 0.35-0.50 | 240 | 192 | 0.420 | 0.438 | +0.018 | +0.65 |
| 0.50-0.65 | 125 | 124 | 0.568 | 0.600 | +0.032 | +0.74 |
| 0.65-0.80 | 70 | 70 | 0.707 | 0.657 | -0.050 | -0.89 |
| 0.80-0.95 | 14 | 14 | 0.847 | 0.714 | -0.133 | -1.09 |

![Reliability diagram](figures/calibration.png)

## H2 Favourite-longshot bias

`outcome = a + b × mid` over 2,412 contracts in 458 events: b = 1.011 (clustered s.e. 0.042; t against 1: +0.26, p = 0.7956), a = -0.0071.

**The calibrated-market null is not rejected**: at this sample size the quotes are consistent with being unbiased probabilities.

## H3 Does it pay after costs?

| Trade | Trades | Events | Mean price | Win rate | Mean P&L per contract | t | Return on cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| sell longshots (buy NO at 1 - bid, mid <= 0.10) | 1,125 | 420 | 0.970 | 96.5% | -0.68¢ | -1.28 | -0.7% |
| buy favourites (buy YES at ask, mid >= 0.50) | 209 | 207 | 0.670 | 62.7% | -5.78¢ | -1.72 | -8.6% |
| buy longshots (buy YES at ask, mid <= 0.10) | 12,323 | 472 | 0.030 | 0.3% | -2.84¢ | -19.76 | -95.0% |

P&L is per contract at the quoted top of book after the taker fee (0.07 × P × (1 − P), rounded up; today's schedule applied to every date). Candles carry no sizes, so this measures the bias in prices, not the capacity of a strategy. Three trades and one regression were specified; a t-statistic near 2 on one of them is weak evidence.

