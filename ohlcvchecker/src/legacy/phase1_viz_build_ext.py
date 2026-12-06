#!/usr/bin/env python3
"""Phase-1 viz builder: two standalone Plotly HTML dashboards.

Reads ONLY the prep layer (data/processed/viz_prep/*) — no new statistics are
computed here. Dropdowns/toggles are native Plotly updatemenus (method='skip');
a small embedded script re-renders via Plotly.react on each click, from data
embedded as JSON (single-file HTML, plotly.js from CDN).

Outputs:
  reports/viz/phase_1_target_eda.html
  reports/viz/phase_1_candles_extrema.html
Run:  .venv/bin/python src/phase1_viz_build_ext.py   (from project root)
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import pyarrow.parquet as pq
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
PREP = ROOT / "data/processed/viz_prep"
OUT = ROOT / "reports/viz"
EDA_PATH = OUT / "phase_1_target_eda.html"
CANDLE_PATH = OUT / "phase_1_candles_extrema.html"
SIZE_LIMIT = {"eda": 10 * 1024 * 1024, "candles": 5 * 1024 * 1024}

UNIVERSE_TXT = "1,060 tickers: 674 USD / 394 CAD"  # per spec (not reconciled, see report)
EXC_PATH = ROOT / "data/processed/excursions_ext.parquet"

META = json.loads((PREP / "meta.json").read_text())
HZ = [int(h) for h in META["horizons"]]
NH = len(HZ)
REG_CODE = {k: v["code"] for k, v in META["regimes"].items()}
NREG = len(REG_CODE)
MKT_CODE = META["markets"]  # {"USD":0,"CAD":1}
MKT_NAMES = ["USD", "CAD"]
# Dropdown order required by spec (codes from meta)
REG_UI = [
    ("all", "All entries"),
    ("vol0", "Low vol"),
    ("vol1", "Mid vol"),
    ("vol2", "High vol"),
    ("trd-1", "Trend down"),
    ("trd0", "Trend flat"),
    ("trd1", "Trend up"),
    ("mwf", "Mon/Wed/Fri entries"),
    ("nonmwf", "Non-MWF (Tue/Thu)"),
]
REG_ORDER = [REG_CODE[k] for k, _ in REG_UI]  # codes 0..8 in UI order
assert REG_ORDER == list(range(NREG)), "regime codes must be 0..8"
HIST_METRIC_CODE = {"mfe_pct": 0, "mae_pct_down": 1, "ret_pct": 2, "mfe_atr": 3, "mae_atr_down": 4}
QKEYS = ["q125", "q25", "q50", "q75", "q875"]


def log(msg: str) -> None:
    print(msg, flush=True)


def f6(x) -> float | None:
    x = float(x)
    if not math.isfinite(x):
        return None
    return float(f"{x:.6g}")


# ----------------------------------------------------------------------------
# Load prep layer
# ----------------------------------------------------------------------------
hist = pd.read_parquet(PREP / "hist.parquet")
hs = pd.read_parquet(PREP / "hist_stats.parquet")
pay = pd.read_parquet(PREP / "payoff.parquet")
dur = pd.read_parquet(PREP / "dur.parquet")
vel = pd.read_parquet(PREP / "vel.parquet")
cs = pd.read_parquet(PREP / "candle_slices.parquet")

# ----------------------------------------------------------------------------
# Coverage assertions (every needed cell must exist before writing)
# ----------------------------------------------------------------------------
full_cells = {(h, r, m) for h in HZ for r in range(NREG) for m in range(2)}
for name, df in [("hist_stats", hs), ("payoff", pay), ("vel", vel)]:
    cells = set(zip(df.H.astype(int), df.regime.astype(int), df.market.astype(int)))
    missing = full_cells - cells
    assert not missing, f"{name} missing cells: {sorted(missing)[:5]} (n={len(missing)})"
    assert len(df) == len(full_cells), f"{name} rows {len(df)} != {len(full_cells)}"
hist_cells = set(zip(hist.H, hist.regime, hist.market, hist.metric))
need_hist = {(h, r, m, k) for h in HZ for r in range(NREG) for m in range(2) for k in HIST_METRIC_CODE.values()}
assert need_hist - hist_cells == set(), "hist.parquet missing (H,regime,market,metric) cells"
dur_cells = set(zip(dur.H, dur.regime, dur.market, dur.which))
assert {(h, r, m, w) for h in HZ for r in range(NREG) for m in range(2) for w in (0, 1)} <= dur_cells
# dur must have k=1..H for every cell
for (h, r, m, w), g in dur.groupby(["H", "regime", "market", "which"]):
    assert sorted(g.k.astype(int)) == list(range(1, int(h) + 1)), "dur k range"
# histogram totals must equal sample size n (metric 0 == mfe_pct)
hsum = hist[hist.metric == 0].groupby(["H", "regime", "market"])["count"].sum()
for _, row in hs.iterrows():
    key = (int(row.H), int(row.regime), int(row.market))
    assert int(hsum.loc[key]) == int(row.n), f"hist sum != n at {key}"
# dur which=0 (peak) total must equal n
dsum = dur[dur.which == 0].groupby(["H", "regime", "market"])["count"].sum()
for _, row in hs.iterrows():
    key = (int(row.H), int(row.regime), int(row.market))
    assert int(dsum.loc[key]) == int(row.n), f"dur_peak sum != n at {key}"
log(f"[assert] coverage OK: {len(full_cells)} (H,regime,market) cells in hist_stats/payoff/vel; "
    f"{len(need_hist)} hist cells; dur 2x{len(full_cells)} cells; totals == n")

# ----------------------------------------------------------------------------
# EDA data packing
# ----------------------------------------------------------------------------
def bin_geom(edges: list[float]) -> dict:
    e = np.asarray(edges, float)
    N = len(e)
    w = np.diff(e)
    c, wd, lo, hi = [], [], [], []
    for b in range(N + 1):
        if b == 0:
            l_, h_ = e[0] - w[0], e[0]
        elif b <= N - 1:
            l_, h_ = e[b - 1], e[b]
        else:
            l_, h_ = e[N - 1], e[N - 1] + w[-1]
        lo.append(l_)
        hi.append(h_)
        c.append((l_ + h_) / 2)
        wd.append(h_ - l_)
    return {"c": [f6(x) for x in c], "w": [f6(x) for x in wd],
            "lo": [f6(x) for x in lo], "hi": [f6(x) for x in hi], "N": N + 1}


BINS = {"pct": bin_geom(META["bin_edges"]["percent"]), "atr": bin_geom(META["bin_edges"]["ATR"])}
# sanity: bin geometry agrees with hist.parquet lo/hi for finite bins
for m, unit in [(0, "pct"), (3, "atr")]:
    sub = hist[(hist.metric == m) & (hist.H == 3) & (hist.regime == 0) & (hist.market == 0)].sort_values("bin")
    assert len(sub) == BINS[unit]["N"], f"bin count mismatch metric {m}"
    for b, lo_p, hi_p in zip(sub.bin, sub.lo, sub.hi):
        g_lo, g_hi = BINS[unit]["lo"][b], BINS[unit]["hi"][b]
        if np.isfinite(lo_p):  # under/overflow bins have +/-inf on one side; check finite sides only
            assert abs(lo_p - g_lo) < 1e-3, (m, b, lo_p, g_lo)
        if np.isfinite(hi_p):
            assert abs(hi_p - g_hi) < 1e-3, (m, b, hi_p, g_hi)

# hist[metric][h][reg][mkt] = dense counts over bins
HIST = {}
for mname, m in HIST_METRIC_CODE.items():
    unit = "pct" if m in (0, 1, 2) else "atr"
    nb = BINS[unit]["N"]
    arr = np.zeros((NH, NREG, 2, nb), dtype=np.int64)
    sub = hist[hist.metric == m]
    hi_ = np.array([HZ.index(int(h)) for h in sub.H])
    arr[hi_, sub.regime.astype(int).to_numpy(), sub.market.astype(int).to_numpy(), sub.bin.astype(int).to_numpy()] = \
        sub["count"].to_numpy()
    HIST[m] = arr.tolist()

# hist_stats: HS[h][reg][mkt] = {col: value}
hs_cols = [c for c in hs.columns if c not in ("H", "regime", "market")]
HS = [[[None] * 2 for _ in range(NREG)] for _ in range(NH)]
for _, row in hs.iterrows():
    d = {c: f6(row[c]) for c in hs_cols}
    HS[HZ.index(int(row.H))][int(row.regime)][int(row.market)] = d
PAY_COLS = [c for c in pay.columns if c not in ("H", "regime", "market")]
PAY = [[[None] * 2 for _ in range(NREG)] for _ in range(NH)]
for _, row in pay.iterrows():
    PAY[HZ.index(int(row.H))][int(row.regime)][int(row.market)] = {c: f6(row[c]) for c in PAY_COLS}
VEL_COLS = [c for c in vel.columns if c not in ("H", "regime", "market", "n_sample")]
VEL = [[[None] * 2 for _ in range(NREG)] for _ in range(NH)]
for _, row in vel.iterrows():
    VEL[HZ.index(int(row.H))][int(row.regime)][int(row.market)] = {c: f6(row[c]) for c in VEL_COLS}
DUR = [[[None] * 2 for _ in range(NREG)] for _ in range(NH)]
for (h, r, m, w), g in dur.groupby(["H", "regime", "market", "which"]):
    g = g.sort_values("k")
    DUR[HZ.index(int(h))][int(r)][int(m)] = DUR[HZ.index(int(h))][int(r)][int(m)] or {}
    DUR[HZ.index(int(h))][int(r)][int(m)]["peak" if w == 0 else "bot"] = [int(x) for x in g["count"]]

rate_keys = [c for c in hs.columns if c.startswith("rate_")]
EDA_RATE_THR_ATR = META["rate_thresholds"]["ATR"]
EDA_RATE_THR_PCT = META["rate_thresholds"]["percent"]

# Date range (metadata min/max of excursions_ext 'date' column; no data scan)
try:
    pf = pq.ParquetFile(EXC_PATH)
    di = pf.schema_arrow.get_field_index("date")
    mins = [pf.metadata.row_group(g).column(di).statistics.min for g in range(pf.metadata.num_row_groups)]
    maxs = [pf.metadata.row_group(g).column(di).statistics.max for g in range(pf.metadata.num_row_groups)]
    DATE_RANGE = f"dates {min(mins)} to {max(maxs)}"
except Exception as exc:  # pragma: no cover
    DATE_RANGE = f"unavailable ({exc})"
log(f"[info] date range from excursions_ext metadata: {DATE_RANGE}")

EDA_DATA = {
    "hz": HZ,
    "reg_labels": [lbl for _, lbl in REG_UI],
    "reg_codes": REG_ORDER,
    "bins": BINS,
    "hist": {str(k): v for k, v in HIST.items()},
    "hs": HS,
    "pay": PAY,
    "vel": VEL,
    "dur": DUR,
    "rate_pct_thr": EDA_RATE_THR_PCT,
    "rate_atr_thr": EDA_RATE_THR_ATR,
}

# ----------------------------------------------------------------------------
# Candle episode packing
# ----------------------------------------------------------------------------
CTX_H = [5, 13, 34, 89, 250]
ANCHOR_LBL = {"median_move": "median move", "tail_breakout": "tail breakout", "mae_spike": "MAE spike"}
EPISODES = []
for eid, g in cs.groupby("episode_id", sort=False):
    g = g.sort_values("bar_rel").reset_index(drop=True)
    assert len(g) == 561 and list(g.bar_rel) == list(range(-300, 261)), f"{eid} bar grid"
    assert g.ok.all(), f"{eid} ok flag"
    t = 300
    r0 = g.iloc[t]
    assert abs(float(r0.close) - float(r0.close_t)) < 1e-9, f"{eid} close_t mismatch"
    dates = g.date.astype(str).str[:10].tolist()
    assert dates[t] == str(r0.anchor_date)[:10], f"{eid} anchor date"
    # pivots: confirm rows carry piv_conf_side and piv_src_rel (pivot bar); price from pivot bar High/Low
    piv = []
    for i in np.where(g.piv_conf_side.to_numpy() != 0)[0]:
        side = int(g.piv_conf_side.iloc[i])
        p = int(g.piv_src_rel.iloc[i])
        c = int(g.bar_rel.iloc[i])
        prow = g.iloc[p + 300]
        assert int(prow.piv_side) == side and c - p == 3, f"{eid} pivot consistency"
        price = float(prow.high) if side > 0 else float(prow.low)
        piv.append([p, side, f6(price), c])
    ctx = {}
    for H in CTX_H:
        d = int(r0[f"dur_peak_h{H}"])
        db = int(r0[f"dur_bottom_h{H}"])
        # zero-recompute consistency: prep MFE/MAE must equal bar-derived extremes
        hi_seg = g.high.iloc[t + 1: t + H + 1].to_numpy()
        lo_seg = g.low.iloc[t + 1: t + H + 1].to_numpy()
        cl = float(r0.close_t)
        assert abs((hi_seg.max() / cl - 1) * 100 - float(r0[f"mfe_pct_h{H}"])) < 1e-3, f"{eid} mfe check H{H}"
        assert abs((lo_seg.min() / cl - 1) * 100 - float(r0[f"mae_pct_h{H}"])) < 1e-3, f"{eid} mae check H{H}"
        ctx[str(H)] = {
            "mfe_pct": f6(r0[f"mfe_pct_h{H}"]), "mae_pct": f6(r0[f"mae_pct_h{H}"]),
            "mfe_atr": f6(r0[f"mfe_atr_h{H}"]), "mae_atr": f6(r0[f"mae_atr_h{H}"]),
            "ret_pct": f6(r0[f"ret_pct_h{H}"]),
            "dur_peak": d, "dur_bottom": db,
            "dd_atr": f6(r0[f"dd_before_peak_atr_h{H}"]),
            "peak_px": f6(g.high.iloc[t + d]), "bot_px": f6(g.low.iloc[t + db]),
        }
    EPISODES.append({
        "id": eid,
        "label": f"{r0.market} {r0.ticker} — {ANCHOR_LBL[r0.anchor_type]} @ {str(r0.anchor_date)[:10]}",
        "market": int(MKT_CODE[r0.market]),
        "t": t,
        "close_t": f6(r0.close_t),
        "atr_t": f6(r0.atr14_t),
        "b50": [f6(r0.band50_lo), f6(r0.band50_hi)],
        "b75": [f6(r0.band75_lo), f6(r0.band75_hi)],
        "dates": dates,
        "o": [f6(x) for x in g.open], "h": [f6(x) for x in g.high],
        "l": [f6(x) for x in g.low], "c": [f6(x) for x in g.close],
        "v": [f6(x) for x in g.volume],
        "piv": piv,
        "ctx": ctx,
    })
EPISODES.sort(key=lambda e: (e["market"] != 0, e["label"]))  # USD first
log(f"[assert] candles: {len(EPISODES)} episodes, 561 bars each, peak/bottom/pivot checks OK")
assert len(EPISODES) == 12

CANDLE_DATA = {"episodes": EPISODES, "H": CTX_H, "R": int(META["candle_pivots"]["R"])}

# ----------------------------------------------------------------------------
# Scaffolding figures (make_subplots + updatemenus; JS fills data on render)
# ----------------------------------------------------------------------------
def scaffold_eda() -> go.Figure:
    fig = make_subplots(rows=2, cols=2, subplot_titles=(
        "A. Histogram of entries: upside / downside / return (% of entries per bin)",
        "B. Quantile profile by horizon (P12.5 / P25 / P50 / P75 / P87.5)",
        "C. Duration of extremes: bar index k of dur_peak vs dur_bottom",
        "D. Path velocity & efficiency boxes (precomputed Box stats)"),
        horizontal_spacing=0.08, vertical_spacing=0.14)
    fig.update_layout(template="plotly_dark", barmode="overlay", height=1000, width=1500,
                      margin=dict(t=190, b=60, l=70, r=70), legend=dict(orientation="h", y=-0.08))
    menus = [
        dict(label="Horizon", buttons=[dict(label=f"H = {h} bars", method="skip", args=["h", i])
                                       for i, h in enumerate(HZ)]),
        dict(label="Units", buttons=[
            dict(label="% change (MFE/MAE/Ret %) · vel %/bar", method="skip", args=["unit", 0]),
            dict(label="ATR multiples · vel ATR/bar", method="skip", args=["unit", 1])]),
        dict(label="Regime", buttons=[dict(label=lbl, method="skip", args=["reg", i])
                                      for i, (_, lbl) in enumerate(REG_UI)]),
        dict(label="Market", buttons=[
            dict(label="USD", method="skip", args=["mkt", 0]),
            dict(label="CAD", method="skip", args=["mkt", 1]),
            dict(label="Both (hist pooled; quantiles per market)", method="skip", args=["mkt", 2])]),
    ]
    xs = [0.0, 0.25, 0.50, 0.76]
    ws = [0.24, 0.24, 0.25, 0.24]
    fig.update_layout(updatemenus=[
        dict(type="dropdown", direction="down", x=xs[i], xanchor="left", y=1.20, yanchor="top",
             bgcolor="#2b2f3a", bordercolor="#888", font=dict(size=12), buttons=m["buttons"],
             active=[0, 0, 0, 2][i], showactive=False, pad=dict(t=4, b=4), name=m["label"])
        for i, m in enumerate(menus)])
    return fig


def scaffold_candles() -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.78, 0.22], vertical_spacing=0.04)
    fig.update_layout(template="plotly_dark", height=880, width=1500,
                      margin=dict(t=235, b=50, l=70, r=40), legend=dict(orientation="h", y=-0.08))
    ep_buttons = [dict(label=e["label"], method="skip", args=["ep", i])
                  for i, e in enumerate(sorted(EPISODES, key=lambda e: (e["market"] != 0, e["label"])))]
    tog = lambda label_on, label_off, key: dict(  # noqa: E731
        type="buttons", direction="right", showactive=True,
        buttons=[dict(label=label_on, method="skip", args=[key, 1]),
                 dict(label=label_off, method="skip", args=[key, 0])], active=0)
    menus = [
        dict(type="dropdown", x=0.0, y=1.25, label="Episode", buttons=ep_buttons, active=0),
        dict(type="dropdown", x=0.46, y=1.25, label="Horizon", buttons=[
            dict(label=f"H = {h} bars", method="skip", args=["h", i]) for i, h in enumerate(CTX_H)], active=2),
        dict(type="buttons", x=0.0, y=1.12, label="Connectors", buttons=[
            dict(label="Peak/Bottom connectors ON", method="skip", args=["conn", 1]),
            dict(label="OFF", method="skip", args=["conn", 0])], active=0),
        dict(type="buttons", x=0.28, y=1.12, label="Pivots", buttons=[
            dict(label="Confirmed pivots (as-of t) ON", method="skip", args=["piv", 1]),
            dict(label="OFF", method="skip", args=["piv", 0])], active=0),
        dict(type="buttons", x=0.52, y=1.12, label="Later", buttons=[
            dict(label="Later-confirming pivots (look-ahead) ON", method="skip", args=["late", 1]),
            dict(label="OFF", method="skip", args=["late", 0])], active=1),
        dict(type="buttons", x=0.76, y=1.12, label="Band", buttons=[
            dict(label="Expected 50/75% band ON", method="skip", args=["band", 1]),
            dict(label="OFF", method="skip", args=["band", 0])], active=0),
    ]
    fig.update_layout(updatemenus=[
        dict(type=m["type"], direction="right" if m["type"] == "buttons" else "down",
             x=m["x"], xanchor="left", y=m["y"], yanchor="top", bgcolor="#2b2f3a",
             bordercolor="#666", font=dict(size=11, color="#eeeeee"), buttons=m["buttons"],
             active=m["active"], showactive=False, name=m["label"])
        for m in menus])
    return fig


# ----------------------------------------------------------------------------
# Browser JS (shared helpers + page-specific render)
# ----------------------------------------------------------------------------
EDA_JS = r"""
(function(){
const D = __DATA__;
const LAYOUT0 = __LAYOUT0__;
const div = document.getElementById('__DIV__');
const S = {h: 2, unit: 0, reg: 0, mkt: 2};   // defaults: H=34, % units, All, USD+CAD
const MN = ['USD','CAD'];
const MKT_LBL = ['USD','CAD','USD+CAD'];
const PCT_SHOW = [1,2,3,5,10,20,30];
const ATR_SHOW = [0.5,1,1.5,2,3,4,5];
const TITLE_BASE = 'Phase 1 target EDA — MFE / MAE / Ret, DD & velocity · __UNIVERSE__ · __DATES__';

function rgba(hex,a){const n=parseInt(hex.slice(1),16);return 'rgba('+(n>>16)+','+((n>>8)&255)+','+(n&255)+','+a+')';}
function mkts(){return S.mkt===2?[0,1]:[S.mkt];}
function sum(a){let s=0;for(const v of a)s+=v;return s;}
function rk(pref,thr){return 'rate_'+pref+'_ge_'+String(thr).replace('.','p');}
function fx(v,nd){return (v==null||!isFinite(v))?'n/a':v.toFixed(nd);}
function vline(x,color,dash,w){return {type:'line',xref:'x',yref:'y domain',x0:x,x1:x,y0:0,y1:1,line:{color:color,dash:dash,width:w}};}
function vrect(x0,x1,color,xr,yr){return {type:'rect',xref:xr||'x',yref:yr||'y domain',x0:x0,x1:x1,y0:0,y1:1,fillcolor:color,line:{width:0},layer:'below'};}

function panelA(traces, shapes){
  const pct = S.unit===0;
  const ms = pct ? [{m:0,k:'mfe_pct',n:'MFE upside %',c:'#2ecc71'},{m:1,k:'mae_pct_down',n:'MAE downside %',c:'#e74c3c'},{m:2,k:'ret_pct',n:'Ret %',c:'#9aa5b1'}]
                 : [{m:3,k:'mfe_atr',n:'MFE upside ATR',c:'#2ecc71'},{m:4,k:'mae_atr_down',n:'MAE downside ATR',c:'#e74c3c'}];
  const B = D.bins[pct?'pct':'atr'];
  for (const mm of ms){
    const sums = new Array(B.c.length).fill(0);
    for (const mk of mkts()){const arr=D.hist[mm.m][S.h][S.reg][mk]; for(let i=0;i<arr.length;i++) sums[i]+=arr[i];}
    const N = sum(sums);
    traces.push({type:'bar',xaxis:'x',yaxis:'y',x:B.c,y:sums.map(v=>N?100*v/N:0),width:B.w,name:mm.n,
      marker:{color:mm.c},opacity:0.45,customdata:B.lo.map((l,i)=>[l,B.hi[i]]),
      hovertemplate:'%{customdata[0]:.2f} to %{customdata[1]:.2f}<br>%{y:.2f}% of entries<extra>'+mm.n+'</extra>'});
    for (const mk of mkts()){
      const st = D.hs[S.h][S.reg][mk];
      const q = qq => st[mm.k+'_'+qq];
      const dsh = (qq)=> (qq==='q50'?'solid':(qq==='q25'||qq==='q75')?'dash':'dot');
      shapes.push(vrect(q('q25'),q('q75'),rgba(mm.c.length===7?mm.c:'#ffffff',0.10)));
      shapes.push(vrect(q('q125'),q('q875'),rgba(mm.c.length===7?mm.c:'#ffffff',0.04)));
      for (const qq of ['q125','q25','q50','q75','q875']) shapes.push(vline(q(qq),mm.c,dsh(qq),qq==='q50'?2:1));
    }
  }
  // occurrence-rate readout (fractions in hist_stats -> %)
  const TH = pct?PCT_SHOW:ATR_SHOW;
  const pU = pct?'mfe_pct':'mfe_atr', pD = pct?'mae_pct_down':'mae_atr_down';
  const txt = ['<b>Happens frequently: share of entries</b>', (pct?'threshold':'k ATR') + '  up ≥k  |  down ≤−k']
  for (const thr of TH){
    const parts = mkts().map(mk=>{const st=D.hs[S.h][S.reg][mk];
      return (MN[mk]+' '+fx(100*st[rk(pU,thr)],1)+'% | '+fx(100*st[rk(pD,thr)],1)+'%');});
    txt.push((pct?'≥'+thr+'%':'≥'+thr+' ATR')+':  '+parts.join('   '));
  }
  return {text: txt.join('<br>')};
}

function panelB(traces){
  const pct = S.unit===0;
  const ser = pct ? [{k:'mfe_pct',n:'Upside MFE %',c:'#2ecc71',s:1},{k:'mae_pct',n:'Downside MAE % (signed)',c:'#e74c3c',s:1}]
                  : [{k:'mfe_atr',n:'Upside MFE ATR',c:'#2ecc71',s:1},{k:'mae_atr',n:'Downside MAE ATR (signed)',c:'#e74c3c',s:1},
                     {k:'dd_atr',n:'DD before peak ATR (shown −)',c:'#f39c12',s:-1}];
  const hz = D.hz;
  for (const sr of ser){
    for (const mk of mkts()){
      const g = (qq)=> hz.map((h,i)=>{const p=D.pay[i][S.reg][mk]; return sr.s*p['payoff_'+sr.k+'_'+qq];});
      const lbl = (qq)=> hz.map((h,i)=>{const p=D.pay[i][S.reg][mk]; return sr.s*p['payoff_'+sr.k+'_'+qq];});
      const mkn = S.mkt===2 ? ' ['+MN[mk]+']' : '';
      const dash = mk===1?'dash':'solid';
      const q125=g('q125'), q25=g('q25'), q50=g('q50'), q75=g('q75'), q875=g('q875');
      const fillc = rgba(sr.c,0.13), fillc2 = rgba(sr.c,0.30);
      traces.push({type:'scatter',mode:'lines',xaxis:'x2',yaxis:'y2',x:hz,y:q125,line:{width:0},showlegend:false,hoverinfo:'skip'});
      traces.push({type:'scatter',mode:'lines',xaxis:'x2',yaxis:'y2',x:hz,y:q875,line:{width:0},fill:'tonexty',fillcolor:fillc,showlegend:false,hoverinfo:'skip'});
      traces.push({type:'scatter',mode:'lines',xaxis:'x2',yaxis:'y2',x:hz,y:q25,line:{width:0},showlegend:false,hoverinfo:'skip'});
      traces.push({type:'scatter',mode:'lines',xaxis:'x2',yaxis:'y2',x:hz,y:q75,line:{width:0},fill:'tonexty',fillcolor:fillc2,showlegend:false,hoverinfo:'skip'});
      traces.push({type:'scatter',mode:'lines+markers',xaxis:'x2',yaxis:'y2',x:hz,y:q50,name:sr.n+mkn+' P50',
        line:{color:sr.c,width:2,dash:dash},marker:{color:sr.c,size:7,symbol:mk===1?'diamond':'circle'},
        text:hz.map((h,i)=>'H='+h+'<br>P12.5 '+fx(q125[i],2)+' · P25 '+fx(q25[i],2)+' · <b>P50 '+fx(q50[i],2)+'</b> · P75 '+fx(q75[i],2)+' · P87.5 '+fx(q875[i],2)),
        hoverinfo:'text'});
    }
  }
}

function panelC(traces){
  const H = D.hz[S.h];
  const x = Array.from({length:H},(_,i)=>i+1);
  const pk = new Array(H).fill(0), bt = new Array(H).fill(0);
  for (const mk of mkts()){const d=D.dur[S.h][S.reg][mk]; for(let i=0;i<H;i++){pk[i]+=d.peak[i]; bt[i]+=d.bot[i];}}
  traces.push({type:'bar',xaxis:'x3',yaxis:'y3',x:x,y:pk,name:'dur_peak (bar of max High)',marker:{color:'#00d2ff'},opacity:0.55,
    hovertemplate:'k=%{x}<br>peak count %{y}<extra></extra>'});
  traces.push({type:'bar',xaxis:'x3',yaxis:'y3',x:x,y:bt,name:'dur_bottom (bar of min Low)',marker:{color:'#ff9f43'},opacity:0.55,
    hovertemplate:'k=%{x}<br>bottom count %{y}<extra></extra>'});
  const np = sum(pk), nb = sum(bt);
  return {text:'k=H pile-up (last bar): peak '+fx(100*pk[H-1]/np,1)+'% · bottom '+fx(100*bt[H-1]/nb,1)+'%'
    +'<br>(share of entries whose extreme lands on the final bar k=H)'};
}

function panelD(traces, shapes){
  const pct = S.unit===0;
  const vk = pct?'vel_pct':'vel_atr';
  const mks = mkts();
  const offV = mks.length===1?[-0.2]:[-0.27,-0.13];
  const offP = mks.length===1?[0.2]:[0.13,0.27];
  const cols = ['#00d2ff','#ffd166'];
  const pc = ['#7ed957','#f78fb3'];
  mks.forEach((mk,j)=>{
    const xs = D.hz.map((h,i)=>i+offV[j]);
    const st = (c)=> D.hz.map((h,i)=>D.vel[i][S.reg][mk][c]);
    traces.push({type:'box',xaxis:'x4',yaxis:'y4',x:xs,q1:st(vk+'_q1'),median:st(vk+'_med'),q3:st(vk+'_q3'),
      lowerfence:st(vk+'_lowerfence'),upperfence:st(vk+'_upperfence'),width:0.12,boxpoints:false,
      name:(pct?'vel %/bar':'vel ATR/bar')+(mks.length>1?' ['+MN[mk]+']':''),
      marker:{color:cols[j]},line:{color:cols[j]},fillcolor:rgba(cols[j],0.25)});
    const xp = D.hz.map((h,i)=>i+offP[j]);
    traces.push({type:'box',xaxis:'x4',yaxis:'y5',x:xp,q1:st('path_eff_q1'),median:st('path_eff_med'),q3:st('path_eff_q3'),
      lowerfence:st('path_eff_lowerfence'),upperfence:st('path_eff_upperfence'),width:0.12,boxpoints:false,
      name:'path efficiency (right axis)'+(mks.length>1?' ['+MN[mk]+']':''),
      marker:{color:pc[j]},line:{color:pc[j]},fillcolor:rgba(pc[j],0.25)});
  });
  shapes.push({type:'rect',xref:'x4',yref:'y4 domain',x0:S.h-0.45,x1:S.h+0.45,y0:0,y1:1,fillcolor:'rgba(255,255,255,0.12)',line:{width:0},layer:'below'});
  return {xs: D.hz.map((h,i)=>i)};
}

function render(){
  const traces=[], shapes=[];
  const pct = S.unit===0;
  const annA = panelA(traces, shapes);
  panelB(traces);
  const annC = panelC(traces);
  panelD(traces, shapes);
  const L = JSON.parse(JSON.stringify(LAYOUT0));
  const H = D.hz[S.h];
  const regLbl = D.reg_labels[S.reg];
  const mktLbl = ['USD only','CAD only','USD + CAD (Both)'][S.mkt];
  L.title = {yref:'container',y:0.975,yanchor:'top',text: TITLE_BASE.replace('__DATES__','__DATES__') + '<br><sup>Active filter: H = '+H+' bars · '+
      (pct?'% change units':'ATR-multiple units')+' · regime: '+regLbl+' · market: '+mktLbl+'</sup>',x:0.01,xanchor:'left',font:{size:16}};
  L.shapes = shapes;
  L.barmode = 'overlay';
  const ann = (L0a => L0a)(LAYOUT0.annotations||[]).map(a=>Object.assign({},a));
  ann.push({text:annA.text,xref:'x domain',yref:'y domain',x:0.99,y:0.99,xanchor:'right',yanchor:'top',align:'left',
      showarrow:false,font:{size:10,family:'monospace'},bgcolor:'rgba(20,22,30,0.8)',bordercolor:'#555',borderwidth:1});
  ann.push({text:annC.text,xref:'x3 domain',yref:'y3 domain',x:0.99,y:0.99,xanchor:'right',yanchor:'top',align:'left',
      showarrow:false,font:{size:10},bgcolor:'rgba(20,22,30,0.8)',bordercolor:'#555',borderwidth:1});
  L.annotations = ann;
  L.xaxis = Object.assign({},L.xaxis,{title:{text:pct?'% change (bin centre; view clipped to ±25%)':'ATR multiples (bin centre; view clipped to −4..+6)'},
      range: pct ? [-25, 25] : [-4, 6]});
  L.yaxis = Object.assign({},L.yaxis,{title:{text:'% of entries'}});
  L.xaxis2 = Object.assign({},L.xaxis2,{type:'log',title:{text:'horizon H (bars, log scale)'},tickmode:'array',tickvals:D.hz,ticktext:D.hz.map(String)});
  L.yaxis2 = Object.assign({},L.yaxis2,{title:{text:pct?'% change':'ATR multiples'},zeroline:true});
  L.xaxis3 = Object.assign({},L.xaxis3,{title:{text:'k = bar index within window (1..H)'}});
  L.yaxis3 = Object.assign({},L.yaxis3,{title:{text:'count of entries'}});
  L.xaxis4 = Object.assign({},L.xaxis4,{tickmode:'array',tickvals:D.hz.map((h,i)=>i),ticktext:D.hz.map(h=>'H='+h),title:{text:'horizon H (regime fixed to slice)'}});
  L.yaxis4 = Object.assign({},L.yaxis4,{title:{text:pct?'vel (%/bar)':'vel (ATR/bar)'},zeroline:true});
  L.yaxis5 = {overlaying:'y4',side:'right',anchor:'x4',showgrid:false,title:{text:'path efficiency (ER)'},zeroline:false,
      template:L.template};
  L.updatemenus = L0menu().map((m,i)=>Object.assign({},m,{active:[S.h,S.unit,S.reg,S.mkt][i]}));
  Plotly.react(div, traces, L, {responsive:true,displaylogo:false});
}
function L0menu(){return LAYOUT0.updatemenus;}

div.on('plotly_buttonclicked', function(e){
  const a = e.button && e.button.args; if(!a) return;
  if(a[0]==='h') S.h=a[1]; else if(a[0]==='unit') S.unit=a[1];
  else if(a[0]==='reg') S.reg=a[1]; else if(a[0]==='mkt') S.mkt=a[1];
  render();
});
render();
})();
"""


CANDLE_JS = r"""
(function(){
const D = __DATA__;
const LAYOUT0 = __LAYOUT0__;
const div = document.getElementById('__DIV__');
const S = {ep:0, h:2, conn:1, piv:1, late:0, band:1};
const EPS = D.episodes;
const HZ = D.H;
function rgba(hex,a){const n=parseInt(hex.slice(1),16);return 'rgba('+(n>>16)+','+((n>>8)&255)+','+(n&255)+','+a+')';}
function fx(v,nd){return (v==null||!isFinite(v))?'n/a':v.toFixed(nd);}

function render(){
  const E = EPS[S.ep], t = E.t, H = HZ[S.h], X = E.dates, C = E.ctx[String(H)];
  const traces=[], shapes=[], ann=[];
  const iEnd = Math.min(X.length-1, t+H);
  // OHLC
  traces.push({type:'candlestick',xaxis:'x',yaxis:'y',x:X,open:E.o,high:E.h,low:E.l,close:E.c,name:'OHLC',
    increasing:{line:{color:'#26a69a'}},decreasing:{line:{color:'#ef5350'}},showlegend:false});
  // horizon window shading (t+1..t+H) and anchor line
  shapes.push({type:'rect',xref:'x',yref:'y domain',x0:X[t+1],x1:X[iEnd],y0:0,y1:1,fillcolor:'rgba(120,160,255,0.10)',line:{width:0},layer:'below'});
  shapes.push({type:'line',xref:'x',yref:'y domain',x0:X[t],x1:X[t],y0:0,y1:1,line:{color:'#ffffff',dash:'dot',width:1}});
  traces.push({type:'scatter',mode:'markers',xaxis:'x',yaxis:'y',x:[X[t]],y:[E.close_t],name:'close_t (anchor)',
    marker:{symbol:'x',size:11,color:'#ffffff'},hovertext:['anchor t = '+X[t]+'<br>close_t = '+E.close_t+'<br>ATR14_t = '+E.atr_t],hoverinfo:'text'});
  // Peak/Bottom layer (connectors + markers)
  if (S.conn){
    traces.push({type:'scatter',mode:'lines',xaxis:'x',yaxis:'y',x:[X[t],X[t+C.dur_peak]],y:[E.close_t,C.peak_px],
      line:{color:'#2ecc71',dash:'dash',width:1.5},name:'Peak_H connector',hoverinfo:'skip',showlegend:false});
    traces.push({type:'scatter',mode:'lines',xaxis:'x',yaxis:'y',x:[X[t],X[t+C.dur_bottom]],y:[E.close_t,C.bot_px],
      line:{color:'#e74c3c',dash:'dash',width:1.5},name:'Bottom_H connector',hoverinfo:'skip',showlegend:false});
    traces.push({type:'scatter',mode:'markers',xaxis:'x',yaxis:'y',x:[X[t+C.dur_peak]],y:[C.peak_px],name:'Peak_H (max High in t+1..t+H)',
      marker:{symbol:'triangle-up',size:12,color:'#2ecc71',line:{color:'#fff',width:1}},
      hovertext:['Peak_'+H+' @ '+X[t+C.dur_peak]+' (bar +'+C.dur_peak+')<br>%Up_'+H+' = '+fx(C.mfe_pct,2)+'%<br>MAE-before-peak (dd_atr) = '+fx(C.dd_atr,2)+' ATR<br>duration: peak bar k='+C.dur_peak+', bottom bar k='+C.dur_bottom],hoverinfo:'text'});
    traces.push({type:'scatter',mode:'markers',xaxis:'x',yaxis:'y',x:[X[t+C.dur_bottom]],y:[C.bot_px],name:'Bottom_H (min Low in t+1..t+H)',
      marker:{symbol:'triangle-down',size:12,color:'#e74c3c',line:{color:'#fff',width:1}},
      hovertext:['Bottom_'+H+' @ '+X[t+C.dur_bottom]+' (bar +'+C.dur_bottom+')<br>%Dn_'+H+' = '+fx(C.mae_pct,2)+'%<br>MAE-before-peak (dd_atr) = '+fx(C.dd_atr,2)+' ATR<br>duration: bottom bar k='+C.dur_bottom+', peak bar k='+C.dur_peak],hoverinfo:'text'});
  }
  // Pivot layers: as-of-t (confirmed at bar <= t) and later-confirming (look-ahead)
  const pivA = E.piv.filter(p=>p[3]<=0), pivL = E.piv.filter(p=>p[3]>0);
  const drawPiv = (list, color, nm, dash) => {
    if (!list.length) return;
    const px = [], py = [], lx = [], ly = [], hov = [];
    for (const [p,side,price,c] of list){
      px.push(X[t+p]); py.push(price);
      lx.push(X[t+p],X[t+c],null); ly.push(price,price,null);
      hov.push((side>0?'Pivot HIGH':'Pivot LOW')+' @ '+X[t+p]+'<br>confirmed (R=3) @ '+X[t+c]+(c<=0?' (as-of t)':' (after t, look-ahead)'));
    }
    traces.push({type:'scatter',mode:'lines',xaxis:'x',yaxis:'y',x:lx,y:ly,line:{color,dash:'dot',width:1},hoverinfo:'skip',showlegend:false,name:nm+' link'});
    traces.push({type:'scatter',mode:'markers',xaxis:'x',yaxis:'y',x:px,y:py,name:nm,
      marker:{symbol:list.map(p=>p[1]>0?'triangle-down':'triangle-up'),size:9,color:dash?'rgba(0,0,0,0)':color,
        line:{color:color,width:1.5}},hovertext:hov,hoverinfo:'text'});
  };
  if (S.piv) drawPiv(pivA, '#f1c40f', 'Confirmed pivots (confirm bar ≤ t)', false);
  if (S.late) drawPiv(pivL, '#b39ddb', 'Later-confirming pivots (look-ahead)', true);
  // expected band around close_t (H=21 ret quantiles)
  if (S.band){
    const xe = X[Math.min(X.length-1, t+21)];
    shapes.push({type:'rect',xref:'x',yref:'y',x0:X[t],x1:xe,y0:E.b75[0],y1:E.b75[1],fillcolor:'rgba(255,200,80,0.07)',line:{width:0},layer:'below'});
    shapes.push({type:'rect',xref:'x',yref:'y',x0:X[t],x1:xe,y0:E.b50[0],y1:E.b50[1],fillcolor:'rgba(255,200,80,0.16)',line:{width:0},layer:'below'});
    ann.push({text:'Expected band (H=21 ret quantiles): dark = P25–P75, light = P12.5–P87.5',xref:'x',yref:'y',x:X[t],y:E.b75[1],
      xanchor:'left',yanchor:'bottom',showarrow:false,font:{size:10,color:'#ffcc66'}});
  }
  // volume
  const up = E.c.map((c,i)=>c>=E.o[i]);
  traces.push({type:'bar',xaxis:'x2',yaxis:'y2',x:X,y:E.v,name:'volume',marker:{color:up.map(u=>u?'rgba(38,166,154,0.6)':'rgba(239,83,80,0.6)')},showlegend:false});
  // view window & y-range
  const v0 = Math.max(0, t-90), v1 = Math.min(X.length-1, t+H+30);
  let lo = Infinity, hi = -Infinity;
  for (let i=v0;i<=v1;i++){ lo=Math.min(lo,E.l[i]); hi=Math.max(hi,E.h[i]); }
  if (S.band){ lo=Math.min(lo,E.b75[0]); hi=Math.max(hi,E.b75[1]); }
  const pad = (hi-lo)*0.06;
  const L = JSON.parse(JSON.stringify(LAYOUT0));
  L.title = {yref:'container',y:0.975,yanchor:'top',text:'Candle episodes — extrema & pivots · '+E.label+' · as-of-t view (pivots confirmed ≤ t)<br><sup>Anchor t = '+X[t]+' · H = '+H+' bars · close_t = '+E.close_t+' · ATR14_t = '+E.atr_t+' · %Up_H = '+fx(C.mfe_pct,2)+'% · %Dn_H = '+fx(C.mae_pct,2)+'% · MAE-before-peak = '+fx(C.dd_atr,2)+' ATR · dur peak/bottom = '+C.dur_peak+'/'+C.dur_bottom+' bars</sup>',x:0.01,xanchor:'left',font:{size:15}};
  L.shapes = shapes;
  L.annotations = (LAYOUT0.annotations||[]).concat(ann);
  L.xaxis = Object.assign({},L.xaxis,{type:'date',range:[X[v0],X[v1]],rangeslider:{visible:false}});
  L.xaxis2 = Object.assign({},L.xaxis2,{type:'date',range:[X[v0],X[v1]],rangeslider:{visible:false}});
  L.yaxis = Object.assign({},L.yaxis,{range:[lo-pad,hi+pad],title:{text:'price'}});
  L.yaxis2 = Object.assign({},L.yaxis2,{title:{text:'volume'}});
  L.updatemenus = LAYOUT0.updatemenus.map((m,i)=>Object.assign({},m,{active:[S.ep,S.h,S.conn?0:1,S.piv?0:1,S.late?0:1,S.band?0:1][i]}));
  L.legend = {orientation:'h',y:-0.10};
  Plotly.react(div, traces, L, {responsive:true,displaylogo:false});
}
div.on('plotly_buttonclicked', function(e){
  const a = e.button && e.button.args; if(!a) return;
  if(a[0]==='ep') S.ep=a[1]; else if(a[0]==='h') S.h=a[1];
  else if(a[0]==='conn') S.conn=a[1]; else if(a[0]==='piv') S.piv=a[1];
  else if(a[0]==='late') S.late=a[1]; else if(a[0]==='band') S.band=a[1];
  render();
});
render();
})();
"""


def build_html(fig: go.Figure, js_template: str, data: dict, div_id: str, title: str, path: Path,
               universe_txt: str, dates_txt: str) -> None:
    fig_json = json.loads(pio.to_json(fig))
    layout0 = fig_json["layout"]
    # subplot-title annotations carry name only; keep them.
    js = (js_template
          .replace("__DATA__", json.dumps(data, separators=(",", ":"), allow_nan=False))
          .replace("__LAYOUT0__", json.dumps(layout0, separators=(",", ":")))
          .replace("__DIV__", div_id)
          .replace("__UNIVERSE__", universe_txt)
          .replace("__DATES__", dates_txt))
    html = fig.to_html(full_html=True, include_plotlyjs="cdn", div_id=div_id,
                       config={"responsive": True, "displaylogo": False})
    html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, flags=re.S)
    if "<title>" not in html:
        html = html.replace("<head>", f"<head><title>{title}</title>", 1)
    html = html.replace("</body>", f"<script>\n{js}\n</script>\n</body>", 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    eda_fig = scaffold_eda()
    build_html(eda_fig, EDA_JS, EDA_DATA, "eda", "Phase 1 — target EDA", EDA_PATH,
               UNIVERSE_TXT, DATE_RANGE)
    cnd_fig = scaffold_candles()
    build_html(cnd_fig, CANDLE_JS, CANDLE_DATA, "candles", "Phase 1 — candle episodes & extrema",
               CANDLE_PATH, UNIVERSE_TXT, DATE_RANGE)
    for p in (EDA_PATH, CANDLE_PATH):
        log(f"[written] {p.relative_to(ROOT)}  {p.stat().st_size/1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
