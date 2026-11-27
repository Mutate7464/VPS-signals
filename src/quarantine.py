"""Training quarantine loader (split-artifact contamination).

Reads config/quarantine.yaml (remove_rows: market, ticker, date) and builds a
boolean exclusion mask over features.parquet rows. Any Phase 3+ fit must apply
this mask before training.

For each quarantined split bar i (per symbol, in trading-bar order):
  - the bar itself is excluded;
  - feature rows t in [i, i+FEATURE_LOOKBACK] are excluded (their lookback
    window contains the jump);
  - label rows t in [i-LABEL_LOOKAHEAD, i) are excluded (their forward label
    window contains the jump).

Rows are isolated, not deleted, so the store and the mask are reversible.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
QUAR_PATH = ROOT / "config" / "quarantine.yaml"
FEATURES_PATH = ROOT / "data" / "processed" / "features.parquet"

FEATURE_LOOKBACK = 233   # longest feature window (Fibonacci), bars
LABEL_LOOKAHEAD = 120    # longest forward label horizon used in gating, bars


def load_quarantine_events(path: Path = QUAR_PATH) -> dict[tuple[str, str], list[pd.Timestamp]]:
    """Return {(market, ticker): [split dates]} from quarantine.yaml remove_rows."""
    doc = yaml.safe_load(Path(path).read_text())
    events: dict[tuple[str, str], list[pd.Timestamp]] = defaultdict(list)
    for row in doc.get("remove_rows") or []:
        events[(str(row["market"]), str(row["ticker"]))].append(pd.Timestamp(str(row["date"])))
    return dict(events)


def load_feature_keys(path: Path = FEATURES_PATH) -> pd.DataFrame:
    """Read only the key columns of features.parquet (market, ticker, date)."""
    import pyarrow.parquet as pq

    keys = pq.read_table(path, columns=["market", "ticker", "date"]).to_pandas()
    keys["date"] = pd.to_datetime(keys["date"])
    return keys


def exclusion_mask(
    keys: pd.DataFrame,
    events: dict[tuple[str, str], list[pd.Timestamp]],
    feature_lookback: int = FEATURE_LOOKBACK,
    label_lookahead: int = LABEL_LOOKAHEAD,
) -> tuple[np.ndarray, dict]:
    """Boolean mask aligned to `keys` rows (True = exclude from training).

    Returns (mask, stats). stats counts events matched to a bar exactly and
    events whose date is absent from the symbol's bar index (matched to the
    next bar on or after the date).
    """
    keys = keys[["market", "ticker", "date"]].reset_index(drop=True)
    mask = np.zeros(len(keys), dtype=bool)
    stats = {"events": 0, "events_matched_exact": 0, "events_unmatched": 0,
             "events_no_symbol": 0}

    grouped = keys.groupby(["market", "ticker"], sort=False).indices
    for key, dates_list in events.items():
        stats["events"] += len(dates_list)
        if key not in grouped:
            stats["events_no_symbol"] += len(dates_list)
            continue
        pos = grouped[key]                       # row positions for this symbol
        order = np.argsort(keys["date"].to_numpy()[pos], kind="stable")
        pos_sorted = pos[order]                  # rows in trading-bar order
        dates = keys["date"].to_numpy()[pos_sorted]
        n = len(dates)
        for d in dates_list:
            i = int(np.searchsorted(dates, np.datetime64(d)))
            if i >= n:
                stats["events_unmatched"] += 1
                continue
            if dates[i] == np.datetime64(d):
                stats["events_matched_exact"] += 1
            else:
                stats["events_unmatched"] += 1
            lo = max(0, i - label_lookahead)
            hi = min(n - 1, i + feature_lookback)
            mask[pos_sorted[lo:hi + 1]] = True
    return mask, stats


def training_rows(df: pd.DataFrame, mask: np.ndarray) -> pd.DataFrame:
    """Drop quarantined rows from a frame aligned to features.parquet row order."""
    if len(df) != len(mask):
        raise ValueError(f"mask length {len(mask)} != frame length {len(df)}")
    return df.loc[~mask]
