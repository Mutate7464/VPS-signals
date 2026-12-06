"""Phase 1 extended viz A: aggregate dashboard (precomputed stats only)."""
import os
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
h = pd.read_csv(f"{ROOT}/reports/phase1_horizon_summary_ext.csv")
rg = pd.read_csv(f"{ROOT}/reports/phase1_regime_summary_ext.csv")
pv = pd.read_csv(f"{ROOT}/reports/phase1_pivot_summary_ext.csv")
COL = {"USD": "#636efa", "CAD": "#ef553b"}
fig = make_subplots(rows=3, cols=3,
    subplot_titles=("MFE (ATR) quantile bands by horizon", "MAE (ATR) quantile bands by horizon",
        "Occurrence rates vs horizon (USD)", "Duration: bars-to-peak / bars-to-bottom (med)",
        "Velocity (ATR/bar) and path efficiency (med)", "Drawdown before peak (ATR)",
        "'Happens frequently' thresholds (ATR, ≥50% of events)", "Regime medians at H=21 (ATR)",
        "Confirmed pivots in window (mean / P≥1)"))
for m, c in COL.items():
    d = h[h.market == m].sort_values("H")
    x = d.H
    fig.add_trace(go.Scatter(x=np.r_[x, x[::-1]], y=np.r_[d.mfe_atr_p95, d.mfe_atr_p05],
                             fill="toself", fillcolor=c, opacity=.12, line_width=0,
                             name=f"{m} P5–P95", legendgroup=m, showlegend=(m == "USD"),
                             hoverinfo="skip"), row=1, col=1)
    fig.add_trace(go.Scatter(x=np.r_[x, x[::-1]], y=np.r_[d.mfe_atr_p75, d.mfe_atr_p25],
                             fill="toself", fillcolor=c, opacity=.35, line_width=0,
                             name=f"{m} P25–P75", legendgroup=m, showlegend=(m == "USD"),
                             hoverinfo="skip"), row=1, col=1)
    fig.add_trace(go.Scatter(x=x, y=d.mfe_atr_med, mode="lines+markers", name=f"{m} median",
                             line=dict(color=c), legendgroup=m), row=1, col=1)
    fig.add_trace(go.Scatter(x=np.r_[x, x[::-1]], y=np.r_[d.mae_atr_p05, d.mae_atr_p95],
                             fill="toself", fillcolor=c, opacity=.12, line_width=0,
                             name=f"{m} P5–P95", legendgroup=m, showlegend=False), row=1, col=2)
    fig.add_trace(go.Scatter(x=np.r_[x, x[::-1]], y=np.r_[d.mae_atr_p25, d.mae_atr_p75],
                             fill="toself", fillcolor=c, opacity=.35, line_width=0,
                             name=f"{m} P25–P75", legendgroup=m, showlegend=False), row=1, col=2)
    fig.add_trace(go.Scatter(x=x, y=d.mae_atr_med, mode="lines+markers", name=f"{m} median",
                             line=dict(color=c), legendgroup=m, showlegend=False), row=1, col=2)
for k, dash in [(1.0, None), (1.5, "dot"), (2.0, "dash"), (3.0, "dashdot")]:
    d = h[h.market == "USD"].sort_values("H")
    fig.add_trace(go.Scatter(x=d.H, y=d[f"P_mfe_ge_{k}"], name=f"P(MFE≥{k} ATR)",
                             mode="lines+markers", line=dict(dash=dash)), row=1, col=3)
    fig.add_trace(go.Scatter(x=d.H, y=d[f"P_mae_le_-{k}"], name=f"P(MAE≤−{k} ATR)",
                             mode="lines+markers", line=dict(dash=dash), showlegend=False), row=1, col=3)
for m, c in COL.items():
    d = h[h.market == m].sort_values("H")
    fig.add_trace(go.Scatter(x=d.H, y=d.dur_peak_med, name=f"{m} to-peak", mode="lines+markers",
                             line=dict(color=c), legendgroup=m), row=2, col=1)
    fig.add_trace(go.Scatter(x=d.H, y=d.dur_bottom_med, name=f"{m} to-bottom", mode="lines+markers",
                             line=dict(color=c, dash="dot"), legendgroup=m, showlegend=False), row=2, col=1)
    fig.add_trace(go.Bar(x=d.H, y=d.vel_atr_bar_med, name=f"{m} vel ATR/bar", marker_color=c,
                         opacity=.7, legendgroup=m), row=2, col=2)
    fig.add_trace(go.Scatter(x=d.H, y=d.eff_med, name=f"{m} path eff", mode="lines+markers",
                             line=dict(color=c, dash="dash"), legendgroup=m,
                             yaxis="y" if m == "USD" else "y", showlegend=False), row=2, col=2)
    fig.add_trace(go.Scatter(x=d.H, y=d.dd_peak_p75, name=f"{m} DD p75", mode="lines+markers",
                             line=dict(color=c), legendgroup=m), row=2, col=3)
    fig.add_trace(go.Scatter(x=d.H, y=d.dd_peak_med, name=f"{m} DD med", mode="lines+markers",
                             line=dict(color=c, dash="dot"), legendgroup=m, showlegend=False), row=2, col=3)
    fig.add_trace(go.Scatter(x=d.H, y=d.frequent_up_atr, name=f"{m} freq↑", mode="lines+markers",
                             line=dict(color=c), legendgroup=m), row=3, col=1)
    fig.add_trace(go.Scatter(x=d.H, y=d.frequent_dn_atr, name=f"{m} freq↓", mode="lines+markers",
                             line=dict(color=c, dash="dot"), legendgroup=m, showlegend=False), row=3, col=1)
    p = pv[pv.market == m].sort_values("H")
    fig.add_trace(go.Scatter(x=p.H, y=p.piv_hi_conf_mean, name=f"{m} piv-hi conf mean",
                             mode="lines+markers", line=dict(color=c), legendgroup=m), row=3, col=3)
    fig.add_trace(go.Scatter(x=p.H, y=p.P_any_piv_conf, name=f"{m} P(any piv conf)", mode="lines+markers",
                             line=dict(color=c, dash="dot"), legendgroup=m, showlegend=False), row=3, col=3)
REG_LBL = {(0, "vol"): "low vol", (1, "vol"): "mid vol", (2, "vol"): "high vol",
           (-1, "trd"): "downtrend", (0, "trd"): "flat", (1, "trd"): "uptrend"}
reg21 = rg[rg.H == 21]
for j, rt in enumerate(["vol", "trd"]):
    d = reg21[reg21.reg_type == rt].sort_values("reg")
    labels = [REG_LBL[(r, rt)] for r in d.reg]
    fig.add_trace(go.Bar(x=[l + f" {mk}" for l, mk in zip(labels, d.market)], y=d.mfe_atr_med,
                         name="MFE med", marker_color="#636efa", showlegend=(j == 0),
                         legendgroup="mfe"), row=3, col=2)
    fig.add_trace(go.Bar(x=[l + f" {mk}" for l, mk in zip(labels, d.market)], y=d.mae_atr_med,
                         name="MAE med", marker_color="#ef553b", showlegend=(j == 0),
                         legendgroup="mae"), row=3, col=2)
fig.update_layout(barmode="group", template="plotly_dark", height=1000,
    title=f"Phase 1 (ext) — target EDA over Fibonacci horizons 3–250 bars · MFE/MAE in ATR units · source: excursions_ext.parquet, 1,060 tickers, 2016–2026")
fig.update_yaxes(title_text="ATR multiples", row=1, col=1)
fig.update_yaxes(title_text="probability", row=1, col=3)
fig.update_yaxes(title_text="ATR/bar", row=2, col=2, secondary_y=False)
fig.write_html(f"{ROOT}/reports/viz/phase_1_target_eda.html", include_plotlyjs="cdn")
print("viz A written")
