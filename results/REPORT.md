# Kalshi vs options: research report
_Generated 2026-12-22 19:58 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 5,490 (5,490 live, 0 backfill); rows without a synchronised Kalshi quote: 51
- Candle-replay check (candle state at fetch time == live book, live rows): 94.7% of 5,445 rows agree
- Snapshots: 128; events: 34; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-22T19:46:40.000932+00:00
- Settled events with outcomes: 33
- Smile model chosen: {'spline': 127, 'svi': 1}

- ⚠️ Candle replay matches the live book for only 94.7% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1489 |                  409 |           34 |              1483 |             33 |        nan |        nan |          nan |      nan |
| spread    |       766 |                  163 |           32 |               761 |             31 |        nan |        nan |          nan |      nan |
| fees      |       639 |                  148 |           28 |               635 |             27 |        nan |        nan |          nan |      nan |
| quote_unc |       377 |                  126 |           28 |               374 |             27 |        nan |        nan |          nan |      nan |
| model_unc |       144 |                   75 |           25 |               142 |             24 |        nan |        nan |          nan |      nan |
| size      |       132 |                   67 |           23 |               130 |             22 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 19,
  "note": "insufficient data (n=19, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 20
- theta_kalshi: insufficient data (n=20, need >= 40)
- theta_realized: {"n": 19, "note": "insufficient data (n=19, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

