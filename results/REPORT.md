# Kalshi vs options: research report
_Generated 2026-12-12 06:39 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 2,190 (2,190 live, 0 backfill); rows without a synchronised Kalshi quote: 33
- Candle-replay check (candle state at fetch time == live book, live rows): 95.1% of 2,158 rows agree
- Snapshots: 47; events: 28; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-11T16:14:35.881225+00:00
- Settled events with outcomes: 28
- Smile model chosen: {'spline': 46, 'svi': 1}

## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |       724 |                  322 |           28 |               724 |             28 |        nan |        nan |          nan |      nan |
| spread    |       261 |                   90 |           26 |               261 |             26 |        nan |        nan |          nan |      nan |
| fees      |       227 |                   76 |           22 |               227 |             22 |        nan |        nan |          nan |      nan |
| quote_unc |       146 |                   65 |           22 |               146 |             22 |        nan |        nan |          nan |      nan |
| model_unc |        65 |                   43 |           19 |                65 |             19 |        nan |        nan |          nan |      nan |
| size      |        57 |                   35 |           17 |                57 |             17 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 15,
  "note": "insufficient data (n=15, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 15
- theta_kalshi: insufficient data (n=15, need >= 40)
- theta_realized: {"n": 15, "note": "insufficient data (n=15, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

