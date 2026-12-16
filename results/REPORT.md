# Kalshi vs options: research report
_Generated 2026-12-16 21:51 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 3,690 (3,690 live, 0 backfill); rows without a synchronised Kalshi quote: 35
- Candle-replay check (candle state at fetch time == live book, live rows): 94.7% of 3,658 rows agree
- Snapshots: 82; events: 31; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-16T21:18:30.712788+00:00
- Settled events with outcomes: 29
- Smile model chosen: {'spline': 81, 'svi': 1}

- ⚠️ Candle replay matches the live book for only 94.7% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1160 |                  379 |           31 |               807 |             29 |        nan |        nan |          nan |      nan |
| spread    |       537 |                  135 |           29 |               325 |             27 |        nan |        nan |          nan |      nan |
| fees      |       454 |                  121 |           25 |               278 |             23 |        nan |        nan |          nan |      nan |
| quote_unc |       273 |                  105 |           25 |               167 |             23 |        nan |        nan |          nan |      nan |
| model_unc |        97 |                   59 |           21 |                81 |             20 |        nan |        nan |          nan |      nan |
| size      |        88 |                   51 |           19 |                72 |             18 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 16,
  "note": "insufficient data (n=16, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 17
- theta_kalshi: insufficient data (n=17, need >= 40)
- theta_realized: {"n": 16, "note": "insufficient data (n=16, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

