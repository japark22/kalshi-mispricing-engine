# Is Kalshi calibrated? Daily S&P 500 range contracts, two hours before the close

_Generated 2026-12-26 18:48 UTC by `python -m kme calibrate`. Quotes are the last one-minute candle closed at or before 120 minutes before each market's close; outcomes are Kalshi's settlement records. Hypotheses, bins and trades were fixed before any outcome was read (`src/kme/calibration.py`). Standard errors are clustered by event._

- Events: 468 (2025-02-13 to 2026-12-24); contracts with a quote at the decision time: 13,658 of 14,070.
- Mean sum of mids per event: 1.393 (1.000 would be a market with no overround).

- Contracts with no posted bid (quoted 0.00 / ask): 11,249; 19 of them settled YES (0.17%). They are excluded from H1 and H2 because their mid is set by the one-cent tick, not by a view.
- H1/H2 sample: 2,396 contracts with a posted bid and offer.

## H1 Calibration by price

| Quoted mid | Contracts | Events | Mean mid | Realised frequency | Gap (realised − mid) | t |
|---|---:|---:|---:|---:|---:|---:|
| 0.00-0.02 | 80 | 65 | 0.015 | 0.000 | -0.015 | n/a |
| 0.02-0.05 | 622 | 334 | 0.031 | 0.019 | -0.012 | -2.12 |
| 0.05-0.10 | 384 | 279 | 0.070 | 0.060 | -0.010 | -0.83 |
| 0.10-0.20 | 443 | 284 | 0.145 | 0.142 | -0.003 | -0.19 |
| 0.20-0.35 | 422 | 309 | 0.268 | 0.263 | -0.005 | -0.29 |
| 0.35-0.50 | 238 | 190 | 0.419 | 0.441 | +0.022 | +0.80 |
| 0.50-0.65 | 125 | 124 | 0.568 | 0.600 | +0.032 | +0.74 |
| 0.65-0.80 | 69 | 69 | 0.707 | 0.652 | -0.055 | -0.96 |
| 0.80-0.95 | 13 | 13 | 0.849 | 0.692 | -0.157 | -1.21 |

![Reliability diagram](figures/calibration.png)

## H2 Favourite-longshot bias

`outcome = a + b × mid` over 2,396 contracts in 454 events: b = 1.010 (clustered s.e. 0.042; t against 1: +0.23, p = 0.8214), a = -0.0070.

**The calibrated-market null is not rejected**: at this sample size the quotes are consistent with being unbiased probabilities.

## H3 Does it pay after costs?

| Trade | Trades | Events | Mean price | Win rate | Mean P&L per contract | t | Return on cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| sell longshots (buy NO at 1 - bid, mid <= 0.10) | 1,118 | 416 | 0.970 | 96.5% | -0.71¢ | -1.34 | -0.7% |
| buy favourites (buy YES at ask, mid >= 0.50) | 207 | 205 | 0.669 | 62.3% | -6.03¢ | -1.78 | -9.0% |
| buy longshots (buy YES at ask, mid <= 0.10) | 12,212 | 468 | 0.030 | 0.4% | -2.85¢ | -19.67 | -94.9% |

P&L is per contract at the quoted top of book after the taker fee (0.07 × P × (1 − P), rounded up; today's schedule applied to every date). Candles carry no sizes, so this measures the bias in prices, not the capacity of a strategy. Three trades and one regression were specified; a t-statistic near 2 on one of them is weak evidence.

