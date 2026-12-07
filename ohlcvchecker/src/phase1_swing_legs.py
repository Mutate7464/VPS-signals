"""Phase 1 rev-b: swing-leg artifact. See phases/phase_1.md Data contract.

One row per confirmed leg (R in config pivot_R, default [3,5]).
Writes data/processed/swing_legs.parquet via <out>.tmp then atomic rename.
Usage: .venv/bin/python src/phase1_swing_legs.py [--limit N] [--out PATH]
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

from phase1_metrics import atr14, swing_legs_for_symbol

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
MINB = CFG["data"]["min_history_bars"]
R_LIST = list(CFG.get("target_eda", {}).get("pivot_R") or [3, 5])
OUT = f"{PROC}/swing_legs.parquet"
LOG = open(f"{ROOT}/logs/phase1_swing_legs.log", "a")

F32, I32, I16, I8 = pa.float32(), pa.int32(), pa.int16(), pa.int8()
SCHEMA = pa.schema([
    ("market", pa.string()), ("ticker", pa.string()),
    ("leg_id", I32), ("dir", I8), ("R", I16),
    ("i_start", I32), ("i_end", I32),
    ("date_start", pa.date32()), ("date_end", pa.date32()),
    ("conf_bar", I32), ("dur_bars", I16),
    ("pct_chg", F32), ("atr_chg", F32), ("vel_pct", F32), ("vel_atr", F32),
    ("path_eff", F32), ("vol_reg", I8), ("trd_reg", I8),
])


def log(msg):
    print(msg, flush=True)
    LOG.write(f"{msg}\n")
    LOG.flush()


def symbol_legs(mkt, sym, df):
    df = df[df["ok"] == True]  # noqa: E712
    df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)
    if n < MINB:
        return []
    o, h, l, c = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close"))
    atr = atr14(h, l, c)
    vol20 = pd.Series(atr / c).rolling(20, min_periods=10).mean().to_numpy()
    q1, q2 = np.nanquantile(vol20, [1 / 3, 2 / 3])
    vol_reg = np.where(np.isnan(vol20), -1,
                       (vol20 > q2).astype(int) * 2 + ((vol20 > q1) & (vol20 <= q2)).astype(int))
    sma100 = pd.Series(c).rolling(100, min_periods=50).mean().to_numpy()
    trd_reg = np.where(np.isnan(sma100), 0,
                       np.where(c > sma100 * 1.02, 1, np.where(c < sma100 * 0.98, -1, 0)))
    dates = df["date"].to_numpy()
    legs = swing_legs_for_symbol(h, l, c, atr, R_list=tuple(R_LIST))
    rows = []
    for leg_id, leg in enumerate(legs, start=1):
        ie = leg["i_end"]
        rows.append({
            "market": mkt, "ticker": sym, "leg_id": leg_id,
            "dir": leg["dir"], "R": leg["R"],
            "i_start": leg["i_start"], "i_end": ie,
            "date_start": dates[leg["i_start"]], "date_end": dates[ie],
            "conf_bar": leg["conf_bar"], "dur_bars": leg["dur_bars"],
            "pct_chg": leg["pct_chg"], "atr_chg": leg["atr_chg"],
            "vel_pct": leg["vel_pct"], "vel_atr": leg["vel_atr"],
            "path_eff": leg["path_eff"],
            "vol_reg": int(vol_reg[ie]), "trd_reg": int(trd_reg[ie]),
        })
    if not rows:
        return []
    cols = {f.name: [r[f.name] for r in rows] for f in SCHEMA}
    arrays = {}
    for f in SCHEMA:
        x = cols[f.name]
        if pa.types.is_string(f.type) or pa.types.is_date32(f.type):
            arrays[f.name] = pa.array(x, type=f.type)
        else:
            arrays[f.name] = pa.array(np.asarray(x).astype(f.type.to_pandas_dtype()), type=f.type)
    return [pa.table(arrays, schema=SCHEMA)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    t0 = time.time()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    if args.limit:
        files = files[: args.limit]
    tmp = args.out + ".tmp"
    writer = pq.ParquetWriter(tmp, SCHEMA, compression="zstd")
    log(f"START_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} files={len(files)} R={R_LIST} out={args.out}")
    nrows = 0
    for i, f in enumerate(files):
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        for t in symbol_legs(mkt, sym, pq.read_table(f).to_pandas()):
            writer.write_table(t)
            nrows += t.num_rows
        if (i + 1) % 200 == 0:
            log(f"{i + 1}/{len(files)} rows={nrows:,} {time.time() - t0:.0f}s")
    writer.close()
    os.replace(tmp, args.out)
    log(f"END_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} rows={nrows:,} {time.time() - t0:.0f}s -> {args.out}")


if __name__ == "__main__":
    main()
