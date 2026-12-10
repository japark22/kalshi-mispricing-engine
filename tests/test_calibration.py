"""Offline tests for the long-history calibration study (synthetic, API-shaped inputs)."""
import numpy as np
import pandas as pd
import pytest

from kme import calibration as C
from kme import config
from kme.kalshi import _close
from kme.storage import read_run_log
from sim import kalshi_markets, world


@pytest.fixture
def tmp_project(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA", tmp_path / "data")
    monkeypatch.setattr(config, "RESULTS", tmp_path / "results")
    return tmp_path


def test_candle_close_handles_all_three_layouts():
    assert _close({"close_dollars": "0.3900"}) == pytest.approx(0.39)     # live path
    assert _close({"close": "0.6200"}) == pytest.approx(0.62)             # historical archive
    assert _close({"close": 62}) == pytest.approx(0.62)                   # legacy integer cents
    assert np.isnan(_close({"close": None})) and np.isnan(_close(None))


def _settled_event(day="2026-03-10", level=6712.0, seed=0):
    model, _ = world(seed=seed)
    mk = kalshi_markets(model, day, result_level=level)
    for m in mk:
        m["close_time"] = f"{day}T20:00:00Z"
    return mk


def _candles(markets, future_price="0.9900"):
    book = {m["ticker"]: m for m in markets}
    close = int(pd.Timestamp(markets[0]["close_time"]).timestamp())

    def fetch(series, ticker, start_ts, end_ts, period=1):
        m = book[ticker]
        assert end_ts == close - C.HORIZON_S
        return [{"end_period_ts": end_ts - 300, "yes_bid": {"close": m["yes_bid_dollars"]},
                 "yes_ask": {"close": m["yes_ask_dollars"]}},
                {"end_period_ts": end_ts + 60, "yes_bid": {"close": future_price},     # after the decision
                 "yes_ask": {"close": future_price}}]
    return fetch


def test_event_quotes_are_point_in_time_and_carry_the_outcome():
    mk = _settled_event()
    q = C.event_quotes(mk[0]["event_ticker"], "KXINX", lambda ev: mk, _candles(mk),
                       today=pd.Timestamp("2026-03-11").date())
    assert len(q) == len(mk) and q["yes"].sum() == 1 and (q["settlement_level"] == 6712.0).all()
    assert q["yes_ask"].max() < 0.99                                  # the later candle was ignored
    assert (q["kalshi_quote_ts"] <= q["decision_ts"]).all()
    # not settled before "today", or results contradicting the level: no rows
    assert C.event_quotes(mk[0]["event_ticker"], "KXINX", lambda ev: mk, _candles(mk),
                          today=pd.Timestamp("2026-03-10").date()) is None
    bad = [dict(m) for m in mk]
    bad[3]["result"] = "yes" if bad[3]["result"] == "no" else "no"
    assert C.event_quotes(mk[0]["event_ticker"], "KXINX", lambda ev: bad, _candles(mk),
                          today=pd.Timestamp("2026-03-11").date()) is None


def test_collect_is_resumable_and_logs(tmp_project):
    events = {}
    for i, d in enumerate(pd.bdate_range("2026-03-02", periods=5)):
        mk = _settled_event(str(d.date()), 6700.0 + 10 * i, seed=i)
        events[mk[0]["event_ticker"]] = mk
    allc = {}
    for mk in events.values():
        allc.update({m["ticker"]: mk for m in mk})

    def candles(series, ticker, s, e, period=1):
        return _candles(allc[ticker])(series, ticker, s, e, period)
    kw = dict(list_events=lambda s: list(events), fetch_event=lambda ev: events[ev], fetch_candles=candles,
              now=pd.Timestamp("2026-04-01", tz="UTC"))
    a = C.collect(max_events=3, **kw)
    assert a["events_written"] == 3 and a["remaining"] == 2
    b = C.collect(max_events=10, **kw)
    assert b["events_written"] == 2 and b["remaining"] == 0
    assert C.collect(max_events=10, **kw)["events_written"] == 0
    assert C.read_quotes()["event_ticker"].nunique() == 5
    assert read_run_log().iloc[-1]["stage"] == "calibration_collect"


def _panel(n_events, bias=0.0, seed=0):
    """Quotes for ``n_events`` events of 20 ranges. ``bias`` > 0 overprices cheap contracts."""
    rng = np.random.default_rng(seed)
    rows = []
    for e in range(n_events):
        centre = rng.normal(10, 1.5)
        w = np.exp(-0.5 * ((np.arange(20) - centre) / 1.8) ** 2)
        p = w / w.sum()
        win = rng.choice(20, p=p)
        quoted = (1 - bias) * p + bias / 20                      # shrink towards equal odds
        for i in range(20):
            mid = float(np.clip(quoted[i], 0.006, 0.994))
            rows.append(dict(event_ticker=f"E{e}", event_date=f"2026-01-{1 + e % 28:02d}", ticker=f"E{e}-{i}",
                             yes_bid=round(mid - 0.005, 4), yes_ask=round(mid + 0.005, 4), yes=float(i == win)))
    return C.usable(pd.DataFrame(rows))


def test_a_calibrated_market_is_not_rejected_and_a_biased_one_is():
    fair = C.two_sided(_panel(600, bias=0.0, seed=1))
    s = C.slope_test(fair)
    assert abs(s["b"] - 1) < 0.08 and s["p_b_vs_1"] > 0.01 and s["events"] == 600
    assert (C.bins_table(fair)["t"].abs() < 3.5).all()
    biased = _panel(600, bias=0.35, seed=1)                     # longshots overpriced
    s = C.slope_test(C.two_sided(biased))
    assert s["b"] > 1.2 and s["p_b_vs_1"] < 1e-4
    r = C.rule_pnl(biased).set_index("rule")
    sell = r.loc[[i for i in r.index if i.startswith("sell longshots")][0]]
    buy = r.loc[[i for i in r.index if i.startswith("buy longshots")][0]]
    assert sell["mean_pnl"] > 0 and sell["t"] > 2 and buy["mean_pnl"] < 0


def test_report_withholds_tests_below_the_minimum_sample(tmp_project, monkeypatch):
    monkeypatch.setattr(config, "MIN_DAYS_FOR_INFERENCE", 40)
    d = _panel(12)
    C.quotes_path().parent.mkdir(parents=True)
    d.drop(columns="mid").to_csv(C.quotes_path(), index=False)
    text = C.build_report()
    assert "Insufficient data for a test (events = 12, need 40)" in text and "## H2" not in text
    _panel(60).drop(columns="mid").to_csv(C.quotes_path(), index=False)
    text = C.build_report()
    assert "## H2 Favourite-longshot bias" in text and "## H3 Does it pay after costs?" in text
    assert (tmp_project / "results" / "calibration_bins.csv").exists()
    assert "![Reliability diagram](figures/calibration.png)" in text
    assert (tmp_project / "results" / "figures" / "calibration.png").stat().st_size > 10_000


def test_archived_events_query_the_archive_first(monkeypatch):
    import kme.kalshi as K
    seen = []

    def fake_get(url, params=None, timeout=30.0, allow_404=False):
        seen.append("historical" if "/historical/" in url else "live")
        return {"candlesticks": [{"end_period_ts": 1}]} if "/historical/" in url else None
    monkeypatch.setattr(K, "get_json", fake_get)
    assert K.candlesticks("KXINX", "T", 0, 10, 1, historical_first=True) and seen == ["historical"]
    seen.clear()
    assert K.candlesticks("KXINX", "T", 0, 10, 1) and seen == ["live", "historical"]


def test_a_bin_with_no_variation_has_no_t_statistic(tmp_project):
    # every contract quoted 0.01/0.02 and none settled YES: the gap is exactly -0.015 everywhere
    d = pd.DataFrame({"event_ticker": [f"E{i}" for i in range(40)], "yes": 0.0,
                      "yes_bid": 0.01, "yes_ask": 0.02})
    d["mid"] = 0.015
    row = C.bins_table(d).iloc[0]
    assert row["gap"] == pytest.approx(-0.015) and np.isnan(row["t"])
    assert C._t(row["t"]) == "n/a" and C._t(-2.416) == "-2.42" and C._t(None) == "n/a"


def test_unusable_events_are_recorded_with_a_reason_and_not_asked_for_again(tmp_project):
    good = _settled_event("2026-03-02", 6700.0, seed=0)
    contradicted = [dict(m) for m in _settled_event("2026-03-03", 6710.0, seed=1)]
    contradicted[3]["result"] = "yes" if contradicted[3]["result"] == "no" else "no"
    unsettled = [dict(m, result="") for m in _settled_event("2026-03-04", 6720.0, seed=2)]
    events = {mk[0]["event_ticker"]: mk for mk in (good, contradicted, unsettled)}
    events["KXINX-EMPTY"] = []
    asked = []

    def fetch_event(ev):
        asked.append(ev)
        return events[ev]

    kw = dict(list_events=lambda s: list(events), fetch_event=fetch_event, fetch_candles=_candles(good),
              now=pd.Timestamp("2026-04-01", tz="UTC"))
    a = C.collect(max_events=10, **kw)
    assert a["events_written"] == 1 and a["skipped"] == 3
    assert a["reasons"] == {"settlement level contradicts the recorded results": 1,
                            "results not final": 1, "no markets listed": 1}
    sk = C.read_skipped().set_index("event_ticker")["reason"].to_dict()
    assert sk == {contradicted[0]["event_ticker"]: "settlement level contradicts the recorded results",
                  "KXINX-EMPTY": "no markets listed"}
    note = read_run_log().iloc[-1]["error_summary"]
    assert "3 events not usable" in note and "1 results not final" in note

    asked.clear()
    b = C.collect(max_events=10, **kw)
    assert asked == [unsettled[0]["event_ticker"]]              # only the one that may still settle
    assert b["events_written"] == 0 and b["remaining"] == 0
