# Kalshi vs options: research report
_Generated 2026-12-15 10:55 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 2,730 (2,730 live, 0 backfill); rows without a synchronised Kalshi quote: 33
- Candle-replay check (candle state at fetch time == live book, live rows): 94.3% of 2,698 rows agree
- Snapshots: 65; events: 29; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-14T19:23:23.398048+00:00
- Settled events with outcomes: 29
- Smile model chosen: {'spline': 64, 'svi': 1}

- ⚠️ Candle replay matches the live book for only 94.3% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |       807 |                  337 |           29 |               807 |             29 |        nan |        nan |          nan |      nan |
| spread    |       325 |                  104 |           27 |               325 |             27 |        nan |        nan |          nan |      nan |
| fees      |       278 |                   90 |           23 |               278 |             23 |        nan |        nan |          nan |      nan |
| quote_unc |       167 |                   75 |           23 |               167 |             23 |        nan |        nan |          nan |      nan |
| model_unc |        81 |                   52 |           20 |                81 |             20 |        nan |        nan |          nan |      nan |
| size      |        72 |                   44 |           18 |                72 |             18 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 16,
  "note": "insufficient data (n=16, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 16
- theta_kalshi: insufficient data (n=16, need >= 40)
- theta_realized: {"n": 16, "note": "insufficient data (n=16, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

