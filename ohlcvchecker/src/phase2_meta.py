"""Phase 2 WI-09: causal metafeatures per symbol (regimes, flags, display-only calendar).

Columns (all use bars <= t only):
  vol_reg   tercile of vol20 = mean(ATR14/close, 20) against EXPANDING cutoffs (data <= t). -1 warm-up
  trd_reg   close vs SMA100 with +/-2% band (1 up, -1 down, 0 flat); 0 during warm-up
  rvol_hi   1 if rvol_21 >= 1.5 (feature window 21 used; Phase-1 flag used rvol20)
  gap_day   1 if gap_atr > 0.5 (gap_atr = |Open_t - Close_{t-1}| / ATR14_t)
  atr_gap   = gap_atr
  mkt_usd   1 if USD
  wd, mwf   weekday (0=Mon) and Mon/Wed/Fri flag. DISPLAY ONLY, excluded from screening.
Cross-sectional same-date ranks are added in WI-10 (compaction), where all symbols are on one date.

Output: data/processed/interim/meta/market=M/symbol=S.parquet (rows align with features parts).
Usage: .venv/bin/python src/phase2_meta.py
"""
import glob
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
from phase1_metrics import atr14  # noqa: E402
from phase2_features import PROC, FULL_DIR, kept_with_prev  # noqa: E402

OUT_DIR = f"{PROC}/interim/meta"
DONE = f"{OUT_DIR}/_done.txt"


def meta_for(df, feat, prev_c=None):
    """df: kept frame (date, open, high, low, close, volume). feat: feature frame rows aligned to df.
    prev_c: raw-sequence prior-session close per kept row (see phase2_features.kept_with_prev)."""
    c = df["close"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    atr = atr14(h, l, c, prev_c=prev_c)
    atr = np.where(atr > 0, atr, np.nan)
    vol20 = pd.Series(atr / c).rolling(20, min_periods=10).mean()
    q1 = vol20.expanding(min_periods=10).quantile(1 / 3)
    q2 = vol20.expanding(min_periods=10).quantile(2 / 3)
    vol_reg = np.where(vol20.isna(), -1, np.where(vol20 <= q1, 0, np.where(vol20 <= q2, 1, 2))).astype(np.int8)
    sma100 = pd.Series(c).rolling(100, min_periods=50).mean().to_numpy()
    trd_reg = np.where(np.isnan(sma100), 0, np.where(c > sma100 * 1.02, 1, np.where(c < sma100 * 0.98, -1, 0))).astype(np.int8)
    rvol21 = feat["rvol_21"].to_numpy(float)
    gap = feat["gap_atr"].to_numpy(float)
    dates = pd.to_datetime(df["date"])
    wd = dates.dt.weekday.to_numpy().astype(np.int8)
    out = pd.DataFrame({
        "date": dates.to_numpy(),
        "vol_reg": vol_reg, "trd_reg": trd_reg,
        "rvol_hi": np.where(np.isnan(rvol21), 0, (rvol21 >= 1.5)).astype(np.int8),
        "gap_day": np.where(np.isnan(gap), 0, (gap > 0.5)).astype(np.int8),
        "atr_gap": gap.astype(np.float32),
        "wd": wd, "mwf": np.isin(wd, [0, 2, 4]).astype(np.int8),
    })
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    done = set(open(DONE).read().split()) if os.path.exists(DONE) else set()
    t0 = time.time()
    n_new = 0
    for f in sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet")):
        mkt = f.split("market=")[1].split("/")[0]
        sym = f.split("symbol=")[1][:-8]
        key = f"{mkt}/{sym}"
        if key in done:
            continue
        fp = f"{FULL_DIR}/market={mkt}/symbol={sym}.parquet"
        if not os.path.exists(fp):
            with open(DONE, "a") as fh:
                fh.write(key + "\n")
            continue
        df, prev_c, _ = kept_with_prev(pq.read_table(f).to_pandas())
        if len(df) < 250:
            with open(DONE, "a") as fh:
                fh.write(key + "\n")
            continue
        feat = pq.read_table(fp, columns=["rvol_21", "gap_atr"]).to_pandas()
        m = meta_for(df, feat, prev_c=prev_c)
        m.insert(0, "ticker", sym)
        m.insert(0, "market", mkt)
        m["mkt_usd"] = np.int8(1 if mkt == "USD" else 0)
        dest = f"{OUT_DIR}/market={mkt}/symbol={sym}.parquet"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        pq.write_table(pa.Table.from_pandas(m, preserve_index=False), dest + ".tmp", compression="zstd")
        os.replace(dest + ".tmp", dest)
        with open(DONE, "a") as fh:
            fh.write(key + "\n")
        n_new += 1
    print(f"meta symbols_written={n_new} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
