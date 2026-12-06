"""Phase 3 loader: leak-free, quarantine-aware, per-market model inputs.

Single entry point for every Phase 3 fit. Guarantees:
  - features.parquet is read in file order, so the quarantine mask stays aligned;
  - split-contamination rows are dropped via src/quarantine.training_rows before
    any fit (mandatory: config/tuning_overrides.yaml -> phase2_decisions_2026_11_27);
  - purged/embargoed fold splits come from data/processed/interim/folds.json with
    purge_bars/embargo_bars read from config/settings.yaml (default 120);
  - per-market views (USD, CAD), each with its own per-date cross-section
    (human decision 2026-11-27: separate models per market).

Usage:
    from phase3_loader import load_store, load_mask, market_view, fold_splits, training_rows

    df = load_store(["natr_34", "yz_8"], targets=["lbl_o_hit_90_5"])
    mask = load_mask(df)
    df = training_rows(df, mask)          # quarantine applied; index preserved
    for market, mdf in market_view(df):   # per-market model
        for meta, tr, va, te in fold_splits(mdf):
            ...                            # tr/va/te are positional arrays into mdf
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

import quarantine
from quarantine import FEATURES_PATH, training_rows  # re-exported

ROOT = Path(__file__).resolve().parents[1]
FOLDS_PATH = ROOT / "data" / "processed" / "interim" / "folds.json"
MASK_PATH = ROOT / "data" / "processed" / "quarantine" / "features_exclusion_mask.parquet"
SETTINGS_PATH = ROOT / "config" / "settings.yaml"

KEY_COLS = ["market", "ticker", "date"]


def settings(path: Path = SETTINGS_PATH) -> dict:
    return yaml.safe_load(Path(path).read_text())


def purge_bars(path: Path = SETTINGS_PATH) -> int:
    """Purge/embargo length in bars (settings.modeling.purge_bars, default 120)."""
    return int((settings(path).get("modeling") or {}).get("purge_bars", 120))


def load_store(features, targets=(), with_ret1=True, path: Path = FEATURES_PATH) -> pd.DataFrame:
    """Read key + requested feature/target columns in features.parquet order.

    Raises ValueError listing any requested column absent from the store, so a
    Phase 3 fit never silently trains on a partial frame.
    """
    import pyarrow.parquet as pq

    schema = pq.read_schema(path).names
    feats = list(features)
    tgts = list(targets)
    cols = list(KEY_COLS)
    if with_ret1 and "ret1" in schema:
        cols.append("ret1")
    wanted = feats + [t for t in tgts if t not in feats]
    missing = [c for c in wanted if c not in schema]
    if missing:
        raise ValueError(f"columns absent from {path.name}: {missing}")
    df = pq.read_table(path, columns=cols + [c for c in wanted if c not in cols]).to_pandas()
    df["date"] = pd.to_datetime(df["date"])
    return df


def load_mask(df: pd.DataFrame, mask_path: Path = MASK_PATH) -> np.ndarray:
    """Boolean exclusion mask aligned to `df` (True = exclude).

    Prefers the prebuilt mask parquet when its keys match `df` row-for-row;
    otherwise rebuilds from config/quarantine.yaml via src/quarantine.
    """
    if Path(mask_path).exists():
        m = pd.read_parquet(mask_path, columns=KEY_COLS + ["excluded"])
        m["date"] = pd.to_datetime(m["date"])
        if len(m) == len(df) and m[["market", "ticker", "date"]].equals(df[KEY_COLS]):
            return m["excluded"].to_numpy(bool)
    events = quarantine.load_quarantine_events()
    mask, _ = quarantine.exclusion_mask(df[KEY_COLS].reset_index(drop=True), events)
    return mask


def market_view(df: pd.DataFrame, markets=("USD", "CAD")):
    """Yield (market, sub-frame) with a reset positional index, per market."""
    for mkt in markets:
        sub = df[df["market"] == mkt].reset_index(drop=True)
        if len(sub):
            yield mkt, sub


def fold_splits(
    df: pd.DataFrame,
    purge: int | None = None,
    folds_path: Path = FOLDS_PATH,
    embargo: int | None = None,
    t1: np.ndarray | None = None,
) -> list[tuple[dict, np.ndarray, np.ndarray, np.ndarray]]:
    """Return [(fold_meta, train_idx, val_idx, test_idx)] with calendar purge/embargo.

    Indices are positional into `df` (which must be one market, one row per date).
    Purge = `purge` bars (default settings.modeling.purge_bars) removed before the
    validation and test windows; embargo uses the same length by default.

    `t1` (optional, aligned to `df`) is each row's label end date. When given, a
    train row is kept only if t1 < the validation start date and a val row only if
    t1 < the test start date; NaT t1 rows are dropped. This closes the leak where a
    gappy ticker's label window reaches past a bar-counted purge boundary.
    """
    p = purge_bars() if purge is None else int(purge)
    e = p if embargo is None else int(embargo)
    udates = np.sort(df["date"].unique())
    di = np.searchsorted(udates, df["date"].to_numpy())
    folds = json.loads(Path(folds_path).read_text())["folds"]
    if t1 is not None and np.asarray(t1).shape[0] != len(df):
        raise ValueError("t1 must be aligned to df")

    def idx(ts, side="left"):
        return int(np.searchsorted(udates, np.datetime64(pd.Timestamp(ts)), side=side))

    out = []
    for f in folds:
        tr_lo = idx(f["train_start"])
        tr_hi = min(idx(f["train_end"], "right") - 1, idx(f["val"][0]) - 1 - p)
        va_lo = idx(f["val"][0])
        va_hi = min(idx(f["val"][1], "right") - 1, idx(f["test"][0]) - 1 - e)
        te_lo = idx(f["test"][0])
        te_hi = idx(f["test"][1], "right") - 1
        m_tr = (di >= tr_lo) & (di <= tr_hi)
        m_va = (di >= va_lo) & (di <= va_hi)
        m_te = (di >= te_lo) & (di <= te_hi)
        n_dropped_t1 = 0
        if t1 is not None:
            t1v = np.asarray(t1)
            va_cut = udates[va_lo] if va_lo < len(udates) else None
            te_cut = udates[te_lo] if te_lo < len(udates) else None
            keep_tr = (t1v < va_cut) if va_cut is not None else ~pd.isna(t1v)
            keep_va = (t1v < te_cut) if te_cut is not None else ~pd.isna(t1v)
            n_dropped_t1 = int((m_tr & ~keep_tr).sum() + (m_va & ~keep_va).sum())
            m_tr &= keep_tr
            m_va &= keep_va
        meta = {"fold": f["fold"], "purge": p, "embargo": e,
                "tr_hi": tr_hi, "va_lo": va_lo, "te_lo": te_lo, "n_dropped_t1": n_dropped_t1,
                "n_train": int(m_tr.sum()), "n_val": int(m_va.sum()), "n_test": int(m_te.sum())}
        out.append((meta, np.flatnonzero(m_tr), np.flatnonzero(m_va), np.flatnonzero(m_te)))
    return out
