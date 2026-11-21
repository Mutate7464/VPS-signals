"""D-031 loader date-guard: every raw read stops at the frozen cutoff 2025-08-20.

Correctness invariant (D-031): ``max(date) <= CUTOFF`` on every read. Reads dated
2025-08-21 or later (hold-out 2025-08-21..2026-08-20 and virgin >=2026-08-21) are
never admitted. Symbol-sequential, float32 immediately, no secrets, no live trading.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

N_JOBS = 2
CUTOFF = np.datetime64("2025-08-20")
PRICE_COLS = ("open", "high", "low", "close", "average")
VOLUME_COLS = ("volume",)
REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_ROOT = REPO_ROOT / "data" / "raw_ohlcv"


def assert_cutoff(df, col="date", cutoff=CUTOFF):
    """Raise ValueError if any ``col`` value exceeds ``cutoff`` (hard invariant)."""
    if col not in df.columns:
        raise KeyError(f"assert_cutoff: frame missing column {col!r}")
    limit = pd.Timestamp(cutoff)
    dates = pd.to_datetime(df[col])
    latest = dates.max()
    if pd.notna(latest) and latest > limit:
        raise ValueError(
            f"D-031 cutoff breach: max({col})={latest.date()} > {limit.date()}"
        )


def read_raw(path, *, cutoff=CUTOFF):
    """Read one raw OHLCV parquet, clipped at ``cutoff`` (symbol-sequential).

    Rows dated after ``cutoff`` are excluded by pyarrow predicate pushdown; the
    hard cutoff assert is re-applied after the read. Price and volume columns are
    cast to float32 immediately (``barCount`` stays integer).
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"raw_ohlcv missing: {path}")
    frame = pd.read_parquet(path, filters=[("date", "<=", pd.Timestamp(cutoff))])
    frame["date"] = pd.to_datetime(frame["date"])
    for col in PRICE_COLS + VOLUME_COLS:
        if col in frame.columns:
            frame[col] = frame[col].astype("float32")
    frame = frame.sort_values("date", kind="mergesort").reset_index(drop=True)
    assert_cutoff(frame, cutoff=cutoff)
    return frame
