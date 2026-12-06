"""Verify the rebuilt features.parquet (ret1 raw-sequence fix, 2026-11-27).

Checks:
  1. Row keys (market, ticker, date) identical to the archived pre-fix store.
  2. ret1 equals the raw close-to-close return (previous raw session, ok=False bars included)
     on every kept row whose previous raw bar has a positive close. Max abs error reported.
  3. Count of |ret1| > 0.5 on kept rows, now vs archived (pre-fix) store.
  4. Jumps next to flagged bars are reported, not asserted to be zero: after the fix ret1 is the raw
     one-session return, so a large move beside a flagged bar is a real raw move (or a raw bad print).
  5. Feature columns in the store equal the ratified kept set (interim/prune_v2.json).
Usage: .venv/bin/python scripts/verify_features_rebuild.py
"""
import glob
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
ARCH = PROC / "archive" / "rebuild_pre_ret1_fix_2026_11_27" / "features.parquet"
NEW = PROC / "features.parquet"


def raw_ret_and_flag(mkt, tkr):
    """Per kept row: raw prev-session return and whether the raw prev bar is ok=False."""
    r = pq.read_table(PROC / f"market={mkt}" / f"symbol={tkr}.parquet").to_pandas()
    r = r.sort_values("date").reset_index(drop=True)
    pos = (r[["open", "high", "low", "close"]] > 0).all(axis=1)
    c = r["close"].where(pos)
    ret = c / c.shift(1) - 1
    prev_flag = (~r["ok"].astype(bool)).shift(1, fill_value=False)
    kept = (r["ok"].astype(bool) & pos).to_numpy()
    out = pd.DataFrame({"date": pd.to_datetime(r["date"])[kept].to_numpy(),
                        "raw_ret": ret[kept].to_numpy(),
                        "prev_flagged": prev_flag[kept].to_numpy()})
    return out


def main():
    new = pq.read_table(NEW, columns=["market", "ticker", "date", "ret1"]).to_pandas()
    new["date"] = pd.to_datetime(new["date"])
    old = pq.read_table(ARCH, columns=["market", "ticker", "date", "ret1"]).to_pandas()
    old["date"] = pd.to_datetime(old["date"])
    print(f"rows new={len(new):,} old={len(old):,}")
    k_new = new[["market", "ticker", "date"]].sort_values(["market", "ticker", "date"]).reset_index(drop=True)
    k_old = old[["market", "ticker", "date"]].sort_values(["market", "ticker", "date"]).reset_index(drop=True)
    print("keys identical:", k_new.equals(k_old))

    max_err, n_chk, n_flag_new, n_flag_bad = 0.0, 0, 0, 0
    stats_new_jumps = 0
    for (mkt, tkr), g in new.groupby(["market", "ticker"], sort=False):
        raw = raw_ret_and_flag(mkt, tkr)
        m = g[["date", "ret1"]].merge(raw, on="date", how="left")
        ok = m["raw_ret"].notna() & m["ret1"].notna()
        err = (m.loc[ok, "ret1"] - m.loc[ok, "raw_ret"]).abs()
        if len(err):
            max_err = max(max_err, float(err.max()))
        n_chk += int(ok.sum())
        stats_new_jumps += int((m["ret1"].abs() > 0.5).sum())
        n_flag_bad += int((m["prev_flagged"] & (m["ret1"].abs() > 0.5)).sum())
    print(f"ret1 vs raw: rows checked={n_chk:,} max abs err={max_err:.2e}")
    print(f"|ret1|>0.5 on kept rows: new={stats_new_jumps}")
    print(f"|ret1|>0.5 on rows whose prior raw bar is ok=False: new={n_flag_bad}")

    old_jumps = int((old["ret1"].abs() > 0.5).sum())
    print(f"|ret1|>0.5 archived (pre-fix) store: {old_jumps}")

    import json
    import yaml
    names = {m["name"] for m in yaml.safe_load(open(PROC / "interim" / "feature_manifest.yaml"))}
    cols = set(pq.read_schema(NEW).names)
    store_feats = cols & names
    ratified = set(json.load(open(PROC / "interim" / "prune_v2.json"))["kept"])
    print(f"store feature columns={len(store_feats)} ratified kept={len(ratified)} "
          f"equal={store_feats == ratified}")
    print(f"store-only={sorted(store_feats - ratified)} ratified-missing={sorted(ratified - store_feats)}")


if __name__ == "__main__":
    main()
