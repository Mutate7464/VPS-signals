"""Phase 1 (extended): forward-excursion EDA over modified-Fibonacci horizons.

Per (market, ticker, date, H in [3,5,8,13,21,34,55,89,144,250]):
  upside/downside: mfe/mae in % and ATR multiples; net fwd return
  duration: bars-to-peak, bars-to-bottom (first touch of extreme)
  velocity: ret/bar (% and ATR units); path efficiency (Kaufman ER)
  drawdown before peak (ATR units, from entry to the MFE peak)
  confirmed L/R pivots (R=3) in forward window: peak-count and
    confirmation-count (confirmation at index+R => causal at window end)
Causal regime buckets from PAST data only: vol tercile (ATR14/close, 20d mean),
trend state vs SMA100 (+2%/-2% band).
Writes data/processed/excursions_ext.parquet (streamed per symbol) and
checkpoint log to logs/phase1_ext.log.
"""
import glob, os, sys, time
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/OHLCVchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
HZ = [3, 5, 8, 13, 21, 34, 55, 89, 144, 250]
R = 3                      # pivot right-bars (confirmation lag)
MINB = CFG["data"]["min_history_bars"]
OUT = f"{PROC}/excursions_ext.parquet"
LOG = open(f"{ROOT}/logs/phase1_ext.log", "a")


def log(msg):
    print(msg, flush=True)
    LOG.write(f"{msg}\n"); LOG.flush()


def atr14(h, l, c):  # Wilder ATR, causal
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    a = tr.copy()
    for i in range(1, len(tr)):
        a[i] = (a[i - 1] * 13 + tr[i]) / 14
    return a


def pivot_flags(arr, is_high):
    """Boolean flags: arr[i] is the EARLIEST extreme of its centered (2R+1)
    window (deterministic tie-break for plateaus). Pivots need R bars of
    history and R bars of future => confirmable at i+R."""
    n = len(arr)
    pad = np.full(n + 2 * R, -np.inf if is_high else np.inf, arr.dtype)
    pad[R:R + n] = arr
    win = np.lib.stride_tricks.sliding_window_view(pad, 2 * R + 1)
    ext = win.max(axis=1) if is_high else win.min(axis=1)
    center_is_ext = arr >= ext if is_high else arr <= ext
    # earliest index achieving the window extreme
    eq = np.abs(win - ext[:, None]) < 1e-6
    first_eq = eq.argmax(axis=1)
    return (center_is_ext & (first_eq == R))[R:n - R]  # valid pivots only


SCHEMA = pa.schema([
    ("market", pa.string()), ("ticker", pa.string()), ("date", pa.date32()),
    ("H", pa.int16()), ("mfe_pct", pa.float32()), ("mae_pct", pa.float32()),
    ("mfe_atr", pa.float32()), ("mae_atr", pa.float32()), ("ret_pct", pa.float32()),
    ("dur_peak", pa.int16()), ("dur_bottom", pa.int16()),
    ("vel_pct_bar", pa.float32()), ("vel_atr_bar", pa.float32()),
    ("dd_before_peak_atr", pa.float32()), ("path_eff", pa.float32()),
    ("piv_hi_win", pa.int16()), ("piv_lo_win", pa.int16()),
    ("piv_hi_conf_win", pa.int16()), ("piv_lo_conf_win", pa.int16()),
    ("vol_reg", pa.int8()), ("trd_reg", pa.int8()),
])


def main():
    t0 = time.time()
    if os.path.exists(OUT):
        os.remove(OUT)
    writer = pq.ParquetWriter(OUT, SCHEMA, compression="zstd")
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    n_files = len(files)
    log(f"START_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} files={n_files} HZ={HZ}")
    nrows = 0
    for i, f in enumerate(files):
        sym = os.path.basename(f)[7:-8]
        mkt = os.path.basename(os.path.dirname(f))[7:]
        df = pq.read_table(f).to_pandas()
        df = df[df["ok"] == True]  # noqa: E712  (drop Phase-0 flagged rows)
        if len(df) < MINB + max(HZ):
            continue
        df = df.sort_values("date").reset_index(drop=True)
        h = df["high"].to_numpy(np.float32); l = df["low"].to_numpy(np.float32)
        c = df["close"].to_numpy(np.float32)
        n = len(c); Hmax = max(HZ)
        if n < MINB + Hmax:
            continue
        atr = atr14(h, l, c).astype(np.float32)
        # causal regimes (past data only)
        atr_pct = atr / c
        vol20 = pd.Series(atr_pct).rolling(20, min_periods=10).mean().to_numpy()
        vol_q1, vol_q2 = np.nanquantile(vol20, [1 / 3, 2 / 3])
        vol_reg = np.where(np.isnan(vol20), -1,
                           (vol20 > vol_q2).astype(np.int8) * 2 + ((vol20 > vol_q1) & (vol20 <= vol_q2)))
        sma100 = pd.Series(c).rolling(100, min_periods=50).mean().to_numpy()
        trd_reg = np.where(np.isnan(sma100), 0,
                           np.where(c > sma100 * 1.02, 1, np.where(c < sma100 * 0.98, -1, 0))).astype(np.int8)
        # pivots (confirmed at idx+R)
        p_hi, p_lo = pivot_flags(h, True), pivot_flags(l, False)
        # map flags to full-length arrays (first R and last R bars can't pivot)
        f_hi = np.zeros(n, bool); f_lo = np.zeros(n, bool)
        f_hi[R:n - R] = p_hi; f_lo[R:n - R] = p_lo
        cs_hi = np.cumsum(f_hi); cs_lo = np.cumsum(f_lo)
        cf_hi = np.zeros(n, np.int32); cf_lo = np.zeros(n, np.int32)
        conf_idx = np.nonzero(f_hi)[0] + R
        np.add.at(cf_hi, conf_idx[conf_idx < n], 1)
        conf_idx = np.nonzero(f_lo)[0] + R
        np.add.at(cf_lo, conf_idx[conf_idx < n], 1)
        cs_hi_c = np.cumsum(cf_hi); cs_lo_c = np.cumsum(cf_lo)

        dates = df["date"].to_numpy()
        wd_off = 0
        for H in HZ:
            nv = n - H  # valid entry rows: window t+1..t+H fully in-sample
            if nv <= 0:
                continue
            hp = np.concatenate([h, np.full(H, -np.inf, np.float32)])
            lp = np.concatenate([l, np.full(H, np.inf, np.float32)])
            cp = np.concatenate([c, np.full(H, np.nan, np.float32)])
            WH = np.lib.stride_tricks.sliding_window_view(hp[1:], H)  # WH[t] = h[t+1..t+H]
            WL = np.lib.stride_tricks.sliding_window_view(lp[1:], H)
            mfe = WH.max(axis=1)[:nv]; mae = WL.min(axis=1)[:nv]
            dur_p = (np.abs(WH[:nv] - mfe[:, None]) < 1e-6).argmax(axis=1).astype(np.int16) + 1
            dur_b = (np.abs(WL[:nv] - mae[:, None]) < 1e-6).argmax(axis=1).astype(np.int16) + 1
            # drawdown before peak: max(running max high - low) over k < dur_p
            cm = np.maximum.accumulate(WH[:nv], axis=1)
            dd = cm - WL[:nv]
            kk = np.arange(H)[None, :]
            dd_bef = np.where(kk < dur_p[:, None], dd, -np.inf).max(axis=1) / atr[:nv]
            # path efficiency: |net ret| / sum |close-to-close moves|
            WC = np.lib.stride_tricks.sliding_window_view(cp, H + 1)[:nv]
            path_len = np.abs(np.diff(WC, axis=1)).sum(axis=1)
            ret = (c[H:n] / c[:nv] - 1).astype(np.float32)
            eff = np.abs(ret) / np.maximum(path_len, 1e-9)
            a_ = atr[:nv]
            tbl = pa.table({
                "market": pa.array(np.full(nv, mkt), type=pa.string()),
                "ticker": pa.array(np.full(nv, sym), type=pa.string()),
                "date": pa.array(dates[:nv], type=pa.date32()),
                "H": pa.array(np.full(nv, H, np.int16)),
                "mfe_pct": ((mfe / c[:nv]) - 1).astype(np.float32),
                "mae_pct": ((mae / c[:nv]) - 1).astype(np.float32),
                "mfe_atr": ((mfe - c[:nv]) / a_).astype(np.float32),
                "mae_atr": ((mae - c[:nv]) / a_).astype(np.float32),
                "ret_pct": ret,
                "dur_peak": dur_p, "dur_bottom": dur_b,
                "vel_pct_bar": (ret / H).astype(np.float32),
                "vel_atr_bar": ((c[H:n] - c[:nv]) / a_ / H).astype(np.float32),
                "dd_before_peak_atr": dd_bef.astype(np.float32),
                "path_eff": eff.astype(np.float32),
                "piv_hi_win": (cs_hi[H:n] - cs_hi[:nv]).astype(np.int16),
                "piv_lo_win": (cs_lo[H:n] - cs_lo[:nv]).astype(np.int16),
                "piv_hi_conf_win": (cs_hi_c[H:n] - cs_hi_c[:nv]).astype(np.int16),
                "piv_lo_conf_win": (cs_lo_c[H:n] - cs_lo_c[:nv]).astype(np.int16),
                "vol_reg": vol_reg[:nv], "trd_reg": trd_reg[:nv],
            }, schema=SCHEMA)
            writer.write_table(tbl)
            nrows += nv
        if (i + 1) % 100 == 0:
            log(f"{i+1}/{n_files} rows={nrows:,} {time.time()-t0:.0f}s")
    writer.close()
    log(f"END_UTC={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} rows={nrows:,} {time.time()-t0:.0f}s -> {OUT}")


if __name__ == "__main__":
    main()
