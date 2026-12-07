"""WI-106: D-031 Task A — asymmetric 2σ/1σ triple-barrier label engine tests."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.fractal_val.guard import CUTOFF
from src.fractal_val.labels import (
    LABEL_COLUMNS,
    barrier_prices,
    build_labels,
    sigma_ewm,
    verticals_for,
)


def _base(n=40, end="2025-08-20", symbol="T"):
    close = 100.0 * np.exp(0.01 * np.sin(np.arange(n)))
    return pd.DataFrame(
        {
            "date": pd.bdate_range(end=end, periods=n),
            "high": close + 0.5,
            "low": close - 0.5,
            "close": close,
            "symbol": symbol,
        }
    )


def _events(df, c, side, symbol="T"):
    return pd.DataFrame(
        {
            "symbol": [symbol],
            "event_date": [df["date"].iloc[c]],
            "swing_i": [c - 2],
            "side": [int(side)],
        }
    )


def _ctx(df, c):
    entry = float(df["close"].iloc[c])
    sigma = float(sigma_ewm(df).iloc[c])
    return entry, sigma


def test_barrier_prices_side_aligned_exp_form():
    entry, s = 100.0, 0.02
    p, a = barrier_prices(entry, s, +1)
    assert p == pytest.approx(entry * np.exp(2.0 * s))
    assert a == pytest.approx(entry * np.exp(-1.0 * s))
    p, a = barrier_prices(entry, s, -1)
    assert p == pytest.approx(entry * np.exp(-2.0 * s))
    assert a == pytest.approx(entry * np.exp(1.0 * s))


def test_long_profit_first():
    df, c = _base(), 25
    entry, s = _ctx(df, c)
    df.loc[c + 1, "high"] = entry * np.exp(2.0 * s)      # exact profit touch
    df.loc[c + 1, "low"] = entry * np.exp(-0.1 * s)      # no adverse touch
    out = build_labels(_events(df, c, +1), df, N=2, verticals=[5])
    row = out.iloc[0]
    assert row["label"] == 1.0
    assert row["bars_to_touch"] == pytest.approx(1.0)
    assert row["mfe"] == pytest.approx((df["high"].iloc[c + 1] - entry) / entry, rel=1e-5)
    assert not bool(row["censored"])


def test_long_adverse_first():
    df, c = _base(), 25
    entry, s = _ctx(df, c)
    df.loc[c + 1, "high"] = entry * np.exp(0.1 * s)
    df.loc[c + 1, "low"] = entry * np.exp(-1.0 * s)      # exact adverse touch
    out = build_labels(_events(df, c, +1), df, N=2, verticals=[5])
    assert out.iloc[0]["label"] == -1.0
    assert out.iloc[0]["bars_to_touch"] == pytest.approx(1.0)


def test_same_bar_double_touch_is_stop():
    df, c = _base(), 25
    entry, s = _ctx(df, c)
    df.loc[c + 1, "high"] = entry * np.exp(2.0 * s)
    df.loc[c + 1, "low"] = entry * np.exp(-1.0 * s)
    out = build_labels(_events(df, c, +1), df, N=2, verticals=[5])
    assert out.iloc[0]["label"] == -1.0


def test_exact_exp_barrier_governs_and_vertical_timeout():
    df, c = _base(), 25
    entry, s = _ctx(df, c)
    for t in (c + 1, c + 2, c + 3):
        df.loc[t, "high"] = entry * np.exp(1.99 * s)     # just below 2σ
        df.loc[t, "low"] = entry * np.exp(-0.5 * s)      # above 1σ
    out = build_labels(_events(df, c, +1), df, N=2, verticals=[3])
    assert out.iloc[0]["label"] == 0.0
    assert np.isnan(out.iloc[0]["bars_to_touch"])

    df.loc[c + 1, "high"] = entry * np.exp(2.0 * s)      # exact 2σ -> profit hit
    out2 = build_labels(_events(df, c, +1), df, N=2, verticals=[3])
    assert out2.iloc[0]["label"] == 1.0


def test_short_profit_first():
    df, c = _base(), 25
    entry, s = _ctx(df, c)
    df.loc[c + 1, "low"] = entry * np.exp(-2.0 * s)      # profit below (short)
    df.loc[c + 1, "high"] = entry * np.exp(0.5 * s)      # below adverse
    out = build_labels(_events(df, c, -1), df, N=2, verticals=[5])
    assert out.iloc[0]["label"] == 1.0


def test_right_censoring_excludes_and_counts():
    df, c = _base(), 38
    out = build_labels(_events(df, c, +1), df, N=2, verticals=[5])
    row = out.iloc[0]
    assert bool(row["censored"])
    assert np.isnan(row["label"])
    counts = out.attrs["censored_counts"]
    assert counts["censored"].sum() == 1
    assert out["event_date"].max() <= pd.Timestamp(CUTOFF)


def test_default_verticals_and_dtypes():
    df, c = _base(), 25
    for N, expected in ((13, [21]), (21, [21]), (55, [21, 55]), (144, [21, 144]),
                        (233, [21, 233])):
        assert verticals_for(N) == expected
        out = build_labels(_events(df, c, +1), df, N=N)
        assert list(out.columns) == LABEL_COLUMNS
        assert sorted(out["vertical"].unique()) == expected
        assert out["mfe"].dtype == np.float32
        assert out["label"].dtype == np.float32
        assert out["censored"].dtype == bool


def test_sigma_ewm_trailing_min_periods():
    df = _base()
    sig = sigma_ewm(df)
    assert np.isnan(sig.iloc[10])
    assert np.isfinite(sig.iloc[25])
    close = df["close"].astype("float64")
    ref = np.log(close / close.shift(1)).ewm(span=20, min_periods=20).std()
    assert sig.iloc[25] == pytest.approx(ref.iloc[25])


def test_build_labels_asserts_cutoff():
    df = _base()
    df.loc[0, "date"] = pd.Timestamp("2025-08-21")
    df = df.sort_values("date").reset_index(drop=True)
    with pytest.raises(ValueError):
        build_labels(_events(df, 25, +1), df, N=2, verticals=[5])
