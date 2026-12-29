# Kalshi vs options: research report
_Generated 2026-12-29 20:54 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 6,930 (6,930 live, 0 backfill); rows without a synchronised Kalshi quote: 51
- Candle-replay check (candle state at fetch time == live book, live rows): 94.8% of 6,885 rows agree
- Snapshots: 176; events: 38; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-29T20:34:17.167458+00:00
- Settled events with outcomes: 37
- Smile model chosen: {'spline': 174, 'svi': 2}

- ⚠️ Candle replay matches the live book for only 94.8% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1594 |                  433 |           38 |              1573 |             37 |        nan |        nan |          nan |      nan |
| spread    |       834 |                  179 |           36 |               815 |             35 |        nan |        nan |          nan |      nan |
| fees      |       679 |                  163 |           32 |               670 |             31 |        nan |        nan |          nan |      nan |
| quote_unc |       391 |                  134 |           32 |               387 |             31 |        nan |        nan |          nan |      nan |
| model_unc |       155 |                   82 |           29 |               152 |             28 |        nan |        nan |          nan |      nan |
| size      |       143 |                   74 |           27 |               140 |             26 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 22,
  "note": "insufficient data (n=22, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 23
- theta_kalshi: insufficient data (n=23, need >= 40)
- theta_realized: {"n": 22, "note": "insufficient data (n=22, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

