"""Phase 1 viz + report from data/processed/excursions.parquet."""
import os
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = os.path.expanduser("~/projects/OHLCVchecker")
res = pd.read_parquet(f"{ROOT}/data/processed/excursions.parquet")
res = res.replace([np.inf, -np.inf], np.nan).dropna(subset=["mfe_atr", "mae_atr"])
res["mwf"] = res["wd"].isin([0, 2, 4])
COL = {"USD": "#636efa", "CAD": "#ef553b"}

def qtab(g):
    return pd.Series({
        "n": len(g), "mfe_med": g.mfe_pct.median(), "mfe_p05": g.mfe_pct.quantile(.05),
        "mae_med": g.mae_pct.median(), "mae_p05": g.mae_pct.quantile(.05),
        "mfe_atr_med": g.mfe_atr.median(), "mfe_atr_p95": g.mfe_atr.quantile(.95),
        "mae_atr_med": g.mae_atr.median(), "mae_atr_p05": g.mae_atr.quantile(.05),
        "dur_med": g.duration_bars.median(),
        "hit_up2atr": (g.mfe_atr >= 2).mean(), "hit_dn2atr": (g.mae_atr <= -2).mean(),
        "p_up": (g.net_fwd_ret > 0).mean(), "vel_med": g.velocity.median(),
    })

summ = res.groupby(["market", "H"]).apply(qtab, include_groups=False).round(4)
summ.to_csv(f"{ROOT}/reports/phase1_horizon_summary.csv")

mwf = res.groupby(["market", "mwf", "H"]).apply(
    lambda g: pd.Series({"mfe_atr_med": g.mfe_atr.median(), "mae_atr_med": g.mae_atr.median(),
                         "hit_up2atr": (g.mfe_atr >= 2).mean(), "n": len(g)}),
    include_groups=False).round(4)
mwf.to_csv(f"{ROOT}/reports/phase1_mwf_summary.csv")
print(mwf.to_string())

# ---- dashboard ----
fig = make_subplots(rows=3, cols=3,
    subplot_titles=("MFE dist by horizon (%), USD", "MAE dist by horizon (%), USD",
                    "MFE vs MAE (ATR units) hexbin H=5",
                    "Middle 50/75 vs tails: mfe_atr by horizon", "Duration-to-peak by horizon", "Velocity by horizon",
                    "MWF vs non-MWF (USD, mfe/mae ATR med)", "Hit-rate vs horizon (USD)", "Yearly drift: median mfe_atr H=5"))
H5 = res[res.H == 5].sample(min(400_000, (res.H == 5).sum()), random_state=0)
for mkt, c in COL.items():
    s = res[(res.market == mkt) & (res.H == 5)]
    fig.add_trace(go.Histogram(x=s.mfe_pct.clip(-.05, .6), nbinsx=80, name=mkt, marker_color=c,
                               opacity=.6, legendgroup=mkt), row=1, col=1)
    fig.add_trace(go.Histogram(x=s.mae_pct.clip(-.6, .05), nbinsx=80, name=mkt, marker_color=c,
                               opacity=.6, legendgroup=mkt, showlegend=False), row=1, col=2)
fig.add_trace(go.Histogram2d(x=H5.mfe_atr.clip(-1, 15), y=H5.mae_atr.clip(-15, 1), zmin=None,
                             colorscale="Viridis", nbinsx=60, nbinsy=60, showscale=False), row=1, col=3)
for mkt, c in COL.items():
    for H in [3, 5, 10, 15, 20]:
        s = res[(res.market == mkt) & (res.H == H)]
        fig.add_trace(go.Violin(y=s.mfe_atr.clip(-1, 12), name=f"{mkt} H{H}", x0=f"H{H}",
                                marker_color=c, legendgroup=mkt, showlegend=(H == 3),
                                points=False, width=.8), row=2, col=1)
        fig.add_trace(go.Box(y=s.duration_bars, name=f"{mkt} H{H}", x0=f"H{H}", marker_color=c,
                             legendgroup=mkt, showlegend=False), row=2, col=2)
        fig.add_trace(go.Box(y=s.velocity.clip(-5, 5), name=f"{mkt} H{H}", x0=f"H{H}", marker_color=c,
                             legendgroup=mkt, showlegend=False), row=2, col=3)
for mkt, c in COL.items():
    for mwf_b, dash in [(True, None), (False, "dash")]:
        s = mwf.loc[(mkt, mwf_b)]
        fig.add_trace(go.Scatter(x=s.index.astype(str), y=s.mfe_atr_med, name=f"{mkt} MFE {'MWF' if mwf_b else 'other'}",
                                 mode="lines+markers", line=dict(color=c, dash="dash" if not mwf_b else None),
                                 legendgroup=mkt, showlegend=(mwf_b)), row=3, col=1)
        s2 = res[(res.market == mkt)].groupby("H").agg(
            up=("mfe_atr", lambda x: (x >= 2).mean()), dn=("mae_atr", lambda x: (x <= -2).mean()),
            pos=("net_fwd_ret", lambda x: (x > 0).mean()))
        fig.add_trace(go.Scatter(x=s2.index, y=s2.up, name=f"{mkt} P(MFE≥2ATR)", mode="lines+markers",
                                 line=dict(color=c), legendgroup=mkt, showlegend=False), row=3, col=2)
        fig.add_trace(go.Scatter(x=s2.index, y=s2.dn, name=f"{mkt} |P(MAE≤-2ATR)|", mode="lines+markers",
                                 line=dict(color=c, dash="dot"), legendgroup=mkt, showlegend=False), row=3, col=2)
yr = res[res.H == 5].copy()
yr["year"] = pd.to_datetime(yr["date"]).dt.year
ydrift = yr.groupby("year").mfe_atr.median()
fig.add_trace(go.Scatter(x=ydrift.index, y=ydrift.values, mode="lines+markers", name="mfe_atr med"), row=3, col=3)
fig.update_layout(title=f"Phase 1 — target EDA: {len(res):,} excursion rows, 1,060 tickers, horizons 3/5/10/15/20 daily bars",
                  height=1000, template="plotly_dark", violinmode="group")
fig.write_html(f"{ROOT}/reports/viz/phase_1_target_eda.html", include_plotlyjs="cdn")
print("viz written")
