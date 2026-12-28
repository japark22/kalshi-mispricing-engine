# Kalshi vs options: research report
_Generated 2026-12-28 23:27 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 6,540 (6,540 live, 0 backfill); rows without a synchronised Kalshi quote: 51
- Candle-replay check (candle state at fetch time == live book, live rows): 94.7% of 6,495 rows agree
- Snapshots: 163; events: 37; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-28T20:45:23.338083+00:00
- Settled events with outcomes: 36
- Smile model chosen: {'spline': 161, 'svi': 2}

- ⚠️ Candle replay matches the live book for only 94.7% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1573 |                  430 |           37 |              1549 |             36 |        nan |        nan |          nan |      nan |
| spread    |       815 |                  176 |           35 |               799 |             34 |        nan |        nan |          nan |      nan |
| fees      |       670 |                  160 |           31 |               661 |             30 |        nan |        nan |          nan |      nan |
| quote_unc |       387 |                  132 |           31 |               380 |             30 |        nan |        nan |          nan |      nan |
| model_unc |       152 |                   80 |           28 |               146 |             27 |        nan |        nan |          nan |      nan |
| size      |       140 |                   72 |           26 |               134 |             25 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 21,
  "note": "insufficient data (n=21, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 22
- theta_kalshi: insufficient data (n=22, need >= 40)
- theta_realized: {"n": 21, "note": "insufficient data (n=21, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

