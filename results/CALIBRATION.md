# Is Kalshi calibrated? Daily S&P 500 range contracts, two hours before the close

_Generated 2026-12-19 18:17 UTC by `python -m kme calibrate`. Quotes are the last one-minute candle closed at or before 120 minutes before each market's close; outcomes are Kalshi's settlement records. Hypotheses, bins and trades were fixed before any outcome was read (`src/kme/calibration.py`). Standard errors are clustered by event._

- Events: 464 (2025-02-13 to 2026-12-18); contracts with a quote at the decision time: 13,538 of 13,950.
- Mean sum of mids per event: 1.395 (1.000 would be a market with no overround).

- Contracts with no posted bid (quoted 0.00 / ask): 11,143; 19 of them settled YES (0.17%). They are excluded from H1 and H2 because their mid is set by the one-cent tick, not by a view.
- H1/H2 sample: 2,382 contracts with a posted bid and offer.

## H1 Calibration by price

| Quoted mid | Contracts | Events | Mean mid | Realised frequency | Gap (realised − mid) | t |
|---|---:|---:|---:|---:|---:|---:|
| 0.00-0.02 | 79 | 64 | 0.015 | 0.000 | -0.015 | n/a |
| 0.02-0.05 | 621 | 333 | 0.031 | 0.019 | -0.012 | -2.11 |
| 0.05-0.10 | 383 | 278 | 0.070 | 0.060 | -0.010 | -0.81 |
| 0.10-0.20 | 437 | 281 | 0.145 | 0.142 | -0.003 | -0.22 |
| 0.20-0.35 | 421 | 308 | 0.268 | 0.264 | -0.005 | -0.25 |
| 0.35-0.50 | 238 | 190 | 0.419 | 0.441 | +0.022 | +0.80 |
| 0.50-0.65 | 124 | 123 | 0.567 | 0.597 | +0.030 | +0.67 |
| 0.65-0.80 | 66 | 66 | 0.706 | 0.652 | -0.055 | -0.94 |
| 0.80-0.95 | 13 | 13 | 0.849 | 0.692 | -0.157 | -1.21 |

![Reliability diagram](figures/calibration.png)

## H2 Favourite-longshot bias

`outcome = a + b × mid` over 2,382 contracts in 450 events: b = 1.009 (clustered s.e. 0.043; t against 1: +0.21, p = 0.8322), a = -0.0069.

**The calibrated-market null is not rejected**: at this sample size the quotes are consistent with being unbiased probabilities.

## H3 Does it pay after costs?

| Trade | Trades | Events | Mean price | Win rate | Mean P&L per contract | t | Return on cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| sell longshots (buy NO at 1 - bid, mid <= 0.10) | 1,115 | 414 | 0.970 | 96.5% | -0.72¢ | -1.35 | -0.7% |
| buy favourites (buy YES at ask, mid >= 0.50) | 203 | 201 | 0.668 | 62.1% | -6.18¢ | -1.80 | -9.3% |
| buy longshots (buy YES at ask, mid <= 0.10) | 12,103 | 464 | 0.030 | 0.4% | -2.86¢ | -19.58 | -94.8% |

P&L is per contract at the quoted top of book after the taker fee (0.07 × P × (1 − P), rounded up; today's schedule applied to every date). Candles carry no sizes, so this measures the bias in prices, not the capacity of a strategy. Three trades and one regression were specified; a t-statistic near 2 on one of them is weak evidence.

