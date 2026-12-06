"""Phase 2 close-out (2026-11-26): Target B volatility-bucket control.

Question: do B survivors survive once volatility level is held fixed? (handover Next step 2)
Control: every kept feature x is replaced by its rank WITHIN (date, natr_34 quintile), so
cross-bucket (volatility-level) variation is removed and only within-bucket ordering remains.
The B gate (lbl_o_mfe_{70,90,120}_3, same fold/BH/ceiling/sign rules) is then rerun.
Interpretation: if global survivors collapse, B is a volatility proxy.

Outputs: data/processed/viz_prep/phase2_screen_b_volctrl.json, reports/phase2_screen_summary_b_volctrl.csv
Usage  : .venv/bin/python src/phase2_screen_b_volctrl.py
"""
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import phase2_screen_ab as ab  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
BUCKET_FEAT = "natr_34"
N_BUCKETS = 5


def bucket_rank_loader(orig_load):
    def load():
        B = orig_load()
        t, di, feats = B["t"], B["di"], B["feats"]
        if BUCKET_FEAT in t.columns:
            vol_pct = pd.Series(t[BUCKET_FEAT].to_numpy(np.float64)).groupby(di).rank(pct=True).to_numpy()
            bucket = np.floor(vol_pct * N_BUCKETS).clip(0, N_BUCKETS - 1)
            key = np.where(np.isfinite(vol_pct), di * N_BUCKETS + bucket, -1).astype(np.float64)
        else:
            raise SystemExit(f"{BUCKET_FEAT} missing")
        key_s = pd.Series(key)
        for f in feats:
            if f in t.columns:
                t[f] = pd.Series(t[f].to_numpy(np.float64)).groupby(key_s).rank(pct=True).to_numpy().astype(np.float32)
        B["t"] = t
        return B
    return load


def main():
    t0 = time.time()
    ab.TA = []      # B-only control: no A labels in this run
    ab.T1A = []
    ab.CKPT = f"{PROC}/interim/ic_series_b_volctrl"
    ab.OUT = f"{PROC}/viz_prep/phase2_screen_b_volctrl.json"
    ab.OUT_CSV = f"{ROOT}/reports/phase2_screen_summary_b_volctrl.csv"
    ab.load_base = bucket_rank_loader(ab.load_base)
    ab.main()
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
