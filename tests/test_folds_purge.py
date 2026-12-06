"""Synthetic tests for label-end-date (t1) purge in fold_splits (WI-003).

A train row is kept only if its label end date t1 falls strictly before the next
window's start (val start for train, test start for val); NaT t1 rows are dropped.
Without t1 the calendar-bar purge alone can leak a gappy ticker's label into the
next window. All frames here are synthetic (no store reads).
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import phase3_loader as L  # noqa: E402


def _df(n=40):
    dates = pd.bdate_range("2015-01-01", periods=n)
    return pd.DataFrame({"date": dates, "market": "USD", "ticker": "T"})


def _folds_file(tmp_path, dates):
    fold = {"fold": 1,
            "train_start": str(dates[0].date()), "train_end": str(dates[15].date()),
            "val": [str(dates[20].date()), str(dates[24].date())],
            "test": [str(dates[30].date()), str(dates[34].date())]}
    p = tmp_path / "folds.json"
    p.write_text(json.dumps({"folds": [fold]}))
    return p


def test_t1_purge_drops_leaking_train_rows(tmp_path):
    df = _df()
    dates = df["date"].to_numpy()
    p = _folds_file(tmp_path, df["date"])
    t1 = np.array(dates, dtype="datetime64[ns]")
    t1[15] = dates[22]                 # gappy ticker: last train label ends inside val
    t1[10] = np.datetime64("NaT", "ns")      # NaT t1 must be dropped

    (meta0, tr0, _, _), = L.fold_splits(df, purge=2, embargo=2, folds_path=p)
    assert (t1[tr0] >= dates[20]).any(), "setup must leak without t1"

    (meta1, tr1, va1, _), = L.fold_splits(df, purge=2, embargo=2, folds_path=p, t1=t1)
    assert len(tr1) < len(tr0)
    assert (t1[tr1] < dates[20]).all(), "kept train label reaches val start"
    assert 15 not in tr1 and 10 not in tr1
    assert meta1["n_dropped_t1"] >= 2
    assert (t1[va1] < dates[30]).all()


def test_t1_none_reproduces_default_indices(tmp_path):
    df = _df()
    p = _folds_file(tmp_path, df["date"])
    base = L.fold_splits(df, purge=2, embargo=2, folds_path=p)
    none = L.fold_splits(df, purge=2, embargo=2, folds_path=p, t1=None)
    assert len(base) == len(none) == 1
    for (m0, a0, b0, c0), (m1, a1, b1, c1) in zip(base, none):
        assert np.array_equal(a0, a1) and np.array_equal(b0, b1) and np.array_equal(c0, c1)
        assert m0["n_dropped_t1"] == 0 and m1["n_dropped_t1"] == 0
