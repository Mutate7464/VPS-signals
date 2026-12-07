"""WI-084 — gap-aware triple-barrier engine (L2-TB), BUILD-ONLY.

G2 ratified 2026-11-19: build now, EVAL burn deferred (prereg frozen at burn time).
This module only labels entry events — no EVAL scoring, no shortlist, no live trading.
Hard guard: never read a raw bar dated 2026-08-21 or later (virgin EVAL window).
Invariants: n_jobs=2, float32 immediately, symbol-sequential reads, no secrets.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

N_JOBS = 2
ATR_WINDOW = 14
EVAL_CUTOFF = "2026-08-21"  # virgin EVAL window starts here; never read on/after
_REPO = Path(__file__).resolve().parents[2]
RAW_ROOT = _REPO / "data" / "raw_ohlcv"
LABELS_ROOT = _REPO / "data" / "features" / "l2_tb"
BENCHMARK_SYMBOL = {"USD": "SPY", "CAD": "XIU"}
LABEL_COLUMNS = [
    "symbol", "date", "l2_meta_hit", "l2_exit_type", "l2_r_mult", "l2_t1_hit",
    "l2_trail_r", "l2_excess_hit", "l2_bars_held", "l2_hit_s10", "l2_hit_s15", "l2_hit_s20",
]
PROFILES = (1.0, 1.5, 2.0)
_DTYPES = {
    "symbol": "str", "l2_meta_hit": "int8", "l2_exit_type": "str", "l2_r_mult": "float32",
    "l2_t1_hit": "int8", "l2_trail_r": "float32", "l2_excess_hit": "int8",
    "l2_bars_held": "int16", "l2_hit_s10": "int8", "l2_hit_s15": "int8", "l2_hit_s20": "int8",
}
DEFAULT_PARAMS = {
    "k_tp": 2.0,
    "k_sl": 1.0,
    "tp_fixed": 0.10,
    "primary_profile": 1.5,
    "t1_pct": 0.05,
    "t1_sigma": 1.5,
    "trail_atr_mult": 2.0,
    "max_bars": 55,
    "benchmark_frame": None,
    "disable_new_features": False,
}
def _guard_cutoff(as_of) -> pd.Timestamp:
    if as_of is None:
        raise ValueError("as_of is required: never read on/after the EVAL cutoff")
    ts = pd.Timestamp(as_of)
    if ts > pd.Timestamp(EVAL_CUTOFF):
        raise ValueError(f"as_of {ts.date()} > EVAL cutoff {EVAL_CUTOFF} (virgin window)")
    return ts


def read_bars(market, symbol, *, as_of=EVAL_CUTOFF, raw_root=RAW_ROOT) -> pd.DataFrame:
    """Read one symbol's OHLCV strictly before ``as_of`` (pyarrow predicate pushdown)."""
    _guard_cutoff(as_of)
    path = Path(raw_root) / f"market={market}" / f"symbol={symbol}.parquet"
    if not path.exists():
        raise FileNotFoundError(f"raw_ohlcv missing: {path}")
    frame = pd.read_parquet(
        path, columns=["date", "open", "high", "low", "close"],
        filters=[("date", "<", pd.Timestamp(as_of))],
    )
    return frame.reset_index(drop=True)


def load_benchmark(market, *, as_of=EVAL_CUTOFF, raw_root=RAW_ROOT) -> pd.DataFrame:
    """Benchmark close rows (SPY for USD, XIU for CAD); presence verified first."""
    symbol = BENCHMARK_SYMBOL[market]
    frame = read_bars(market, symbol, as_of=as_of, raw_root=raw_root)
    return frame[["date", "close"]].reset_index(drop=True)


def _as_dict(ohlcv) -> dict[str, pd.DataFrame]:
    if isinstance(ohlcv, dict):
        return {str(k): v for k, v in ohlcv.items()}
    if "symbol" in ohlcv.columns:
        return {str(s): g for s, g in ohlcv.groupby("symbol", sort=True)}
    raise TypeError("ohlcv must be a {symbol: frame} dict or a frame with 'symbol'")


def _prepare_bars(frame):
    b = frame.sort_values("date", kind="mergesort").reset_index(drop=True)
    missing = [c for c in ("open", "high", "low", "close") if c not in b.columns]
    if missing:
        raise KeyError(f"ohlcv missing columns {missing}")
    prev = b["close"].shift(1).fillna(b["close"])
    tr = np.maximum.reduce([
        (b["high"] - b["low"]).to_numpy("float64"),
        (b["high"] - prev).abs().to_numpy("float64"),
        (b["low"] - prev).abs().to_numpy("float64"),
    ])
    atr = pd.Series(tr).rolling(ATR_WINDOW, min_periods=1).mean().to_numpy("float64")
    return b, atr


def _barrier_exit(o, h, lo, c, i, end, tpl, sl):
    """First touch on bars (i, end]; gap fills at the open; TP beats SL inside a bar."""
    for j in range(i + 1, end + 1):
        if o[j] >= tpl:
            return "GAP_TP", j, float(o[j])
        if o[j] <= sl:
            return "GAP_SL", j, float(o[j])
        if h[j] >= tpl and lo[j] <= sl:
            return "TP", j, float(tpl)  # documented optimistic tie-break
        if h[j] >= tpl:
            return "TP", j, float(tpl)
        if lo[j] <= sl:
            return "SL", j, float(sl)
    return "TIMEOUT", end, float(c[end])


def _t1_hit(o, h, i, last, t1, sl) -> int:
    for j in range(i + 1, last + 1):
        if o[j] <= sl:
            return 0
        if h[j] >= t1:
            return 1
    return 0


def _trail_exit(o, h, lo, c, atr, i, end, entry, mult):
    level = entry - mult * atr[i]
    for j in range(i + 1, end + 1):
        if o[j] <= level:
            return j, float(o[j])
        if lo[j] <= level:
            return j, float(level)
        level = max(level, h[j] - mult * atr[j])
    return end, float(c[end])


def _bench_close_at(d, dates, close) -> float:
    k = int(np.searchsorted(dates, np.datetime64(pd.Timestamp(d)), side="right")) - 1
    return float(close[k]) if k >= 0 else float("nan")


def _label_event(sym, date, i, end, entry, sigma, o, h, lo, c, atr, p, bar_dates, bench):
    disabled = bool(p["disable_new_features"])
    stop = p["k_sl"] * sigma * p["primary_profile"]
    hits = {f"l2_hit_s{int(round(pr * 10))}": 0 for pr in PROFILES}
    t1 = 0
    trail_r = 0.0
    excess = 0
    if disabled:
        etype, j, px = "TIMEOUT", end, float(c[end])
        sl = entry * (1.0 - stop)
    else:
        sl = entry * (1.0 - stop)
        primary = None
        for prof in PROFILES:
            stop_p = p["k_sl"] * sigma * prof
            tpl = entry * (1.0 + max(p["tp_fixed"], p["k_tp"] * sigma * prof))
            etype_p, j_p, px_p = _barrier_exit(o, h, lo, c, i, end, tpl, entry * (1.0 - stop_p))
            hits[f"l2_hit_s{int(round(prof * 10))}"] = int(etype_p in ("TP", "GAP_TP"))
            if prof == p["primary_profile"]:
                primary = (etype_p, j_p, px_p)
        etype, j, px = primary
        t1 = _t1_hit(o, h, i, j, entry * (1.0 + max(p["t1_pct"], p["t1_sigma"] * sigma)), sl)
        _, px_t = _trail_exit(o, h, lo, c, atr, i, end, entry, p["trail_atr_mult"])
        trail_r = (px_t / entry - 1.0) / stop
        if bench is not None and np.isfinite(px):
            b_dates, b_close = bench
            a = _bench_close_at(date, b_dates, b_close)
            b = _bench_close_at(bar_dates[j], b_dates, b_close)
            if np.isfinite(a) and np.isfinite(b) and a > 0:
                excess = int((px / entry - 1.0) - (b / a - 1.0) > 0)
    r_raw = px / entry - 1.0
    r_mult = r_raw if disabled else r_raw / stop
    return {
        "symbol": sym, "date": date, "l2_meta_hit": int(etype in ("TP", "GAP_TP")),
        "l2_exit_type": etype, "l2_r_mult": r_mult, "l2_t1_hit": t1,
        "l2_trail_r": trail_r, "l2_excess_hit": excess, "l2_bars_held": j - i, **hits,
    }


def run_barriers(events, ohlcv, params=None) -> pd.DataFrame:
    """Label entry events with gap-aware triple barriers (symbol-sequential).

    TIMEOUT exits are forced non-hits. With ``disable_new_features`` the engine
    reproduces the frozen fixed_h55 time exit (R unit = 1.0, so ``l2_r_mult`` is
    the raw return at bar ``max_bars``).
    """
    p = {**DEFAULT_PARAMS, **(params or {})}
    if int(p["max_bars"]) < 1:
        raise ValueError("max_bars must be >= 1")
    if p["primary_profile"] not in PROFILES:
        raise ValueError(f"primary_profile must be one of {PROFILES}")
    ev = events.copy()
    for col in ("symbol", "date", "sigma_pre"):
        if col not in ev.columns:
            raise KeyError(f"events missing column {col!r}")
    ev["date"] = pd.to_datetime(ev["date"]).dt.normalize()
    frames = _as_dict(ohlcv)
    bench = p.get("benchmark_frame")
    if bench is not None:
        bench = bench.sort_values("date", kind="mergesort").reset_index(drop=True)
        bench = (pd.to_datetime(bench["date"]).to_numpy("datetime64[ns]"),
                 bench["close"].to_numpy("float64"))
    rows = []
    for sym, grp in ev.groupby("symbol", sort=True):
        key = str(sym)
        if key not in frames:
            raise KeyError(f"ohlcv missing symbol {key!r}")
        b, atr = _prepare_bars(frames[key])
        o = b["open"].to_numpy("float64")
        h = b["high"].to_numpy("float64")
        lo = b["low"].to_numpy("float64")
        c = b["close"].to_numpy("float64")
        bar_dates = pd.to_datetime(b["date"]).to_numpy("datetime64[ns]")
        n = len(b)
        for row in grp.reset_index(drop=True).itertuples(index=False):
            i = int(np.searchsorted(bar_dates, np.datetime64(pd.Timestamp(row.date)), side="left"))
            if i >= n:
                continue
            sigma = float(row.sigma_pre)
            if not np.isfinite(sigma) or sigma <= 0:
                raise ValueError(f"{key} {row.date}: sigma_pre must be finite and > 0")
            end = min(i + int(p["max_bars"]), n - 1)
            rows.append(_label_event(key, row.date, i, end, float(c[i]), sigma,
                                     o, h, lo, c, atr, p, bar_dates, bench))
    if not rows:
        return pd.DataFrame({col: pd.Series(dtype=dt) for col, dt in _DTYPES.items()})[LABEL_COLUMNS]
    out = pd.DataFrame(rows)
    for col, dt in _DTYPES.items():
        out[col] = out[col].astype(dt)
    out["date"] = pd.to_datetime(out["date"]).dt.date
    return out[LABEL_COLUMNS].sort_values(["date", "symbol"], kind="mergesort").reset_index(drop=True)


def write_labels(table, market, *, out_root=LABELS_ROOT) -> Path:
    """Materialize labels to ``data/features/l2_tb/labels_{MKT}.parquet`` (date32)."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    schema = pa.schema([
        ("symbol", pa.string()), ("date", pa.date32()), ("l2_meta_hit", pa.int8()),
        ("l2_exit_type", pa.string()), ("l2_r_mult", pa.float32()), ("l2_t1_hit", pa.int8()),
        ("l2_trail_r", pa.float32()), ("l2_excess_hit", pa.int8()), ("l2_bars_held", pa.int16()),
        ("l2_hit_s10", pa.int8()), ("l2_hit_s15", pa.int8()), ("l2_hit_s20", pa.int8()),
    ])
    frame = table[LABEL_COLUMNS].copy()
    frame["date"] = pd.to_datetime(frame["date"]).dt.date
    tbl = pa.Table.from_pandas(frame, schema=schema, preserve_index=False)
    path = Path(out_root) / f"labels_{market}.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(tbl, path)
    return path
