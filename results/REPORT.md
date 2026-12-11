# Kalshi vs options: research report
_Generated 2026-12-11 06:42 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 2,010 (2,010 live, 0 backfill); rows without a synchronised Kalshi quote: 32
- Candle-replay check (candle state at fetch time == live book, live rows): 94.9% of 1,978 rows agree
- Snapshots: 41; events: 28; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-10T16:44:06.587382+00:00
- Settled events with outcomes: 27
- Smile model chosen: {'spline': 40, 'svi': 1}

- ⚠️ Candle replay matches the live book for only 94.9% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |       691 |                  322 |           28 |               569 |             27 |        nan |        nan |          nan |      nan |
| spread    |       231 |                   90 |           26 |               121 |             25 |        nan |        nan |          nan |      nan |
| fees      |       201 |                   76 |           22 |               101 |             21 |        nan |        nan |          nan |      nan |
| quote_unc |       129 |                   65 |           22 |                61 |             21 |        nan |        nan |          nan |      nan |
| model_unc |        51 |                   38 |           18 |                51 |             18 |        nan |        nan |          nan |      nan |
| size      |        43 |                   30 |           16 |                43 |             16 |        nan |        nan |          nan |      nan |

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

