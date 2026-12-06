"""Phase 1 spec-aligned metric kernels. Pure numpy/pandas, no I/O.

Conventions
- Inputs: 1-D arrays for ONE symbol, sorted by date, ok==True rows, any float dtype.
- Entry = bar t (known at close t). Forward window = bars t+1..t+H.
- Trailing metrics at t use bars <= t only.
- Extreme bars are inclusive: "before peak" segments include the peak bar.
"""
import numpy as np
import pandas as pd

GB_MIN_ATR = 0.1          # Close_Giveback undefined if (Peak-Close)/ATR below this
PAYOFF_FLOOR_ATR = 0.05   # floor on |MAE_before_Peak| in Payoff_Ratio
FT_MULTS = (1.0, 1.5, 2.0)
GAP_ATR_THRESHOLD = 0.5
RVOL_HI_THRESHOLD = 1.5
ZONE_BAND = 0.05


def atr14(h, l, c, prev_c=None):
    """Wilder ATR(14), causal. prev_c: prior-session close per bar (default: previous element of c)."""
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    prev = np.roll(c, 1) if prev_c is None else np.asarray(prev_c, np.float64)
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev), np.abs(l - prev)))
    tr[0] = h[0] - l[0]
    a = tr.copy()
    for i in range(1, len(tr)):
        a[i] = (a[i - 1] * 13 + tr[i]) / 14
    return a


def pivot_flags(arr, is_high, R):
    """flags[i] is True iff arr[i] is the earliest extreme of its centred (2R+1) window.
    Confirmable at bar i+R. The first and last R bars are always False."""
    arr = np.asarray(arr, np.float64)
    n = len(arr)
    pad = np.full(n + 2 * R, -np.inf if is_high else np.inf)
    pad[R:R + n] = arr
    win = np.lib.stride_tricks.sliding_window_view(pad, 2 * R + 1)
    ext = win.max(axis=1) if is_high else win.min(axis=1)
    center_is_ext = arr >= ext if is_high else arr <= ext
    first_eq = (np.abs(win - ext[:, None]) < 1e-9).argmax(axis=1)
    flags = center_is_ext & (first_eq == R)
    flags[:R] = False
    flags[n - R:] = False
    return flags


def confirmed_pivot_cumsums(h, l, R):
    """Returns (cs_hi, cs_lo, cs_hi_conf, cs_lo_conf), cumulative counts by bar index.
    cs_*: pivots located at <= i. cs_*_conf: pivots confirmed at <= i (location + R)."""
    n = len(h)
    f_hi = pivot_flags(h, True, R)
    f_lo = pivot_flags(l, False, R)
    cf_hi = np.zeros(n, np.int64)
    cf_lo = np.zeros(n, np.int64)
    ci = np.nonzero(f_hi)[0] + R
    np.add.at(cf_hi, ci[ci < n], 1)
    ci = np.nonzero(f_lo)[0] + R
    np.add.at(cf_lo, ci[ci < n], 1)
    return np.cumsum(f_hi), np.cumsum(f_lo), np.cumsum(cf_hi), np.cumsum(cf_lo)


def yang_zhang(o, h, l, c, w, prev_c=None):
    """Yang-Zhang volatility per bar over the w bars ending at t (NaN during warm-up).

    prev_c: prior-session close per bar (e.g. from the raw sequence before any bar filter).
    Default: the previous element of c.
    """
    o = np.asarray(o, np.float64)
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    if prev_c is None:
        prev_c = np.concatenate([[np.nan], c[:-1]])
    else:
        prev_c = np.asarray(prev_c, np.float64)
    ovn = pd.Series(np.log(o / prev_c))
    opc = pd.Series(np.log(c / o))
    rs = pd.Series(np.log(h / c) * np.log(h / o) + np.log(l / c) * np.log(l / o))
    k = 0.34 / (1.34 + (w + 1) / (w - 1))
    var = ovn.rolling(w).var(ddof=1) + k * opc.rolling(w).var(ddof=1) + (1 - k) * rs.rolling(w).mean()
    return np.sqrt(var.clip(lower=0)).to_numpy()


def trailing_range_vols(o, h, l, c, w):
    """Parkinson, Garman-Klass, Rogers-Satchell, Yang-Zhang over w bars ending at t."""
    o = np.asarray(o, np.float64)
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    pk = pd.Series(np.log(h / l) ** 2 / (4 * np.log(2)))
    gk = pd.Series(0.5 * np.log(h / l) ** 2 - (2 * np.log(2) - 1) * np.log(c / o) ** 2)
    rs = pd.Series(np.log(h / c) * np.log(h / o) + np.log(l / c) * np.log(l / o))
    return {
        "pk": np.sqrt(pk.rolling(w).mean().clip(lower=0)).to_numpy(),
        "gk": np.sqrt(gk.rolling(w).mean().clip(lower=0)).to_numpy(),
        "rs": np.sqrt(rs.rolling(w).mean().clip(lower=0)).to_numpy(),
        "yz": yang_zhang(o, h, l, c, w),
    }


def trailing_bar_metrics(o, h, l, c, v):
    """Per-bar trailing metrics (all causal). Keys match store columns."""
    o = np.asarray(o, np.float64)
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    v = np.asarray(v, np.float64)
    atr = atr14(h, l, c)
    sma_vol = pd.Series(v).rolling(20).mean().to_numpy()
    dv = c * v
    dv_med = pd.Series(dv).rolling(63, min_periods=21).median().to_numpy()
    ret1 = np.concatenate([[np.nan], np.diff(c) / c[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        amihud_bar = np.where(dv > 0, np.abs(ret1) / dv, np.nan)
        rvol = np.where(sma_vol > 0, v / sma_vol, np.nan)
    amihud = pd.Series(amihud_bar).rolling(20).mean().to_numpy()
    tv = trailing_range_vols(o, h, l, c, 20)
    return {
        "natr14": atr / c,
        "rvol20": rvol,
        "dv_med63": dv_med,
        "amihud20": amihud,
        "sma_vol20": sma_vol,
        "pk20": tv["pk"],
        "gk20": tv["gk"],
        "rs20": tv["rs"],
        "yz20": tv["yz"],
    }


def fwd_window_metrics(o, h, l, c, v, atr, H, sma_vol20, yz_H):
    """Forward-window metrics for entries t = 0..n-H-1 (arrays of length n-H).
    Returns a dict whose keys are the store column names."""
    o, h, l, c, v, atr, sma_vol20, yz_H = (
        np.asarray(x, np.float64) for x in (o, h, l, c, v, atr, sma_vol20, yz_H)
    )
    n = len(c)
    nv = n - H

    def win(x):  # W[t, k] = x[t+1+k], k in 0..H-1
        return np.lib.stride_tricks.sliding_window_view(x[1:], H)[:nv]

    WO, WH, WL, WC, WV = win(o), win(h), win(l), win(c), win(v)
    prevC = np.lib.stride_tricks.sliding_window_view(c, H)[:nv]      # prevC[t,k] = c[t+k]
    fullC = np.lib.stride_tricks.sliding_window_view(c, H + 1)[:nv]  # c[t..t+H]
    cp = c[:nv]
    a = np.where(atr[:nv] > 0, atr[:nv], np.nan)  # zero ATR -> NaN, never inf
    ar = np.arange(nv)

    mfe_p = WH.max(1)
    mae_p = WL.min(1)
    dur_p = WH.argmax(1) + 1
    dur_b = WL.argmin(1) + 1
    mfe_atr = (mfe_p - cp) / a
    mae_atr = (mae_p - cp) / a
    cm_h = np.maximum.accumulate(WH, axis=1)
    cm_l = np.minimum.accumulate(WL, axis=1)
    dd_bef = np.where(np.arange(H)[None, :] < dur_p[:, None], cm_h - WL, -np.inf).max(1) / a
    mfe_bb = (cm_h[ar, dur_b - 1] - cp) / a
    mae_bp = (cm_l[ar, dur_p - 1] - cp) / a
    gain = mfe_p - cp
    rng_sum = (WH - WL).sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        gb = np.where(gain / a >= GB_MIN_ATR, (mfe_p - c[H:n]) / gain, np.nan)
    path_len = np.abs(np.diff(fullC, axis=1)).sum(1)
    ret = c[H:n] / cp - 1
    ft = {}
    for m in FT_MULTS:
        hit = WH >= (cp + m * a)[:, None]
        ft[m] = np.where(hit.any(1), hit.argmax(1) + 1, 0)
    r2 = pd.Series(np.diff(np.log(c), prepend=np.nan) ** 2)
    rv = np.sqrt(r2.rolling(H).mean().shift(-H).to_numpy()[:nv])
    return {
        "mfe_pct": mfe_p / cp - 1,
        "mae_pct": mae_p / cp - 1,
        "mfe_atr": mfe_atr,
        "mae_atr": mae_atr,
        "ret_pct": ret,
        "dur_peak": dur_p,
        "dur_bottom": dur_b,
        "vel_pct": (mfe_p / cp - 1) / np.maximum(dur_p, 1),
        "vel_atr": mfe_atr / np.maximum(dur_p, 1),
        "vel_pct_net": ret / H,
        "vel_atr_net": (c[H:n] - cp) / a / H,
        "dd_before_peak_atr": dd_bef,
        "path_eff": np.abs(c[H:n] - cp) / np.maximum(path_len, 1e-12),
        "oc_H": c[H:n] / o[1:nv + 1] - 1,
        "gap_share": np.where(rng_sum > 0, np.abs(WO - prevC).sum(1) / np.where(rng_sum > 0, rng_sum, 1.0), np.nan),
        "up_down_ratio": (WC > WO).sum(1) / np.maximum((WC < WO).sum(1), 1),
        "mfe_before_bottom_atr": mfe_bb,
        "mae_before_peak_atr": mae_bp,
        "payoff_ratio": mfe_atr / np.maximum(np.abs(mae_bp), PAYOFF_FLOOR_ATR),
        "close_giveback": gb,
        "ft_1atr": ft[1.0],
        "ft_1p5atr": ft[1.5],
        "ft_2atr": ft[2.0],
        "fwd_rvol_peak": WV[ar, dur_p - 1] / sma_vol20[:nv],
        "fwd_rv": rv,
        "vol_ratio_fwd": np.where(yz_H[:nv] > 0, rv / np.where(yz_H[:nv] > 0, yz_H[:nv], 1.0), np.nan),
    }


# --- Rev-b (2026-11-22) data-mix kernels: all causal (bars <= t only) ---

def atr_gap_series(o, c, atr):
    """|Open_t - Close_{t-1}| / ATR14[t]; NaN at t=0 or ATR<=0."""
    o = np.asarray(o, np.float64)
    c = np.asarray(c, np.float64)
    atr = np.asarray(atr, np.float64)
    gap = np.full(len(c), np.nan)
    if len(c) > 1:
        with np.errstate(divide="ignore", invalid="ignore"):
            gap[1:] = np.abs(o[1:] - c[:-1]) / np.where(atr[1:] > 0, atr[1:], np.nan)
    return gap


def gap_day_series(o, c, atr, threshold=GAP_ATR_THRESHOLD):
    """i8: 1 if atr_gap exceeds threshold else 0 (NaN gap -> 0)."""
    g = atr_gap_series(o, c, atr)
    return np.where(np.isfinite(g) & (g > threshold), 1, 0).astype(np.int8)


def rvol_hi_series(rvol20, threshold=RVOL_HI_THRESHOLD):
    """i8: 1 if trailing rvol20 >= threshold (high volume bucket) else 0."""
    r = np.asarray(rvol20, np.float64)
    return np.where(np.isfinite(r) & (r >= threshold), 1, 0).astype(np.int8)


def zone_series(h, l, c, R=3, band=ZONE_BAND, trail=20):
    """Causal bar-context zone + proximity, from pivots confirmed at t (i+R<=t).

    Candidates are the last confirmed high pivot (price=high[i]) and last
    confirmed low pivot (price=low[i]). zone_prox_pct =
    min(|Close[t]-pivot_price|) / trailing_range, trailing_range =
    max(high[t-trail+1..t]) - min(low[t-trail+1..t]) (NaN if no confirmed
    pivot or range<=0).
    zone: 2 if prox<=band and nearest candidate is a high pivot; -2 if
    nearest is a low pivot; else the leg direction from the last two
    confirmed pivots of opposite type (up: last=hi after lo -> 1;
    down: last=lo after hi -> -1); 0 chop if <2 opposite pivots known.
    Returns (zone i8 array, zone_prox_pct f32 array). O(n) sweep.
    """
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    n = len(c)
    zone = np.zeros(n, np.int8)
    prox = np.full(n, np.nan)
    if n == 0:
        return zone, prox.astype(np.float32)
    f_hi = pivot_flags(h, True, R)
    f_lo = pivot_flags(l, False, R)
    # trailing range (causal rolling, min_periods=1)
    hs = pd.Series(h)
    ls = pd.Series(l)
    trange = (hs.rolling(trail, min_periods=1).max() - ls.rolling(trail, min_periods=1).min()).to_numpy()
    last_hi = None  # (idx, price)
    last_lo = None
    # last two opposite-type confirmed pivots in chronological order: keep
    # full ordered history of last pivot of each type is enough: leg dir is
    # determined by which confirmed pivot (hi vs lo) is more recent.
    last_event = None  # (idx, is_high)
    for t in range(n):
        ci = t - R  # pivot at ci becomes confirmed at t
        if ci >= 0:
            if f_hi[ci]:
                last_hi = (ci, h[ci])
                last_event = (ci, True)
            if f_lo[ci]:
                last_lo = (ci, l[ci])
                last_event = (ci, False)
        cands = []
        if last_hi is not None:
            cands.append((abs(c[t] - last_hi[1]), True))
        if last_lo is not None:
            cands.append((abs(c[t] - last_lo[1]), False))
        if not cands or not (trange[t] > 0):
            zone[t] = 0
            continue
        dist, is_hi = min(cands, key=lambda x: x[0])
        p = dist / trange[t]
        prox[t] = p
        if p <= band:
            zone[t] = 2 if is_hi else -2
        elif last_event is not None and last_hi is not None and last_lo is not None:
            zone[t] = 1 if last_event[1] else -1
        else:
            zone[t] = 0
    return zone, prox.astype(np.float32)


def strict_alternation(piv):
    """Compress (idx, is_high, price) pivots, sorted by idx, to strict hi/lo alternation.

    Consecutive same-type pivots keep the most extreme (max high / min low).
    A high and a low on the same bar cannot both bound a leg (zero length), so
    the later-listed one (the low) is dropped. Repeats until stable, so a drop
    never leaves two same-type neighbours behind.
    """
    out = list(piv)
    while True:
        new = []
        merged = False
        for idx, is_hi, price in out:
            if new and new[-1][1] == is_hi:
                if (is_hi and price > new[-1][2]) or ((not is_hi) and price < new[-1][2]):
                    new[-1] = (idx, is_hi, price)
                merged = True
            elif new and new[-1][0] == idx:
                merged = True  # same bar, opposite type: drop the later one
            else:
                new.append((idx, is_hi, price))
        out = new
        if not merged:
            return out


def swing_legs_for_symbol(h, l, c, atr, R_list=(3, 5)):
    """Confirmed swing legs for one symbol. Returns list of dicts.

    For each R: pivot_flags hi/lo, chronological pivot list compressed so
    consecutive same-type pivots keep the most extreme (max high / min low).
    A leg joins successive opposite-type pivots. Only legs whose end pivot
    is confirmed within the series (i_end+R < n) are returned.
    Price endpoints: low pivot -> low[i], high pivot -> high[i].
    path_eff in price units: abs(p_end-p_start)/sum(|close steps|).
    """
    h = np.asarray(h, np.float64)
    l = np.asarray(l, np.float64)
    c = np.asarray(c, np.float64)
    atr = np.asarray(atr, np.float64)
    n = len(c)
    legs = []
    for R in R_list:
        f_hi = pivot_flags(h, True, R)
        f_lo = pivot_flags(l, False, R)
        piv = []  # (idx, is_high, price)
        for i in range(n):
            if f_hi[i]:
                piv.append((i, True, h[i]))
            if f_lo[i]:
                piv.append((i, False, l[i]))
        piv.sort(key=lambda x: x[0])
        comp = strict_alternation(piv)
        for a, b in zip(comp, comp[1:]):
            i0, hi0, p0 = a
            i1, hi1, p1 = b
            dur = i1 - i0
            if dur <= 0 or hi0 == hi1:
                continue
            conf = i1 + R
            if conf >= n:
                continue
            direction = 1 if (not hi0 and hi1) else -1
            net = p1 - p0
            pct = net / p0 * 100.0 if p0 > 0 else np.nan
            a_end = atr[i1] if atr[i1] > 0 else np.nan
            atr_chg = net / a_end if np.isfinite(a_end) else np.nan
            # Path length on the same pivot-to-pivot basis as `net`: total
            # variation through the leg extremes + closes, so |net| <= path
            # always (triangle inequality) and path_eff is in [0, 1].
            mid = np.abs(np.diff(c[i0:i1 + 1])).sum() if i1 > i0 else 0.0
            path = abs(c[i0] - p0) + mid + abs(p1 - c[i1])
            path_eff = abs(net) / path if path > 0 else 0.0
            path_eff = min(path_eff, 1.0)
            legs.append({
                "R": int(R), "dir": int(direction),
                "i_start": int(i0), "i_end": int(i1),
                "conf_bar": int(conf), "dur_bars": int(dur),
                "pct_chg": float(pct), "atr_chg": float(atr_chg),
                "vel_pct": float(pct / dur), "vel_atr": float(atr_chg / dur),
                "path_eff": float(path_eff),
            })
    return legs
