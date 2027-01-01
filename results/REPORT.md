# Kalshi vs options: research report
_Generated 2027-01-01 20:57 UTC by `python -m kme report`. Every figure below is computed from files in `data/`; sections without enough data say so._

## Data coverage
- Panel rows: 7,740 (7,740 live, 0 backfill); rows without a synchronised Kalshi quote: 51
- Candle-replay check (candle state at fetch time == live book, live rows): 94.7% of 7,695 rows agree
- Snapshots: 203; events: 40; first decision 2026-10-09T19:44:21.670578+00:00, last 2026-12-31T20:28:16.688602+00:00
- Settled events with outcomes: 40
- Smile model chosen: {'spline': 201, 'svi': 2}

- ⚠️ Candle replay matches the live book for only 94.7% of rows - the carry-forward assumption behind synchronised quotes is weak.
## Edge funnel
Stages are cumulative (see `src/kme/edge.py`). Kalshi prices are synchronised to the option chain's as-of time, so this measures mispricing; it is a tradeable backtest only with a real-time option feed. Model-error tolerance = 0.0021 (range contracts, same-day only). P&L is per contract after fees, t-stat clusters by event day, shown only with >= 40 settled event days.

| stage     |   signals |   contracts_distinct |   event_days |   settled_signals |   settled_days |   mean_pnl |   hit_rate |   daily_mean |   t_stat |
|:----------|----------:|---------------------:|-------------:|------------------:|---------------:|-----------:|-----------:|-------------:|---------:|
| naive     |      1669 |                  449 |           40 |              1669 |             40 |    -0.0230 |     0.4350 |      -0.0182 |  -1.3014 |
| spread    |       893 |                  192 |           38 |               893 |             38 |   nan      |   nan      |     nan      | nan      |
| fees      |       713 |                  176 |           34 |               713 |             34 |   nan      |   nan      |     nan      | nan      |
| quote_unc |       404 |                  142 |           34 |               404 |             34 |   nan      |   nan      |     nan      | nan      |
| model_unc |       163 |                   87 |           30 |               163 |             30 |   nan      |   nan      |     nan      | nan      |
| size      |       151 |                   79 |           28 |               151 |             28 |   nan      |   nan      |     nan      | nan      |

## Which forecast was better? (log score on the realised range)
```
{
  "n_events": 25,
  "note": "insufficient data (n=25, need >= 40 settled events)"
}
```

## Risk premium or mispricing? (pricing-kernel tilt)
- Snapshots with a full partition + density grid: 25
- theta_kalshi: insufficient data (n=25, need >= 40)
- theta_realized: {"n": 25, "note": "insufficient data (n=25, need >= 40)"}

## Figures
![latest](figures/latest_snapshot.png)

![funnel](figures/edge_funnel.png)

