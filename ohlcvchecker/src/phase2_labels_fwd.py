"""Phase 2 close-out extension (2026-11-26): forward Target A labels, two options.

Built on the causal A state (lbl_ca{R}_dir, src/phase2_labels_a_causal.py). Per bar t, horizon H
in {70, 90, 120} (bars; same H as the C/B targets):

  Option 1 (persistence), R in {34, 45, 55}:
    lbl_fp{R}_{H}     = 1 if lbl_ca{R}_dir[t+H] == lbl_ca{R}_dir[t], else 0. NaN if either state is
                        NaN or t+H is beyond the symbol's last bar.
    lbl_fp{R}_{H}_t1  = date[t+H] (event end; event purge key). NaT when the label is NaN.

  Option 2 (forward price sign), H only:
    lbl_fs_{H}        = 1 if close[t+H] / open[t+1] - 1 > 0, else 0. Entry is open(t+1) (screen v2
                        convention). NaN if t+H is beyond the last bar or open[t+1] <= 0.
    lbl_fs_{H}_t1     = date[t+H].

Every label reads bars > t only through its own forward window. Features are not touched here.
Output: data/processed/interim/labels_fwd/market=M/symbol=S.parquet (one row per bar, same rows
as labels_a_causal; date-aligned and asserted).
Usage:  .venv/bin/python src/phase2_labels_fwd.py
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
from phase2_features import MINB, clean_frame  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
LAB_CAUSAL = f"{PROC}/interim/labels_a_causal"
OUT_DIR = f"{PROC}/interim/labels_fwd"
RS = [34, 45, 55]
HS = [70, 90, 120]


def fwd_labels(df, lab):
    """df: clean price frame (date, open, close). lab: causal A labels, same rows."""
    dates = pd.to_datetime(df["date"]).to_numpy()
    assert np.array_equal(dates, pd.to_datetime(lab["date"]).to_numpy()), "row/date mismatch"
    n = len(df)
    o = df["open"].to_numpy(np.float64)
    c = df["close"].to_numpy(np.float64)
    out = {"date": dates}
    for R in RS:
        s = lab[f"lbl_ca{R}_dir"].to_numpy(np.float64)
        for H in HS:
            y = np.full(n, np.nan, np.float32)
            t1 = np.full(n, np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
            if n > H:
                idx = np.arange(n - H)
                ok = np.isfinite(s[idx]) & np.isfinite(s[idx + H])
                yy = np.where(ok, (s[idx] == s[idx + H]).astype(np.float32), np.nan)
                y[idx] = yy
                t1[idx[ok]] = dates[idx[ok] + H]
            out[f"lbl_fp{R}_{H}"] = y
            out[f"lbl_fp{R}_{H}_t1"] = t1
    for H in HS:
        y = np.full(n, np.nan, np.float32)
        t1 = np.full(n, np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
        if n > H + 1:
            idx = np.arange(n - H - 1)
            entry = o[idx + 1]
            # entry = open[t+1]; exit = close[t+H]
            ok = np.isfinite(entry) & (entry > 0) & np.isfinite(c[idx + H])
            ret = c[idx + H] / entry - 1.0
            ok = ok & np.isfinite(ret)
            y[idx] = np.where(ok, (ret > 0).astype(np.float32), np.nan)
            t1[idx[ok]] = dates[idx[ok] + H]
        out[f"lbl_fs_{H}"] = y
        out[f"lbl_fs_{H}_t1"] = t1
    return pd.DataFrame(out)


def main():
    t0 = time.time()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    n_sym = 0
    for f in files:
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        cap = f"{LAB_CAUSAL}/market={mkt}/symbol={sym}.parquet"
        if not os.path.exists(cap):
            continue
        df = clean_frame(pq.read_table(f).to_pandas())
        if len(df) < MINB:
            continue
        lab = pq.read_table(cap).to_pandas()
        out = fwd_labels(df, lab)
        dest = f"{OUT_DIR}/market={mkt}/symbol={sym}.parquet"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        pq.write_table(pa.Table.from_pandas(out, preserve_index=False), dest + ".tmp", compression="zstd")
        os.replace(dest + ".tmp", dest)
        n_sym += 1
    print(f"forward A labels: symbols={n_sym} {time.time() - t0:.0f}s -> {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
