"""Tests for src/phase3_loader.py (synthetic stores; no dependency on the real data)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import phase3_loader as L  # noqa: E402


def _toy_store(path, markets=("USD", "CAD"), n=2600):
    dates = pd.bdate_range("2016-01-01", periods=n)
    rows = []
    for mkt in markets:
        for d in dates:
            rows.append((mkt, f"{mkt}1", d, 0.01, 1.0))
    df = pd.DataFrame(rows, columns=L.KEY_COLS + ["ret1", "featA"])
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), path)
    return df


def test_load_store_order_and_columns(tmp_path):
    p = tmp_path / "features.parquet"
    _toy_store(p)
    df = L.load_store(["featA"], targets=[], path=p)
    assert list(df.columns[:3]) == L.KEY_COLS
    assert "featA" in df.columns and "ret1" in df.columns
    assert pd.api.types.is_datetime64_any_dtype(df["date"])


def test_load_store_missing_column_raises(tmp_path):
    p = tmp_path / "features.parquet"
    _toy_store(p)
    try:
        L.load_store(["nope_233"], path=p)
    except ValueError as e:
        assert "nope_233" in str(e)
    else:
        raise AssertionError("expected ValueError for missing column")


def test_market_view_isolates(tmp_path):
    p = tmp_path / "features.parquet"
    _toy_store(p)
    df = L.load_store(["featA"], path=p)
    seen = {m: set(sub["market"]) for m, sub in L.market_view(df)}
    assert seen == {"USD": {"USD"}, "CAD": {"CAD"}}
    for _, sub in L.market_view(df):
        assert list(sub.index) == list(range(len(sub)))  # positional reset


def test_load_mask_prefers_matching_prebuilt(tmp_path):
    p = tmp_path / "features.parquet"
    store = _toy_store(p, markets=("USD",))
    df = L.load_store(["featA"], path=p)
    mask_p = tmp_path / "mask.parquet"
    ex = np.zeros(len(df), bool)
    ex[[10, 11, 12]] = True
    store.assign(excluded=ex).to_parquet(mask_p, index=False)
    m = L.load_mask(df, mask_path=mask_p)
    assert m.sum() == 3 and bool(m[11])


def test_load_mask_rebuilds_when_unmatched(tmp_path):
    p = tmp_path / "features.parquet"
    _toy_store(p)
    df = L.load_store(["featA"], path=p)
    # mask file for a different row count -> must fall back to yaml rebuild
    bad = tmp_path / "mask.parquet"
    df.iloc[:5].assign(excluded=True).to_parquet(bad, index=False)
    m = L.load_mask(df, mask_path=bad)
    assert m.shape == (len(df),)  # rebuilt from config/quarantine.yaml


def test_training_rows_drops_masked(tmp_path):
    p = tmp_path / "features.parquet"
    _toy_store(p, markets=("USD",))
    df = L.load_store(["featA"], path=p)
    mask = np.zeros(len(df), bool)
    mask[[0, 1, 500]] = True
    kept = L.training_rows(df, mask)
    assert len(kept) == len(df) - 3
    assert 0 not in kept.index and 500 not in kept.index


def test_fold_splits_purge_and_no_overlap(tmp_path):
    p = tmp_path / "features.parquet"
    _toy_store(p, markets=("USD",), n=2600)
    df = L.load_store(["featA"], path=p)
    _, sub = next(L.market_view(df))
    folds = L.fold_splits(sub, purge=120)
    assert len(folds) == 10
    for meta, tr, va, te in folds:
        # train strictly before val, separated by at least the purge length
        if len(tr) and len(va):
            assert sub["date"].iloc[tr].max() < sub["date"].iloc[va].min()
        # val ends before test starts (embargoed)
        if len(va) and len(te):
            assert sub["date"].iloc[va].max() < sub["date"].iloc[te].min()
        # folds are disjoint
        assert not (set(tr) & set(va)) and not (set(va) & set(te)) and not (set(tr) & set(te))
        # purge gap on the calendar index
        assert meta["tr_hi"] < meta["va_lo"] - meta["purge"] + 1
