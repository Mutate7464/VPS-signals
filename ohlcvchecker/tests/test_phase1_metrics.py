import numpy as np
import pandas as pd
import pytest

from phase1_metrics import (
    atr14,
    fwd_window_metrics,
    pivot_flags,
    trailing_bar_metrics,
    yang_zhang,
)


def test_pivot_flags_picks_centre_extremes():
    arr = np.array([1, 2, 5, 3, 1, 2, 4, 2, 1], dtype=float)
    flags = pivot_flags(arr, True, 1)
    assert list(np.nonzero(flags)[0]) == [2, 6]


def test_pivot_flags_edges_never_pivot():
    arr = np.array([9, 1, 1, 1, 9], dtype=float)
    flags = pivot_flags(arr, False, 2)
    assert not flags[:2].any()
    assert not flags[-2:].any()


def test_atr14_constant_range():
    h = np.full(30, 11.0)
    l = np.full(30, 10.0)
    c = np.full(30, 10.5)
    assert np.allclose(atr14(h, l, c), 1.0)


def test_yang_zhang_constant_prices_zero_after_warmup():
    x = np.full(10, 10.0)
    yz = yang_zhang(x, x, x, x, 3)
    assert np.isnan(yz[:3]).all()
    assert np.allclose(yz[3:], 0.0)


# Hand-checked 4-bar fixture. Entry t=0, H=2, window bars 1..2.
O = np.array([10.0, 10.5, 11.5, 10.0])
HI = np.array([10.5, 12.0, 13.0, 10.5])
LO = np.array([9.5, 10.0, 11.0, 8.5])
CL = np.array([10.0, 11.0, 12.0, 9.0])
VOL = np.ones(4)
ATR = np.ones(4)
ONES = np.ones(4)


def _m():
    return fwd_window_metrics(O, HI, LO, CL, VOL, ATR, 2, ONES, ONES)


def test_fwd_window_hand_checked_t0():
    m = _m()
    assert m["mfe_atr"][0] == pytest.approx(3.0)
    assert m["mae_atr"][0] == pytest.approx(0.0)
    assert m["dur_peak"][0] == 2
    assert m["dur_bottom"][0] == 1
    assert m["ret_pct"][0] == pytest.approx(0.2)
    assert m["oc_H"][0] == pytest.approx(12 / 10.5 - 1)
    assert m["gap_share"][0] == pytest.approx(0.25)
    assert m["up_down_ratio"][0] == pytest.approx(2.0)
    assert m["mfe_before_bottom_atr"][0] == pytest.approx(2.0)
    assert m["mae_before_peak_atr"][0] == pytest.approx(0.0)
    assert m["payoff_ratio"][0] == pytest.approx(60.0)
    assert m["close_giveback"][0] == pytest.approx(1 / 3)
    assert m["ft_1atr"][0] == 1
    assert m["ft_1p5atr"][0] == 1
    assert m["ft_2atr"][0] == 1
    assert m["dd_before_peak_atr"][0] == pytest.approx(2.0)
    # Kaufman ER in price units: |12-10| / (|11-10| + |12-11|) = 1.0
    assert m["path_eff"][0] == pytest.approx(1.0)
    assert m["vel_atr"][0] == pytest.approx(1.5)
    assert m["vel_pct"][0] == pytest.approx(0.15)
    assert m["vel_atr_net"][0] == pytest.approx(1.0)
    assert m["vel_pct_net"][0] == pytest.approx(0.1)


def test_fwd_rv_uses_only_forward_returns():
    m = _m()
    expected = np.sqrt(np.mean([np.log(11 / 10) ** 2, np.log(12 / 11) ** 2]))
    assert m["fwd_rv"][0] == pytest.approx(expected)
    assert m["vol_ratio_fwd"][0] == pytest.approx(expected)  # yz_H denominator is 1


def test_trailing_bar_metrics_shapes_and_warmup():
    rng = np.random.default_rng(0)
    n = 120
    c = 50 + np.cumsum(rng.normal(0, 0.5, n))
    o = c + rng.normal(0, 0.1, n)
    h = np.maximum(o, c) + 0.3
    l = np.minimum(o, c) - 0.3
    v = rng.integers(100_000, 1_000_000, n).astype(float)
    m = trailing_bar_metrics(o, h, l, c, v)
    for k in ("natr14", "rvol20", "dv_med63", "amihud20", "pk20", "gk20", "rs20", "yz20", "sma_vol20"):
        assert len(m[k]) == n, k
    assert np.isnan(m["rvol20"][:19]).all()
    assert np.isfinite(m["natr14"][100:]).all()


def test_zero_atr_gives_nan_not_inf():
    # ATR is 0 (flat history) but price moves inside the window: naive division gives inf
    h = np.array([10.0, 11.0, 12.0])
    l = np.array([10.0, 10.0, 10.0])
    c = np.array([10.0, 11.0, 12.0])
    m = fwd_window_metrics(c, h, l, c, np.ones(3), np.zeros(3), 2, np.ones(3), np.ones(3))
    for k in ("mfe_atr", "mae_atr", "mae_before_peak_atr", "mfe_before_bottom_atr",
              "payoff_ratio", "vel_atr", "vel_atr_net", "dd_before_peak_atr", "close_giveback"):
        assert np.isnan(m[k]).all(), k
