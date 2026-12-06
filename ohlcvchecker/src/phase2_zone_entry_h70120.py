"""Phase 2 (WI-02b + next-open variant): per-bar zone at bands 5/10/20/30 and
forward MFE/MAE at H=70/90/120 for TWO entry conventions.

Entry conventions
  close  : base = close[t]        (what every existing store/label uses; not tradable
          at a signal computed on that close)
  open   : base = open[t+1]       (tradable; the variant requested 2026-11-24)

Forward window is bars t+1..t+H inclusive for both.  For the open variant the base is
open(t+1), so the window's own first bar contributes its high/low after the entry.
MFE/MAE are ATR-normalised by atr14[t] (ATR at the signal bar, not the entry bar).

Zone is the existing causal classifier (`phase1_metrics.zone_series`, R=3, trail=20):
  +2 top_turn / -2 bot_turn / +1 mid_up / -1 mid_down / 0 chop
The band only decides turning vs middle; `zone_prox_pct` is band-independent.

Writes one part per symbol to data/processed/interim/zone_entry_h70120/, with a done
manifest so the run resumes.  Usage:
  .venv/bin/python src/phase2_zone_entry_h70120.py [--limit N] [--out DIR]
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
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase1_metrics import atr14, zone_series  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
MINB = int(CFG["data"]["min_history_bars"])
ZONE_R = int(CFG["target_eda"]["zone_R"])
ZONE_TRAIL = int(CFG["target_eda"]["zone_trail_bars"])

BANDS = (0.05, 0.10, 0.20, 0.30)
HORIZONS = (70, 90, 120)
F32, I8 = pa.float32(), pa.int8()

COLS = [("market", pa.string()), ("ticker", pa.string()), ("date", pa.date32()),
        ("zone_prox_pct", F32)]
COLS += [(f"z{int(b * 100):02d}", I8) for b in BANDS]
for e in ("c", "o"):
    for H in HORIZONS:
        COLS.append((f"mfe_{e}{H}", F32))
        COLS.append((f"mae_{e}{H}", F32))
SCHEMA = pa.schema(COLS)


def fwd_max(x, H):
    """fwd_max[t] = nanmax(x[t+1 : t+H+1]); NaN where the window is incomplete."""
    n = len(x)
    xp = np.concatenate([x, np.full(H, np.nan)])
    w = sliding_window_view(xp, H)
    out = np.full(n, np.nan)
    if n > H:
        out[: n - H] = np.nanmax(w[1: n - H + 1], axis=1)
    return out


def fwd_min(x, H):
    n = len(x)
    xp = np.concatenate([x, np.full(H, np.nan)])
    w = sliding_window_view(xp, H)
    out = np.full(n, np.nan)
    if n > H:
        out[: n - H] = np.nanmin(w[1: n - H + 1], axis=1)
    return out


def symbol_rows(mkt, sym, df):
    df = df[df["ok"] == True]  # noqa: E712
    df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)
    if n < MINB + max(HORIZONS) + 2:
        return None
    o, h, l, c = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close"))
    atr = atr14(h, l, c)

    out = {"market": mkt, "ticker": sym, "date": df["date"].to_numpy(),
           "zone_prox_pct": np.full(n, np.nan, np.float32)}
    prox_ref = None
    for b in BANDS:
        z, prox = zone_series(h, l, c, R=ZONE_R, band=b, trail=ZONE_TRAIL)
        out[f"z{int(b * 100):02d}"] = z
        prox_ref = prox  # identical across bands by construction
    out["zone_prox_pct"] = prox_ref

    o_next = np.concatenate([o[1:], [np.nan]])  # open(t+1)
    for H in HORIZONS:
        hi = fwd_max(h, H)
        lo = fwd_min(l, H)
        for e, base in (("c", c), ("o", o_next)):
            with np.errstate(invalid="ignore", divide="ignore"):
                out[f"mfe_{e}{H}"] = ((hi - base) / atr).astype(np.float32)
                out[f"mae_{e}{H}"] = ((lo - base) / atr).astype(np.float32)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=f"{PROC}/interim/zone_entry_h70120")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    done_path = os.path.join(args.out, "_done.txt")
    done = set()
    if os.path.exists(done_path) and not args.force:
        done = set(open(done_path).read().split())

    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    if args.limit:
        files = files[: args.limit]
    t0 = time.time()
    n_new = 0
    for i, f in enumerate(files):
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        key = f"{mkt}_{sym}"
        if key in done:
            continue
        rows = symbol_rows(mkt, sym, pq.read_table(f).to_pandas())
        if rows is not None:
            arrays = {}
            for name, typ in COLS:
                v = rows[name]
                if pa.types.is_string(typ):
                    arrays[name] = pa.array(np.full(len(rows["date"]), v, dtype=object), type=typ)
                elif pa.types.is_date32(typ):
                    arrays[name] = pa.array(v, type=typ)
                else:
                    arrays[name] = pa.array(np.asarray(v, dtype=typ.to_pandas_dtype()), type=typ)
            pq.write_table(pa.table(arrays, schema=SCHEMA),
                           os.path.join(args.out, f"{key}.parquet"), compression="zstd")
        with open(done_path, "a") as fh:
            fh.write(key + "\n")
        n_new += 1
        if (i + 1) % 100 == 0:
            print(f"{i + 1}/{len(files)} new={n_new} {time.time() - t0:.0f}s", flush=True)
    print(f"DONE new={n_new} total_files={len(os.listdir(args.out)) - 1} "
          f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()