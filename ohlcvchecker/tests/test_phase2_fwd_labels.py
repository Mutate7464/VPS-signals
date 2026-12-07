"""Forward Target A labels (2026-11-26): recompute independently from raw prices and causal state."""
import glob
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
sys.path.insert(0, f"{ROOT}/src")
from phase2_features import clean_frame  # noqa: E402

LAB = f"{PROC}/interim/labels_fwd"
CAUSAL = f"{PROC}/interim/labels_a_causal"
SAMPLE = sorted(glob.glob(f"{LAB}/market=*/symbol=*.parquet"))[::150][:8]


@pytest.mark.parametrize("fpath", SAMPLE)
def test_fwd_labels_match_direct_recompute(fpath):
    mkt = fpath.split("market=")[1].split("/")[0]
    sym = fpath.split("symbol=")[1][:-8]
    fw = pq.read_table(fpath).to_pandas()
    raw = clean_frame(pq.read_table(f"{PROC}/market={mkt}/symbol={sym}.parquet").to_pandas())
    ca = pq.read_table(f"{CAUSAL}/market={mkt}/symbol={sym}.parquet").to_pandas()
    dates = pd.to_datetime(raw["date"]).to_numpy()
    assert np.array_equal(dates, pd.to_datetime(fw["date"]).to_numpy())
    n = len(fw)
    o = raw["open"].to_numpy(float)
    c = raw["close"].to_numpy(float)
    rng = np.random.default_rng(0)
    for R in (34, 45, 55):
        s = ca[f"lbl_ca{R}_dir"].to_numpy(float)
        for H in (70, 90, 120):
            col = fw[f"lbl_fp{R}_{H}"].to_numpy(float)
            t1 = pd.to_datetime(fw[f"lbl_fp{R}_{H}_t1"]).to_numpy()
            # tail rows beyond the window are NaN
            assert np.isnan(col[n - H:]).all()
            for t in rng.integers(0, max(n - H, 1), size=200):
                if t + H >= n or not (np.isfinite(s[t]) and np.isfinite(s[t + H])):
                    assert np.isnan(col[t])
                    continue
                assert col[t] == float(s[t] == s[t + H])
                assert t1[t] == dates[t + H]
    for H in (70, 90, 120):
        col = fw[f"lbl_fs_{H}"].to_numpy(float)
        t1 = pd.to_datetime(fw[f"lbl_fs_{H}_t1"]).to_numpy()
        assert np.isnan(col[n - H - 1:]).all()
        for t in rng.integers(0, n - H - 1, size=200):
            if not (o[t + 1] > 0):
                assert np.isnan(col[t]); continue
            ret = c[t + H] / o[t + 1] - 1
            assert col[t] == float(ret > 0)
            assert t1[t] == dates[t + H]
