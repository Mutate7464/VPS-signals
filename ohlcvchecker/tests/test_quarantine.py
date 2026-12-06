"""Tests for src/quarantine.py split-contamination mask (synthetic, no store needed)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from quarantine import exclusion_mask  # noqa: E402


def _keys(n_bars=600, symbols=("CAD|AAA",)):
    rows = []
    dates = pd.bdate_range("2010-01-01", periods=n_bars)
    for s in symbols:
        mkt, tkr = s.split("|")
        rows += [(mkt, tkr, d) for d in dates]
    return pd.DataFrame(rows, columns=["market", "ticker", "date"]), dates


def test_window_bounds_and_event_row():
    keys, dates = _keys()
    i = 300
    events = {("CAD", "AAA"): [dates[i]]}
    mask, stats = exclusion_mask(keys, events, feature_lookback=233, label_lookahead=120)
    excluded = np.flatnonzero(mask)
    assert excluded.min() == i - 120
    assert excluded.max() == i + 233
    assert len(excluded) == 120 + 1 + 233
    assert stats["events_matched_exact"] == 1


def test_window_clipped_at_series_edges():
    keys, dates = _keys()
    events = {("CAD", "AAA"): [dates[5], dates[-3]]}
    mask, _ = exclusion_mask(keys, events)
    assert mask[0] and mask[5 + 233]
    assert mask[-1]  # tail event window reaches last bar


def test_symbols_isolated():
    keys, dates = _keys(symbols=("CAD|AAA", "USD|BBB"))
    events = {("CAD", "AAA"): [dates[300]]}
    mask, _ = exclusion_mask(keys, events)
    b_rows = keys.index[(keys["ticker"] == "BBB")].to_numpy()
    assert not mask[b_rows].any()


def test_unsorted_input_uses_bar_order():
    keys, dates = _keys()
    shuffled = keys.sample(frac=1.0, random_state=0).reset_index(drop=True)
    events = {("CAD", "AAA"): [dates[300]]}
    mask, _ = exclusion_mask(shuffled, events)
    excluded_dates = shuffled.loc[mask, "date"]
    assert excluded_dates.min() == dates[180]
    assert excluded_dates.max() == dates[533]


def test_missing_symbol_counted():
    keys, dates = _keys()
    mask, stats = exclusion_mask(keys, {("USD", "ZZZ"): [dates[10]]})
    assert not mask.any()
    assert stats["events_no_symbol"] == 1
