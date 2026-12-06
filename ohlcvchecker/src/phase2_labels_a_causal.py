"""Phase 2 close-out (2026-11-26): causal rebuild of Target A labels.

Replaces the leaky lbl_a{R}_dir (full-sample pivot compression, see
reports/02_causality_probe_ab.md P3). New definition, per bar t and scale R in {34,45,55}:

  lbl_ca{R}_dir  = direction of the most recent pivot CONFIRMED at or before t
                   (pivot at ci confirmed at ci+R): +1 if that pivot is a low (up leg in
                   progress), -1 if a high. No compression, no later pivots used.
                   If a high and a low are confirmed on the same bar, the high is kept
                   (same rule as strict_alternation: the later-listed low is dropped).
  lbl_ca{R}_t1   = confirmation date of the NEXT pivot confirmed after t (the causal end of
                   the current leg). Event purge key: NaT when no later pivot is confirmed.

This is a nowcast of the causal swing state, not a forecast. Whether it is predictable
from past features is what the A gate measures. Rows exist for every bar after the
first confirmed pivot; dir is NaN before that.

Output: data/processed/interim/labels_a_causal/market=M/symbol=S.parquet
Usage:  .venv/bin/python src/phase2_labels_a_causal.py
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
from phase1_metrics import pivot_flags  # noqa: E402
from phase2_features import MINB, clean_frame  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
OUT_DIR = f"{PROC}/interim/labels_a_causal"
RS = [34, 45, 55]


def causal_events(h, l, R):
    """ev[t] = +1 (low confirmed at t), -1 (high confirmed at t), 0 otherwise."""
    n = len(h)
    f_hi = pivot_flags(h, True, R)
    f_lo = pivot_flags(l, False, R)
    ev = np.zeros(n, np.int8)
    for ci in np.flatnonzero(f_hi | f_lo):
        conf = ci + R
        if conf < n:
            ev[conf] = -1 if f_hi[ci] else 1  # high wins a same-bar tie
    return ev


def symbol_labels(df):
    h = df["high"].to_numpy(np.float64)
    l = df["low"].to_numpy(np.float64)
    dates = pd.to_datetime(df["date"]).to_numpy()
    n = len(df)
    out = {"date": dates}
    ar = np.arange(n)
    for R in RS:
        ev = causal_events(h, l, R)
        last = np.maximum.accumulate(np.where(ev != 0, ar, -1))
        state = np.where(last >= 0, ev[np.maximum(last, 0)], 0).astype(np.float32)
        state[last < 0] = np.nan
        # next event strictly after t
        nxt_incl = np.minimum.accumulate(np.where(ev != 0, ar, n)[::-1])[::-1]
        nxt = np.r_[nxt_incl[1:], n]
        t1 = np.full(n, np.datetime64("NaT"), dtype="datetime64[ns]")
        ok = nxt < n
        t1[ok] = dates[nxt[ok]]
        out[f"lbl_ca{R}_dir"] = state
        out[f"lbl_ca{R}_t1"] = t1
    return pd.DataFrame(out)


def main():
    t0 = time.time()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    n_sym = 0
    for f in files:
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        df = clean_frame(pq.read_table(f).to_pandas())
        if len(df) < MINB:  # same gate as features build
            continue
        lab = symbol_labels(df)
        dest = f"{OUT_DIR}/market={mkt}/symbol={sym}.parquet"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        pq.write_table(pa.Table.from_pandas(lab, preserve_index=False), dest + ".tmp", compression="zstd")
        os.replace(dest + ".tmp", dest)
        n_sym += 1
    print(f"causal A labels: symbols={n_sym} {time.time() - t0:.0f}s -> {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
