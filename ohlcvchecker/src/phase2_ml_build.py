#!/usr/bin/env python3
"""P2-ML full-universe target store (Phase 2 restart, 2026-12-03).

Pass 1: per (market, ticker) clean bars -> targets.symbol_targets -> per-symbol parquet
        data/processed/interim/p2ml/targets/market=M/symbol=T.parquet  (checkpointed: skip if present; tmp+rename)
Pass 2: per market, cross-sectional labels (xs_rank_N, qb_N) over (market, date) from the fwd_ret_N columns
        -> data/processed/interim/p2ml/xs_M.parquet
Raw OHLCV is read-only. Features are not touched. Resumable: rerun to continue after an interruption.
"""
from __future__ import annotations

import glob
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import targets as T  # noqa: E402
from phase2_features import clean_frame  # noqa: E402

CFG = yaml.safe_load(open(ROOT / "config/settings.yaml"))
PROC = Path(os.path.expanduser(CFG["paths"]["processed_dir"]))
OUT = PROC / "interim" / "p2ml"
TDIR = OUT / "targets"
HZ = list(T.HORIZONS)


def build_symbol(mkt: str, tk: str, src: str):
    dst = TDIR / f"market={mkt}" / f"symbol={tk}.parquet"
    if dst.exists():
        return "skip"
    dst.parent.mkdir(parents=True, exist_ok=True)
    raw = pq.read_table(src, columns=["date", "open", "high", "low", "close", "volume", "ok"]).to_pandas()
    cl = clean_frame(raw)
    if len(cl) < CFG["data"]["min_history_bars"]:
        return "short"
    cl["date"] = pd.to_datetime(cl["date"])
    tg = T.symbol_targets(cl)
    tg.insert(0, "ticker", tk)
    tg.insert(0, "market", mkt)
    tmp = dst.with_suffix(".tmp")
    pq.write_table(pa.Table.from_pandas(tg, preserve_index=False), tmp, compression="zstd")
    os.replace(tmp, dst)
    return "ok"


def cross_section(mkt: str):
    files = sorted(glob.glob(str(TDIR / f"market={mkt}" / "symbol=*.parquet")))
    cols = ["market", "ticker", "date"] + [f"fwd_ret_{N}" for N in HZ]
    frames = [pd.read_parquet(f, columns=cols) for f in files]
    long = pd.concat(frames, ignore_index=True)
    T.add_cross_section(long)
    keep = ["market", "ticker", "date"] + [f"{p}_{N}" for N in HZ for p in ("xs_rank", "qb")]
    out = long[keep].copy()
    out["date"] = pd.to_datetime(out["date"])
    tmp = OUT / f"xs_{mkt}.tmp"
    out.to_parquet(tmp, compression="zstd", index=False)
    os.replace(tmp, OUT / f"xs_{mkt}.parquet")
    return len(out), long.attrs.get("boundary_ties", {})


def main():
    t0 = time.time()
    stats = {}
    for mkt in ["USD", "CAD"]:
        cnt = {"ok": 0, "skip": 0, "short": 0}
        for src in sorted(glob.glob(str(PROC / f"market={mkt}" / "symbol=*.parquet"))):
            tk = Path(src).stem.split("=", 1)[1]
            cnt[build_symbol(mkt, tk, src)] += 1
        print(f"{mkt} pass1 {cnt} elapsed {time.time()-t0:.0f}s", flush=True)
        stats[mkt] = cnt
    for mkt in ["USD", "CAD"]:
        n, ties = cross_section(mkt)
        print(f"{mkt} xs rows {n:,} boundary ties {ties} elapsed {time.time()-t0:.0f}s", flush=True)
        stats[f"{mkt}_xs_rows"] = n
    print("DONE", stats, flush=True)


if __name__ == "__main__":
    main()
