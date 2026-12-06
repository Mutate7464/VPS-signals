"""Phase 2 WI-04: Target C first-touch barrier labels at H = 70 / 90 / 120 bars.

Two entry conventions (current_issues decision: open(t+1) is the label primary,
close(t) is the baseline):
  c : base = close[t]
  o : base = open[t+1]   (tradable)
Forward window = bars t+1..t+H (daily high/low), ATR14 at t-1 (pre-event scale, since 2026-11-24).
Ladder (U_atr, F_atr): upper = base + U*ATR, floor = base - F*ATR.

Per (entry e, H, U) columns, all forward-only:
  lbl_{e}_mfe_{H}_{U}        1 if any high in window >= upper       (P(MFE>=U) baseline)
  lbl_{e}_hit_{H}_{U}        1 if upper touched strictly before floor (barrier win)
  lbl_{e}_floorfirst_{H}_{U} 1 if floor touched first, incl. same bar (conservative tie)
  lbl_{e}_samebar_{H}_{U}    1 if upper and floor both touched on one bar
  lbl_{e}_res_{H}_{U}        resolving bar offset k in 1..H (t1 = bar t+k); H if no touch
Per H: lbl_mfe100_{H} flag (close-based mfe_atr > 100, penny tail).
Rows with an incomplete window (last H bars of a symbol) are null.

One parquet per symbol under data/processed/interim/labels_c/market=M/symbol=S.parquet,
resumable via _done.txt. Usage: .venv/bin/python src/phase2_labels_c.py [--limit N]
"""
import argparse
import glob
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

sys.path.insert(0, os.path.dirname(__file__))
from phase1_metrics import atr14  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
MINB = CFG["data"]["min_history_bars"]
H_LIST = [70, 90, 120]
LADDER = [(3, 1.0), (5, 1.5), (8, 2.0), (12, 3.0)]
OUT_DIR = f"{PROC}/interim/labels_c"
DONE = f"{OUT_DIR}/_done.txt"


def symbol_labels(o, h, l, c):
    """dict column -> float32 array of length n (NaN = null)."""
    n = len(c)
    atr = atr14(h, l, c)
    atr = np.where(atr > 0, atr, np.nan)
    # Normalise by ATR(t-1): the signal bar's own range (e.g. a >50% event) must not inflate the scale.
    atr_prev = np.concatenate([[np.nan], atr[:-1]])
    out = {}
    for H in H_LIST:
        m = n - H  # entries with a full forward window t+1..t+H
        if m <= 0:
            continue
        sw_h = np.lib.stride_tricks.sliding_window_view(h[1:], H)[:m]
        sw_l = np.lib.stride_tricks.sliding_window_view(l[1:], H)[:m]
        a = atr_prev[:m]
        ok = np.isfinite(a)

        def put(name, arr):
            full = np.full(n, np.nan, np.float32)
            full[:m] = np.where(ok, arr.astype(np.float32), np.nan)
            out[name] = full

        mfe_atr = (sw_h.max(1) - c[:m]) / a
        flag = np.full(n, np.nan, np.float32)
        flag[:m] = np.where(ok, (mfe_atr > 100).astype(np.float32), np.nan)
        out[f"lbl_mfe100_{H}"] = flag
        # continuous Target B outcome: forward MFE in pre-event ATR units, close entry
        mfe_c = np.full(n, np.nan, np.float32)
        mfe_c[:m] = np.where(ok, ((sw_h.max(1) - c[:m]) / a).astype(np.float32), np.nan)
        out[f"lbl_b_mfe_pre_{H}"] = mfe_c

        for ent, base in (("c", c[:m]), ("o", o[1:m + 1])):
            for U, F in LADDER:
                up = base + U * a
                fl = base - F * a
                up_hit = sw_h >= up[:, None]
                fl_hit = sw_l <= fl[:, None]
                any_u = up_hit.any(1)
                any_f = fl_hit.any(1)
                fi_u = np.where(any_u, up_hit.argmax(1), H + 1)
                fi_f = np.where(any_f, fl_hit.argmax(1), H + 1)
                key = f"{ent}_{H}_{U}"
                put(f"lbl_{ent}_mfe_{H}_{U}", any_u)
                put(f"lbl_{ent}_hit_{H}_{U}", any_u & (fi_u < fi_f))
                put(f"lbl_{ent}_floorfirst_{H}_{U}", any_f & (fi_f <= fi_u))
                put(f"lbl_{ent}_floor_any_{H}_{U}", any_f)  # floor breached at any point in window (floor-hold = 0)
                put(f"lbl_{ent}_samebar_{H}_{U}", any_u & any_f & (fi_u == fi_f))
                res = np.minimum(fi_u, fi_f)
                res = np.where(res > H, H, res + 1)  # bar offset k = res+1, or H if no touch
                put(f"lbl_{ent}_res_{H}_{U}", res)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    done = set(open(DONE).read().split()) if os.path.exists(DONE) else set()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    if args.limit:
        files = files[: args.limit]
    t0 = time.time()
    n_new = 0
    for i, f in enumerate(files):
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        key = f"{mkt}/{sym}"
        if key in done:
            continue
        df = pq.read_table(f, columns=["date", "open", "high", "low", "close", "ok"]).to_pandas()
        df = df[df["ok"] == True]  # noqa: E712
        df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
        df = df.sort_values("date").reset_index(drop=True)
        dest = f"{OUT_DIR}/market={mkt}/symbol={sym}.parquet"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if len(df) >= MINB:
            o, h, l, c = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close"))
            cols = symbol_labels(o, h, l, c)
            data = {"market": mkt, "ticker": sym,
                    "date": pd.to_datetime(df["date"].to_numpy())}
            data.update(cols)
            tbl = pd.DataFrame(data)
            tmp = dest + ".tmp"
            pq.write_table(pa.Table.from_pandas(tbl, preserve_index=False), tmp, compression="zstd")
            os.replace(tmp, dest)
            n_new += 1
        with open(DONE, "a") as fh:
            fh.write(key + "\n")
        if (i + 1) % 200 == 0:
            print(f"{i + 1}/{len(files)} {time.time() - t0:.0f}s", flush=True)
    print(f"done symbols_written={n_new} total_done={len(done) + n_new} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
