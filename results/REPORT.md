# Kalshi vs options: research report
_Generated 2026-12-21 21:46 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 5,400 (5,400 live, 0 backfill); rows without a synchronised Kalshi quote: 51
- Candle-replay check (candle state at fetch time == live book, live rows): 94.7% of 5,355 rows agree
- Snapshots: 125; events: 33; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-21T20:18:01.839380+00:00
- Settled events with outcomes: 32
- Smile model chosen: {'spline': 124, 'svi': 1}

- ⚠️ Candle replay matches the live book for only 94.7% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1483 |                  406 |           33 |              1406 |             32 |        nan |        nan |          nan |      nan |
| spread    |       761 |                  160 |           31 |               712 |             30 |        nan |        nan |          nan |      nan |
| fees      |       635 |                  145 |           27 |               604 |             26 |        nan |        nan |          nan |      nan |
| quote_unc |       374 |                  124 |           27 |               366 |             26 |        nan |        nan |          nan |      nan |
| model_unc |       142 |                   74 |           24 |               135 |             23 |        nan |        nan |          nan |      nan |
| size      |       130 |                   66 |           22 |               123 |             21 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 18,
  "note": "insufficient data (n=18, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 19
- theta_kalshi: insufficient data (n=19, need >= 40)
- theta_realized: {"n": 18, "note": "insufficient data (n=18, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

