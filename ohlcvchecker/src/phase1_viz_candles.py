"""Phase 1 extended viz B: candlestick extrema + pivot examples.

For sample tickers: last LOOKBACK bars candlestick, confirmed pivot-high/low
markers (R=3, confirmation at index+R), one highlighted entry with forward
window shading, MFE/MAE marker lines, duration connectors, ATR context.
Plus quantile/regime histograms (precomputed from excursion sample).
"""
import os
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import pyarrow.parquet as pq  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
sys.path.insert(0, f"{ROOT}/src")
from phase1_target_eda_ext import atr14, pivot_flags  # noqa: E402

PROC = f"{ROOT}/data/processed"
R, H = 3, 21
LOOKBACK = 180
SAMPLES = [("USD", "AAPL"), ("USD", "SMCI"), ("CAD", "RY"), ("CAD", "BAM")]

fig = make_subplots(rows=len(SAMPLES), cols=1, vertical_spacing=0.06,
                    subplot_titles=[f"{mkt}:{sym} — last {LOOKBACK} bars, pivots (R={R}), "
                                    f"example entry + H={H} excursion" for mkt, sym in SAMPLES],
                    row_heights=[1 / len(SAMPLES)] * len(SAMPLES))
for row, (mkt, sym) in enumerate(SAMPLES, start=1):
    f = f"{PROC}/market={mkt}/symbol={sym}.parquet"
    if not os.path.exists(f):
        continue
    df = pq.read_table(f).to_pandas()
    df = df[df["ok"] == True].sort_values("date").reset_index(drop=True)  # noqa: E712
    df = df.tail(LOOKBACK + H).reset_index(drop=True)
    d = df.tail(LOOKBACK).reset_index(drop=True)
    h = df["high"].to_numpy(np.float32); l = df["low"].to_numpy(np.float32)
    c = df["close"].to_numpy(np.float32)
    ph, pl = pivot_flags(h, True), pivot_flags(l, False)
    piv_hi_idx = np.nonzero(ph)[0]          # index into df
    piv_lo_idx = np.nonzero(pl)[0]
    vis_lo = LOOKBACK  # first visible bar index in df
    dates = pd.to_datetime(d["date"])
    fig.add_trace(go.Candlestick(x=dates, open=d.open, high=d.high, low=d.low, close=d.close,
                                 name=f"{sym}", increasing_line_color="#26a69a",
                                 decreasing_line_color="#ef5350", showlegend=False), row=row, col=1)
    # confirmed pivot markers: only pivots whose confirmation (idx+R) already happened
    hi_v = piv_hi_idx[(piv_hi_idx >= vis_lo) & (piv_hi_idx + R < len(df))]
    lo_v = piv_lo_idx[(piv_lo_idx >= vis_lo) & (piv_lo_idx + R < len(df))]
    fig.add_trace(go.Scatter(x=dates[hi_v - vis_lo], y=df.high.to_numpy()[hi_v],
                             mode="markers", marker=dict(symbol="triangle-down", size=9, color="#00e5ff"),
                             name="pivot high (confirmed +3)", showlegend=(row == 1)), row=row, col=1)
    fig.add_trace(go.Scatter(x=dates[lo_v - vis_lo], y=df.low.to_numpy()[lo_v],
                             mode="markers", marker=dict(symbol="triangle-up", size=9, color="#ffd54f"),
                             name="pivot low (confirmed +3)", showlegend=(row == 1)), row=row, col=1)
    # example entry: 25 bars before end (window fully visible)
    t = len(df) - 1 - H - 5
    atr_t = atr14(h, l, c)[t]
    w = df.iloc[t + 1:t + 1 + H]
    win_dates = pd.to_datetime(w["date"])
    peak_k = int(w["high"].to_numpy().argmax())          # bars-to-peak
    bot_k = int(w["low"].to_numpy().argmin())
    mfe, mae = w["high"].max(), w["low"].min()
    # window shading
    fig.add_vrect(x0=win_dates.iloc[0], x1=win_dates.iloc[-1], fillcolor="#636efa", opacity=.08,
                  line_width=0, row=row, col=1)
    # MFE/MAE marker lines over the window
    fig.add_trace(go.Scatter(x=[win_dates.iloc[peak_k]], y=[mfe], mode="markers+text",
                             marker=dict(symbol="star", size=13, color="#00e676"),
                             text=[f"MFE +{(mfe/c[t]-1)*100:.1f}% ({(mfe-c[t])/atr_t:.1f} ATR, {peak_k+1} bars)"],
                             textposition="top center", textfont_size=10,
                             name="MFE peak", showlegend=(row == 1)), row=row, col=1)
    fig.add_trace(go.Scatter(x=[win_dates.iloc[bot_k]], y=[mae], mode="markers+text",
                             marker=dict(symbol="star", size=13, color="#ff5252"),
                             text=[f"MAE {(mae/c[t]-1)*100:.1f}% ({(mae-c[t])/atr_t:.1f} ATR, {bot_k+1} bars)"],
                             textposition="bottom center", textfont_size=10,
                             name="MAE bottom", showlegend=(row == 1)), row=row, col=1)
    # duration connectors: entry -> peak -> window end
    entry_date = dates.iloc[t - vis_lo]
    fig.add_trace(go.Scatter(x=[entry_date, win_dates.iloc[peak_k]], y=[c[t], mfe],
                             mode="lines", line=dict(color="#00e676", dash="dot", width=1.5),
                             name="duration→peak", showlegend=(row == 1)), row=row, col=1)
    fig.add_trace(go.Scatter(x=[entry_date, win_dates.iloc[bot_k]], y=[c[t], mae],
                             mode="lines", line=dict(color="#ff5252", dash="dot", width=1.5),
                             name="duration→bottom", showlegend=(row == 1)), row=row, col=1)
    fig.add_annotation(x=entry_date, y=c[t], text=f"entry {win_dates.iloc[0].date()}", showarrow=True,
                       arrowhead=2, ay=-30, font_size=10, row=row, col=1)
    fig.update_xaxes(rangeslider_visible=False, row=row, col=1)

# quantile / regime histogram panel from excursion sample
ex = pd.read_parquet(f"{ROOT}/data/processed/excursions_ext.parquet",
                     columns=["market", "H", "mfe_atr", "mae_atr", "vol_reg", "trd_reg", "dur_peak"])
ex = ex[ex.H == 21].replace([np.inf, -np.inf], np.nan).dropna(subset=["mfe_atr", "mae_atr"])
if len(ex) > 300_000:
    ex = ex.sample(300_000, random_state=0)
fig2 = make_subplots(rows=1, cols=3,
    subplot_titles=(f"MFE vs MAE (ATR) — H=21, n={len(ex):,}",
                    "MFE (ATR) by volatility regime — H=21",
                    "MFE (ATR) by trend regime — H=21"))
fig2.add_trace(go.Histogram2d(x=ex.mfe_atr.clip(0, 15), y=ex.mae_atr.clip(-15, 0),
                              colorscale="Viridis", nbinsx=70, nbinsy=70, showscale=False), row=1, col=1)
VLBL = {0: "low vol", 1: "mid vol", 2: "high vol"}
TLBL = {-1: "downtrend", 0: "flat", 1: "uptrend"}
for r, colr in zip([0, 1, 2], ["#4fc3f7", "#ffb74d", "#e57373"]):
    s = ex[ex.vol_reg == r].mfe_atr.clip(-1, 15)
    fig2.add_trace(go.Histogram(x=s, nbinsx=80, name=VLBL[r], marker_color=colr, opacity=.55), row=1, col=2)
for r, colr in zip([-1, 0, 1], ["#e57373", "#9575cd", "#81c784"]):
    s = ex[ex.trd_reg == r].mfe_atr.clip(-1, 15)
    fig2.add_trace(go.Histogram(x=s, nbinsx=80, name=TLBL[r], marker_color=colr, opacity=.55), row=1, col=3)

import plotly.io as pio  # noqa: E402
fig.update_layout(template="plotly_dark", height=420 * len(SAMPLES),
                  title=f"Phase 1 (ext) — candlestick extrema examples · confirmed L/R pivots R={R} · "
                        f"H={H} forward excursion annotation")
pio.write_html(fig, f"{ROOT}/reports/viz/phase_1_candles_extrema.html",
               include_plotlyjs="cdn", full_html=True)
with open(f"{ROOT}/reports/viz/phase_1_candles_extrema.html", "a") as fh:
    fh.write(fig2.to_html(full_html=False, include_plotlyjs=False))
print("viz B written")
