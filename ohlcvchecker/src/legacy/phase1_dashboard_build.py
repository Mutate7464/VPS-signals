"""Phase 1 spec dashboards: prep + HTML build.

Writes (reads excursions_ext.parquet + processed bars, read-only):
  reports/viz/phase_1_dashboard.html          Panels 1-4 + controls (H, scale, regime, liquidity, market)
  reports/viz/phase_1_candles_extrema.html    Panel 5: 5 episode types, candles + volume + RVOL,
                                              horizon overlays, R=3 / R=5 pivots
  data/processed/viz_prep/v2/dashboard.json   embedded data (kept for audit/verify)

Liquidity tier: liq_pct = rank of trailing dv_med63 within (market, date) (causal, cross-section at t).
Regimes: all, low_vol (vol_reg 0), high_vol (vol_reg 2), uptrend (trd 1), down_chop (trd -1,0), mwf (wd 0,2,4).
Scales: pct (%), atr (ATR multiples), yz (mfe_pct / yz20, 1-bar YZ multiples; NaN if yz20<=0).
MAE is shown as positive downside. MAE_before_Peak is shown in ATR units for all scales.
"""
import json
import os
import time

import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.parquet as pq

from phase1_metrics import pivot_flags, atr14

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
EXT = f"{PROC}/excursions_ext.parquet"
VIZ = f"{ROOT}/reports/viz"
PREP = f"{PROC}/viz_prep/v2"
HZ = [3, 5, 8, 13, 21, 34, 55, 89, 144, 250]
SCALES = ["pct", "atr", "yz"]
MKTS = ["USD", "CAD", "Both"]
REGS = ["all", "low_vol", "high_vol", "uptrend", "down_chop", "mwf"]
LIQS = ["all", "top50", "top25"]
NBIN = 60
QLEV = [0.125, 0.25, 0.5, 0.75, 0.875]
SAMP = 200_000
PRE, POST = 120, 260
OVERLAY_H = [5, 13, 34, 89, 250]
EP_TYPES = ["median_middle50", "clean_upper_edge", "high_heat_mae", "choppy_giveback", "gap_spike"]
EP_LABEL = {
    "median_middle50": "Median middle-50% (mfe_atr closest to USD H=21 median)",
    "clean_upper_edge": "Clean upper-edge breakout (mfe_atr>=P87.5, dd_before_peak<=P25)",
    "high_heat_mae": "High-heat MAE before peak (mae_before_peak<=P12.5, mfe_atr>=P50)",
    "choppy_giveback": "Choppy giveback (close_giveback>=P50, mfe_atr>=P50, path_eff<=P25) [relaxed: spec P87.5 gives 0 rows]",
    "gap_spike": "Gap spike (gap_share>=P87.5, mfe_atr>=P50)",
}
COLS = ["market", "ticker", "date", "mfe_pct", "mae_pct", "mfe_atr", "mae_atr", "dur_peak", "dur_bottom",
        "vel_atr", "vel_pct", "path_eff", "mae_before_peak_atr", "close_giveback", "gap_share",
        "dd_before_peak_atr", "ret_pct", "vol_reg", "trd_reg", "wd", "yz20"]
DS = ds.dataset(EXT)
RNG = np.random.default_rng(42)


def log(m):
    print(m, flush=True)


def liq_table():
    t = DS.to_table(columns=["market", "ticker", "date", "dv_med63"], filter=pc.field("H") == 3).to_pandas()
    t["liq_pct"] = t.groupby(["market", "date"])["dv_med63"].rank(pct=True)
    return t[["market", "ticker", "date", "liq_pct"]]


def load_h(H, liq):
    t = DS.to_table(columns=COLS, filter=pc.field("H") == H).to_pandas()
    t = t.merge(liq, on=["market", "ticker", "date"], how="left")
    return t


def scale_arrays(t):
    pct_m = t["mfe_pct"].to_numpy(np.float64) * 100
    pct_d = -t["mae_pct"].to_numpy(np.float64) * 100
    atr_m = t["mfe_atr"].to_numpy(np.float64)
    atr_d = -t["mae_atr"].to_numpy(np.float64)
    yz = t["yz20"].to_numpy(np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        yz_ok = yz > 0
        yz_m = np.where(yz_ok, t["mfe_pct"].to_numpy(np.float64) / np.where(yz_ok, yz, 1), np.nan)
        yz_d = np.where(yz_ok, -t["mae_pct"].to_numpy(np.float64) / np.where(yz_ok, yz, 1), np.nan)
    return {"pct": (pct_m, pct_d), "atr": (atr_m, atr_d), "yz": (yz_m, yz_d)}


def masks(t):
    mkt = {"USD": (t["market"] == "USD").to_numpy(), "CAD": (t["market"] == "CAD").to_numpy(),
           "Both": np.ones(len(t), bool)}
    vr = t["vol_reg"].to_numpy(); tr = t["trd_reg"].to_numpy(); wd = t["wd"].to_numpy()
    reg = {"all": np.ones(len(t), bool), "low_vol": vr == 0, "high_vol": vr == 2, "uptrend": tr == 1,
           "down_chop": np.isin(tr, [-1, 0]), "mwf": np.isin(wd, [0, 2, 4])}
    lp = t["liq_pct"].to_numpy()
    liq = {"all": np.ones(len(t), bool), "top50": np.nan_to_num(lp, nan=-1) >= 0.5,
           "top25": np.nan_to_num(lp, nan=-1) >= 0.75}
    return mkt, reg, liq


def qfloat(x):
    return [None if not np.isfinite(v) else round(float(v), 5) for v in x]


def build_prep():
    t0 = time.time()
    liq = liq_table()
    D = {"H": HZ, "scales": SCALES, "mkts": MKTS, "regs": REGS, "liqs": LIQS, "qlev": QLEV,
         "reg_label": {"all": "All bars", "low_vol": "Low vol (tercile 0)", "high_vol": "High vol (tercile 2)",
                       "uptrend": "Uptrend (close > SMA100 +2%)", "down_chop": "Downtrend/chop",
                       "mwf": "MWF anchors"},
         "liq_label": {"all": "All", "top50": "Top 50% dollar vol", "top25": "Top 25% dollar vol"},
         "hist": {}, "edges": {}, "q": {}, "dur": {}, "heat": {}, "viol": {}, "counts": {}}
    for H in HZ:
        t = load_h(H, liq)
        n_all = len(t)
        S = scale_arrays(t)
        mk, rg, lq = masks(t)
        # per-H, per-scale edges from a fixed sample (both sides together)
        for sc in SCALES:
            m_, d_ = S[sc]
            both = np.concatenate([m_[:500_000], d_[:500_000]])
            both = both[np.isfinite(both)]
            lo = min(0.0, float(np.quantile(both, 0.005)))
            hi = max(float(np.quantile(both, 0.995)), lo + 1e-6)
            edges = np.linspace(lo, hi, NBIN + 1)
            D["edges"][f"{H}|{sc}"] = qfloat(edges)
            for mname in MKTS:
                for rname in REGS:
                    for lname in LIQS:
                        m = mk[mname] & rg[rname] & lq[lname]
                        key = f"{H}|{sc}|{mname}|{rname}|{lname}"
                        mv = m_[m]; dv = d_[m]
                        mv = mv[np.isfinite(mv)]; dv = dv[np.isfinite(dv)]
                        cm = np.histogram(np.clip(mv, lo, hi), bins=edges)[0]
                        cd = np.histogram(np.clip(dv, lo, hi), bins=edges)[0]
                        D["hist"][key] = {"mfe": cm.tolist(), "mae": cd.tolist(),
                                          "n_mfe": int(mv.size), "n_mae": int(dv.size)}
                        # quantiles from capped sample
                        def qs(v):
                            if v.size == 0:
                                return [None] * len(QLEV)
                            if v.size > SAMP:
                                v = RNG.choice(v, SAMP, replace=False)
                            return qfloat(np.quantile(v, QLEV))
                        D["q"][key] = {"mfe": qs(mv), "mae": qs(dv)}
                        if sc == "atr":
                            mbp = t["mae_before_peak_atr"].to_numpy(np.float64)[m]
                            mbp = -mbp[np.isfinite(mbp)]
                            D["q"][key]["mbp"] = qs(mbp)
                        D["counts"][key] = int(m.sum())
        # duration counts
        for mname in MKTS:
            for rname in REGS:
                for lname in LIQS:
                    m = mk[mname] & rg[rname] & lq[lname]
                    key = f"{H}|{mname}|{rname}|{lname}"
                    pk = np.clip(t["dur_peak"].to_numpy(np.int64)[m], 1, H)
                    bt = np.clip(t["dur_bottom"].to_numpy(np.int64)[m], 1, H)
                    D["dur"][key] = {"peak": np.bincount(pk, minlength=H + 1)[1:].tolist(),
                                     "bottom": np.bincount(bt, minlength=H + 1)[1:].tolist()}
        # heatmap (Both, liq all) + violin per regime
        for rname in REGS:
            m = rg[rname] & mk["Both"] & lq["all"]
            v = t["vel_atr"].to_numpy(np.float64)[m]
            pe = t["path_eff"].to_numpy(np.float64)[m]
            ok = np.isfinite(v) & np.isfinite(pe)
            v = v[ok]; pe = pe[ok]
            if v.size > SAMP:
                idx = RNG.choice(v.size, SAMP, replace=False)
                v = v[idx]; pe = pe[idx]
            if v.size:
                vlo, vhi = np.quantile(v, [0.005, 0.995])
                xe = np.linspace(vlo, vhi, 41)
                ye = np.linspace(0, 1, 26)
                z = np.histogram2d(np.clip(v, vlo, vhi), np.clip(pe, 0, 1), bins=[xe, ye])[0]
                D["heat"][f"{H}|{rname}"] = {"x": qfloat(xe), "y": qfloat(ye), "z": z.T.astype(int).tolist()}
            else:
                D["heat"][f"{H}|{rname}"] = {"x": [], "y": [], "z": []}
            vi = t["vel_atr"].to_numpy(np.float64)[m]; gv = t["close_giveback"].to_numpy(np.float64)[m]
            vi = vi[np.isfinite(vi)]; gv = gv[np.isfinite(gv)]
            D["viol"][f"{H}|{rname}"] = {
                "vel": qfloat(RNG.choice(vi, min(300, vi.size), replace=False)) if vi.size else [],
                "give": qfloat(RNG.choice(gv, min(300, gv.size), replace=False)) if gv.size else []}
        log(f"H={H} rows={n_all:,} {time.time() - t0:.0f}s")
        del t, S
    return D


def episodes(liq_unused=None):
    """Pick 5 episodes (H=21) with the spec rules; one per type. Deterministic (rng 42)."""
    t = DS.to_table(columns=["market", "ticker", "date", "mfe_atr", "mae_atr", "mae_before_peak_atr",
                             "dd_before_peak_atr", "close_giveback", "path_eff", "gap_share", "mfe_pct",
                             "ret_pct"], filter=pc.field("H") == 21).to_pandas()
    t = t.dropna(subset=["mfe_atr", "mae_before_peak_atr", "dd_before_peak_atr", "close_giveback",
                         "path_eff", "gap_share"])
    t = t.sort_values(["market", "ticker", "date"]).reset_index(drop=True)
    usd = t[t.market == "USD"]
    q = lambda s, p: float(s.quantile(p))
    med_usd = float(usd["mfe_atr"].median())
    rules = {
        "median_middle50": t.index[np.argsort((t["mfe_atr"] - med_usd).abs().to_numpy(), kind="stable")],
        "clean_upper_edge": t[(t.mfe_atr >= q(t.mfe_atr, .875)) & (t.dd_before_peak_atr <= q(t.dd_before_peak_atr, .25))].index,
        "high_heat_mae": t[(t.mae_before_peak_atr <= q(t.mae_before_peak_atr, .125)) & (t.mfe_atr >= q(t.mfe_atr, .5))].index,
        # spec rule (giveback>=P87.5 & mfe>=P50 & path_eff<=P25) matches 0 rows in H=21 (structural:
        # a giveback that large on a big gain forces a large net move, which lifts path_eff).
        # Relaxed to giveback>=P50; recorded as a deviation in the report.
        "choppy_giveback": t[(t.close_giveback >= q(t.close_giveback, .5)) & (t.mfe_atr >= q(t.mfe_atr, .5))
                             & (t.path_eff <= q(t.path_eff, .25))].index,
        "gap_spike": t[(t.gap_share >= q(t.gap_share, .875)) & (t.mfe_atr >= q(t.mfe_atr, .5))].index,
    }
    return t, rules


def bars_for(mkt, tk):
    b = pq.read_table(f"{PROC}/market={mkt}/symbol={tk}.parquet").to_pandas()
    b = b[b["ok"] == True]  # noqa: E712
    b = b[(b[["open", "high", "low", "close"]] > 0).all(axis=1)]
    return b.sort_values("date").reset_index(drop=True)


def build_episodes():
    t, rules = episodes()
    out = []
    cache = {}
    for etype in EP_TYPES:
        cand = rules[etype]
        order = list(cand) if etype == "median_middle50" else list(RNG.permutation(list(cand)))
        for idx in order:
            r = t.loc[idx]
            key = (r.market, r.ticker)
            if key not in cache:
                cache[key] = bars_for(*key)
            b = cache[key]
            d = pd.Timestamp(r.date).date()
            hit = np.flatnonzero(b["date"].to_numpy() == d)
            if hit.size != 1:
                continue
            tt = int(hit[0])
            if tt - PRE < 0 or tt + POST >= len(b):
                continue
            out.append(bar_payload(etype, r, b, tt))
            break
        else:
            raise RuntimeError(f"no valid episode for {etype}")
    return out


def bar_payload(etype, r, b, tt):
    o = b["open"].to_numpy(float); h = b["high"].to_numpy(float); l = b["low"].to_numpy(float)
    c = b["close"].to_numpy(float); v = b["volume"].to_numpy(float)
    atr = atr14(h, l, c)
    sma = pd.Series(v).rolling(20).mean().to_numpy()
    rvol = np.where(sma > 0, v / np.where(sma > 0, sma, 1), np.nan)
    s, e = tt - PRE, tt + POST + 1
    bars = {"date": [str(x) for x in b["date"].iloc[s:e]], "o": o[s:e].tolist(), "h": h[s:e].tolist(),
            "l": l[s:e].tolist(), "c": c[s:e].tolist(), "v": v[s:e].tolist(), "rvol": qfloat(rvol[s:e])}
    marks = []
    ct = c[tt]
    for H in OVERLAY_H:
        if tt + H >= len(b):
            continue
        hw = h[tt + 1:tt + H + 1]; lw = l[tt + 1:tt + H + 1]
        dp = int(np.argmax(hw)) + 1; db = int(np.argmin(lw)) + 1
        marks.append({"H": H, "peak_rel": dp, "peak_price": float(hw.max()),
                      "bottom_rel": db, "bottom_price": float(lw.min()),
                      "close_t": float(ct), "mfe_atr_21": float(r.mfe_atr) if H == 21 else None})
    # MAE_before_Peak floor for H=21 (entry-based, same definition as the store)
    hw = h[tt + 1:tt + 22]; lw = l[tt + 1:tt + 22]
    dp21 = int(np.argmax(hw)) + 1
    floor21 = float(np.min(lw[:dp21]))
    piv = {}
    for R in (3, 5):
        hi = pivot_flags(h, True, R); lo = pivot_flags(l, False, R)
        ph = [int(i - tt) for i in np.flatnonzero(hi) if s <= i <= e - 1]
        pl = [int(i - tt) for i in np.flatnonzero(lo) if s <= i <= e - 1]
        ch = [int(i + R - tt) for i in np.flatnonzero(hi) if s <= i and i + R <= e - 1]
        cl = [int(i + R - tt) for i in np.flatnonzero(lo) if s <= i and i + R <= e - 1]
        piv[f"R{R}"] = {"hi_loc": ph, "lo_loc": pl, "hi_conf": ch, "lo_conf": cl}
    return {
        "type": etype, "label": EP_LABEL[etype], "market": r.market, "ticker": r.ticker,
        "anchor_date": str(r.date), "t_rel": 0, "ret_pct": float(r.ret_pct), "mfe_atr_21": float(r.mfe_atr),
        "mae_before_peak_atr_21": float(r.mae_before_peak_atr), "close_giveback_21": float(r.close_giveback),
        "gap_share_21": float(r.gap_share), "path_eff_21": float(r.path_eff), "floor21": floor21,
        "bars": bars, "marks": marks, "pivots": piv, "bar_index_start": s,
    }


def main():
    os.makedirs(PREP, exist_ok=True)
    D = build_prep()
    with open(f"{PREP}/prep_stats.json", "w") as f:  # checkpoint before the episode step
        json.dump({k: v for k, v in D.items() if k not in ("hist", "q", "dur", "heat", "viol", "edges")}, f)
    D["episodes"] = build_episodes()
    with open(f"{PREP}/dashboard.json", "w") as f:
        json.dump(D, f, separators=(",", ":"))
    log(f"dashboard.json bytes={os.path.getsize(f'{PREP}/dashboard.json'):,}")
    from phase1_dashboard_html import write_html
    write_html(D)


if __name__ == "__main__":
    main()
