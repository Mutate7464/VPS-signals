"""P2-ML target engineering (Phase 2 restart, 2026-12-03). Leak-free target generators.

Horizons N (trading bars) come from settings.yaml `phase2_ml.horizons` (ratified 70/90/120).
Every forward quantity at row t reads bars t+1..t+N only; every trailing threshold at t reads
bars <= t only. Cross-sectional targets (rank, quantile bucket) are built AFTER the per-ticker
forward return, per (market, date). Features are never touched here.

Per-symbol input: clean_frame() output (ok==True, positive OHLC, date-sorted, one row per bar).
Per-symbol output: float32 columns, NaN where the forward window is incomplete or undefined.

Target columns (suffix _N = horizon):
  fwd_ret_N     c[t+N]/c[t]-1                                         (forward)
  xs_rank_N     (rank-1)/(count-1) of fwd_ret_N within (market,date) in [0,1]   (cross-sectional)
  qb_N          +1 if xs_rank >= qhi, -1 if xs_rank <= qlo, else 0   (cross-sectional, 30/40/30 default)
  dist_ext_N    (c_t - min low[t+1..t+N]) / (max high - min low) in [0,1]
  lvol_N        log std of daily log returns over t+1..t+N           (forward realised vol)
  volreg_N      1 if fwd std_N > 75th pct of trailing 60-bar std at t (trailing threshold)
  rvol_N        1 if mean volume[t+1..t+N] > rvol_mult * MA20 volume at t (rvol_mode=mean)
  rvol_reg_N    log(mean fwd volume / MA20 volume at t)
  tb_N          triple barrier, +/- tb_atr_mult*ATR14(t): +1 upper hit first, -1 lower first
                (same-bar double hit -> -1, conservative), 0 vertical expiry at N
  vnr_N         fwd_ret_N / sigma20(t)                               (vol-normalised return, unwinsorised)
  lmfemae_N     log(MFE/MAE) over t+1..t+N, MFE=max high/c_t-1, MAE=1-min low/c_t, each floored at 1e-4
  meta_N        binary meta-label on the primary rule fire bars (SMA10 crosses above SMA50 at t):
                1 if fwd_ret_N - meta_cost > 0; NaN on non-fire rows

Winsorising (for Ridge) is a model-side step: see winsorise_train().
"""
from __future__ import annotations

import os
import warnings

import numpy as np
import pandas as pd
import yaml
from numpy.lib.stride_tricks import sliding_window_view

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
P2ML = CFG["phase2_ml"]
HORIZONS = list(P2ML["horizons"])


def _shift_fwd(a: np.ndarray, N: int) -> np.ndarray:
    """out[t] = a[t+N] (NaN where t+N is beyond the series)."""
    n = len(a)
    out = np.full(n, np.nan)
    if N < n:
        out[: n - N] = a[N:]
    return out


def _fwd_windows(a: np.ndarray, N: int) -> np.ndarray:
    """(n, N) matrix W with W[t] = a[t+1..t+N]; rows with an incomplete window are all-NaN."""
    a = np.asarray(a, dtype=np.float64)
    n = len(a)
    pad = np.concatenate([a[1:], np.full(N, np.nan)])
    W = sliding_window_view(pad, N)[:n].copy()
    W[np.arange(n) + N > n - 1] = np.nan
    return W


def _nanmax(W):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmax(W, axis=1)


def _nanmin(W):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmin(W, axis=1)


def _nanmean(W):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(W, axis=1)


def tb_mult(cfg: dict, N: int) -> float:
    """Triple-barrier width in ATR units for horizon N (dict keyed by horizon, or a scalar)."""
    m = cfg["tb_atr_mult"]
    return float(m[N]) if isinstance(m, dict) else float(m)


def _nanstd(W):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanstd(W, axis=1, ddof=1)


def trailing_stats(c: np.ndarray, h: np.ndarray, l: np.ndarray, v: np.ndarray, cfg: dict = P2ML) -> dict:
    """Causal (bars <= t) statistics used as thresholds and scales. Element t reads bars <= t only."""
    n = len(c)
    lr = np.full(n, np.nan)
    lr[1:] = np.diff(np.log(c))
    pc = np.full(n, np.nan)
    pc[1:] = c[:-1]
    tr = np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc)))  # fmax ignores NaN
    atr = pd.Series(tr).rolling(cfg["atr_window"], min_periods=cfg["atr_window"]).mean().to_numpy()
    sig = pd.Series(lr).rolling(cfg["sigma_window"], min_periods=cfg["sigma_window"]).std().to_numpy()
    trail_std = pd.Series(lr).rolling(cfg["vol_ref_window"], min_periods=cfg["vol_ref_window"]).std()
    thr = trail_std.rolling(cfg["vol_ref_window"], min_periods=cfg["vol_ref_window"]).quantile(
        cfg["vol_regime_q"]).to_numpy()
    ma_v = pd.Series(v).rolling(cfg["rvol_window"], min_periods=cfg["rvol_window"]).mean().to_numpy()
    sma_f = pd.Series(c).rolling(cfg["meta_fast"], min_periods=cfg["meta_fast"]).mean().to_numpy()
    sma_s = pd.Series(c).rolling(cfg["meta_slow"], min_periods=cfg["meta_slow"]).mean().to_numpy()
    prev_above = np.full(n, False)
    prev_above[1:] = sma_f[:-1] <= sma_s[:-1]
    fire = (sma_f > sma_s) & prev_above  # NaN comparisons are False

    return {"lr": lr, "atr": atr, "sig": sig, "thr": thr, "ma_v": ma_v, "fire": fire}


def symbol_targets(df: pd.DataFrame, cfg: dict = P2ML) -> pd.DataFrame:
    """Per-ticker target frame. df: clean bars with date, open, high, low, close, volume."""
    df = df.sort_values("date").reset_index(drop=True)
    c = df["close"].to_numpy(np.float64)
    h = df["high"].to_numpy(np.float64)
    l = df["low"].to_numpy(np.float64)
    v = df["volume"].to_numpy(np.float64)
    n = len(c)
    dts = df["date"].to_numpy()
    out = {"date": dts}
    if n == 0:
        return pd.DataFrame(out)

    tr_stats = trailing_stats(c, h, l, v, cfg)
    lr, atr, sig, thr, ma_v, fire = (tr_stats[x] for x in ("lr", "atr", "sig", "thr", "ma_v", "fire"))

    for N in HORIZONS:
        k = tb_mult(cfg, N)
        up_lvl = c + k * atr
        dn_lvl = c - k * atr
        full = np.arange(n) + N <= n - 1
        cN = _shift_fwd(c, N)
        with np.errstate(all="ignore"):
            fwd_ret = np.where(full, cN / c - 1.0, np.nan)
        Hw = _fwd_windows(h, N)
        Lw = _fwd_windows(l, N)
        Vw = _fwd_windows(v, N)
        Rw = _fwd_windows(lr, N)
        hmax = _nanmax(Hw)
        lmin = _nanmin(Lw)
        vmax = _nanmax(Vw)
        fstd = _nanstd(Rw)

        with np.errstate(all="ignore"):
            dist = np.clip((c - lmin) / (hmax - lmin), 0.0, 1.0)
            dist = np.where(full & (hmax - lmin > 0), dist, np.nan)

            lvol = np.log(np.where(fstd > 0, fstd, np.nan))
            lvol = np.where(full, lvol, np.nan)

            volreg = np.where(full & np.isfinite(fstd) & np.isfinite(thr), (fstd > thr).astype(float), np.nan)

            # rvol_max: audit column (max over window; fires on most rows at H>=70, see dataset audit)
            ratio_max = np.where(full & (ma_v > 0), vmax / ma_v, np.nan)
            rvol_max = np.where(np.isfinite(ratio_max), (ratio_max > cfg["rvol_mult"]).astype(float), np.nan)
            # rvol (used by models): window-mean forward volume vs trailing MA (ratified 2026-12-03)
            vmean = _nanmean(Vw)
            ratio_mean = np.where(full & (ma_v > 0), vmean / ma_v, np.nan)
            if cfg.get("rvol_mode", "mean") == "mean":
                ratio = ratio_mean
            else:
                ratio = ratio_max
            rvol = np.where(np.isfinite(ratio), (ratio > cfg["rvol_mult"]).astype(float), np.nan)
            rvol_reg = np.where(np.isfinite(ratio) & (ratio > 0), np.log(ratio), np.nan)

            hit_up = Hw >= up_lvl[:, None]
            hit_dn = Lw <= dn_lvl[:, None]
            has_up = hit_up.any(axis=1)
            has_dn = hit_dn.any(axis=1)
            idx_up = np.where(has_up, hit_up.argmax(axis=1), N + 1)
            idx_dn = np.where(has_dn, hit_dn.argmax(axis=1), N + 1)
            up_first = has_up & (idx_up < idx_dn)
            dn_first = has_dn & (idx_dn <= idx_up)  # same-bar double hit -> stop (-1)
            tb = np.where(up_first, 1.0, np.where(dn_first, -1.0, 0.0))
            tb = np.where(full & np.isfinite(atr), tb, np.nan)

            vnr = np.where(full & (sig > 0), fwd_ret / sig, np.nan)

            mfe = hmax / c - 1.0
            mae = 1.0 - lmin / c
            lmm = np.log(np.maximum(mfe, 1e-4) / np.maximum(mae, 1e-4))
            lmm = np.where(full, lmm, np.nan)

            meta_cost = float(cfg["meta_cost"])
            meta = np.where(fire & np.isfinite(fwd_ret), ((fwd_ret - meta_cost) > 0).astype(float), np.nan)

        out[f"fwd_ret_{N}"] = fwd_ret
        out[f"dist_ext_{N}"] = dist
        out[f"lvol_{N}"] = lvol
        out[f"volreg_{N}"] = volreg
        out[f"rvol_{N}"] = rvol
        out[f"rvol_reg_{N}"] = rvol_reg
        out[f"rvol_max_{N}"] = rvol_max
        out[f"tb_{N}"] = tb
        out[f"vnr_{N}"] = vnr
        out[f"lmfemae_{N}"] = lmm
        out[f"meta_{N}"] = meta
        t1 = np.full(n, np.datetime64("NaT", np.datetime_data(dts.dtype)[0]), dtype=dts.dtype)
        t1[full] = dts[N:]
        out[f"t1_{N}"] = t1

    return pd.DataFrame({key: (val.astype(np.float32) if not (key == "date" or key.startswith("t1_")) else val)
                         for key, val in out.items()})


def add_cross_section(long: pd.DataFrame, cfg: dict = P2ML) -> pd.DataFrame:
    """long: columns market, date, fwd_ret_N for each horizon. Adds xs_rank_N and qb_N per (market, date).

    Built AFTER per-ticker forward returns. Labels only; no feature is touched.
    Returns the frame (modified in place) and the boundary-tie count per horizon in long.attrs.
    """
    qlo, qhi = cfg["quantile_split"]
    ties = {}
    for N in HORIZONS:
        g = long.groupby(["market", "date"])[f"fwd_ret_{N}"]
        r = g.rank(method="average")
        cnt = g.transform("count")
        xs = (r - 1.0) / (cnt - 1.0)
        xs = xs.where(cnt > 1)
        long[f"xs_rank_{N}"] = xs.astype(np.float32)
        qb = np.where(xs >= qhi, 1.0, np.where(xs <= qlo, -1.0, 0.0))
        long[f"qb_{N}"] = np.where(xs.notna(), qb, np.nan).astype(np.float32)
        ties[N] = int(((xs == qhi) | (xs == qlo)).sum())
    long.attrs["boundary_ties"] = ties
    return long


def winsorise_train(train_vals: np.ndarray, vals: np.ndarray, q=(0.01, 0.99)) -> np.ndarray:
    """Clip `vals` at quantiles of `train_vals` only (no test-set information)."""
    lo, hi = np.nanquantile(train_vals, q[0]), np.nanquantile(train_vals, q[1])
    return np.clip(vals, lo, hi)


def target_columns(kind: str | None = None) -> list[str]:
    """Names of all target columns (optionally filtered by family prefix)."""
    fams = ["fwd_ret", "xs_rank", "qb", "dist_ext", "lvol", "volreg", "rvol", "rvol_reg", "rvol_max", "tb", "vnr", "lmfemae", "meta"]
    cols = [f"{f}_{N}" for f in fams for N in HORIZONS]
    if kind:
        cols = [c for c in cols if c.rsplit("_", 1)[0] == kind or c.startswith(kind + "_")]
    return cols
