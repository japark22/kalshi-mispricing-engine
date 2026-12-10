# Is Kalshi calibrated? Daily S&P 500 range contracts, two hours before the close

_Generated 2026-12-10 00:31 UTC by `python -m kme calibrate`. Quotes are the last one-minute candle closed at or before 120 minutes before each market's close; outcomes are Kalshi's settlement records. Hypotheses, bins and trades were fixed before any outcome was read (`src/kme/calibration.py`). Standard errors are clustered by event._

- Events: 456 (2025-02-13 to 2026-12-08); contracts with a quote at the decision time: 13,298 of 13,710.
- Mean sum of mids per event: 1.400 (1.000 would be a market with no overround).

- Contracts with no posted bid (quoted 0.00 / ask): 10,956; 19 of them settled YES (0.17%). They are excluded from H1 and H2 because their mid is set by the one-cent tick, not by a view.
- H1/H2 sample: 2,329 contracts with a posted bid and offer.

## H1 Calibration by price

| Quoted mid | Contracts | Events | Mean mid | Realised frequency | Gap (realised − mid) | t |
|---|---:|---:|---:|---:|---:|---:|
| 0.00-0.02 | 75 | 60 | 0.015 | 0.000 | -0.015 | n/a |
| 0.02-0.05 | 610 | 327 | 0.031 | 0.018 | -0.013 | -2.42 |
| 0.05-0.10 | 371 | 271 | 0.070 | 0.059 | -0.010 | -0.87 |
| 0.10-0.20 | 425 | 274 | 0.145 | 0.139 | -0.006 | -0.40 |
| 0.20-0.35 | 413 | 302 | 0.268 | 0.266 | -0.002 | -0.09 |
| 0.35-0.50 | 232 | 185 | 0.419 | 0.444 | +0.025 | +0.88 |
| 0.50-0.65 | 124 | 123 | 0.567 | 0.597 | +0.030 | +0.67 |
| 0.65-0.80 | 66 | 66 | 0.706 | 0.652 | -0.055 | -0.94 |
| 0.80-0.95 | 13 | 13 | 0.849 | 0.692 | -0.157 | -1.21 |

![Reliability diagram](figures/calibration.png)

## H2 Favourite-longshot bias

`outcome = a + b × mid` over 2,329 contracts in 442 events: b = 1.014 (clustered s.e. 0.043; t against 1: +0.32, p = 0.7457), a = -0.0080.

**The calibrated-market null is not rejected**: at this sample size the quotes are consistent with being unbiased probabilities.

## H3 Does it pay after costs?

| Trade | Trades | Events | Mean price | Win rate | Mean P&L per contract | t | Return on cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| sell longshots (buy NO at 1 - bid, mid <= 0.10) | 1,088 | 406 | 0.970 | 96.6% | -0.63¢ | -1.19 | -0.7% |
| buy favourites (buy YES at ask, mid >= 0.50) | 203 | 201 | 0.668 | 62.1% | -6.18¢ | -1.80 | -9.3% |
| buy longshots (buy YES at ask, mid <= 0.10) | 11,889 | 456 | 0.030 | 0.3% | -2.90¢ | -19.60 | -95.3% |

P&L is per contract at the quoted top of book after the taker fee (0.07 × P × (1 − P), rounded up; today's schedule applied to every date). Candles carry no sizes, so this measures the bias in prices, not the capacity of a strategy. Three trades and one regression were specified; a t-statistic near 2 on one of them is weak evidence.

