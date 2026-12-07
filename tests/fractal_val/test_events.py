"""WI-106: D-031 Task A — fractal event generator tests (synthetic series)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.fractal_val.events import EVENT_COLUMNS, atr_wilder, find_fractals
from src.fractal_val.guard import CUTOFF


def _frame(high, low=None, close=None, symbol="T"):
    high = np.asarray(high, dtype="float64")
    low = high - 1.0 if low is None else np.asarray(low, dtype="float64")
    close = high - 0.5 if close is None else np.asarray(close, dtype="float64")
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=len(high)),
            "high": high,
            "low": low,
            "close": close,
            "symbol": symbol,
        }
    )


def test_atr_wilder_constant_true_range():
    df = _frame([2.0] * 30, low=[0.0] * 30, close=[1.0] * 30)
    atr = atr_wilder(df, 14)
    assert atr.dtype == np.float32
    assert np.isnan(atr.iloc[12])
    assert atr.iloc[13] == pytest.approx(2.0)
    assert atr.iloc[29] == pytest.approx(2.0)


def test_find_fractals_zigzag_known():
    base = np.array([0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 2, 1, 0], dtype="float64")
    df = _frame(base + 0.5, low=base - 0.5, close=base)
    out = find_fractals(df, 2)

    assert list(out.columns) == EVENT_COLUMNS
    assert out["swing_i"].tolist() == [3, 6, 9]
    assert out["side"].tolist() == [-1, 1, -1]  # high=short(-1), low=long(+1)
    # publication is shifted by N: event_date = date at i+N
    assert out["event_date"].tolist() == [df["date"].iloc[i + 2] for i in (3, 6, 9)]
    assert out["side"].dtype == np.int8
    assert out["pre_filter"].dtype == bool
    assert out["swing_size_atr"].dtype == np.float32
    # first events precede ATR14 availability -> not admissible
    assert not out["pre_filter"].any()


def test_find_fractals_tie_resolves_to_earliest_bar():
    high = np.array([0, 1, 2, 2, 1, 0, -1], dtype="float64")
    df = _frame(high, low=high - 1.0, close=high - 0.5)
    out = find_fractals(df, 1)
    highs = out[out["side"] == -1]["swing_i"].tolist()
    assert highs == [2]  # plateau {2,3} -> earliest bar only


def _triangle(n_blocks=6):
    base = np.array([0, 1, 2, 3, 2, 1, 0, -1] * n_blocks, dtype="float64")
    return _frame(base + 0.5, low=base - 0.5, close=base, symbol="Z")


def test_significance_matches_prior_opposite_and_atr():
    df = _triangle()
    out = find_fractals(df, 2)
    atr = atr_wilder(df, 14).to_numpy()
    high = df["high"].to_numpy()
    low = df["low"].to_numpy()

    last = {1: np.nan, -1: np.nan}
    for _, row in out.iterrows():
        i, side = int(row["swing_i"]), int(row["side"])
        opp = last[-side]
        if np.isfinite(opp) and np.isfinite(atr[i]):
            diff = abs((low[i] if side >= 0 else high[i]) - opp)
            assert row["swing_size_atr"] == pytest.approx(diff / atr[i], rel=1e-6)
            assert bool(row["pre_filter"]) == (diff / atr[i] >= 0.75)
        last[side] = low[i] if side >= 0 else high[i]

    finite = out[out["swing_size_atr"].notna()]
    assert len(finite) > 0
    assert finite["pre_filter"].all()  # clean 4-unit swings vs ATR ~1.4


def test_significance_filter_rejects_small_swing():
    n = 40
    close = np.empty(n)
    close[:15] = np.linspace(106.0, 100.0, 15)
    close[15:] = [100.6, 100.4, 100.3, 100.2, 100.1, 100.0, 100.2, 100.4, 100.6,
                  100.7, 100.5, 100.3, 100.1, 99.9, 99.8, 99.7, 99.6, 99.5, 99.4,
                  99.3, 99.2, 99.1, 99.0, 98.9, 98.8]
    high, low = close.copy(), close.copy()
    high[:15], low[:15] = close[:15] + 3.0, close[:15] - 3.0
    high[15:], low[15:] = close[15:] + 0.15, close[15:] - 0.15
    df = _frame(high, low=low, close=close, symbol="S")

    out = find_fractals(df, 2)
    row = out[out["swing_i"] == 24].iloc[0]
    assert np.isfinite(row["swing_size_atr"])
    assert row["swing_size_atr"] < 0.75
    assert not bool(row["pre_filter"])


def test_publication_shift_truncation():
    df = _triangle()
    full = find_fractals(df, 2)
    k = 40  # keep bars 0..39
    trunc = find_fractals(df.iloc[:k].copy(), 2)

    assert (full["event_date"] > df["date"].iloc[k - 1]).any()
    vis_full = full[full["event_date"] <= df["date"].iloc[k - 1]].reset_index(drop=True)
    pd.testing.assert_frame_equal(vis_full, trunc.reset_index(drop=True))


def test_find_fractals_asserts_cutoff():
    df = _frame([1.0] * 30)
    df.loc[0, "date"] = pd.Timestamp("2025-08-21")
    with pytest.raises(ValueError):
        find_fractals(df, 2)
