# Kalshi vs options: research report
_Generated 2026-12-10 04:21 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 1,590 (1,590 live, 0 backfill); rows without a synchronised Kalshi quote: 32
- Candle-replay check (candle state at fetch time == live book, live rows): 95.1% of 1,558 rows agree
- Snapshots: 34; events: 27; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-09T18:58:14.818462+00:00
- Settled events with outcomes: 25
- Smile model chosen: {'spline': 33, 'svi': 1}

## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |       541 |                  303 |           27 |               486 |             25 |        nan |        nan |          nan |      nan |
| spread    |        96 |                   72 |           25 |                49 |             23 |        nan |        nan |          nan |      nan |
| fees      |        71 |                   58 |           21 |                35 |             19 |        nan |        nan |          nan |      nan |
| quote_unc |        46 |                   46 |           21 |                32 |             19 |        nan |        nan |          nan |      nan |
| model_unc |        28 |                   28 |           17 |                24 |             16 |        nan |        nan |          nan |      nan |
| size      |        21 |                   21 |           15 |                17 |             14 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 14,
  "note": "insufficient data (n=14, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 15
- theta_kalshi: insufficient data (n=15, need >= 40)
- theta_realized: {"n": 14, "note": "insufficient data (n=14, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

