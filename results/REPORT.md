## ⚠️ ATTENTION
- Stage `snapshot_kalshi` failed 3 of its last 6 attempts: ValueError: no open markets returned

# Kalshi vs options: research report
_Generated 2026-12-25 19:23 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 6,030 (6,030 live, 0 backfill); rows without a synchronised Kalshi quote: 51
- Candle-replay check (candle state at fetch time == live book, live rows): 94.7% of 5,985 rows agree
- Snapshots: 146; events: 36; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-24T17:57:19.540785+00:00
- Settled events with outcomes: 36
- Smile model chosen: {'spline': 145, 'svi': 1}

- ⚠️ Candle replay matches the live book for only 94.7% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1549 |                  426 |           36 |              1549 |             36 |        nan |        nan |          nan |      nan |
| spread    |       799 |                  172 |           34 |               799 |             34 |        nan |        nan |          nan |      nan |
| fees      |       661 |                  156 |           30 |               661 |             30 |        nan |        nan |          nan |      nan |
| quote_unc |       380 |                  129 |           30 |               380 |             30 |        nan |        nan |          nan |      nan |
| model_unc |       146 |                   77 |           27 |               146 |             27 |        nan |        nan |          nan |      nan |
| size      |       134 |                   69 |           25 |               134 |             25 |        nan |        nan |          nan |      nan |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 21,
  "note": "insufficient data (n=21, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 21
- theta_kalshi: insufficient data (n=21, need >= 40)
- theta_realized: {"n": 21, "note": "insufficient data (n=21, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

