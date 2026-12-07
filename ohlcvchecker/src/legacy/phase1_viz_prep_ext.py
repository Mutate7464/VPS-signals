"""Phase 1 extended viz prep: pre-aggregations for the target-EDA Plotly dashboards.

Inputs (read-only):
  data/processed/excursions_ext.parquet         (one row per market,ticker,date,H)
  data/processed/market={USD,CAD}/symbol=*.parquet  (OHLC, used for candle episodes)
Outputs -> data/processed/viz_prep/:
  hist.parquet          Panel A: binned counts (long: H,regime,market,metric,bin)
  hist_stats.parquet    Panel A: quantiles + occurrence rates (wide, one row per cell)
  payoff.parquet        Panel B: quantiles of mfe/mae/dd/ret, medians/means of path/vel
  dur.parquet           Panel C: histogram of dur_peak / dur_bottom, k=1..H
  vel.parquet           Panel D: Tukey box stats on <=200k sample per cell
  candle_slices.parquet candle viewer: 12 episodes x 561 bars + context + R=3 pivots
  meta.json             bin edges, regime labels, horizons, episodes, row counts
Horizon-by-horizon (pyarrow filter on H only), float32, checkpointed per H in
viz_prep/_ckpt (deleted at the end unless --keep-ckpt). Single process, no n_jobs.

Usage:  .venv/bin/python src/phase1_viz_prep_ext.py [--force] [--keep-ckpt]
"""
import argparse
import json
import os
import resource
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
EXT = f"{PROC}/excursions_ext.parquet"
OUT = f"{PROC}/viz_prep"
CKPT = f"{OUT}/_ckpt"
LOG = f"{ROOT}/logs/phase1_viz_prep_ext.log"
DS = ds.dataset(EXT)

HZ = [3, 5, 8, 13, 21, 34, 55, 89, 144, 250]
MARKETS = ["USD", "CAD"]
MKT_CODE = {"USD": 0, "CAD": 1}
REGIMES = ["all", "vol0", "vol1", "vol2", "trd-1", "trd0", "trd1", "mwf", "nonmwf"]
REG_CODE = {r: i for i, r in enumerate(REGIMES)}
REG_LABEL = {
    "all": "All entries", "vol0": "Vol tercile low (vol_reg=0)",
    "vol1": "Vol tercile mid (vol_reg=1)", "vol2": "Vol tercile high (vol_reg=2)",
    "trd-1": "Trend down (close < SMA100*0.98)", "trd0": "Trend flat (SMA100 band)",
    "trd1": "Trend up (close > SMA100*1.02)",
    "mwf": "Entry weekday Mon/Wed/Fri", "nonmwf": "Entry weekday Tue/Thu (non-MWF)",
}
HIST_METRICS = ["mfe_pct", "mae_pct_down", "ret_pct", "mfe_atr", "mae_atr_down"]
HIST_SRC = {"mfe_pct": "mfe_pct_p", "mae_pct_down": "mae_pct_down", "ret_pct": "ret_pct_p",
            "mfe_atr": "mfe_atr", "mae_atr_down": "mae_atr_down"}
PCT_HIST = {"mfe_pct", "mae_pct_down", "ret_pct"}
# ATR edges: 0.25 ATR steps over [-15, 40]; under/overflow bins kept.
ATR_EDGES = np.round(np.arange(-15, 40.25, 0.25), 4)
# %-edges (percent units): 0.5% steps within +-5%, geometric 5%..60% beyond.
PCT_EDGES = np.unique(np.round(np.concatenate([-np.geomspace(60, 5, 41), np.linspace(-5, 5, 21),
                                                 np.geomspace(5, 60, 41)]), 6))
K_ATR = np.round(np.arange(0.5, 6.0001, 0.25), 2)                       # 23 thresholds
K_PCT = np.array([0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40], float)
Q_LEVELS = [0.125, 0.25, 0.5, 0.75, 0.875, 0.05, 0.95]
Q_NAMES = ["q125", "q25", "q50", "q75", "q875", "q05", "q95"]
PAY_Q = [0.125, 0.25, 0.5, 0.75, 0.875]
PAY_QN = ["q125", "q25", "q50", "q75", "q875"]
SAMPLE_N = 200_000
PIV_R = 3
PRE, POST = 300, 260
CTX_H = [5, 13, 21, 34, 89, 250]
# Chosen by data (see meta.json 'candle_pick_stats'): mega-cap, volatile/meme, steady bank, gap-heavy.
CANDLE_TICKERS = [("USD", "AAPL", "mega_cap_liquid"), ("USD", "SMCI", "volatile_meme"),
                  ("CAD", "RY", "steady_financial"), ("CAD", "HUT", "gap_heavy_choppy")]
EP_TYPES = {"a": "median_move", "b": "tail_breakout", "c": "mae_spike"}
CELL_COLS = ["mfe_pct_p", "mae_pct_p", "mae_pct_down", "ret_pct_p", "mfe_atr", "mae_atr",
             "mae_atr_down", "dd_before_peak_atr", "path_eff", "vel_pct_p", "vel_atr", "vel_pct_net_p", "vel_atr_net",
             "dur_peak", "dur_bottom"]
LOGF = None


def log(msg):
    print(msg, flush=True)
    if LOGF is not None:
        LOGF.write(msg + "\n")
        LOGF.flush()


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_pq(df, path):
    df.to_parquet(path, compression="zstd", index=False)


# ---------------------------------------------------------------- Panels A-D
def load_h(H):
    t = DS.to_table(columns=["market", "date", "mfe_pct", "mae_pct", "ret_pct", "mfe_atr", "mae_atr",
                             "dur_peak", "dur_bottom", "vel_pct", "vel_atr", "vel_pct_net", "vel_atr_net",
                             "dd_before_peak_atr", "path_eff", "vol_reg", "trd_reg"],
                    filter=pc.field("H") == H)
    d = {"usd": np.asarray(pc.equal(t["market"], "USD").to_numpy())}
    days = np.asarray(pc.cast(t["date"], pa.int32()).to_numpy()).astype(np.int32)
    d["wd"] = ((days + 3) % 7).astype(np.int8)          # 1970-01-01 was Thu (=3), Mon=0
    d["_nonfinite"] = {}
    for c in ["mfe_pct", "mae_pct", "ret_pct", "mfe_atr", "mae_atr", "vel_pct", "vel_atr", "vel_pct_net", "vel_atr_net",
              "dd_before_peak_atr", "path_eff"]:
        a = np.asarray(t[c].to_numpy()).astype(np.float32)
        bad = ~np.isfinite(a)                    # upstream inf (ATR=0 divisions) -> missing
        d["_nonfinite"][c] = int(bad.sum())
        a[bad] = np.nan
        d[c] = a
    for c in ["dur_peak", "dur_bottom"]:
        d[c] = np.asarray(t[c].to_numpy()).astype(np.int16)
    for c in ["vol_reg", "trd_reg"]:
        d[c] = np.asarray(t[c].to_numpy()).astype(np.int8)
    del t
    d["mfe_pct_p"] = d["mfe_pct"] * np.float32(100)     # percent units
    d["mae_pct_p"] = d["mae_pct"] * np.float32(100)
    d["mae_pct_down"] = -d["mae_pct_p"]                   # positive downside
    d["ret_pct_p"] = d["ret_pct"] * np.float32(100)
    d["vel_pct_p"] = d["vel_pct"] * np.float32(100)
    d["vel_pct_net_p"] = d["vel_pct_net"] * np.float32(100)
    d["mae_atr_down"] = -d["mae_atr"]
    return d


def srt(x):
    x = x[~np.isnan(x)]
    return np.sort(x)


def rate_ge(sv, thr):
    n = max(sv.size, 1)
    return ((sv.size - np.searchsorted(sv, thr, side="left")) / n).astype(np.float32)


def box(v):
    q1, med, q3, p05, p95 = np.quantile(v, [0.25, 0.5, 0.75, 0.05, 0.95])
    iqr = q3 - q1
    return {"q1": q1, "med": med, "q3": q3,
            "lowerfence": max(v.min(), q1 - 1.5 * iqr), "upperfence": min(v.max(), q3 + 1.5 * iqr),
            "p05": p05, "p95": p95}


def process_h(H):
    t0 = time.time()
    d = load_h(H)
    N = len(d["usd"])
    mwf = np.isin(d["wd"], [0, 2, 4])
    RM = {"all": None, "vol0": d["vol_reg"] == 0, "vol1": d["vol_reg"] == 1, "vol2": d["vol_reg"] == 2,
          "trd-1": d["trd_reg"] == -1, "trd0": d["trd_reg"] == 0, "trd1": d["trd_reg"] == 1,
          "mwf": mwf, "nonmwf": ~mwf}
    rows = {k: [] for k in ["hist", "stats", "payoff", "dur", "vel"]}
    counts = {"rows": int(N), "cells": {}, "oob_dur": {}, "nonfinite_set_to_nan": d["_nonfinite"],
              "path_eff_gt_1": int(np.nansum(d["path_eff"] > 1))}
    for mkt in MARKETS:
        mk = d["usd"] if mkt == "USD" else ~d["usd"]
        counts[mkt] = int(mk.sum())
        for reg in REGIMES:
            m = mk if RM[reg] is None else (mk & RM[reg])
            idx = np.flatnonzero(m)
            n = int(idx.size)
            counts["cells"][f"{mkt}|{reg}"] = n
            cell = {c: d[c][idx] for c in CELL_COLS}
            rc = {"H": H, "regime": REG_CODE[reg], "market": MKT_CODE[mkt]}

            # ---- hist (counts) + stats (quantiles, rates)
            sv = {}
            for mi, mname in enumerate(HIST_METRICS):
                v = srt(cell[HIST_SRC[mname]])
                sv[mname] = v
                edges = PCT_EDGES if mname in PCT_HIST else ATR_EDGES
                cnt = np.bincount(np.searchsorted(edges, v, side="right"), minlength=len(edges) + 1)
                assert cnt.sum() == v.size
                k = np.arange(len(edges) + 1)
                rows["hist"].append(pd.DataFrame({
                    "H": np.full(k.size, H, np.int16), "regime": np.full(k.size, REG_CODE[reg], np.int8),
                    "market": np.full(k.size, MKT_CODE[mkt], np.int8), "metric": np.full(k.size, mi, np.int8),
                    "bin": k.astype(np.int16),
                    "lo": np.concatenate([[-np.inf], edges]).astype(np.float32),
                    "hi": np.concatenate([edges, [np.inf]]).astype(np.float32),
                    "count": cnt.astype(np.int32)}))
            st = dict(rc, n=n)
            for mname in HIST_METRICS:
                v = sv[mname]
                q = np.quantile(v, Q_LEVELS) if v.size else np.full(len(Q_LEVELS), np.nan)
                for qn, qv in zip(Q_NAMES, q):
                    st[f"{mname}_{qn}"] = np.float32(qv)
            for thr, names_src in [(K_ATR, ("mfe_atr", "mae_atr_down", "atr")),
                                   (K_PCT, ("mfe_pct", "mae_pct_down", "pct"))]:
                r_up = rate_ge(sv[names_src[0]], thr)
                r_dn = rate_ge(sv[names_src[1]], thr)
                for j, k_ in enumerate(thr):
                    kn = f"{k_:g}".replace(".", "p")
                    st[f"rate_{names_src[0]}_ge_{kn}"] = float(r_up[j])
                    st[f"rate_{names_src[1]}_ge_{kn}"] = float(r_dn[j])
            rows["stats"].append(st)

            # ---- payoff (Panel B)
            pay = dict(rc, n=n)
            for short, src in [("mfe_pct", "mfe_pct_p"), ("mfe_atr", "mfe_atr"), ("mae_pct", "mae_pct_p"),
                               ("mae_atr", "mae_atr"), ("dd_atr", "dd_before_peak_atr"),
                               ("ret_pct", "ret_pct_p")]:
                v = srt(cell[src])
                q = np.quantile(v, PAY_Q)
                for qn, qv in zip(PAY_QN, q):
                    pay[f"payoff_{short}_{qn}"] = np.float32(qv)
            for short, src in [("path_eff", "path_eff"), ("vel_pct", "vel_pct_p"), ("vel_atr", "vel_atr")]:
                v = srt(cell[src])
                pay[f"payoff_{short}_mean"] = np.float32(v.mean())
                pay[f"payoff_{short}_med"] = np.float32(np.median(v))
            rows["payoff"].append(pay)

            # ---- dur (Panel C): counts at k=1..H
            for wi, src in enumerate(["dur_peak", "dur_bottom"]):
                dv = np.clip(cell[src].astype(np.int64), 0, H + 1)
                cnt = np.bincount(dv, minlength=H + 2)
                counts["oob_dur"][f"{H}|{mkt}|{reg}|{src}"] = int(n - cnt[1:H + 1].sum())
                kk = np.arange(1, H + 1)
                rows["dur"].append(pd.DataFrame({
                    "H": np.full(H, H, np.int16), "regime": np.full(H, REG_CODE[reg], np.int8),
                    "market": np.full(H, MKT_CODE[mkt], np.int8), "which": np.full(H, wi, np.int8),
                    "k": kk.astype(np.int16), "count": cnt[1:H + 1].astype(np.int32)}))

            # ---- vel (Panel D): Tukey box stats on a max-200k sample
            rng = np.random.default_rng([H, REG_CODE[reg], MKT_CODE[mkt], 20261122])
            sel = rng.choice(n, SAMPLE_N, replace=False) if n > SAMPLE_N else np.arange(n)
            vrow = dict(rc, n_sample=int(sel.size))
            for short, src in [("vel_pct", "vel_pct_p"), ("vel_atr", "vel_atr"), ("path_eff", "path_eff")]:
                v = cell[src][sel]
                v = v[~np.isnan(v)]
                b = box(v)
                for kname in ["q1", "med", "q3", "lowerfence", "upperfence", "p05", "p95"]:
                    vrow[f"{short}_{kname}"] = np.float32(b[kname])
            rows["vel"].append(vrow)
            del cell, sv
    for name, key in [("hist", "hist"), ("stats", "hist_stats"), ("payoff", "payoff"), ("dur", "dur"), ("vel", "vel")]:
        part = rows[name]
        df = pd.concat(part, ignore_index=True) if part and isinstance(part[0], pd.DataFrame) else pd.DataFrame(part)
        write_pq(df, f"{CKPT}/{key}_H{H}.parquet")
    with open(f"{CKPT}/counts_H{H}.json", "w") as f:
        json.dump(counts, f)
    log(f"  H={H:>3} rows={N:,} USD={counts['USD']:,} CAD={counts['CAD']:,} "
        f"rss={rss_mb():.0f}MB {time.time() - t0:.0f}s")


def assemble():
    tables = {}
    for key in ["hist", "hist_stats", "payoff", "dur", "vel"]:
        dfs = [pd.read_parquet(f"{CKPT}/{key}_H{H}.parquet") for H in HZ]
        df = pd.concat(dfs, ignore_index=True)
        dtype_map = {"H": "int16", "regime": "int8", "market": "int8", "metric": "int8", "which": "int8",
                     "bin": "int16", "k": "int16", "count": "int32", "n": "int32", "n_sample": "int32"}
        df = df.astype({c: t for c, t in dtype_map.items() if c in df.columns})
        for c in df.columns:
            if df[c].dtype == np.float64:
                df[c] = df[c].astype(np.float32)
        tables[key] = df
    sizes = {}
    for key, df in tables.items():
        write_pq(df, f"{OUT}/{key}.parquet")
    counts = {H: json.load(open(f"{CKPT}/counts_H{H}.json")) for H in HZ}
    return tables, counts


# ---------------------------------------------------------------- candles
def atr14(h, l, c):  # Wilder ATR, causal; identical to src/phase1_target_eda_ext.py
    tr = np.maximum(h - l, np.maximum(np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    a = tr.copy()
    for i in range(1, len(tr)):
        a[i] = (a[i - 1] * 13 + tr[i]) / 14
    return a


def pivot_flags(h, l, R):
    n = len(h)
    hi = np.zeros(n, bool)
    lo = np.zeros(n, bool)
    for i in range(R, n - R):
        hi[i] = (h[i] >= h[i - R:i + R + 1].max()) and (h[i] > h[i - R:i].max())
        lo[i] = (l[i] <= l[i - R:i + R + 1].min()) and (l[i] < l[i - R:i].min())
    return hi, lo


def build_candles(payoff):
    eps, bars_all, ctx_list, checks = [], [], [], {}
    cols_ex = ["date", "H", "mfe_pct", "mae_pct", "mfe_atr", "mae_atr", "ret_pct", "dur_peak",
               "dur_bottom", "dd_before_peak_atr"]
    band = {}
    for mkt in MARKETS:
        r = payoff[(payoff.H == 21) & (payoff.regime == REG_CODE["all"]) & (payoff.market == MKT_CODE[mkt])].iloc[0]
        band[mkt] = {q: float(r[f"payoff_ret_pct_{q}"]) for q in PAY_QN}
    for mkt, tk, cat in CANDLE_TICKERS:
        raw = pd.read_parquet(f"{PROC}/market={mkt}/symbol={tk}.parquet",
                              columns=["date", "open", "high", "low", "close", "volume", "ok"])
        df = raw[raw["ok"]].sort_values("date").reset_index(drop=True)
        n = len(df)
        dstr = df["date"].astype(str).to_numpy()
        idx_map = {s: i for i, s in enumerate(dstr)}
        h = df["high"].to_numpy(np.float32)
        l = df["low"].to_numpy(np.float32)
        c = df["close"].to_numpy(np.float32)
        atr = atr14(h, l, c).astype(np.float32)
        hi_f, lo_f = pivot_flags(h, l, PIV_R)
        gap = np.abs(df["open"].to_numpy(np.float64)[1:] / c[:-1].astype(np.float64) - 1) > 0.04
        all21 = DS.to_table(columns=["date", "mfe_pct", "mfe_atr", "mae_atr", "ret_pct"],
                            filter=(pc.field("market") == mkt) & (pc.field("ticker") == tk) & (pc.field("H") == 21)).to_pandas()
        all21["ds"] = all21["date"].astype(str)
        all21["t"] = all21["ds"].map(idx_map)
        assert all21["t"].notna().all(), f"{mkt} {tk}: excursion date not in ok-series"
        all21["t"] = all21["t"].astype(int)
        # implied-ATR cross-check against excursions' mfe_atr definition
        ok_rows = all21[all21.mfe_atr.abs() > 1]
        implied = c[ok_rows.t.to_numpy()].astype(np.float64) * ok_rows.mfe_pct.to_numpy() / ok_rows.mfe_atr.to_numpy()
        rel = np.abs(implied / atr[ok_rows.t.to_numpy()] - 1)
        checks[f"{mkt}|{tk}"] = {"median_abs_rel_diff_implied_vs_atr14": float(np.median(rel)),
                                 "p95_abs_rel_diff": float(np.quantile(rel, 0.95)),
                                 "gap_rate_gt4pct": float(gap.mean()), "gap_events": int(gap.sum()),
                                 "bars": int(n), "vol_ann": float(np.std(np.diff(np.log(c.astype(np.float64)))) * np.sqrt(252))}
        v = all21[(all21.t >= PRE) & (all21.t <= n - 1 - POST)].copy()
        picks = []
        used = set()
        for code, dist_col, sel_col, target in [
            ("a", (v.ret_pct - v.ret_pct.median()).abs(), "ret_pct", float(v.ret_pct.median())),
            ("b", (v.mfe_atr - v.mfe_atr.quantile(0.95)).abs(), "mfe_atr", float(v.mfe_atr.quantile(0.95))),
            ("c", (v.mae_atr - v.mae_atr.quantile(0.05)).abs(), "mae_atr", float(v.mae_atr.quantile(0.05)))]:
            for j in dist_col.sort_values(kind="stable").index:
                t = int(v.loc[j, "t"])
                if t not in used:
                    used.add(t)
                    picks.append((code, t, sel_col, float(v.loc[j, sel_col]), target, v.loc[j, "ds"]))
                    break
        for code, t, sel_col, sel_val, target, dstr_t in picks:
            eid = f"{mkt}_{tk}_{code}_{dstr_t}"
            ctx_ex = DS.to_table(columns=cols_ex, filter=(pc.field("market") == mkt) & (pc.field("ticker") == tk)
                                 & pc.field("H").isin(CTX_H) & (pc.field("date") == pa.scalar(datetime.strptime(dstr_t, "%Y-%m-%d").date(), pa.date32()))).to_pandas()
            ctx = {"episode_id": eid, "ticker": tk, "market": mkt, "anchor_type": EP_TYPES[code],
                   "anchor_date": dstr_t, "t_index": t, "close_t": float(c[t]), "atr14_t": float(atr[t])}
            assert len(ctx_ex) == len(CTX_H), f"{eid}: context rows {len(ctx_ex)}"
            for _, r in ctx_ex.iterrows():  # percent units for pct fields
                hh = int(r.H)
                for f_ in ["mfe_pct", "mae_pct", "mfe_atr", "mae_atr", "ret_pct"]:
                    ctx[f"{f_}_h{hh}"] = float(r[f_]) * (100.0 if f_ in ("mfe_pct", "mae_pct", "ret_pct") else 1.0)
                for f_ in ["dur_peak", "dur_bottom", "dd_before_peak_atr"]:
                    ctx[f"{f_}_h{hh}"] = float(r[f_])
            ctx["band50_lo"] = c[t] * (1 + band[mkt]["q25"] / 100.0)
            ctx["band50_hi"] = c[t] * (1 + band[mkt]["q75"] / 100.0)
            ctx["band75_lo"] = c[t] * (1 + band[mkt]["q125"] / 100.0)
            ctx["band75_hi"] = c[t] * (1 + band[mkt]["q875"] / 100.0)
            s, e = t - PRE, t + POST + 1
            sl = df.iloc[s:e]
            b = pd.DataFrame({"episode_id": eid, "bar_rel": np.arange(-PRE, POST + 1).astype(np.int16),
                              "date": sl["date"].to_numpy(), "open": sl["open"].to_numpy(np.float32),
                              "high": sl["high"].to_numpy(np.float32), "low": sl["low"].to_numpy(np.float32),
                              "close": sl["close"].to_numpy(np.float32), "volume": sl["volume"].to_numpy(np.float32),
                              "ok": True, "atr14": atr[s:e]})
            piv_side = np.zeros(e - s, np.int8)
            conf_side = np.zeros(e - s, np.int8)
            conf_src = pd.array([pd.NA] * (e - s), dtype="Int16")
            n_hi = n_lo = 0
            for i in range(s, e - PIV_R):
                if hi_f[i]:
                    piv_side[i - s] = 1; n_hi += 1
                elif lo_f[i]:
                    piv_side[i - s] = -1; n_lo += 1
                else:
                    continue
                conf_side[i + PIV_R - s] = piv_side[i - s]
                conf_src[i + PIV_R - s] = i - t
            b["piv_side"] = piv_side
            b["piv_conf_side"] = conf_side
            b["piv_src_rel"] = pd.Series(conf_src, dtype="Int16")
            for k_, v_ in ctx.items():
                if k_ != "episode_id":
                    b[k_] = v_
            bars_all.append(b)
            ctx_list.append(dict(ctx, selection_rule=f"{code}:{EP_TYPES[code]}", selection_col=sel_col,
                                 selection_value=sel_val, target_value=target, n_pivots_hi=n_hi, n_pivots_lo=n_lo,
                                 bars=int(e - s)))
            eps.append({"episode_id": eid, "ticker": tk, "market": mkt, "category": cat,
                        "anchor_type": EP_TYPES[code], "anchor_date": dstr_t, "t_index_ok_series": t,
                        "selection_rule": f"{code}:{EP_TYPES[code]}", "selection_col": sel_col,
                        "selection_value": sel_val, "target_value": target, "bars": int(e - s)})
    bars = pd.concat(bars_all, ignore_index=True)
    bars["date"] = pd.to_datetime(bars["date"]).dt.date
    for k_ in bars.columns:
        if bars[k_].dtype == np.float64:
            bars[k_] = bars[k_].astype(np.float32)
    for k_ in bars.columns:
        if bars[k_].dtype == np.int64:
            bars[k_] = bars[k_].astype(np.int32)
    bars["bar_rel"] = bars["bar_rel"].astype(np.int16)
    bars["piv_side"] = bars["piv_side"].astype(np.int8)
    bars["piv_conf_side"] = bars["piv_conf_side"].astype(np.int8)
    write_pq(bars, f"{OUT}/candle_slices.parquet")
    return eps, checks


def write_meta(counts, eps, checks):
    meta = {
        "generated_utc": utc_now(),
        "source": "data/processed/excursions_ext.parquet (+ processed OHLC, ok==True bars)",
        "horizons": HZ, "markets": {"USD": 0, "CAD": 1},
        "regimes": {r: {"code": REG_CODE[r], "label": REG_LABEL[r]} for r in REGIMES},
        "hist_metrics": {m: {"code": i, "units": ("percent" if m in PCT_HIST else "ATR"),
                             "note": ("mae_atr_down = -mae_atr (positive downside)" if m == "mae_atr_down" else
                                      "mae_pct_down = -mae_pct*100 (positive downside, percent)" if m == "mae_pct_down" else "")}
                         for i, m in enumerate(HIST_METRICS)},
        "bin_edges": {"ATR": [float(x) for x in ATR_EDGES], "percent": [float(x) for x in PCT_EDGES]},
        "bin_note": "searchsorted(side=right): bin k in [edges[k-1], edges[k]); bin 0 = underflow (<edges[0]); last bin = overflow (>=edges[-1]). Columns lo/hi in hist.parquet.",
        "rate_thresholds": {"ATR": [float(x) for x in K_ATR], "percent": [float(x) for x in K_PCT]},
        "quantile_levels": {n_: l_ for n_, l_ in zip(Q_NAMES, Q_LEVELS)},
        "units": {"pct columns": "percent (x100 of source fraction)", "ATR columns": "ATR multiples",
                  "payoff mae_pct / mae_atr": "stored as-is (signed, negative); viz negates",
                  "vel_pct_net": "percent per bar", "path_eff": "dimensionless (Kaufman ER)"},
        "candle_pivots": {"R": PIV_R, "rule": "earliest extreme of centered 2R+1 window; confirmed at i+R",
                          "piv_side": "+1 high / -1 low on pivot bar", "piv_conf_side": "same sign on confirm bar i+R",
                          "piv_src_rel": "pivot bar rel index on confirm bar"},
        "candle_window": {"pre": PRE, "post": POST, "bars_per_episode": PRE + POST + 1, "bar_rel": "-300..260 (0 = anchor t)"},
        "candle_pick_stats": checks,
        "episodes": eps,
        "vel_sample_n": SAMPLE_N,
        "source_rows_per_H": {str(H): counts[H] for H in HZ},
        "deviations": [
            "mae stored as positive downside in hist/hist_stats; stored signed (as-is) in payoff per spec note.",
            "Box stats (q1/med/q3/fences/P5/P95) live only in vel.parquet; payoff carries medians/means.",
            "Candle episodes: 4 tickers x 3 anchors = 12 episodes (spec's '12' interpreted this way).",
            "Candle ATR14 is the excursions-file Wilder ATR (full causal series), not slice-only warm-up.",
            "Expected band uses payoff ret_pct quantiles (H=21, regime all, market): price = close_t*(1+q/100).",
            "Candle pivots include ones confirmed after the anchor (confirm bar_rel > 0); filter with piv_conf_side on bar_rel<=0 to get the as-of-t view.",
            "vol_reg=-1 (warm-up NaN regime) rows are included in 'all' and mwf/nonmwf; excluded from vol0/1/2.",
        ],
    }
    with open(f"{OUT}/meta.json", "w") as f:
        json.dump(meta, f, indent=1, default=float)


# ---------------------------------------------------------------- verify
def verify(payoff_df):
    log("== VERIFY ==")
    total = 0
    for f_ in sorted(os.listdir(OUT)):
        p = f"{OUT}/{f_}"
        if os.path.isfile(p):
            total += os.path.getsize(p)
    log(f"viz_prep dir total: {total/1e6:.2f} MB")
    for f_ in ["hist.parquet", "hist_stats.parquet", "payoff.parquet", "dur.parquet", "vel.parquet", "candle_slices.parquet"]:
        t = pq.read_table(f"{OUT}/{f_}")
        dt = {str(x.type) for x in t.schema}
        log(f"  {f_:24s} rows={t.num_rows:>9,} cols={t.num_columns:>3} size={os.path.getsize(f'{OUT}/{f_}')/1e6:6.2f} MB dtypes={sorted(dt)}")
    cs = pd.read_parquet(f"{OUT}/candle_slices.parquet")
    g = cs.groupby("episode_id").agg(bars=("bar_rel", "size"), close_t=("close_t", "first"), atr14_t=("atr14_t", "first"))
    ctx_cols = ["close_t", "atr14_t", "mfe_pct_h5", "mae_atr_h13", "mfe_pct_h250", "dd_before_peak_atr_h34"]
    nulls = cs.groupby("episode_id")[ctx_cols].apply(lambda x: x.isna().sum().sum())
    log(f"  candle episodes: {len(g)} | min bars {g.bars.min()} | ctx nulls total {int(nulls.sum())}")
    hs = pd.read_parquet(f"{OUT}/hist.parquet")
    dd = pd.DataFrame(hs)
    # spot-check: H=21, vol_reg=1, USD; independent raw read
    raw = DS.to_table(columns=["mfe_atr", "mae_atr"], filter=(pc.field("H") == 21) & (pc.field("vol_reg") == 1)
                      & (pc.field("market") == "USD"))
    raw_mfe = raw["mfe_atr"].drop_null()
    raw_mae = raw["mae_atr"].drop_null()
    cell = dd[(dd.H == 21) & (dd.regime == REG_CODE["vol1"]) & (dd.market == MKT_CODE["USD"])]
    for mi, rawv, label in [(HIST_METRICS.index("mfe_atr"), raw_mfe, "mfe_atr"),
                            (HIST_METRICS.index("mae_atr_down"), -raw_mae.to_numpy(), "mae_atr_down")]:
        s = int(cell[cell.metric == mi]["count"].sum())
        log(f"  spot H=21 vol1 USD {label}: hist sum={s:,} raw non-null={len(rawv):,} match={s == len(rawv)}")
    st = pd.read_parquet(f"{OUT}/hist_stats.parquet")
    sc = st[(st.H == 21) & (st.regime == REG_CODE["vol1"]) & (st.market == MKT_CODE["USD"])].iloc[0]
    rawq = float(np.quantile(raw_mfe.to_numpy(), 0.5))
    log(f"  spot H=21 vol1 USD mfe_atr_q50: stats={sc['mfe_atr_q50']:.4f} raw={rawq:.4f} n={int(sc['n']):,}")
    pay = payoff_df[(payoff_df.H == 21) & (payoff_df.regime == REG_CODE["vol1"]) & (payoff_df.market == MKT_CODE["USD"])].iloc[0]
    log(f"  spot payoff mfe_atr_q50={pay['payoff_mfe_atr_q50']:.4f} (should equal stats)")
    dur = pd.read_parquet(f"{OUT}/dur.parquet")
    dsum = dur[(dur.H == 21) & (dur.regime == REG_CODE["vol1"]) & (dur.market == MKT_CODE["USD"]) & (dur.which == 0)]["count"].sum()
    log(f"  spot dur_peak H=21 vol1 USD: hist sum={int(dsum):,} (must equal n={int(sc['n']):,})")
    return total


def main():
    global LOGF
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="recompute all H (ignore checkpoints)")
    ap.add_argument("--keep-ckpt", action="store_true")
    args = ap.parse_args()
    os.makedirs(CKPT, exist_ok=True)
    LOGF = open(LOG, "a")
    start = utc_now()
    log(f"\n## phase1_viz_prep_ext\nSTART_UTC={start} HZ={HZ}")
    for H in HZ:
        done = all(os.path.exists(f"{CKPT}/{k}_H{H}.parquet") for k in ["hist", "hist_stats", "payoff", "dur", "vel"]) \
               and os.path.exists(f"{CKPT}/counts_H{H}.json")
        if done and not args.force:
            log(f"  H={H} checkpoint present, skip")
            continue
        process_h(H)
    tables, counts = assemble()
    payoff_df = tables["payoff"]
    eps, checks = build_candles(payoff_df)
    write_meta(counts, eps, checks)
    total = verify(payoff_df)
    if not args.keep_ckpt:
        for f_ in os.listdir(CKPT):
            os.remove(f"{CKPT}/{f_}")
        os.rmdir(CKPT)
    sizes = {f_: os.path.getsize(f"{OUT}/{f_}") for f_ in sorted(os.listdir(OUT)) if os.path.isfile(f"{OUT}/{f_}")}
    rows = {k: pq.ParquetFile(f"{OUT}/{k}.parquet").metadata.num_rows
            for k in ["hist", "hist_stats", "payoff", "dur", "vel", "candle_slices"]}
    log(f"END_UTC={utc_now()} peak_rss_MB={rss_mb():.0f}")
    log(f"output_sizes_bytes={json.dumps(sizes)}")
    log(f"output_rows={json.dumps(rows)}")
    log(f"viz_prep_total_MB={total/1e6:.2f}")
    LOGF.close()


if __name__ == "__main__":
    main()
