"""Phase 1 (spec-aligned): forward-excursion store over modified-Fibonacci horizons.

Per (market, ticker, date, H in HZ): see docs/metric inventory in
.hermes/plans/2026-11-22_212459-phase1-spec-alignment.md. Kernel: src/phase1_metrics.py.
Regime cut points (vol terciles) are full-sample quantiles: EDA labels, not causal thresholds.
Writes data/processed/excursions_ext.parquet via <out>.tmp then atomic rename.
Usage: .venv/bin/python src/phase1_target_eda_ext.py [--limit N] [--out PATH]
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

from phase1_metrics import (
    atr14,
    atr_gap_series,
    confirmed_pivot_cumsums,
    fwd_window_metrics,
    gap_day_series,
    rvol_hi_series,
    trailing_bar_metrics,
    yang_zhang,
    zone_series,
)

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
HZ = list(CFG.get("target_eda", {}).get("horizons_bars") or [3, 5, 8, 13, 21, 34, 55, 89, 144, 233])
assert 233 in HZ and 250 not in HZ, f"Hz must be pinned to 233, got {HZ}"
MINB = CFG["data"]["min_history_bars"]
TE = CFG.get("target_eda", {})
GAP_THR = float(TE.get("gap_atr_threshold", 0.5))
RVOL_HI_THR = float(TE.get("rvol_hi_threshold", 1.5))
ZONE_R = int(TE.get("zone_R", 3))
ZONE_BAND = float(TE.get("zone_band_pct", 0.05))
ZONE_TRAIL = int(TE.get("zone_trail_bars", 20))
OUT = f"{PROC}/excursions_ext.parquet"
LOG = open(f"{ROOT}/logs/phase1_ext.log", "a")

F32, I16, I8 = pa.float32(), pa.int16(), pa.int8()
SCHEMA = pa.schema([
    ("market", pa.string()), ("ticker", pa.string()), ("date", pa.date32()),
    ("H", I16), ("wd", I8),
    ("mfe_pct", F32), ("mae_pct", F32), ("mfe_atr", F32), ("mae_atr", F32), ("ret_pct", F32),
    ("dur_peak", I16), ("dur_bottom", I16),
    ("vel_pct", F32), ("vel_atr", F32), ("vel_pct_net", F32), ("vel_atr_net", F32),
    ("dd_before_peak_atr", F32), ("path_eff", F32),
    ("oc_H", F32), ("gap_share", F32), ("up_down_ratio", F32),
    ("mfe_before_bottom_atr", F32), ("mae_before_peak_atr", F32),
    ("payoff_ratio", F32), ("close_giveback", F32),
    ("ft_1atr", I16), ("ft_1p5atr", I16), ("ft_2atr", I16),
    ("fwd_rvol_peak", F32), ("fwd_rv", F32), ("vol_ratio_fwd", F32),
    ("piv_hi_win", I16), ("piv_lo_win", I16), ("piv_hi_conf_win", I16), ("piv_lo_conf_win", I16),
    ("piv5_hi_win", I16), ("piv5_lo_win", I16), ("piv5_hi_conf_win", I16), ("piv5_lo_conf_win", I16),
    ("vol_reg", I8), ("trd_reg", I8),
    ("natr14", F32), ("rvol20", F32), ("dv_med63", F32), ("amihud20", F32),
    ("pk20", F32), ("gk20", F32), ("rs20", F32), ("yz20", F32), ("yz_H", F32),
    ("zone", I8), ("zone_prox_pct", F32), ("gap_day", I8), ("atr_gap", F32), ("rvol_hi", I8),
])
TRAILING = ("natr14", "rvol20", "dv_med63", "amihud20", "pk20", "gk20", "rs20", "yz20")


def log(msg):
    print(msg, flush=True)
    LOG.write(f"{msg}\n")
    LOG.flush()


def build_table(cols, nv):
    arrays = {}
    for f in SCHEMA:
        x = cols[f.name]
        if np.ndim(x) == 0:
            x = np.full(nv, x, dtype=object) if pa.types.is_string(f.type) else np.full(nv, x)
        if pa.types.is_string(f.type) or pa.types.is_date32(f.type):
            arrays[f.name] = pa.array(x, type=f.type)
        else:
            arrays[f.name] = pa.array(np.asarray(x).astype(f.type.to_pandas_dtype()), type=f.type)
    return pa.table(arrays, schema=SCHEMA)


def symbol_tables(mkt, sym, df):
    df = df[df["ok"] == True]  # noqa: E712
    # guard: ok=True rows with a non-positive price exist (ALA 2017-12-21 low=-0.117); log() would be NaN
    df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)
    if n < MINB + max(HZ):
        return []
    o, h, l, c, v = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
    tb = trailing_bar_metrics(o, h, l, c, v)
    atr = atr14(h, l, c)
    vol20 = pd.Series(atr / c).rolling(20, min_periods=10).mean().to_numpy()
    q1, q2 = np.nanquantile(vol20, [1 / 3, 2 / 3])
    vol_reg = np.where(np.isnan(vol20), -1,
                       (vol20 > q2).astype(int) * 2 + ((vol20 > q1) & (vol20 <= q2)).astype(int))
    sma100 = pd.Series(c).rolling(100, min_periods=50).mean().to_numpy()
    trd_reg = np.where(np.isnan(sma100), 0,
                       np.where(c > sma100 * 1.02, 1, np.where(c < sma100 * 0.98, -1, 0)))
    CS = {R: confirmed_pivot_cumsums(h, l, R) for R in (3, 5)}
    zone, zone_prox = zone_series(h, l, c, R=ZONE_R, band=ZONE_BAND, trail=ZONE_TRAIL)
    agap = atr_gap_series(o, c, atr)
    gday = gap_day_series(o, c, atr, threshold=GAP_THR)
    rhi = rvol_hi_series(tb["rvol20"], threshold=RVOL_HI_THR)
    wd = pd.to_datetime(df["date"]).dt.day_of_week.to_numpy()
    dates = df["date"].to_numpy()
    out = []
    for H in HZ:
        nv = n - H
        if nv <= 0:
            continue
        yzH = yang_zhang(o, h, l, c, H)
        cols = dict(fwd_window_metrics(o, h, l, c, v, atr, H, tb["sma_vol20"], yzH))
        for k in TRAILING:
            cols[k] = tb[k][:nv]
        cols["yz_H"] = yzH[:nv]
        cols.update(market=mkt, ticker=sym, date=dates[:nv], H=H, wd=wd[:nv],
                    vol_reg=vol_reg[:nv], trd_reg=trd_reg[:nv],
                    zone=zone[:nv], zone_prox_pct=zone_prox[:nv],
                    gap_day=gday[:nv], atr_gap=agap[:nv], rvol_hi=rhi[:nv])
        for R, pfx in ((3, "piv"), (5, "piv5")):
            hi, lo, hi_c, lo_c = CS[R]
            cols[f"{pfx}_hi_win"] = hi[H:n] - hi[:nv]
            cols[f"{pfx}_lo_win"] = lo[H:n] - lo[:nv]
            cols[f"{pfx}_hi_conf_win"] = hi_c[H:n] - hi_c[:nv]
            cols[f"{pfx}_lo_conf_win"] = lo_c[H:n] - lo_c[:nv]
        out.append(build_table(cols, nv))
    return out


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
    log(f"START_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} files={len(files)} HZ={HZ} out={args.out}")
    nrows = 0
    for i, f in enumerate(files):
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        for t in symbol_tables(mkt, sym, pq.read_table(f).to_pandas()):
            writer.write_table(t)
            nrows += t.num_rows
        if (i + 1) % 100 == 0:
            log(f"{i + 1}/{len(files)} rows={nrows:,} {time.time() - t0:.0f}s")
    writer.close()
    os.replace(tmp, args.out)
    log(f"END_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} rows={nrows:,} {time.time() - t0:.0f}s -> {args.out}")


if __name__ == "__main__":
    main()
