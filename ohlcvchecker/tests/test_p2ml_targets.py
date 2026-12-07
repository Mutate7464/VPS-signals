"""Tests for src/targets.py (P2-ML). Brute-force reference + forward-window leakage checks."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import targets as T  # noqa: E402


def _synthetic(n=600, seed=1):
    rng = np.random.default_rng(seed)
    c = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    o = c * (1 + rng.normal(0, 0.005, n))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.01, n)))
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.01, n)))
    v = rng.lognormal(12, 0.5, n)
    dates = pd.bdate_range("2015-01-01", periods=n)
    return pd.DataFrame({"date": dates, "open": o, "high": h, "low": l, "close": c, "volume": v})


def _ref_row(df, t, N, k=None):
    """Plain-loop reference for one row t (independent of the vectorised code)."""
    cfg = T.P2ML
    k = T.tb_mult(cfg, N) if k is None else k
    c, h, l, v = df.close.values, df.high.values, df.low.values, df.volume.values
    n = len(df)
    out = {}
    if t + N > n - 1:
        return out
    out["fwd_ret"] = c[t + N] / c[t] - 1
    raw = (c[t] - min(l[t + 1:t + N + 1])) / (max(h[t + 1:t + N + 1]) - min(l[t + 1:t + N + 1]))
    out["dist"] = min(max(raw, 0.0), 1.0)  # spec: in [0,1]; clipped (c_t can sit outside the forward range)
    # ATR14 at t (simple rolling mean of true range, needs 14 TRs ending at t)
    trs = []
    for j in range(t - 13, t + 1):
        pc = c[j - 1]
        trs.append(max(h[j] - l[j], abs(h[j] - pc), abs(l[j] - pc)))
    atr = np.mean(trs)
    up, dn = c[t] + k * atr, c[t] - k * atr
    tb = 0.0
    for j in range(t + 1, t + N + 1):
        hu, hd = h[j] >= up, l[j] <= dn
        if hu and hd:
            tb = -1.0
            break
        if hu:
            tb = 1.0
            break
        if hd:
            tb = -1.0
            break
    out["tb"] = tb
    out["rvol"] = float(np.mean(v[t + 1:t + N + 1]) > cfg["rvol_mult"] * np.mean(v[t - 19:t + 1]))
    out["rvol_max"] = float(max(v[t + 1:t + N + 1]) > cfg["rvol_mult"] * np.mean(v[t - 19:t + 1]))
    return out


def test_forward_targets_match_bruteforce():
    df = _synthetic()
    tg = T.symbol_targets(df)
    checked = 0
    for N in T.HORIZONS:
        for t in range(40, len(df) - N, 17):
            ref = _ref_row(df, t, N)
            if not ref:
                continue
            assert np.isclose(tg.loc[t, f"fwd_ret_{N}"], ref["fwd_ret"], rtol=1e-5), (N, t)
            assert np.isclose(tg.loc[t, f"dist_ext_{N}"], ref["dist"], rtol=1e-4), (N, t)
            assert tg.loc[t, f"tb_{N}"] == ref["tb"], (N, t)
            assert tg.loc[t, f"rvol_{N}"] == ref["rvol"], (N, t)
            assert tg.loc[t, f"rvol_max_{N}"] == ref["rvol_max"], (N, t)
            checked += 1
    assert checked > 60


def test_incomplete_forward_window_is_nan():
    df = _synthetic()
    tg = T.symbol_targets(df)
    for N in T.HORIZONS:
        tail = tg[f"fwd_ret_{N}"].iloc[-N:]
        assert tail.isna().all(), N
        assert tg[f"tb_{N}"].iloc[-N:].isna().all(), N


def test_labels_at_t_do_not_read_beyond_t_plus_N():
    """Perturb bars strictly after t+N: labels at t must not change (forward window is tight)."""
    df = _synthetic(seed=3)
    base = T.symbol_targets(df)
    N = T.HORIZONS[0]
    t = 60
    df2 = df.copy()
    rest = slice(t + N + 1, None)
    df2.loc[df2.index[rest], ["high", "low", "close", "volume"]] *= 3.0
    alt = T.symbol_targets(df2)
    cols = [c for c in base.columns if c != "date" and c.endswith(f"_{N}")
            and not c.startswith(("meta", "lmfemae", "t1"))]
    for c in cols:
        a, b = base.loc[t, c], alt.loc[t, c]
        assert (np.isnan(a) and np.isnan(b)) or np.isclose(a, b, rtol=1e-6), c


def test_trailing_thresholds_do_not_read_future():
    """Every trailing statistic (ATR, sigma, vol-regime threshold, volume MA, SMA fire) at t
    must be identical when all bars after t are altered."""
    df = _synthetic(seed=5)
    t = 150
    df2 = df.copy()
    df2.loc[df2.index[t + 1:], ["open", "high", "low", "close", "volume"]] *= 0.5
    a = T.trailing_stats(df.close.values, df.high.values, df.low.values, df.volume.values)
    b = T.trailing_stats(df2.close.values, df2.high.values, df2.low.values, df2.volume.values)
    for key in a:
        x, y = a[key][: t + 1], b[key][: t + 1]
        assert np.array_equal(np.nan_to_num(x.astype(float), nan=-9e9),
                              np.nan_to_num(y.astype(float), nan=-9e9)), key
    # sanity: the perturbation does change the forward-looking output, so the check is not vacuous
    fa = T.symbol_targets(df)[f"fwd_ret_{T.HORIZONS[0]}"].values[t]
    fb = T.symbol_targets(df2)[f"fwd_ret_{T.HORIZONS[0]}"].values[t]
    assert not np.isclose(fa, fb)


def test_cross_section_ranks_are_per_date_and_bounded():
    rng = np.random.default_rng(0)
    rows = []
    for mkt in ["USD", "CAD"]:
        for d in pd.bdate_range("2016-01-01", periods=5):
            for i in range(9):
                rows.append({"market": mkt, "date": d, "ticker": f"T{i}", **{f"fwd_ret_{N}": rng.normal() for N in T.HORIZONS}})
    long = pd.DataFrame(rows)
    T.add_cross_section(long)
    for N in T.HORIZONS:
        x = long[f"xs_rank_{N}"]
        assert x.min() >= 0 and x.max() <= 1
        assert long.groupby(["market", "date"])[f"xs_rank_{N}"].min().eq(0).all()
        assert long.groupby(["market", "date"])[f"xs_rank_{N}"].max().eq(1).all()
        assert set(long[f"qb_{N}"].dropna().unique()) <= {-1.0, 0.0, 1.0}

def test_t1_label_end_dates_are_dates_of_bar_t_plus_n():
    """t1_N[t] = date of bar t+N; NaT on the last N rows; kept as datetime64 (not float32)."""
    df = _synthetic()
    tg = T.symbol_targets(df)
    dts = pd.to_datetime(df["date"]).to_numpy()
    n = len(df)
    for N in T.HORIZONS:
        col = f"t1_{N}"
        assert col in tg.columns
        assert np.issubdtype(tg[col].to_numpy().dtype, np.datetime64)
        t1 = pd.to_datetime(tg[col]).to_numpy()
        assert t1[: n - N].tolist() == dts[N:].tolist(), N
        assert np.isnat(t1[n - N:]).all(), N
