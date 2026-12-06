"""Phase-1 viz rev-C: 2x2 target-EDA dashboard + candlestick extrema page.

Spec (2026-11-23): 2x2 linked dashboard driven by top-level dropdowns
(Horizon/Scale, Units %%/ATR, Regime, Heat/Selectivity); candles page with
episode/archetype selector, zone-overlay selector, annotation-layer toggle.

Usage:
  ./.venv/bin/python src/phase1_viz_revC.py --prep    # build viz payloads
  ./.venv/bin/python src/phase1_viz_revC.py --html    # reuse payloads, rebuild HTML only
  ./.venv/bin/python src/phase1_viz_revC.py           # prep + html
"""
import json, os, sys, time
import numpy as np, pandas as pd
import pyarrow as pa, pyarrow.compute as pc, pyarrow.dataset as ds

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
EXT = f"{PROC}/excursions_ext.parquet"
LEGS = f"{PROC}/swing_legs.parquet"
VIZ = f"{ROOT}/reports/viz"
OUT = f"{PROC}/viz_prep/revC"
HZ = [3, 5, 8, 13, 21, 34, 55, 89, 144, 233]
PLOTLY = "https://cdn.plot.ly/plotly-2.35.2.min.js"
SAMPLE_N = 400_000
VIOLIN_N = 1200
RNG = np.random.default_rng(20261123)
YEARS = 20.0                      # 2006-10-26 .. 2026-10-22
PRECISION_EVENTS_PER_YR = 200     # "high precision" tier budget
os.makedirs(OUT, exist_ok=True)
os.makedirs(VIZ, exist_ok=True)

# ---- regimes (bars) / leg regimes -----------------------------------------
REG = ["all", "vol0", "vol1", "vol2", "trd-1", "trd0", "trd1",
       "rvol_hi", "rvol_lo", "gap", "nogap", "mwf", "nonmwf"]
REG_LABEL = {"all": "All", "vol0": "Vol low", "vol1": "Vol mid", "vol2": "Vol high",
             "trd-1": "Trend down", "trd0": "Trend flat", "trd1": "Trend up",
             "rvol_hi": "RVOL high", "rvol_lo": "RVOL low", "gap": "Gap days",
             "nogap": "No gap", "mwf": "MWF", "nonmwf": "non-MWF"}
HEAT = ["all", "lowheat", "highprec"]
HEAT_LABEL = {"all": "All setups", "lowheat": "Low heat (MAE_pre<0.75 ATR)",
              "highprec": f"High precision (<{PRECISION_EVENTS_PER_YR} ev/yr)"}
LEG_REG = ["all", "vol0", "vol1", "vol2", "trd-1", "trd0", "trd1"]

COLS = ["market", "wd", "mfe_pct", "mae_pct", "ret_pct", "mfe_atr", "mae_atr",
        "mae_before_peak_atr", "path_eff", "vel_atr", "vol_reg", "trd_reg",
        "zone", "zone_prox_pct", "gap_day", "rvol_hi", "close_giveback"]
CORE_Q = ["mfe_atr", "mae_atr_down", "mae_bpeak_down", "ret_pct_p", "path_eff",
          "vel_atr", "mfe_pct_p", "mae_pct_down", "giveback", "ratio_bpeak_mfe"]
QLEV = [0.10, 0.25, 0.50, 0.75, 0.90]

XED = np.round(np.arange(0, 12.5001, 0.5), 3)      # mfe_atr bins (0..12.5, 25)
YED = np.round(np.arange(-6.0, 0.0001, 0.25), 3)     # mae_before_peak bins (-6..0, 24)


def qlist(v):
    v = v[np.isfinite(v)]
    if v.size == 0:
        return [None] * len(QLEV)
    return [round(float(x), 5) for x in np.quantile(v, QLEV)]


def reg_masks(d):
    mwf = np.isin(d["wd"], [0, 2, 4])
    return {
        "all": np.ones(len(d["zone"]), bool),
        "vol0": d["vol_reg"] == 0, "vol1": d["vol_reg"] == 1, "vol2": d["vol_reg"] == 2,
        "trd-1": d["trd_reg"] == -1, "trd0": d["trd_reg"] == 0, "trd1": d["trd_reg"] == 1,
        "rvol_hi": d["rvol_hi"] == 1, "rvol_lo": d["rvol_hi"] == 0,
        "gap": d["gap_day"] == 1, "nogap": d["gap_day"] == 0,
        "mwf": mwf, "nonmwf": ~mwf,
    }


def heat_masks(d, n):
    mbp = d["mae_before_peak_atr"]          # <=0, ATR units
    mfe = d["mfe_atr"]
    frac = (PRECISION_EVENTS_PER_YR * YEARS) / max(n, 1)
    frac = min(max(frac, 1e-6), 1.0)
    # threshold on an intensity rank, but exclude degenerate penny-price rows
    # (mfe_atr > 100) whose near-zero ATR blows up the extreme quantile
    valid = np.isfinite(mfe) & (mfe < 100)
    thr = float(np.nanquantile(mfe[valid], 1 - frac)) if valid.any() else float("inf")
    return {"all": np.ones(n, bool),
            "lowheat": np.isfinite(mbp) & (mbp > -0.75),
            "highprec": valid & (mfe >= thr)}, thr, frac


def prep():
    t0 = time.time()
    pay = {"HZ": HZ, "reg": REG, "reg_label": REG_LABEL, "heat": HEAT, "heat_label": HEAT_LABEL,
           "years": YEARS, "xed": XED.tolist(), "yed": YED.tolist(), "leg_reg": LEG_REG,
           "cells": {}, "zone": {}, "path": {}, "regn": {}, "counts": {}, "prec": {}}
    DS = ds.dataset(EXT)
    for H in HZ:
        th = time.time()
        t = DS.to_table(columns=COLS, filter=pc.field("H") == H).to_pandas()
        n = len(t)
        pay["counts"][str(H)] = int(n)
        d = {c: (t[c].to_numpy().astype(np.float64) if t[c].dtype.kind == "f"
                 else t[c].to_numpy()) for c in COLS}
        d["mfe_pct_p"] = d["mfe_pct"] * 100
        d["mae_pct_down"] = -d["mae_pct"] * 100
        d["ret_pct_p"] = d["ret_pct"] * 100
        d["mae_atr_down"] = -d["mae_atr"]
        d["mae_bpeak_down"] = -d["mae_before_peak_atr"]
        d["giveback"] = d["close_giveback"]
        with np.errstate(invalid="ignore", divide="ignore"):
            d["ratio_bpeak_mfe"] = np.where(d["mfe_atr"] > 1e-9,
                                            -d["mae_before_peak_atr"] / d["mfe_atr"], np.nan)
        RM = reg_masks(d)
        HM, thr, frac = heat_masks(d, n)
        pay["prec"][str(H)] = {"thr_mfe_atr": round(thr, 4), "frac": frac}
        mk = {"USD": d["market"] == "USD", "CAD": d["market"] == "CAD", "Both": np.ones(n, bool)}
        # ---- exact zone / data-mix counts (full slice), per market -------------
        z = d["zone"]; prox = np.abs(d["zone_prox_pct"])
        for mm, mkm in mk.items():
            nn = int(mkm.sum()); zz = z[mkm]
            c = {"n": nn}
            for zv in [2, 1, 0, -1, -2]:
                c[f"zone_{zv}"] = int((zz == zv).sum())
            c["turn"] = int((np.abs(zz) == 2).sum())
            c["mid"] = int((np.abs(zz) == 1).sum())
            c["chop"] = int((zz == 0).sum())
            pp = prox[mkm]
            fin = np.isfinite(pp)
            c["prox_finite"] = int(fin.sum())
            for b in [0.05, 0.10, 0.20]:
                c[f"prox_le_{b}"] = int(np.nansum(pp <= b))
            c["mid60"] = int(np.nansum(pp > 0.20))      # interior beyond 20% -> central 60%
            c["mid80"] = int(np.nansum(pp > 0.10))      # interior beyond 10% -> central 80%
            c["turn_x_rvolhi"] = int(((np.abs(zz) == 2) & (d["rvol_hi"][mkm] == 1)).sum())
            c["turn_x_gap"] = int(((np.abs(zz) == 2) & (d["gap_day"][mkm] == 1)).sum())
            pay["zone"][f"{H}|{mm}"] = c
        # ---- sample -----------------------------------------------------------
        idx = RNG.choice(n, min(SAMPLE_N, n), replace=False); idx.sort()
        s = {k: v[idx] for k, v in d.items()}
        sRM = reg_masks(s); sHM, _, _ = heat_masks(s, len(idx))
        sMk = {"USD": s["market"] == "USD", "CAD": s["market"] == "CAD",
               "Both": np.ones(len(idx), bool)}
        pcx = (XED[:-1] + XED[1:]) / 2
        pcy = (YED[:-1] + YED[1:]) / 2
        for mm in ["USD", "CAD", "Both"]:
            for rg in REG:
                for ht in HEAT:
                    m = sMk[mm] & sRM[rg] & sHM[ht]
                    nsm = int(m.sum())
                    if nsm < 40:
                        continue
                    cell = {"n": nsm, "q": {k: qlist(s[k][m]) for k in CORE_Q}}
                    xv = s["mfe_atr"][m]; yv = s["mae_before_peak_atr"][m]
                    ok = np.isfinite(xv) & np.isfinite(yv)
                    xc = np.clip(xv[ok], XED[0], XED[-1] - 1e-9)
                    yc = np.clip(yv[ok], YED[0], YED[-1] - 1e-9)
                    hz, _, _ = np.histogram2d(xc, yc, bins=[XED, YED])
                    cell["heat2d"] = hz.astype(int).tolist()      # shape (len XED-1, len YED-1)
                    pay["cells"][f"{H}|{mm}|{rg}|{ht}"] = cell
            # path_eff sample by regime (for violin) + annualized freq
            pv = s["path_eff"]
            pv = np.where(np.isfinite(pv), np.clip(pv, 0, 1), np.nan)
            pay["path"][f"{H}|{mm}"] = {}
            pay["regn"][f"{H}|{mm}"] = {rg: int((mk[mm] & RM[rg]).sum()) for rg in REG}
            for rg in REG:
                m = sMk[mm] & sRM[rg]
                arr = pv[m]; arr = arr[np.isfinite(arr)]
                if arr.size == 0:
                    continue
                take = RNG.choice(arr.size, min(VIOLIN_N, arr.size), replace=False)
                pay["path"][f"{H}|{mm}"][rg] = [round(float(v), 4) for v in arr[take]]
        print(f"H={H} n={n:,} sample={len(idx):,} cells={len(pay['cells'])} "
              f"prec_thr={thr:.2f} {time.time()-th:.0f}s", flush=True)
        del t, d, s
    # ---- swing legs ----------------------------------------------------------
    legs = pd.read_parquet(LEGS)
    legs["abs_vel_atr"] = legs["vel_atr"].abs()
    legs["abs_pct"] = legs["pct_chg"].abs()
    nleg = len(legs)
    pay["legs_n"] = int(nleg)
    LEGM = {"USD": legs.market == "USD", "CAD": legs.market == "CAD",
            "Both": np.ones(nleg, bool)}
    LEGRM = {"all": np.ones(nleg, bool), "vol0": legs.vol_reg == 0, "vol1": legs.vol_reg == 1,
             "vol2": legs.vol_reg == 2, "trd-1": legs.trd_reg == -1, "trd0": legs.trd_reg == 0,
             "trd1": legs.trd_reg == 1}
    pay["legs"] = {}

    def lhist(sub):
        if len(sub) < 20:
            return None
        dv = np.clip(sub.dur_bars.to_numpy(int), 1, 120)
        dh = np.bincount(dv, minlength=121)[1:].tolist()
        va = sub.abs_vel_atr.to_numpy(float); va = va[np.isfinite(va)]
        edges = np.unique(np.quantile(va, np.linspace(0, 1, 31))) if va.size else np.array([0.0, 1.0])
        if edges.size < 2:
            edges = np.array([0.0, float(va.max()) + 1e-6]) if va.size else np.array([0.0, 1.0])
        vh = {"edges": [round(float(x), 4) for x in edges],
              "counts": np.histogram(va, bins=edges)[0].tolist()}
        return {"n": int(len(sub)), "dur_hist": dh, "vel_hist": vh,
                "dur_med": float(sub.dur_bars.median()), "dur_mean": float(sub.dur_bars.mean()),
                "pct_med": float(sub.abs_pct.median()), "vel_atr_med": float(sub.abs_vel_atr.median()),
                "eff_med": float(sub.path_eff.median())}

    Rvals = [int(x) for x in sorted(legs.R.unique())]
    pay["legsR"] = Rvals
    for mm, mkm in LEGM.items():
        for rg, rgm in LEGRM.items():
            for dd_ in (1, -1):
                for R in Rvals:
                    h = lhist(legs[mkm & rgm & (legs.dir == dd_) & (legs.R == R)])
                    if h:
                        pay["legs"][f"{mm}|{rg}|{dd_}|{R}"] = h
    json.dump(pay, open(f"{OUT}/target_payload.json", "w"), separators=(",", ":"))
    print("payload bytes", os.path.getsize(f"{OUT}/target_payload.json"),
          "legs", nleg, "elapsed", round(time.time() - t0, 1), "s", flush=True)
    return pay


# ---- candlestick prep ------------------------------------------------------
def atr14(h, l, c):
    tr = np.maximum(h - l, np.maximum(np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    a = tr.copy()
    for i in range(1, len(tr)):
        a[i] = (a[i - 1] * 13 + tr[i]) / 14
    return a


def piv_flags(h, l, R):
    n = len(h); hi = np.zeros(n, bool); lo = np.zeros(n, bool)
    for i in range(R, n - R):
        hi[i] = (h[i] >= h[i - R:i + R + 1].max()) and (h[i] > h[i - R:i].max())
        lo[i] = (l[i] <= l[i - R:i + R + 1].min()) and (l[i] < l[i - R:i].min())
    return hi, lo


def build_candles(pay):
    PRE, POST = 120, 260; CTX = [5, 13, 21, 34, 89, 233]
    EX = ds.dataset(EXT)
    # ---- pick one concrete episode per archetype from the real store ----------
    tk = [("USD", "AAPL"), ("USD", "NVDA"), ("USD", "SMCI"), ("CAD", "RY"), ("CAD", "HUT")]
    h21 = EX.to_table(columns=["market", "ticker", "date", "zone", "zone_prox_pct",
                               "gap_day", "rvol_hi", "mfe_atr", "mae_atr",
                               "mae_before_peak_atr", "close_giveback", "ret_pct",
                               "path_eff", "dur_peak", "dur_bottom"],
                      filter=pc.field("H") == 21).to_pandas()
    h21 = h21[h21.ticker.isin([t for _, t in tk])]
    h21["ds"] = h21.date.astype(str)

    def pick(df, cond, key, asc):
        c = df[cond]
        if len(c) == 0:
            c = df
        return c.sort_values(key, ascending=asc).iloc[0]

    wanted = ["clean_lowheat_up", "high_heat_giveback", "turning_5_10_reversal",
              "middle_trend_leg", "gap_high_rvol_spike"]
    label = {"clean_lowheat_up": "Clean Low-Heat Up-Leg",
             "high_heat_giveback": "High-Heat / Giveback Trap",
             "turning_5_10_reversal": "5-10% Turning Reversal",
             "middle_trend_leg": "Middle 60-80% Trend Leg",
             "gap_high_rvol_spike": "Gap / High-RVOL Spike"}
    picks = {}
    for tkr in ["AAPL", "NVDA", "SMCI", "RY", "HUT"]:
        sub = h21[h21.ticker == tkr]
        if len(sub) == 0:
            continue
        for w in wanted:
            if w in picks:
                continue
            if w == "clean_lowheat_up":
                r = pick(sub, (sub.mfe_atr > 3) & (sub.mae_before_peak_atr > -0.4) & (sub.ret_pct > 0), "mfe_atr", False)
            elif w == "high_heat_giveback":
                r = pick(sub, (sub.close_giveback > 0.7) & (sub.mfe_atr > 2), "close_giveback", False)
            elif w == "turning_5_10_reversal":
                r = pick(sub, (np.abs(sub.zone) == 2) & (sub.mfe_atr > 1.5), "mfe_atr", False)
            elif w == "middle_trend_leg":
                r = pick(sub, (sub.zone == 1) & (sub.ret_pct > 0.03) & (sub.path_eff > 0.25), "ret_pct", False)
            else:
                r = pick(sub, (sub.gap_day == 1) & (sub.rvol_hi == 1), "mfe_atr", False)
            picks[w] = r
    eps = []
    for w in wanted:
        if w not in picks:
            continue
        r = picks[w]
        mkt, tkr = r.market, r.ticker
        raw = pd.read_parquet(f"{PROC}/market={mkt}/symbol={tkr}.parquet",
                              columns=["date", "open", "high", "low", "close", "volume", "ok"])
        df = raw[raw.ok].sort_values("date").reset_index(drop=True); n = len(df)
        dstr = df["date"].astype(str).to_numpy()
        h = df.high.to_numpy(np.float32); l = df.low.to_numpy(np.float32)
        c = df.close.to_numpy(np.float32); o = df.open.to_numpy(np.float32)
        v = df.volume.to_numpy(np.float32)
        atr = atr14(h, l, c).astype(np.float32)
        t_idx = int(np.where(dstr == r.ds)[0][0])
        s, e = max(0, t_idx - PRE), min(n, t_idx + POST + 1)
        tt = min(max(t_idx, PRE), n - 1 - POST)
        s, e = tt - PRE, tt + POST + 1
        ex = EX.to_table(columns=["date", "H", "zone", "zone_prox_pct", "gap_day", "atr_gap",
                                  "rvol_hi", "mfe_atr", "mae_atr", "ret_pct", "dur_peak",
                                  "dur_bottom", "mae_before_peak_atr", "close_giveback"],
                         filter=(pc.field("market") == mkt) & (pc.field("ticker") == tkr)).to_pandas()
        ex["ds"] = ex.date.astype(str)
        zmap = {rr.ds: (int(rr.zone), float(rr.zone_prox_pct), int(rr.gap_day),
                        float(rr.atr_gap), int(rr.rvol_hi))
                for rr in ex[ex.H == 3].itertuples()}
        hi3, lo3 = piv_flags(h, l, 3); hi5, lo5 = piv_flags(h, l, 5)
        bars = []
        for i in range(s, e):
            ds_ = dstr[i]; z = zmap.get(ds_, (0, float("nan"), 0, float("nan"), 0))
            gap_ohlc = int(abs(o[i] / c[i - 1] - 1) > 0.04) if i > 0 else 0
            bars.append({"rel": int(i - tt), "date": ds_, "o": float(o[i]), "h": float(h[i]),
                         "l": float(l[i]), "c": float(c[i]), "v": float(v[i]), "atr": float(atr[i]),
                         "zone": z[0], "prox": z[1], "gap_day": z[2], "atr_gap": z[3], "rvol_hi": z[4],
                         "gap_ohlc": gap_ohlc,
                         "p3": int(1 if hi3[i] else (-1 if lo3[i] else 0)),
                         "p5": int(1 if hi5[i] else (-1 if lo5[i] else 0))})
        marks = {}
        for hh in CTX:
            hw = h[tt + 1:tt + hh + 1]; lw = l[tt + 1:tt + hh + 1]
            if len(hw) == hh:
                marks[str(hh)] = {"peak_rel": int(np.argmax(hw) + 1), "peak": float(hw.max()),
                                  "bottom_rel": int(np.argmin(lw) + 1), "bottom": float(lw.min())}
        ctx = {}
        for _, rr in ex[ex.ds == r.ds].iterrows():
            hh = int(rr.H)
            for f_ in ["mfe_atr", "mae_atr", "ret_pct", "mae_before_peak_atr", "close_giveback"]:
                ctx[f"{f_}_h{hh}"] = float(rr[f_])
            ctx[f"dur_peak_h{hh}"] = float(rr.dur_peak); ctx[f"dur_bottom_h{hh}"] = float(rr.dur_bottom)
        eps.append({"id": f"{mkt}_{tkr}_{w}", "archetype": w, "label": label[w],
                    "market": mkt, "ticker": tkr, "anchor": r.ds, "t": tt,
                    "close_t": float(c[tt]), "atr_t": float(atr[tt]), "zone": int(r.zone),
                    "prox": float(r.zone_prox_pct), "gap_day": int(r.gap_day), "rvol_hi": int(r.rvol_hi),
                    "ctx": ctx, "bars": bars, "marks": marks})
    json.dump(eps, open(f"{OUT}/candle_payload.json", "w"), separators=(",", ":"))
    print("candle eps", len(eps), "bytes", os.path.getsize(f"{OUT}/candle_payload.json"), flush=True)
    return eps


if __name__ == "__main__":
    do_prep = "--html" not in sys.argv
    pay = prep() if do_prep else json.load(open(f"{OUT}/target_payload.json"))
    eps = build_candles(pay) if do_prep else json.load(open(f"{OUT}/candle_payload.json"))
    import phase1_viz_revC_html as HB   # separate module to keep this file readable
    HB.build_htmls(pay, eps, PAGE_PLOTLY=PLOTLY, VIZ=VIZ)
