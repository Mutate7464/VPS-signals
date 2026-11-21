"""WI-106 / D-031 Task A — Decision-4 fractal event generator.

Swing high at bar ``i`` iff ``high[i] == max(high[i-N .. i+N])``; swing low is
symmetric on ``low``. A plateau tie resolves to the earliest bar of the plateau.
The extremum is measured on the **unshifted** bar ``i``; the published
``event_date`` is **shifted by N** to the confirmation bar ``i+N`` (plan Task A3).

Significance filter (G2): ``|extremum - prior opposite extremum| >= 0.75*ATR14[i]``
where the prior opposite extremum is the most recent opposite-type fractal at the
same ``N`` measured **pre-filter** (raw fractals). ``atr_wilder`` uses Wilder
smoothing (G3), matching the repo convention in ``feature_engine``.

Invariants: cutoff-guarded reads, float32 outputs, symbol-sequential.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .guard import CUTOFF, assert_cutoff

SIGNIFICANCE_K = 0.75
ATR_WINDOW = 14

EVENT_COLUMNS = [
    "symbol",
    "event_date",
    "swing_i",
    "side",
    "swing_size_pct",
    "swing_size_atr",
    "pre_filter",
]


def atr_wilder(df: pd.DataFrame, window: int = ATR_WINDOW) -> pd.Series:
    """Wilder-smoothed ATR(``window``) as float32 (G3).

    ``TR = max(high-low, |high-prev_close|, |low-prev_close|)``; Wilder smoothing
    is ``tr.ewm(alpha=1/window, adjust=False)`` -- the same convention the repo's
    ``feature_engine.wilder_atr`` uses.
    """
    high = df["high"].astype("float64")
    low = df["low"].astype("float64")
    prev_close = df["close"].astype("float64").shift(1)
    tr = pd.concat(
        [(high - low).abs(), (high - prev_close).abs(), (low - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    atr = tr.ewm(alpha=1.0 / window, min_periods=window, adjust=False).mean()
    return atr.astype("float32")


def _swing_bars(series: pd.Series, N: int, mode: str) -> np.ndarray:
    s = series.astype("float64")
    win = 2 * N + 1
    centered = s.rolling(win, center=True, min_periods=win)
    left = s.rolling(N, min_periods=N)
    if mode == "high":
        mask = (s == centered.max()) & (s > left.max().shift(1))
    else:
        mask = (s == centered.min()) & (s < left.min().shift(1))
    return np.flatnonzero(mask.to_numpy())


def _symbol(df: pd.DataFrame) -> str:
    if "symbol" in df.columns and len(df) and pd.notna(df["symbol"].iloc[0]):
        return str(df["symbol"].iloc[0])
    return ""


def find_fractals(df: pd.DataFrame, N: int, *, cutoff=CUTOFF) -> pd.DataFrame:
    """Return the fractal event frame for one symbol at window ``N``.

    Columns: ``symbol, event_date(=date at i+N), swing_i(=index i), side
    (+1 long at a swing low / -1 short at a swing high), swing_size_pct
    (|extremum-prior_opposite|/|prior_opposite|), swing_size_atr
    (|extremum-prior_opposite|/ATR14[i]), pre_filter(bool)``.
    """
    if N < 1:
        raise ValueError("N must be >= 1")
    assert_cutoff(df, cutoff=cutoff)
    df = df.sort_values("date", kind="mergesort").reset_index(drop=True)

    dates = pd.to_datetime(df["date"]).to_numpy()
    high = df["high"].astype("float64").to_numpy()
    low = df["low"].astype("float64").to_numpy()
    atr = atr_wilder(df, ATR_WINDOW).to_numpy()

    recs = [(int(i), -1, float(high[i])) for i in _swing_bars(df["high"], N, "high")]
    recs += [(int(i), +1, float(low[i])) for i in _swing_bars(df["low"], N, "low")]
    recs.sort(key=lambda r: r[0])

    last = {+1: np.nan, -1: np.nan}  # most recent extremum per side (pre-filter)
    sym = _symbol(df)
    rows = []
    for i, side, ext in recs:
        opp = last[-side]
        size_atr = size_pct = np.nan
        keep = False
        if np.isfinite(opp):
            diff = abs(ext - opp)
            a = atr[i]
            if np.isfinite(a) and a > 0:
                size_atr = diff / a
                keep = bool(size_atr >= SIGNIFICANCE_K)
            if opp != 0:
                size_pct = diff / abs(opp)
        rows.append((sym, dates[i + N], i, side, size_pct, size_atr, keep))
        last[side] = ext

    out = pd.DataFrame(rows, columns=EVENT_COLUMNS)
    out["event_date"] = pd.to_datetime(out["event_date"])
    out["side"] = out["side"].astype("int8")
    out["swing_i"] = out["swing_i"].astype("int64")
    out["swing_size_pct"] = out["swing_size_pct"].astype("float32")
    out["swing_size_atr"] = out["swing_size_atr"].astype("float32")
    out["pre_filter"] = out["pre_filter"].astype(bool)
    return out
