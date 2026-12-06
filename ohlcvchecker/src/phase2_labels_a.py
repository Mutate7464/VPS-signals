"""Phase 2 WI-05: Target A event labels — leg in progress at bar t.

Definition (confirmed 2026-11-24, plan default): for each confirmed leg at scale R in
{34, 45, 55} and each bar t with i_start + R <= t < i_end, the bar t is inside the leg
(start pivot confirmed by t, leg not yet ended). Label = the leg's realised outcome:
  dir, atr_chg (signed, ATR units), vel_atr, path_eff, dur_bars.
t1 = conf_bar date (end pivot confirmed at i_end + R). The label span is [t, t1]; purge
must drop any training row whose t1 reaches into the test block.

Long form, one row per (bar t, R) inside a leg. Bars are indexed exactly as in
phase1_swing_legs.symbol_legs (ok=True, positive OHLC, date-sorted), which is the same
row order as the labels_c parts, so dates are read from there.

Output: data/processed/interim/labels_a/market=M/symbol=S.parquet (resumable via _done.txt).
Usage: .venv/bin/python src/phase2_labels_a.py [--limit N]
"""
import argparse
import glob
import os
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
R_SET = [34, 45, 55]
STORE = f"{PROC}/swing_legs.parquet"
LABELS_C = f"{PROC}/interim/labels_c"
OUT_DIR = f"{PROC}/interim/labels_a"
DONE = f"{OUT_DIR}/_done.txt"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    done = set(open(DONE).read().split()) if os.path.exists(DONE) else set()

    legs = pq.read_table(STORE, columns=["market", "ticker", "R", "leg_id", "dir", "i_start", "i_end",
                                         "conf_bar", "dur_bars", "atr_chg", "vel_atr", "path_eff"]).to_pandas()
    legs = legs[legs["R"].isin(R_SET)]
    groups = {k: g for k, g in legs.groupby(["market", "ticker"], sort=False)}

    parts = sorted(glob.glob(f"{LABELS_C}/market=*/symbol=*.parquet"))
    if args.limit:
        parts = parts[: args.limit]
    t0 = time.time()
    n_new = 0
    for p in parts:
        mkt = os.path.basename(os.path.dirname(p)).removeprefix("market=")
        sym = os.path.basename(p).removeprefix("symbol=").removesuffix(".parquet")
        key = f"{mkt}/{sym}"
        if key in done:
            continue
        g = groups.get((mkt, sym))
        dest = f"{OUT_DIR}/market={mkt}/symbol={sym}.parquet"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if g is not None and len(g):
            dates = pd.to_datetime(pq.read_table(p, columns=["date"]).column("date").to_pandas()).to_numpy()
            rows = []
            for R, gr in g.groupby("R"):
                for r in gr.itertuples(index=False):
                    t = np.arange(r.i_start + R, r.i_end)  # leg in progress, start pivot confirmed
                    if t.size == 0:
                        continue
                    rows.append(pd.DataFrame({
                        "market": mkt, "ticker": sym,
                        "date": dates[t],
                        "R": np.int16(R), "leg_id": np.int32(r.leg_id),
                        "k": (t - r.i_start).astype(np.int16),
                        "dir": np.int8(r.dir),
                        "atr_chg": np.float32(r.atr_chg), "vel_atr": np.float32(r.vel_atr),
                        "path_eff": np.float32(r.path_eff), "dur_bars": np.int16(r.dur_bars),
                        "t1": dates[r.conf_bar],
                    }))
            tbl = pd.concat(rows, ignore_index=True) if rows else None
            if tbl is not None:
                tbl["date"] = pd.to_datetime(tbl["date"])
                tbl["t1"] = pd.to_datetime(tbl["t1"])
                tmp = dest + ".tmp"
                pq.write_table(pa.Table.from_pandas(tbl, preserve_index=False), tmp, compression="zstd")
                os.replace(tmp, dest)
                n_new += 1
        with open(DONE, "a") as fh:
            fh.write(key + "\n")
    print(f"done symbols_written={n_new} total_done={len(done) + n_new} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
