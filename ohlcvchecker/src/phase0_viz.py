"""Phase 0 viz + report builder. Reads reports/phase0_audit_summary.csv."""
import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
aud = pd.read_csv(f"{ROOT}/reports/phase0_audit_summary.csv", parse_dates=["date_min", "date_max"])
aud["span_years"] = (aud["date_max"] - aud["date_min"]).dt.days / 365.25

fig = make_subplots(rows=2, cols=2, subplot_titles=(
    "Ticker date coverage (first→last date)", "History span distribution",
    "Anomaly counts by market", "Liquidity: median dollar volume (log)"))
for mkt, color in [("USD", "#636efa"), ("CAD", "#ef553b")]:
    s = aud[aud.market == mkt].sort_values("date_min").reset_index(drop=True)
    fig.add_trace(go.Scatter(x=s.index, y=s["date_min"], mode="markers", name=f"{mkt} start",
                             marker=dict(color=color, size=3), text=s["ticker"],
                             legendgroup=mkt), row=1, col=1)
    fig.add_trace(go.Scatter(x=s.index, y=s["date_max"], mode="markers", name=f"{mkt} end",
                             marker=dict(color=color, size=3, symbol="line-ns"),
                             legendgroup=mkt, showlegend=False, text=s["ticker"]), row=1, col=1)
    fig.add_trace(go.Histogram(x=s["span_years"], name=mkt, nbinsx=40,
                               marker_color=color, legendgroup=mkt, showlegend=False), row=1, col=2)
an = ["zero_vol", "bad_ohlc", "big_gap", "gap_events"]
for mkt, color in [("USD", "#636efa"), ("CAD", "#ef553b")]:
    s = aud[aud.market == mkt]
    fig.add_trace(go.Bar(x=an, y=[s[c].sum() for c in an], name=mkt, marker_color=color,
                         legendgroup=mkt, showlegend=False), row=2, col=1)
for mkt, color in [("USD", "#636efa"), ("CAD", "#ef553b")]:
    s = aud[aud.market == mkt]
    fig.add_trace(go.Histogram(x=np.log10(s["med_dollar_vol"].clip(lower=1)), name=mkt,
                               nbinsx=40, marker_color=color, legendgroup=mkt, showlegend=False), row=2, col=2)
fig.update_yaxes(type="date", row=1, col=1)
fig.update_layout(title=f"Phase 0 — data audit: {len(aud)} tickers, 2006-10 → 2026-11 (daily bars)",
                  height=750, template="plotly_dark")
fig.write_html(f"{ROOT}/reports/viz/phase_0_data_audit.html", include_plotlyjs="cdn")

L = []
L.append("# Phase 0 — Data Audit\n")
L.append(f"Raw: 1,068 symbols (674 USD, 394 CAD), daily bars 2006-10-26 → 2026-11-06. Processed copy at `data/processed/` (zstd parquet, float32). Per-symbol metrics: `reports/phase0_audit_summary.csv`.\n")
L.append("## Key numbers\n")
L.append(f"- Usable history (≥250 bars): **1,060/1,068** (8 dropped: short histories).\n")
L.append(f"- Median rows/symbol: USD 5,025 (~20y), CAD 4,551 (~18y).\n")
L.append(f"- Anomalies: zero/neg volume rows {int(aud.zero_vol.sum())}, bad OHLC (high<low) {int(aud.bad_ohlc.sum())}, |ret|>50% events {int(aud.big_gap.sum())}, calendar gaps >4d {int(aud.gap_events.sum())}.\n")
w = aud.nsmallest(10, "med_dollar_vol")[["market", "ticker", "n_rows", "med_dollar_vol", "zero_vol", "big_gap"]]
L.append("## 10 least-liquid tickers (candidate exclusions — Gate 1 decision)\n")
L.append(w.to_markdown(index=False) + "\n")
L.append("## Liquidity quantiles (median daily dollar volume, by market)\n")
q = aud.groupby("market")["med_dollar_vol"].describe(percentiles=[.1, .25, .5, .75, .9])
L.append(q.to_markdown() + "\n")
L.append("## Data freshness note\n")
L.append("All series end **2026-11-06** (~2 weeks stale relative to today, 2026-11-21). Confirm upstream download cadence before Phase 2 modeling.\n")
L.append("Visual: `reports/viz/phase_0_data_audit.html`\n")
open(f"{ROOT}/reports/00_data_audit.md", "w").write("\n".join(L))
print("wrote report + viz")
print(q[["10%", "50%", "90%"]].round(0))
