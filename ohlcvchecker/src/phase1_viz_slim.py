"""Phase 1 viz v2: precomputed-quantile traces (small HTML)."""
import os
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
res = pd.read_parquet(f"{ROOT}/data/processed/excursions.parquet")
res = res.replace([np.inf, -np.inf], np.nan).dropna(subset=["mfe_atr", "mae_atr"])
res["mwf"] = res["wd"].isin([0, 2, 4])
COL = {"USD": "#636efa", "CAD": "#ef553b"}
HZS = [3, 5, 10, 15, 20]

def boxvals(s):
    return dict(q1=s.quantile(.25), median=s.median(), q3=s.quantile(.75),
                lowerfence=s.quantile(.02), upperfence=s.quantile(.98))

fig = make_subplots(rows=3, cols=3, subplot_titles=(
    "MFE dist by horizon (%), H=5", "MAE dist by horizon (%), H=5",
    "MFE vs MAE (ATR units) hexbin H=5",
    "MFE (ATR units) by horizon", "Duration-to-peak by horizon", "Velocity by horizon",
    "MWF vs non-MWF (ATR medians)", "Hit rates vs horizon (USD)", "Yearly drift: mfe_atr median H=5"))
H5 = res[res.H == 5].sample(200_000, random_state=0)
fig.add_trace(go.Histogram(x=H5[H5.market == "USD"].mfe_pct.clip(-.05, .5), nbinsx=70, name="USD",
                           marker_color=COL["USD"]), row=1, col=1)
fig.add_trace(go.Histogram(x=H5[H5.market == "CAD"].mfe_pct.clip(-.05, .5), nbinsx=70, name="CAD",
                           marker_color=COL["CAD"], opacity=.6), row=1, col=1)
fig.add_trace(go.Histogram(x=H5[H5.market == "USD"].mae_pct.clip(-.5, .05), nbinsx=70, name="USD",
                           marker_color=COL["USD"], showlegend=False), row=1, col=2)
fig.add_trace(go.Histogram(x=H5[H5.market == "CAD"].mae_pct.clip(-.5, .05), nbinsx=70, name="CAD",
                           marker_color=COL["CAD"], opacity=.6, showlegend=False), row=1, col=2)
fig.add_trace(go.Histogram2d(x=H5.mfe_atr.clip(-1, 12), y=H5.mae_atr.clip(-12, 1),
                             colorscale="Viridis", nbinsx=60, nbinsy=60, showscale=False), row=1, col=3)

def add_quantbox(col, row, series_by_key):
    keys = list(series_by_key)
    fig.add_trace(go.Box(x=keys, q1=[boxvals(series_by_key[k]).get("q1") for k in keys],
                         median=[boxvals(series_by_key[k]).get("median") for k in keys],
                         q3=[boxvals(series_by_key[k]).get("q3") for k in keys],
                         lowerfence=[boxvals(series_by_key[k]).get("lowerfence") for k in keys],
                         upperfence=[boxvals(series_by_key[k]).get("upperfence") for k in keys],
                         name="quantile box", showlegend=False, line_color="#888"), row=row, col=col)

for mkt, c in COL.items():
    mv = {f"H{H}": res[(res.market == mkt) & (res.H == H)].mfe_atr.clip(-1, 12) for H in HZS}
    dv = {f"H{H}": res[(res.market == mkt) & (res.H == H)].duration_bars for H in HZS}
    vv = {f"H{H}": res[(res.market == mkt) & (res.H == H)].velocity.clip(-5, 5) for H in HZS}
    fig.add_trace(go.Scatter(x=list(mv), y=[mv[k].median() for k in mv], name=f"{mkt} median",
                             mode="lines+markers", line=dict(color=c), legendgroup=mkt,
                             error_y=dict(type="data", symmetric=False,
                                          array=[mv[k].quantile(.9) - mv[k].median() for k in mv],
                                          arrayminus=[mv[k].median() - mv[k].quantile(.1) for k in mv])),
                  row=2, col=1)
    fig.add_trace(go.Scatter(x=list(dv), y=[dv[k].median() for k in dv], name=f"{mkt} dur med",
                             mode="lines+markers", line=dict(color=c), legendgroup=mkt, showlegend=False), row=2, col=2)
    fig.add_trace(go.Scatter(x=list(vv), y=[vv[k].median() for k in vv], name=f"{mkt} vel med",
                             mode="lines+markers", line=dict(color=c), legendgroup=mkt, showlegend=False), row=2, col=3)

mwf = pd.read_csv(f"{ROOT}/reports/phase1_mwf_summary.csv")
for mkt, c in COL.items():
    for flag, lbl, dash in [(True, "MWF", None), (False, "other", "dash")]:
        s = mwf[(mwf.market == mkt) & (mwf.mwf == flag)].sort_values("H")
        fig.add_trace(go.Scatter(x=s.H, y=s.mfe_atr_med, name=f"{mkt} {lbl}", mode="lines+markers",
                                 line=dict(color=c, dash=dash), legendgroup=mkt, showlegend=(flag)), row=3, col=1)
    s2 = res[res.market == mkt].groupby("H").agg(
        up=("mfe_atr", lambda x: (x >= 2).mean()), dn=("mae_atr", lambda x: (x <= -2).mean()),
        pos=("net_fwd_ret", lambda x: (x > 0).mean()))
    fig.add_trace(go.Scatter(x=s2.index, y=s2.up, name="P(MFE≥2ATR)", mode="lines+markers",
                             line=dict(color=c), legendgroup=mkt, showlegend=False), row=3, col=2)
    fig.add_trace(go.Scatter(x=s2.index, y=-s2.dn, name="−P(MAE≤−2ATR)", mode="lines+markers",
                             line=dict(color=c, dash="dot"), legendgroup=mkt, showlegend=False), row=3, col=2)
yr = res[res.H == 5].copy()
yr["year"] = pd.to_datetime(yr["date"]).dt.year
yd = yr.groupby("year").mfe_atr.median()
fig.add_trace(go.Scatter(x=yd.index, y=yd.values, mode="lines+markers", name="mfe_atr med"), row=3, col=3)
fig.update_layout(title=f"Phase 1 — target EDA: {len(res):,} excursion rows, 1,060 tickers, horizons 3/5/10/15/20",
                  height=1000, template="plotly_dark")
fig.write_html(f"{ROOT}/reports/viz/phase_1_target_eda.html", include_plotlyjs="cdn")
print("viz v2 written")
