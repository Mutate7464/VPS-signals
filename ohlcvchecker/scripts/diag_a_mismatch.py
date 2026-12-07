"""Diagnose Target A label vs causal pivot state mismatches (one symbol, one R).

Usage: .venv/bin/python scripts/diag_a_mismatch.py MKT SYM R
Prints, for the first mismatched label row: the label leg (i_start, i_end, dir), the
flagged pivots that sit inside the leg (index, type, confirm bar), and the causal state
at the mismatched bar, so the superseding pivot can be seen.
"""
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
sys.path.insert(0, f"{ROOT}/src")
from phase1_metrics import pivot_flags  # noqa: E402
from phase2_features import clean_frame  # noqa: E402
from probe_causality_ab import causal_dir  # noqa: E402

mkt, sym, R = sys.argv[1], sys.argv[2], int(sys.argv[3])
PROC = f"{ROOT}/data/processed"
df = clean_frame(pq.read_table(f"{PROC}/market={mkt}/symbol={sym}.parquet").to_pandas())
h, l, c = (df[k].to_numpy(np.float64) for k in ("high", "low", "close"))
dates = pd.to_datetime(df["date"]).to_numpy()
la = pq.read_table(f"{PROC}/interim/labels_a/market={mkt}/symbol={sym}.parquet").to_pandas()
la = la[la["R"] == R].reset_index(drop=True)
st = causal_dir(h, l, c, R)
pos = np.searchsorted(dates, la["date"].to_numpy())
bad = np.flatnonzero(st[pos] != la["dir"].to_numpy())
print(f"{mkt}/{sym} R={R}: rows={len(la)} mismatches={len(bad)}")
if not len(bad):
    sys.exit(0)
i = bad[0]
t = pos[i]
leg_dir = int(la["dir"].iloc[i])
k = int(la["k"].iloc[i])
i_start = t - k
t1 = pd.Timestamp(la["t1"].iloc[i]).date()
print(f"first mismatch: bar t={t} date={pd.Timestamp(dates[t]).date()} label_dir={leg_dir} causal={int(st[t])} "
      f"k={k} i_start={i_start} ({pd.Timestamp(dates[i_start]).date()}) t1={t1}")
fh, fl = pivot_flags(h, True, R), pivot_flags(l, False, R)
for j in range(i_start, t + R + 1):
    if fh[j] or fl[j]:
        typ = "HIGH" if fh[j] else "LOW"
        print(f"  pivot idx={j} date={pd.Timestamp(dates[j]).date()} type={typ} "
              f"price={h[j] if fh[j] else l[j]:.4f} confirmed_at={j + R} ({pd.Timestamp(dates[j + R]).date()})")
