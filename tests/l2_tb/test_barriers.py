"""WI-084 — L2-TB engine tests (BUILD-ONLY; no EVAL scoring).

Smoke reads only pre-2022 raw bars: the 2026-08-21+ virgin window is never touched.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.l2_tb.barriers import (
    LABEL_COLUMNS,
    load_benchmark,
    read_bars,
    run_barriers,
)

D0 = pd.Timestamp("2021-01-04")


def _bars(rows: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["date", "open", "high", "low", "close"])


def _flat(n: int, price: float = 100.0, band: float = 0.5) -> pd.DataFrame:
    return _bars([(D0 + pd.Timedelta(days=k), price, price + band, price - band, price)
                  for k in range(n)])


def _events(symbol: str, date, sigma: float = 0.02) -> pd.DataFrame:
    return pd.DataFrame({"symbol": [symbol], "date": [date], "sigma_pre": [sigma]})


def test_gap_stop_fills_at_open():
    """Open beyond the stop → GAP_SL filled at the open, not the stop level."""
    bars = _flat(3)
    bars.loc[1, ["open", "high", "low", "close"]] = [94.0, 96.0, 93.0, 95.0]
    out = run_barriers(_events("AAA", D0), {"AAA": bars}, {"benchmark_frame": None})
    row = out.iloc[0]
    assert list(out.columns) == LABEL_COLUMNS
    assert row.l2_exit_type == "GAP_SL"
    assert row.l2_meta_hit == 0
    assert row.l2_bars_held == 1
    assert row.l2_r_mult == pytest.approx(-2.0, abs=1e-6)  # -6% / 3% stop


def test_timeout_is_forced_non_hit():
    """No barrier touched → TIMEOUT at max_bars, forced meta_hit=0."""
    bars = _flat(60)
    out = run_barriers(_events("AAA", D0), {"AAA": bars}, {"benchmark_frame": None})
    row = out.iloc[0]
    assert row.l2_exit_type == "TIMEOUT"
    assert row.l2_meta_hit == 0
    assert row.l2_bars_held == 55
    assert row.l2_r_mult == pytest.approx(0.0, abs=1e-6)


def test_tp_wins_intrabar_tie():
    """Bar breaching both barriers credits TP; profiles split; T1 and excess fire."""
    bars = _flat(3)
    bars.loc[1, ["open", "high", "low", "close"]] = [100.0, 115.0, 90.0, 95.0]
    bench = _bars([(D0, 100.0, 100.0, 100.0, 100.0),
                   (D0 + pd.Timedelta(days=1), 90.0, 90.0, 90.0, 90.0),
                   (D0 + pd.Timedelta(days=2), 90.0, 90.0, 90.0, 90.0)])
    out = run_barriers(_events("AAA", D0, sigma=0.06), {"AAA": bars},
                       {"benchmark_frame": bench})
    row = out.iloc[0]
    assert row.l2_hit_s10 == 1  # +12% TP credited even though low breached its stop
    assert row.l2_hit_s15 == 0
    assert row.l2_hit_s20 == 0
    assert row.l2_exit_type == "SL"  # primary 1.5σ: high 115 < 118, low 90 <= 91
    assert row.l2_r_mult == pytest.approx(-1.0, abs=1e-6)
    assert row.l2_t1_hit == 1
    assert row.l2_excess_hit == 1  # arm -9% vs benchmark -10%


def test_disabled_reproduces_fixed_h55():
    """New features disabled → fixed_h55 first-touch behavior (time exit only)."""
    closes = np.linspace(100.0, 130.0, 60)
    bars = _bars([(D0 + pd.Timedelta(days=k), closes[k], closes[k] + 0.2,
                   closes[k] - 0.2, closes[k]) for k in range(60)])
    out = run_barriers(_events("AAA", D0), {"AAA": bars}, {"disable_new_features": True})
    row = out.iloc[0]
    assert row.l2_exit_type == "TIMEOUT"
    assert row.l2_bars_held == 55
    assert row.l2_r_mult == pytest.approx(closes[55] / closes[0] - 1.0, rel=1e-5)
    assert row.l2_meta_hit == 0
    assert row.l2_hit_s10 == row.l2_hit_s15 == row.l2_hit_s20 == 0
    assert row.l2_t1_hit == 0 and row.l2_excess_hit == 0


@pytest.mark.parametrize("symbol", ["AAPL", "MSFT", "KO"])
def test_fixed_h55_reproduction_smoke_usd(symbol: str):
    """Real pre-2022 USD smoke set: TIMEOUT at 55 bars equals close[55]/close[0]-1."""
    bars = read_bars("USD", symbol, as_of="2022-01-01")
    assert len(bars) > 1200
    assert pd.to_datetime(bars["date"]).max() < pd.Timestamp("2022-01-01")
    idx = [0, 500, 1000]
    events = pd.DataFrame({"symbol": [symbol] * 3,
                           "date": [bars["date"].iloc[k] for k in idx],
                           "sigma_pre": [0.02] * 3})
    out = run_barriers(events, {symbol: bars}, {"disable_new_features": True})
    assert len(out) == 3
    close = bars["close"].to_numpy("float64")
    for k, row in zip(idx, out.itertuples()):
        assert row.l2_exit_type == "TIMEOUT"
        assert row.l2_bars_held == 55
        assert row.l2_r_mult == pytest.approx(close[k + 55] / close[k] - 1.0, rel=1e-5)


def test_benchmark_present_and_pre_cutoff():
    bench = load_benchmark("USD", as_of="2022-01-01")
    assert len(bench) > 1200
    assert pd.to_datetime(bench["date"]).max() < pd.Timestamp("2022-01-01")


def test_virgin_window_guard():
    with pytest.raises(ValueError):
        read_bars("USD", "AAPL", as_of="2026-08-22")
    with pytest.raises(ValueError):
        load_benchmark("USD", as_of="2026-08-22")
