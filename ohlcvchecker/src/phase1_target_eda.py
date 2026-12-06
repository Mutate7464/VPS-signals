"""Phase 1: forward-excursion EDA (MFE/MAE/duration/velocity).

Strictly causal: ATR14 from past bars only; forward windows start at t+1.
Per (market, ticker, date, horizon): mfe_pct, mae_pct, mfe_atr, mae_atr,
duration_bars (bars to MFE peak), velocity (net fwd return / ATR / sqrt(H)),
weekday. Writes results parquet + per-horizon quantile summary CSV.
"""
import glob, os, time
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
HZ = CFG["target_eda"]["horizons_bars"]
Q_LO, Q_HI = CFG["target_eda"]["tail_quantiles"]
MINB = CFG["data"]["min_history_bars"]
OUT = f"{PROC}/excursions.parquet"
CKPT = f"{PROC}/_phase1_ckpt.parquet"

def atr14(h, l, c):  # Wilder ATR, causal (uses bar t and earlier only)
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    a = tr.copy()
    for i in range(1, len(tr)):
        a[i] = (a[i-1] * 13 + tr[i]) / 14
    return a

def main():
    t0 = time.time()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    rows = []
    for i, f in enumerate(files):
        sym = os.path.basename(f)[7:-8]
        mkt = os.path.basename(os.path.dirname(f))[7:]
        df = pq.read_table(f, columns=["date", "high", "low", "close", "volume"]).to_pandas()
        if len(df) < MINB + max(HZ):
            continue
        df = df.sort_values("date").reset_index(drop=True)
        h = df["high"].to_numpy(np.float32); l = df["low"].to_numpy(np.float32)
        c = df["close"].to_numpy(np.float32)
        n = len(c); atr = atr14(h, l, c)
        # forward rolling max/min via shifted windows
        for H in HZ:
            mfe = np.full(n, np.nan, np.float32); mae = np.full(n, np.nan, np.float32)
            dur = np.full(n, np.nan, np.float32)
            for k in range(1, H + 1):
                fh = np.full(n, np.nan, np.float32); fh[:-k] = h[k:]
                fl = np.full(n, np.nan, np.float32); fl[:-k] = l[k:]
                better_up = np.isnan(mfe) | (fh > mfe)
                mfe = np.where(better_up, fh, mfe)
                mae = np.where(np.isnan(mae) | (fl < mae), fl, mae)
                dur = np.where(np.isnan(fh) | (fh >= mfe) & ~np.isnan(fh), np.where(np.isnan(fh), dur, k), dur)
            valid = slice(0, n - H)
            r = c[H:] / c[:-H] - 1
            wd = pd.to_datetime(df["date"]).dt.weekday.to_numpy()
            rows.append(pd.DataFrame({
                "market": mkt, "ticker": sym, "date": df["date"][:n - H].to_numpy(),
                "H": H, "mfe_pct": (mfe[valid] / c[valid] - 1).astype(np.float32),
                "mae_pct": (mae[valid] / c[valid] - 1).astype(np.float32),
                "mfe_atr": (mfe[valid] - c[valid]) / atr[valid],
                "mae_atr": (mae[valid] - c[valid]) / atr[valid],
                "duration_bars": dur[valid],
                "velocity": (r / np.maximum(atr[valid] / c[valid], 1e-6) / np.sqrt(H)).astype(np.float32),
                "net_fwd_ret": r.astype(np.float32),
                "wd": wd[:n - H],
            }))
        if (i + 1) % 200 == 0:
            pd.concat(rows).to_parquet(CKPT, index=False)
            print(f"{i+1}/{len(files)} {time.time()-t0:.0f}s rows={len(rows[0]) if rows else 0}")
    res = pd.concat(rows, ignore_index=True)
    res.to_parquet(OUT, index=False)
    print(f"done {time.time()-t0:.0f}s, {len(res):,} rows -> {OUT}")

if __name__ == "__main__":
    main()
