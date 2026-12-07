"""Phase 2 WI-10: collinearity prune (train <= 2015 sample) and compaction into features.parquet.

Kept set: the ratified interim/prune_v2.json list (default). `--greedy` runs the diagnostic
greedy prune instead; its output is NOT the stored set (it kept 101 of 175 on 2026-11-27).
Greedy prune: |Spearman| >= 0.90 on a ~300k-row sample of bars dated <= 2015-12-31, which is the
earliest fold's training set and a subset of every later fold's training set (leak-free for all
folds). Greedy keep: features ordered by window ascending then family; a feature is dropped if its
|rho| with any already-kept feature is >= 0.90. Metafeatures are not pruned.

Compaction: one row group per symbol in data/processed/features.parquet with
  keys (market, ticker, date), t1_date (latest forward bar any Phase-2 C or A label touches),
  kept features, metafeatures (wd/mwf display-only), cross-sectional same-date ranks of key
  features (added in a second streaming pass), all lbl_* outcome columns (no noise_* columns).
Usage: .venv/bin/python src/phase2_compact.py
"""
import glob
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

sys.path.insert(0, os.path.dirname(__file__))
from phase2_features import PROC, FULL_DIR, clean_frame, MANIFEST  # noqa: E402

META_DIR = f"{PROC}/interim/meta"
LABC = f"{PROC}/interim/labels_c"
LABA = f"{PROC}/interim/labels_a"
ZONE = f"{PROC}/interim/zone_entry_h70120"
OUT = f"{PROC}/features.parquet"
PRUNE_LOG = f"{PROC}/interim/prune_log.json"
PRUNE_V2 = f"{PROC}/interim/prune_v2.json"
R_SET = [34, 45, 55]
XS_KEYS = ["rvol_21", "natr_21", "don_pos_55", "cmf_21", "ret1", "rsi_13", "heat_21", "sma_ratio_55"]
FAM_ORDER = {"bar": 0, "trend": 1, "momentum": 2, "volatility": 3, "location": 4, "volume": 5,
             "liquidity": 6, "heat": 7, "rank": 8}
TRAIN_END = np.datetime64("2015-12-31")
RHO_MAX = 0.90
SAMPLE_ROWS = 300_000


def feature_names():
    man = yaml.safe_load(open(MANIFEST))
    return man


def prune(man):
    names = [m["name"] for m in man]
    fam = {m["name"]: m["family"] for m in man}
    win = {m["name"]: m["window"] for m in man}
    rng = np.random.default_rng(20260124)
    parts = sorted(glob.glob(f"{FULL_DIR}/market=*/symbol=*.parquet"))
    frames = []
    total_train = 0
    for p in parts:
        t = pq.read_table(p, columns=["date"] + names)
        d = t.column("date").to_numpy()
        mask = d <= TRAIN_END
        total_train += int(mask.sum())
        frames.append((p, mask))
    rate = min(1.0, SAMPLE_ROWS / max(total_train, 1))
    X = []
    for p, mask in frames:
        t = pq.read_table(p, columns=names).to_pandas()
        keep = mask & (rng.random(len(mask)) < rate)
        if keep.any():
            X.append(t.loc[keep].to_numpy(np.float64))
    X = np.vstack(X)
    med = np.nanmedian(X, axis=0)
    inds = np.where(np.isnan(X))
    X[inds] = np.take(med, inds[1])
    R = pd.DataFrame(X, columns=names).rank(pct=True).to_numpy()
    R = np.nan_to_num(R - R.mean(0))
    C = np.corrcoef(R, rowvar=False)
    order = sorted(names, key=lambda n: (win[n], FAM_ORDER.get(fam[n], 99), n))
    idx = {n: i for i, n in enumerate(names)}
    kept, dropped = [], []
    for n in order:
        if not kept:
            kept.append(n)
            continue
        j = [idx[k] for k in kept]
        rho = np.abs(C[idx[n], j])
        k = int(np.argmax(rho))
        if rho[k] >= RHO_MAX:
            dropped.append({"feature": n, "partner": kept[k], "abs_rho": float(rho[k])})
        else:
            kept.append(n)
    log = {"sample_rows": int(len(X)), "train_rows_total": int(total_train), "rho_max": RHO_MAX,
           "n_candidates": len(names), "n_kept": len(kept), "dropped": dropped, "kept": kept}
    os.makedirs(os.path.dirname(PRUNE_LOG), exist_ok=True)
    json.dump(log, open(PRUNE_LOG, "w"), indent=1)
    return kept


def label_cols(df):
    return [c for c in df.columns if c.startswith("lbl_")]


def build_symbol_table(mkt, sym, kept):
    """Assemble one symbol's compacted rows (aligned to the features parts)."""
    fp = f"{FULL_DIR}/market={mkt}/symbol={sym}.parquet"
    feat = pq.read_table(fp).to_pandas()
    n = len(feat)
    dates = pd.to_datetime(feat["date"]).to_numpy().astype("datetime64[ns]")
    out = {"market": feat["market"].to_numpy(), "ticker": feat["ticker"].to_numpy(), "date": dates}
    for c in kept:
        out[c] = feat[c].to_numpy(np.float32)
    meta = pq.read_table(f"{META_DIR}/market={mkt}/symbol={sym}.parquet").to_pandas()
    assert len(meta) == n, f"meta rows {len(meta)} != features {n} for {mkt}/{sym}"
    for c in ["vol_reg", "trd_reg", "rvol_hi", "gap_day", "atr_gap", "mkt_usd", "mwf", "wd"]:
        out[c] = meta[c].to_numpy()
    lab = pq.read_table(f"{LABC}/market={mkt}/symbol={sym}.parquet").to_pandas()
    assert len(lab) == n, f"labels rows {len(lab)} != features {n} for {mkt}/{sym}"
    t1 = np.full(n, np.datetime64("NaT"), dtype="datetime64[ns]")
    res_cols = [c for c in lab.columns if c.startswith("lbl_") and "_res_" in c]
    idx = np.arange(n)
    best = np.full(n, -1, dtype=np.int64)
    for c in res_cols:
        r = lab[c].to_numpy(float)
        ok = np.isfinite(r)
        cand = np.where(ok, idx + np.nan_to_num(r).astype(np.int64), -1)
        best = np.maximum(best, cand)
    valid = (best >= 0) & (best < n)
    t1[valid] = dates[best[valid]]
    for c in lab.columns:
        if c.startswith("lbl_") and "_res_" not in c and c not in ("lbl_mfe_dummy",):
            out[c] = lab[c].to_numpy(np.float32) if c != "lbl_c_t1" else lab[c].to_numpy()
    for R in R_SET:
        la = pq.read_table(f"{LABA}/market={mkt}/symbol={sym}.parquet").to_pandas() if os.path.exists(
            f"{LABA}/market={mkt}/symbol={sym}.parquet") else None
        dir_a = np.full(n, np.nan, np.float32)
        atr_a = np.full(n, np.nan, np.float32)
        t1_a = np.full(n, np.datetime64("NaT"), dtype="datetime64[ns]")
        if la is not None:
            s = la[la["R"] == R]
            if len(s):
                pos = pd.Index(dates).get_indexer(pd.to_datetime(s["date"]).to_numpy())
                good = pos >= 0
                dir_a[pos[good]] = s["dir"].to_numpy(np.float32)[good]
                atr_a[pos[good]] = s["atr_chg"].to_numpy(np.float32)[good]
                t1s = pd.to_datetime(s["t1"]).to_numpy()
                t1_a[pos[good]] = t1s[good]
                vt = t1_a[~np.isnat(t1_a)]
                # leg t1 folds into the row's purge horizon
                cur = t1[:]
                for i in pos[good]:
                    if np.isnat(cur[i]) or t1_a[i] > cur[i]:
                        cur[i] = t1_a[i]
                t1 = cur
        out[f"lbl_a{R}_dir"] = dir_a
        out[f"lbl_a{R}_atr"] = atr_a
        out[f"lbl_a{R}_t1"] = t1_a
    # t1_date kept: event-based purge key for Target A (label metadata, never a feature).
    # z20 removed 2026-11-25 (zone-derived, not in prune-v2 kept list; handover item 6).
    out["t1_date"] = t1
    return pd.DataFrame(out)


def ratified_kept(man):
    """Ratified kept set = interim/prune_v2.json (pairwise-complete prune, accepted 2026-11-25;
    rvol_55_rk55 drop 2026-11-26). The store must hold exactly the features the screen gated on."""
    kept_set = set(json.load(open(PRUNE_V2))["kept"])
    names = [m["name"] for m in man]
    missing = sorted(kept_set - set(names))
    if missing:
        raise ValueError(f"ratified kept features missing from manifest: {missing}")
    return [n for n in names if n in kept_set]


def main():
    t0 = time.time()
    man = feature_names()
    if "--greedy" in sys.argv:  # diagnostic only: the greedy prune is NOT the ratified set
        kept = prune(man)
        print(f"greedy prune (diagnostic): candidates={len(man)} kept={len(kept)}", flush=True)
    else:
        kept = ratified_kept(man)
    print(f"kept features={len(kept)} ({time.time() - t0:.0f}s)", flush=True)
    tmp = OUT + ".tmp"
    writer = None
    n_rows = 0
    schema_cols = None
    for f in sorted(glob.glob(f"{FULL_DIR}/market=*/symbol=*.parquet")):
        mkt = f.split("market=")[1].split("/")[0]
        sym = f.split("symbol=")[1][:-8]
        if not os.path.exists(f"{META_DIR}/market={mkt}/symbol={sym}.parquet"):
            continue
        df = build_symbol_table(mkt, sym, kept)
        tbl = pa.Table.from_pandas(df, preserve_index=False)
        if writer is None:
            writer = pq.ParquetWriter(tmp, tbl.schema, compression="zstd")
            schema_cols = list(df.columns)
            ref_schema = tbl.schema
        tbl = tbl.cast(ref_schema)  # fails loudly if a symbol's columns or types differ
        writer.write_table(tbl)  # one row group per symbol
        n_rows += len(df)
    writer.close()
    os.replace(tmp, OUT)
    print(f"compacted rows={n_rows:,} cols={len(schema_cols)} ({time.time() - t0:.0f}s)", flush=True)
    add_xs_ranks(kept)


def add_xs_ranks(kept):
    """Second pass: same-date cross-sectional percentile ranks of key features (date t only)."""
    keys = [k for k in XS_KEYS if k in kept]
    dates_all, cols = [], {k: [] for k in keys}
    pf = pq.ParquetFile(OUT)
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg, columns=["date"] + keys).to_pandas()
        dates_all.append(t["date"].to_numpy())
        for k in keys:
            cols[k].append(t[k].to_numpy(np.float32))
    d = pd.Series(np.concatenate(dates_all))
    rk = {}
    for k in keys:
        s = pd.Series(np.concatenate(cols[k]))
        rk[f"xs_{k}"] = s.groupby(d).rank(pct=True).to_numpy(np.float32)
    tmp = OUT + ".xs.tmp"
    writer = None
    off = 0
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg)
        m = t.num_rows
        for name, arr in rk.items():
            t = t.append_column(name, pa.array(arr[off:off + m]))
        off += m
        if writer is None:
            writer = pq.ParquetWriter(tmp, t.schema, compression="zstd")
        writer.write_table(t)
    writer.close()
    os.replace(tmp, OUT)
    print(f"xs ranks added: {[f'xs_{k}' for k in keys]}", flush=True)


if __name__ == "__main__":
    main()
