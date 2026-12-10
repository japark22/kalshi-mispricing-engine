"""Is Kalshi itself calibrated? A long-history study that needs no option data.

The main comparison (Kalshi against same-day options) gains one settled event per
trading day. Kalshi's public archive, however, holds every settled daily S&P range
event with one-minute quote candles. That is enough to ask a prior question with real
statistical power: when a contract was quoted at p two hours before the close, did it
pay off a fraction p of the time?

Fixed before any outcome was read:

* Decision time: 120 minutes before each market's own ``close_time`` (the horizon the
  main scorer uses). The quote is the last one-minute candle that closed at or before
  that moment, looked up over the previous 12 hours; later candles are never used.
* Sample: every settled event of the series, every contract with a quote at the decision
  time. Outcomes come from the same settlement records as the main study.
* H1 (calibration): realised frequency minus quoted mid, by fixed price bin.
* H2 (favourite-longshot bias): the regression ``outcome = a + b * mid``; the null of a
  calibrated market is b = 1, and b > 1 means cheap contracts are overpriced. The
  contracts of an event are exhaustive, so outcomes and (nearly) mids sum to one per
  event: that ties the intercept to the slope, and the slope alone carries the test.
* H3 (does it pay after costs): two trades at executable prices, after the taker fee -
  "sell longshots" (buy NO at 1 - bid when mid <= 0.10 and bid >= 0.01) and "buy
  favourites" (buy YES at the ask when mid >= 0.50). "Buy longshots" (buy YES at the ask
  when mid <= 0.10) is reported as the mirror image.
* H1 and H2 use contracts with a posted bid (bid >= 0.01 and ask <= 0.99). A contract
  quoted 0.00 / 0.01 has a mid of half a cent only because of the one-cent tick, so
  including it would manufacture "overpriced longshots". Those contracts are counted
  and their realised frequency is shown separately.
* Contracts in one event are mutually exclusive, so every standard error is clustered
  by event, and nothing is tested below ``config.MIN_DAYS_FOR_INFERENCE`` events.

Candles carry no sizes, so P&L is per contract at the top of book with no claim that
size was available.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from scipy import stats

from . import config
from .edge import kalshi_fee
from .kalshi import candlesticks, event_markets_with_source, markets_frame, quote_at
from .http import get_json
from .model import SUPPORTED, realized_yes
from .storage import append_csv, log_stage, utcnow

HORIZON_S = 120 * 60
LOOKBACK_S = 12 * 3600
BINS = [0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.50, 0.65, 0.80, 0.95, 1.0000001]
LONGSHOT_MAX = 0.10
FAVOURITE_MIN = 0.50
QUOTE_COLS = ["event_ticker", "event_date", "ticker", "strike_type", "floor_strike", "cap_strike",
              "close_time", "decision_ts", "yes_bid", "yes_ask", "kalshi_quote_ts", "volume",
              "yes", "settlement_level"]


def quotes_path():
    return config.DATA / "calibration" / "quotes.csv"


def skipped_path():
    return config.DATA / "calibration" / "skipped.csv"


def read_skipped() -> pd.DataFrame:
    """Events examined once and found unusable for good, with the reason."""
    p = skipped_path()
    if not p.exists():
        return pd.DataFrame(columns=["event_ticker", "reason", "checked"])
    return pd.read_csv(p).drop_duplicates("event_ticker", keep="last")


# Reasons that will not change: such an event is recorded and never fetched again.
# An event that has not settled yet is not on this list; it is simply tried again.
PERMANENT = {"no markets listed", "no range or tail contracts", "no single settlement level",
             "settlement level contradicts the recorded results"}


def read_quotes() -> pd.DataFrame:
    p = quotes_path()
    if not p.exists():
        return pd.DataFrame(columns=QUOTE_COLS)
    return pd.read_csv(p).drop_duplicates(["event_ticker", "ticker"], keep="last")


# ----------------------------------------------------------------- collection
def list_settled_events(series: str, max_pages: int = 20) -> list[str]:
    """Event tickers of every settled event of ``series``, newest first."""
    out, cursor = [], None
    for _ in range(max_pages):
        params = {"series_ticker": series, "status": "settled", "limit": 200}
        if cursor:
            params["cursor"] = cursor
        js = get_json(f"{config.KALSHI_BASE}/events", params) or {}
        out += [e.get("event_ticker") for e in js.get("events", []) or [] if e.get("event_ticker")]
        cursor = js.get("cursor")
        if not cursor:
            break
    return out


def event_quotes(event_ticker: str, series: str, fetch_event=event_markets_with_source,
                 fetch_candles=candlesticks, today=None) -> pd.DataFrame | None:
    """Decision-time quotes and outcomes of one settled event; None if it is not usable."""
    return event_quotes_why(event_ticker, series, fetch_event, fetch_candles, today)[0]


def event_quotes_why(event_ticker: str, series: str, fetch_event=event_markets_with_source,
                     fetch_candles=candlesticks, today=None) -> tuple[pd.DataFrame | None, str]:
    """(quotes, "") for a usable event, (None, reason) otherwise.

    ``fetch_event`` may return the market list or (market list, came_from_archive).
    """
    got = fetch_event(event_ticker)
    markets, archived = got if isinstance(got, tuple) else (got, False)
    if archived and fetch_candles is candlesticks:
        def fetch_candles(s, t, a, b, period):          # noqa: E306 - archived event: archive first
            return candlesticks(s, t, a, b, period, historical_first=True)
    m = markets_frame(markets)
    if m.empty:
        return None, "no markets listed"
    m = m[m["strike_type"].isin(SUPPORTED)].copy()
    if m.empty:
        return None, "no range or tail contracts"
    if not m["result"].isin(["yes", "no"]).all():
        return None, "results not final"
    today = today or utcnow().tz_convert(config.ET).date()
    if m["event_date"].isna().any() or pd.Timestamp(m["event_date"].iloc[0]).date() >= today:
        return None, "event date missing or not yet past"
    levels = m["expiration_value"].dropna().unique()
    level = float(levels[0]) if len(levels) == 1 else np.nan
    if not np.isfinite(level):
        return None, "no single settlement level"
    y = (m["result"] == "yes").astype(float).to_numpy()
    check = realized_yes(m["strike_type"], m["floor_strike"], m["cap_strike"], level)
    known = ~np.isnan(check)
    if not np.all(check[known] == y[known]):         # same consistency rule as settle.py
        return None, "settlement level contradicts the recorded results"
    rows = []
    for r, yes in zip(m.itertuples(index=False), y):
        close_ts = int(pd.Timestamp(r.close_time).timestamp())
        t = close_ts - HORIZON_S
        q = quote_at(fetch_candles(series, r.ticker, t - LOOKBACK_S, t, 1), t)
        rows.append(dict(event_ticker=r.event_ticker, event_date=str(r.event_date), ticker=r.ticker,
                         strike_type=r.strike_type, floor_strike=r.floor_strike, cap_strike=r.cap_strike,
                         close_time=r.close_time, decision_ts=t, yes_bid=q["yes_bid"], yes_ask=q["yes_ask"],
                         kalshi_quote_ts=q["kalshi_quote_ts"], volume=r.volume, yes=yes,
                         settlement_level=level))
    return pd.DataFrame(rows, columns=QUOTE_COLS), ""


def collect(series: str | None = None, max_events: int = 60, list_events=list_settled_events,
            fetch_event=event_markets_with_source, fetch_candles=candlesticks, now=None,
            max_minutes: float | None = None) -> dict:
    """Add up to ``max_events`` settled events not yet in data/calibration/quotes.csv.

    Resumable: each event is appended as soon as it is read, finished events are skipped
    on the next run, and ``max_minutes`` stops cleanly before a job time limit.
    """
    deadline = None if max_minutes is None else time.time() + 60 * max_minutes
    series = series or config.SERIES[0]
    run_time = now or utcnow()
    done = set(read_quotes()["event_ticker"]) | set(read_skipped()["event_ticker"])
    pending = [e for e in list_events(series) if e not in done]
    todo = pending[:max_events]
    written, skipped, problems, why = 0, 0, [], {}
    attempted = 0
    for ev in todo:
        if deadline is not None and time.time() > deadline:
            break
        attempted += 1
        try:
            q, reason = event_quotes_why(ev, series, fetch_event, fetch_candles,
                                         today=run_time.tz_convert(config.ET).date())
            if q is None:
                skipped += 1
                why[reason] = why.get(reason, 0) + 1
                if reason in PERMANENT:          # never ask for this event again
                    append_csv(skipped_path(), pd.DataFrame(
                        [dict(event_ticker=ev, reason=reason, checked=run_time.isoformat())]))
                continue
            append_csv(quotes_path(), q)
            written += 1
        except Exception as e:  # noqa: BLE001 - one bad event must not stop the backfill
            problems.append(f"{ev}: {type(e).__name__}: {e}")
    status = "success" if not problems else ("partial" if written else "failed")
    reasons = ", ".join(f"{n} {r}" for r, n in sorted(why.items(), key=lambda kv: -kv[1]))
    note = "; ".join(problems[:5]) + (f"; {skipped} events not usable ({reasons})" if skipped else "")
    log_stage("calibration_collect", status, written, note.strip("; "), run_time)
    return dict(events_written=written, skipped=skipped, reasons=why,
                remaining=len(pending) - attempted, problems=problems[:5])


# ------------------------------------------------------------------- analysis
def usable(q: pd.DataFrame) -> pd.DataFrame:
    """Contracts with a two-sided quote at the decision time; adds the mid."""
    d = q.dropna(subset=["yes_bid", "yes_ask", "yes"]).copy()
    d = d[(d["yes_ask"] >= d["yes_bid"]) & (d["yes_ask"] > 0) & (d["yes_bid"] < 1)]
    d["mid"] = 0.5 * (d["yes_bid"] + d["yes_ask"])
    return d


def two_sided(d: pd.DataFrame) -> pd.DataFrame:
    """Contracts with a posted bid and offer away from the tick limits (the H1/H2 sample)."""
    return d[(d["yes_bid"] >= 0.01) & (d["yes_ask"] <= 0.99)]


def _cluster_mean(x: np.ndarray, cluster: np.ndarray) -> tuple[float, float, int]:
    """Mean of x with a standard error clustered on ``cluster``: (mean, se, clusters)."""
    n = len(x)
    if n == 0:
        return np.nan, np.nan, 0
    mean = x.mean()
    s = pd.Series(x - mean).groupby(cluster).sum().to_numpy()
    g = len(s)
    if g < 2:
        return float(mean), np.nan, g
    se = float(np.sqrt(g / (g - 1) * (s ** 2).sum()) / n)
    # Every contract in a bin can have the same outcome and the same mid (all quoted
    # 0.01/0.02, none settled YES). The deviations are then rounding noise, and a
    # standard error of 1e-19 is not a standard error.
    return float(mean), (se if se > 1e-9 else np.nan), g


def _t(v) -> str:
    """A t statistic for a table, or n/a when it cannot be computed."""
    return "n/a" if v is None or not np.isfinite(v) else f"{v:+.2f}"


def bins_table(d: pd.DataFrame) -> pd.DataFrame:
    rows = []
    b = pd.cut(d["mid"], BINS, right=False)
    for iv, g in d.groupby(b, observed=True):
        gap, se, n_ev = _cluster_mean((g["yes"] - g["mid"]).to_numpy(), g["event_ticker"].to_numpy())
        rows.append(dict(bin=f"{iv.left:.2f}-{min(iv.right, 1.0):.2f}", contracts=len(g), events=n_ev,
                         mean_mid=float(g["mid"].mean()), realised=float(g["yes"].mean()), gap=gap, se=se,
                         t=gap / se if se and se > 0 else np.nan))
    return pd.DataFrame(rows)


def slope_test(d: pd.DataFrame) -> dict:
    """outcome = a + b * mid with event-clustered errors; the test is b against 1."""
    y, p = d["yes"].to_numpy(float), d["mid"].to_numpy(float)
    X = np.column_stack([np.ones(len(p)), p])
    xtx_inv = np.linalg.inv(X.T @ X)
    beta = xtx_inv @ X.T @ y
    u = X * (y - X @ beta)[:, None]
    S = pd.DataFrame(u).groupby(d["event_ticker"].to_numpy()).sum().to_numpy()
    g = len(S)
    V = xtx_inv @ (S.T @ S) @ xtx_inv * g / (g - 1)
    se_b = float(np.sqrt(V[1, 1]))
    t = float((beta[1] - 1) / se_b)
    return dict(a=float(beta[0]), b=float(beta[1]), se_b=se_b, t_b_vs_1=t,
                p_b_vs_1=float(2 * stats.norm.sf(abs(t))), contracts=len(y), events=g)


def rule_pnl(d: pd.DataFrame) -> pd.DataFrame:
    """After-fee P&L per contract of the three fixed trades, with event-clustered t-statistics."""
    rules = {
        "sell longshots (buy NO at 1 - bid, mid <= 0.10)":
            (d[(d["mid"] <= LONGSHOT_MAX) & (d["yes_bid"] >= 0.01)], "no"),
        "buy favourites (buy YES at ask, mid >= 0.50)": (d[d["mid"] >= FAVOURITE_MIN], "yes"),
        "buy longshots (buy YES at ask, mid <= 0.10)": (d[d["mid"] <= LONGSHOT_MAX], "yes"),
    }
    rows = []
    for name, (g, side) in rules.items():
        if g.empty:
            rows.append(dict(rule=name, trades=0, events=0))
            continue
        price = (g["yes_ask"] if side == "yes" else 1.0 - g["yes_bid"]).to_numpy(float)
        payoff = (g["yes"] if side == "yes" else 1.0 - g["yes"]).to_numpy(float)
        ok = (price > 0) & (price < 1)
        pnl = payoff[ok] - price[ok] - kalshi_fee(price[ok])
        mean, se, n_ev = _cluster_mean(pnl, g["event_ticker"].to_numpy()[ok])
        rows.append(dict(rule=name, trades=int(ok.sum()), events=n_ev, mean_price=float(price[ok].mean()),
                         win_rate=float(payoff[ok].mean()), mean_pnl=mean, se=se,
                         t=mean / se if se and se > 0 else np.nan,
                         return_on_cost=float(pnl.sum() / price[ok].sum())))
    return pd.DataFrame(rows)


def calibration_figure(bt: pd.DataFrame, s: dict, first: str, last: str, path) -> None:
    """Reliability diagram: realised frequency against the quoted mid, with clustered 95% intervals.

    A bin whose standard error cannot be computed (every outcome the same) is drawn
    without an interval rather than with a misleading zero-width one.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from rnd.plotting import INK_2, S1, S2, style

    style()
    fig, ax = plt.subplots(figsize=(6.4, 6.0))
    ax.plot([0, 1], [0, 1], color=INK_2, lw=1, ls=":", label="Perfectly calibrated")
    se = bt["se"].to_numpy(float)
    has_ci = np.isfinite(se)
    x, y = bt["mean_mid"].to_numpy(float), bt["realised"].to_numpy(float)
    size = 18 + 180 * np.sqrt(bt["contracts"].to_numpy(float) / bt["contracts"].max())
    ax.errorbar(x[has_ci], y[has_ci], yerr=1.96 * se[has_ci], fmt="none", ecolor=S1, elinewidth=1.4,
                capsize=3, alpha=0.8)
    ax.scatter(x, y, s=size, color=S1, zorder=3, label="Kalshi quotes, by price bin (area: contracts)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("Quoted probability (mid), two hours before the close")
    ax.set_ylabel("How often it happened")
    ax.set_title("Is Kalshi calibrated? Daily S&P 500 range contracts", loc="left")
    ax.text(0.98, 0.04,
            f"{s['contracts']:,} contracts with a bid and an offer,\nin {s['events']:,} daily events, {first} to {last}\n"
            f"slope b = {s['b']:.3f} (s.e. {s['se_b']:.3f}; 1 = calibrated)\n"
            "95% intervals clustered by event",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5, color=INK_2)
    ax.legend(loc="upper left", fontsize=8.5)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def build_report() -> str:
    q = read_quotes()
    d = usable(q)
    config.RESULTS.mkdir(parents=True, exist_ok=True)
    n_ev = d["event_ticker"].nunique() if len(d) else 0
    need = config.MIN_DAYS_FOR_INFERENCE
    L = ["# Is Kalshi calibrated? Daily S&P 500 range contracts, two hours before the close", "",
         f"_Generated {utcnow():%Y-%m-%d %H:%M} UTC by `python -m kme calibrate`. Quotes are the last one-minute "
         "candle closed at or before 120 minutes before each market's close; outcomes are Kalshi's settlement "
         "records. Hypotheses, bins and trades were fixed before any outcome was read "
         "(`src/kme/calibration.py`). Standard errors are clustered by event._", ""]
    if n_ev == 0:
        L.append("No data yet - insufficient data. Run `python -m kme calibrate`.")
    else:
        L += [f"- Events: {n_ev:,} ({d['event_date'].min()} to {d['event_date'].max()}); contracts with a quote "
              f"at the decision time: {len(d):,} of {len(q):,}.",
              f"- Mean sum of mids per event: {d.groupby('event_ticker')['mid'].sum().mean():.3f} "
              "(1.000 would be a market with no overround).", ""]
        nb = d[d["yes_bid"] < 0.01]
        d2 = two_sided(d)
        L += [f"- Contracts with no posted bid (quoted 0.00 / ask): {len(nb):,}; {int(nb['yes'].sum())} of them "
              f"settled YES ({nb['yes'].mean():.2%}). They are excluded from H1 and H2 because their mid is set "
              "by the one-cent tick, not by a view.",
              f"- H1/H2 sample: {len(d2):,} contracts with a posted bid and offer.", ""] if len(nb) else []
        bt = bins_table(d2)
        bt.to_csv(config.RESULTS / "calibration_bins.csv", index=False, float_format="%.6g")
        L += ["## H1 Calibration by price", "",
              "| Quoted mid | Contracts | Events | Mean mid | Realised frequency | Gap (realised − mid) | t |",
              "|---|---:|---:|---:|---:|---:|---:|"]
        for r in bt.itertuples(index=False):
            L.append(f"| {r.bin} | {r.contracts:,} | {r.events:,} | {r.mean_mid:.3f} | {r.realised:.3f} | "
                     f"{r.gap:+.3f} | {_t(r.t)} |")
        L.append("")
        if n_ev < need:
            L.append(f"Insufficient data for a test (events = {n_ev}, need {need}). The table is descriptive.")
        else:
            s = slope_test(d2)
            try:
                calibration_figure(bt, s, str(d["event_date"].min()), str(d["event_date"].max()),
                                   config.RESULTS / "figures" / "calibration.png")
                L += ["![Reliability diagram](figures/calibration.png)", ""]
            except Exception as e:  # noqa: BLE001 - a figure must never block the report
                L += [f"_Figure not drawn: {type(e).__name__}: {e}_", ""]
            L += ["## H2 Favourite-longshot bias", "",
                  f"`outcome = a + b × mid` over {s['contracts']:,} contracts in {s['events']:,} events: "
                  f"b = {s['b']:.3f} (clustered s.e. {s['se_b']:.3f}; t against 1: {s['t_b_vs_1']:+.2f}, "
                  f"p {'< 0.0001' if s['p_b_vs_1'] < 1e-4 else '= %.4f' % s['p_b_vs_1']}), a = {s['a']:+.4f}.", "",
                  ("**The calibrated-market null is rejected.** " +
                   ("Cheap contracts pay off less often than their price implies and expensive ones more "
                    "often (b > 1): a favourite-longshot bias." if s["b"] > 1 else
                    "Cheap contracts pay off more often than their price implies (b < 1): the reverse of a "
                    "favourite-longshot bias."))
                  if s["p_b_vs_1"] < 0.05 else
                  "**The calibrated-market null is not rejected**: at this sample size the quotes are "
                  "consistent with being unbiased probabilities.", ""]
            rp = rule_pnl(d)
            rp.to_csv(config.RESULTS / "calibration_rules.csv", index=False, float_format="%.6g")
            L += ["## H3 Does it pay after costs?", "",
                  "| Trade | Trades | Events | Mean price | Win rate | Mean P&L per contract | t | Return on cost |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"]
            for r in rp.itertuples(index=False):
                if r.trades == 0:
                    L.append(f"| {r.rule} | 0 | 0 | | | | | |")
                    continue
                L.append(f"| {r.rule} | {r.trades:,} | {r.events:,} | {r.mean_price:.3f} | {r.win_rate:.1%} | "
                         f"{r.mean_pnl * 100:+.2f}¢ | {_t(r.t)} | {r.return_on_cost:+.1%} |")
            L += ["", "P&L is per contract at the quoted top of book after the taker fee "
                  f"({config.TAKER_FEE_COEF} × P × (1 − P), rounded up; today's schedule applied to every "
                  "date). Candles carry no sizes, so this "
                  "measures the bias in prices, not the capacity of a strategy. Three trades and one "
                  "regression were specified; a t-statistic near 2 on one of them is weak evidence.", ""]
    text = "\n".join(L) + "\n"
    (config.RESULTS / "CALIBRATION.md").write_text(text)
    log_stage("calibration_report", "success", int(n_ev), "")
    return text
