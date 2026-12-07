"""Phase 2 viz + report: correlation heatmap, edge-vs-middle separation, regime drift."""
import os
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
df = pd.read_parquet(f"{ROOT}/data/processed/features_labels.parquet")
FEATS = ["ret_1", "ret_5", "ret_10", "ret_21", "vol_21", "atr_ratio", "rsi14",
         "sma50_ratio", "sma200_ratio", "pos_52w", "dv_z63", "gap", "vol_ratio"]
df["year"] = pd.to_datetime(df["date"]).dt.year

corr = df[FEATS + ["labelC"]].corr(method="spearman").round(3)
fig = make_subplots(rows=2, cols=2, subplot_titles=(
    "Feature correlation (Spearman)", "labelA base rate by feature decile (top 4 |corr|)",
    "labelB rate by feature decile (top 4 |corr|)", "Regime drift: yearly base rates"))
fig.add_trace(go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, zmin=-1, zmax=1,
                         colorscale="RdBu", reversescale=True, showscale=False), row=1, col=1)

def top_feats(target):
    c2 = df[FEATS + [target]].corr(method="spearman")[target].drop(target).abs()
    return c2.sort_values(ascending=False).head(4).index.tolist()

for target, dash in [("labelA", None), ("labelB", "dash")]:
    for f in top_feats(target):
        dec = pd.qcut(df[f], 10, labels=False, duplicates="drop")
        rate = df.groupby(dec)[target].mean()
        fig.add_trace(go.Scatter(x=rate.index + 1, y=rate.values, mode="lines+markers",
                                 name=f"{target}:{f}", line=dict(width=2, dash=dash)), row=1, col=2)
yr = df.groupby("year").agg(A=("labelA", lambda x: (x == 1).mean()),
                            B=("labelB", "mean"),
                            C=("labelC", "mean"),
                            n=("labelA", "size"))
fig.add_trace(go.Scatter(x=yr.index, y=yr.A, name="P(labelA=+1)", mode="lines+markers"), row=2, col=1)
fig.add_trace(go.Scatter(x=yr.index, y=yr.B, name="P(labelB=1)", mode="lines+markers"), row=2, col=1)
fig.add_trace(go.Scatter(x=yr.index, y=yr.C, name="labelC mean", mode="lines+markers", yaxis="y2"), row=2, col=1)
fig.add_trace(go.Bar(x=yr.index, y=np.log10(yr["n"]), name="log10 rows", marker_opacity=.3), row=2, col=2)
med = df.groupby("year")[["atr_ratio", "vol_21", "pos_52w"]].median()
for c in med.columns:
    fig.add_trace(go.Scatter(x=med.index, y=med[c], name=f"med {c}", mode="lines+markers"), row=2, col=2)
fig.update_layout(title="Phase 2 — features & regimes (4.2M rows, 1,184 tickers)",
                  height=900, template="plotly_dark")
fig.write_html(f"{ROOT}/reports/viz/phase_2_features_regimes.html", include_plotlyjs="cdn")

# numeric outputs for report
sep = {}
for target in ["labelA", "labelB"]:
    top = top_feats(target)
    for f in top:
        dec = pd.qcut(df[f], 10, labels=False, duplicates="drop")
        r = df.groupby(dec)[target].mean()
        sep[f"{target}:{f}"] = (float(r.iloc[0]), float(r.iloc[-1]))
print(yr.round(4).to_string())
print(f"\nbase rates: labelA +1={(df.labelA==1).mean():.3f} -1={(df.labelA==-1).mean():.3f} "
      f"0={(df.labelA==0).mean():.3f} | labelB={df.labelB.mean():.3f} | "
      f"labelC mean={df.labelC.mean():.3f} std={df.labelC.std():.3f}")
print("\nedge-vs-middle decile spread (p10 rate vs p90 rate):")
for k, v in sep.items():
    print(f"  {k}: {v[0]:.3f} -> {v[1]:.3f}")
corr.to_csv(f"{ROOT}/reports/phase2_feature_corr.csv")
yr.to_csv(f"{ROOT}/reports/phase2_yearly_drift.csv")
