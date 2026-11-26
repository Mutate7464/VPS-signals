"""WI-11 purge and embargo checks on the fold definitions."""
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

PROC = os.path.expanduser("~/projects/OHLCVchecker/data/processed")
FOLDS = f"{PROC}/interim/folds.json"
FEAT = f"{PROC}/features.parquet"


def _load():
    t = pq.read_table(FEAT, columns=["date", "t1_date"]).to_pandas()
    t["date"] = pd.to_datetime(t["date"])
    t["t1_date"] = pd.to_datetime(t["t1_date"])
    return t


def test_train_rows_purged_and_embargoed():
    folds = json.load(open(FOLDS))["folds"]
    t = _load()
    cal = pd.DatetimeIndex(np.sort(t["date"].unique()))
    for f in folds:
        val_start = pd.Timestamp(f["val"][0])
        train = t[(t["date"] <= pd.Timestamp(f["train_end"])) & (t["t1_date"] < pd.Timestamp(f["purge_cutoff_t1_before"]))]
        assert len(train) > 0
        max_t1 = train["t1_date"].max()
        assert max_t1 < val_start, f"fold {f['fold']}: train t1 reaches validation"
        bars_gap = cal.searchsorted(val_start) - cal.searchsorted(max_t1)
        assert bars_gap >= 120, f"fold {f['fold']}: embargo gap {bars_gap} < 120 bars"


def test_thirds_have_equal_spans():
    folds = json.load(open(FOLDS))["folds"]
    for f in folds:
        spans = [(pd.Timestamp(b) - pd.Timestamp(a)).days for a, b in f["thirds"]]
        assert max(spans) - min(spans) <= 2, f"fold {f['fold']} thirds spans {spans}"
