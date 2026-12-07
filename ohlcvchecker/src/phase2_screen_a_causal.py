"""Phase 2 close-out (2026-11-26): Target A gate on CAUSAL labels, with mutant controls.

Reuses the screen-ab gate (phase2_screen_ab.main / process_feature / fold stats) but:
  * labels: lbl_ca{R}_dir / lbl_ca{R}_t1 from data/processed/interim/labels_a_causal (src/phase2_labels_a_causal.py)
  * features: the 92 kept features (rvol_55_rk55 dropped 2026-11-26 by pair rule)
  * mutant controls (must survive the gate, or the gate is broken):
      mut_old_dir     = legacy lbl_a34_dir (full-sample compression, reads later pivots)
      mut_ret1_next   = ret1 of bar t+1 (reads the next bar)
  * Case 'all' rows, purge by causal t1 < fold purge_cutoff, HAC lag 55, same BH/ceiling/sign rules.
Outputs: data/processed/viz_prep/phase2_screen_a_causal.json, reports/phase2_screen_summary_a_causal.csv
Checkpoints: data/processed/interim/ic_series_a_causal/

Usage: .venv/bin/python src/phase2_screen_a_causal.py
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
import phase2_screen_ab as ab  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
LAB = f"{PROC}/interim/labels_a_causal"
RS = [34, 45, 55]
TA_C = [f"lbl_ca{r}_dir" for r in RS]
T1_C = [f"lbl_ca{r}_t1" for r in RS]
MUTANTS = ["mut_old_dir", "mut_ret1_next"]


def load_base_causal():
    prune = json.load(open(ab.PRUNE))
    feats = prune["kept"]
    schema = pq.read_schema(ab.FEAT).names
    base_cols = ["market", "ticker", "date", "ret1", "lbl_a34_dir"] + ab.TB
    in_file = [f for f in feats if f in schema and f not in base_cols]
    missing = [f for f in feats if f not in schema]
    t = pq.read_table(ab.FEAT, columns=base_cols + in_file).to_pandas()
    if missing:
        frames = []
        for p in sorted(glob.glob(f"{PROC}/interim/features/market=*/symbol=*.parquet")):
            mkt = p.split("market=")[1].split("/")[0]
            sym = p.split("symbol=")[1].split(".parquet")[0]
            pt = pq.read_table(p, columns=["date"] + missing).to_pandas()
            pt["market"], pt["ticker"] = mkt, sym
            frames.append(pt)
        pm = pd.concat(frames, ignore_index=True)
        t = t.merge(pm, on=["market", "ticker", "date"], how="left", validate="one_to_one")
    t["_sym"] = t["market"].astype(str) + "|" + t["ticker"].astype(str)
    order = np.lexsort((t["date"].to_numpy(), t["_sym"].to_numpy()))
    t = t.iloc[order].reset_index(drop=True)

    # causal labels (join on keys; features rows are the base)
    labs = []
    for p in sorted(glob.glob(f"{LAB}/market=*/symbol=*.parquet")):
        mkt = p.split("market=")[1].split("/")[0]
        sym = p.split("symbol=")[1].split(".parquet")[0]
        lt = pq.read_table(p).to_pandas()
        lt["market"], lt["ticker"] = mkt, sym
        labs.append(lt)
    lab = pd.concat(labs, ignore_index=True)
    t = t.merge(lab, on=["market", "ticker", "date"], how="left", validate="one_to_one")

    # mutants
    t["mut_old_dir"] = t["lbl_a34_dir"].astype(np.float32)
    t["mut_ret1_next"] = t.groupby("_sym")["ret1"].shift(-1).astype(np.float32)
    feats = feats + MUTANTS

    dates = t["date"].to_numpy()
    udates = np.unique(dates)
    di = np.searchsorted(udates, dates).astype(np.int32)
    sym = pd.factorize(t["_sym"])[0].astype(np.int32)
    N = len(t)
    seg_start = np.r_[0, np.flatnonzero(np.diff(sym)) + 1]
    seg_end = np.r_[seg_start[1:], N]
    labels_b = {c: t[c].to_numpy(np.float32) for c in ab.TB}
    labels_a = {c: np.where(np.isfinite(t[c].to_numpy(np.float64)),
                            (t[c].to_numpy(np.float64) > 0).astype(np.float32), np.nan).astype(np.float32)
                for c in TA_C}
    t1 = {c: pd.to_datetime(t[c]).to_numpy() for c in T1_C}
    return {"t": t, "feats": feats, "udates": udates, "di": di,
            "seg_start": seg_start, "seg_end": seg_end, "N": N, "labels_b": labels_b,
            "labels_a": labels_a, "t1": t1, "missing": missing}


def main():
    ab.TA = TA_C
    ab.T1A = T1_C
    ab.CKPT = f"{PROC}/interim/ic_series_a_causal"
    ab.OUT = f"{PROC}/viz_prep/phase2_screen_a_causal.json"
    ab.OUT_CSV = f"{ROOT}/reports/phase2_screen_summary_a_causal.csv"
    ab.load_base = load_base_causal
    ab.main()


if __name__ == "__main__":
    main()
