"""WI-106 / D-031 Task A — asymmetric 2σ/1σ triple-barrier label engine (G1).

``sigma`` is the trailing ``ewm(span=20, min_periods=20).std()`` of daily log
returns to the confirmation bar. Barriers are **side-aligned** from the
confirmation close ``c = i+N``: for a long (``side>=0``) the profit barrier is
``close*exp(+2σ)`` and the adverse barrier ``close*exp(-1σ)``; for a short the
signs flip. Touch is intrabar high/low; a same-bar touch of both is classified as
the stop ``-1`` (conservative). Verticals: primary 21 for all ``N``; secondary
``N`` for ``N in {55,89,144,233}``. Events whose vertical would end after
2025-08-20 are right-censored (excluded) and counted.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .guard import CUTOFF, assert_cutoff

PRIMARY_VERTICAL = 21
SECONDARY_N = (55, 89, 144, 233)
SIGMA_SPAN = 20
PROFIT_SIGMA = 2.0
ADVERSE_SIGMA = 1.0

LABEL_COLUMNS = [
    "symbol",
    "event_date",
    "N",
    "vertical",
    "label",
    "mfe",
    "mae",
    "bars_to_touch",
    "censored",
]


def sigma_ewm(df: pd.DataFrame, span: int = SIGMA_SPAN) -> pd.Series:
    """Trailing log-return std to the confirmation bar (float64)."""
    close = df["close"].astype("float64")
    logret = np.log(close / close.shift(1))
    return logret.ewm(span=span, min_periods=span).std()


def verticals_for(N: int, primary: int = PRIMARY_VERTICAL) -> list[int]:
    """Primary vertical for all ``N``; secondary ``= N`` for the four long windows."""
    verticals = {primary}
    if N in SECONDARY_N:
        verticals.add(N)
    return sorted(verticals)


def barrier_prices(entry: float, sigma: float, side: int) -> tuple[float, float]:
    """Return ``(profit_price, adverse_price)`` in ``close*exp(kσ)`` form (G1)."""
    profit = entry * np.exp(PROFIT_SIGMA * sigma)
    adverse = entry * np.exp(-ADVERSE_SIGMA * sigma)
    if side >= 0:  # long: profit above, adverse below
        return profit, adverse
    return entry * np.exp(-PROFIT_SIGMA * sigma), entry * np.exp(ADVERSE_SIGMA * sigma)


def _label_one(high, low, c, entry, sigma, side, vertical, last_idx):
    if c + vertical > last_idx:  # right-censored: vertical ends past the cutoff
        return np.nan, np.nan, np.nan, np.nan, True
    profit_px, adverse_px = barrier_prices(entry, sigma, side)
    label, touch_bar = 0.0, c + vertical
    for t in range(c + 1, c + vertical + 1):
        if side >= 0:
            profit_hit, adverse_hit = high[t] >= profit_px, low[t] <= adverse_px
        else:
            profit_hit, adverse_hit = low[t] <= profit_px, high[t] >= adverse_px
        if adverse_hit:  # adverse checked first -> same-bar double touch = stop
            label, touch_bar = -1.0, t
            break
        if profit_hit:
            label, touch_bar = 1.0, t
            break
    seg_hi, seg_lo = high[c + 1 : touch_bar + 1], low[c + 1 : touch_bar + 1]
    if side >= 0:
        mfe, mae = (seg_hi.max() - entry) / entry, (seg_lo.min() - entry) / entry
    else:
        mfe, mae = (entry - seg_lo.min()) / entry, (entry - seg_hi.max()) / entry
    bars = np.nan if label == 0.0 else float(touch_bar - c)
    return label, mfe, mae, bars, False


def censored_counts(labels: pd.DataFrame) -> pd.DataFrame:
    """Right-censored counts per ``(N, vertical)`` (reported artifact)."""
    if len(labels) == 0:
        return pd.DataFrame(columns=["N", "vertical", "censored", "total"])
    return labels.groupby(["N", "vertical"], as_index=False).agg(
        censored=("censored", "sum"), total=("censored", "size")
    )


def build_labels(
    events: pd.DataFrame, df: pd.DataFrame, N: int, *, verticals=None, cutoff=CUTOFF
) -> pd.DataFrame:
    """Label every event of one symbol/``N`` across the requested verticals.

    ``events`` is a ``find_fractals`` frame. Output columns per LABEL_COLUMNS;
    ``label`` is ``+1`` (side-aligned profit first), ``-1`` (adverse/stop) or ``0``
    (vertical timeout), and ``NaN`` for right-censored rows. Censored counts are
    attached on ``out.attrs["censored_counts"]``.
    """
    assert_cutoff(df, cutoff=cutoff)
    df = df.sort_values("date", kind="mergesort").reset_index(drop=True)
    dates = pd.to_datetime(df["date"]).to_numpy()
    high = df["high"].astype("float64").to_numpy()
    low = df["low"].astype("float64").to_numpy()
    close = df["close"].astype("float64").to_numpy()
    sigma = sigma_ewm(df).to_numpy()
    last_idx = len(df) - 1
    vs = sorted(verticals) if verticals is not None else verticals_for(N)
    sym = events["symbol"].iloc[0] if "symbol" in getattr(events, "columns", []) and len(events) else ""

    rows = []
    for _, ev in events.iterrows():
        stamp = pd.Timestamp(ev["event_date"]).to_datetime64()
        c = int(np.searchsorted(dates, stamp, side="left"))
        if c >= len(df) or dates[c] != stamp:
            continue
        s = sigma[c]
        if not (np.isfinite(s) and s > 0 and np.isfinite(close[c])):
            continue
        side = 1 if np.sign(ev["side"]) >= 0 else -1
        entry = float(close[c])
        for v in vs:
            label, mfe, mae, bars, cens = _label_one(
                high, low, c, entry, float(s), side, int(v), last_idx
            )
            rows.append((sym, pd.Timestamp(ev["event_date"]), int(N), int(v),
                         label, mfe, mae, bars, cens))

    out = pd.DataFrame(rows, columns=LABEL_COLUMNS)
    out["event_date"] = pd.to_datetime(out["event_date"])
    out["N"] = out["N"].astype("int64")
    out["vertical"] = out["vertical"].astype("int64")
    out["label"] = out["label"].astype("float32")
    out["mfe"] = out["mfe"].astype("float32")
    out["mae"] = out["mae"].astype("float32")
    out["bars_to_touch"] = out["bars_to_touch"].astype("float32")
    out["censored"] = out["censored"].astype(bool)
    out.attrs["censored_counts"] = censored_counts(out)
    return out
