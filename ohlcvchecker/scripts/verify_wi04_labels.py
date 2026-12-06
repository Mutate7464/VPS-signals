"""WI-04 verification (ATR(t-1) normalisation): Target C barrier labels.

Independent recompute from processed prices for the first N symbols:
  - close-entry lbl_c_mfe_{H}_{U} == ((max high[t+1..t+H]) - close_t) / ATR14[t-1] >= U
    (exact-boundary float ties within 1e-6 ATR are tolerated)
  - hit <= mfe ; hit and floorfirst mutually exclusive ; samebar implies both touches ; res in 1..H
Usage: .venv/bin/python scripts/verify_wi04_labels.py --symbols 2000
"""
import argparse
import glob
import os
import sys

import numpy as np
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
sys.path.insert(0, f"{ROOT}/src")
from phase1_metrics import atr14  # noqa: E402

LABELS = f"{ROOT}/data/processed/interim/labels_c"
PROC = f"{ROOT}/data/processed"
LADDER = [3, 5, 8, 12]


def clean(f):
    import pandas as pd
    df = pq.read_table(f, columns=["date", "open", "high", "low", "close", "ok"]).to_pandas()
    df = df[df["ok"] == True]  # noqa: E712
    df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
    return df.sort_values("date").reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbols", type=int, default=5)
    args = ap.parse_args()
    fails, checked = [], 0
    for lf in sorted(glob.glob(f"{LABELS}/market=*/symbol=*.parquet"))[: args.symbols]:
        mk = lf.split("market=")[1].split("/")[0]
        sy = lf.split("symbol=")[1][:-8]
        L = pq.read_table(lf).to_pandas()
        df = clean(f"{PROC}/market={mk}/symbol={sy}.parquet")
        n = len(df)
        if len(L) != n:
            fails.append(f"{mk}/{sy}: row count {len(L)} != {n}")
            continue
        h, l, c = (df[k].to_numpy(float) for k in ("high", "low", "close"))
        atr = atr14(h, l, c)
        atr_prev = np.concatenate([[np.nan], np.where(atr > 0, atr, np.nan)[:-1]])
        for H in (70, 90, 120):
            m = n - H
            if m <= 0:
                continue
            sw_h = np.lib.stride_tricks.sliding_window_view(h[1:], H)[:m]
            mfe_pre = (sw_h.max(1) - c[:m]) / atr_prev[:m]
            for U in LADDER:
                lab = L[f"lbl_c_mfe_{H}_{U}"].to_numpy(float)[:m]
                ok = np.isfinite(mfe_pre) & ~np.isnan(lab)
                mism = ok & ((lab == 1) != (mfe_pre >= U))
                mism &= np.abs(mfe_pre - U) > 1e-6
                if mism.any():
                    fails.append(f"{mk}/{sy} mfe H{H} U{U}: {int(mism.sum())} mismatches")
                checked += int(ok.sum())
        for H in (70, 90, 120):
            for U in LADDER:
                hit = L[f"lbl_c_hit_{H}_{U}"].fillna(0).to_numpy()
                mf = L[f"lbl_c_mfe_{H}_{U}"].fillna(0).to_numpy()
                ff = L[f"lbl_c_floorfirst_{H}_{U}"].fillna(0).to_numpy()
                sb = L[f"lbl_c_samebar_{H}_{U}"].fillna(0).to_numpy()
                res = L[f"lbl_c_res_{H}_{U}"].dropna().to_numpy()
                if (hit > mf).any():
                    fails.append(f"{mk}/{sy} hit>mfe {H} U{U}")
                if ((hit + ff) > 1).any():
                    fails.append(f"{mk}/{sy} hit and floorfirst {H} U{U}")
                if ((sb > 0) & ((mf == 0) | (ff == 0))).any():
                    fails.append(f"{mk}/{sy} samebar invalid {H} U{U}")
                if not ((res >= 1) & (res <= H)).all():
                    fails.append(f"{mk}/{sy} res range {H} U{U}")
    print(f"checked_cells={checked:,}")
    print("FAILS:", fails[:10] if fails else "none")


if __name__ == "__main__":
    main()
