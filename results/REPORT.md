# Kalshi vs options: research report
_Generated 2026-12-30 20:20 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 7,500 (7,500 live, 0 backfill); rows without a synchronised Kalshi quote: 51
- Candle-replay check (candle state at fetch time == live book, live rows): 94.8% of 7,455 rows agree
- Snapshots: 195; events: 39; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-30T19:39:16.243626+00:00
- Settled events with outcomes: 38
- Smile model chosen: {'spline': 193, 'svi': 2}

- ⚠️ Candle replay matches the live book for only 94.8% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1644 |                  442 |           39 |              1594 |             38 |        nan |        nan |          nan |      nan |
| spread    |       877 |                  187 |           37 |               834 |             36 |        nan |        nan |          nan |      nan |
| fees      |       705 |                  171 |           33 |               679 |             32 |        nan |        nan |          nan |      nan |
| quote_unc |       402 |                  140 |           33 |               391 |             32 |        nan |        nan |          nan |      nan |
| model_unc |       163 |                   87 |           30 |               155 |             29 |        nan |        nan |          nan |      nan |
| size      |       151 |                   79 |           28 |               143 |             27 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 23,
  "note": "insufficient data (n=23, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 24
- theta_kalshi: insufficient data (n=24, need >= 40)
- theta_realized: {"n": 23, "note": "insufficient data (n=23, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

