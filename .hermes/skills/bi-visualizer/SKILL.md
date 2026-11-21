---
name: bi-visualizer
description: Interactive plotly dashboards + HITL CSV for OHLCVchecker. Use in every phase.
---

# BI Visualizer (OHLCVchecker)

## Deliverable contract
One self-contained interactive HTML per phase in `reports/viz/`:
- `phase_0_data_audit.html` — per-ticker date coverage heatmap/summary,
  missing bars, zero-volume/price anomalies, liquidity quantiles, split/gap
  flags. Filters by market.
- `phase_1_target_eda.html` — MFE vs MAE distributions (% and ATR multiples)
  across horizons 3/5/10/15/20 and MWF vs non-MWF; middle 50%/75% vs tail
  quantile bands; duration histograms; velocity distributions.
- `phase_2_features_regimes.html` — correlation heatmap, edge-vs-middle
  separation, multi-year regime drift.
- `phase_3_model_compare.html` — precision@K, lift, calibration, year
  stability, SHAP drivers per family.
- `phase_4_hitl_viewer.html` — OHLCV + indicators + barrier/excursion
  overlay + SHAP drivers for shortlisted tickers, linked to
  `data/hitl_reviews.csv`.

## Rules
- plotly with `include_plotlyjs="cdn"` for small files; self-contained
  (inline) if user may view offline — ask at Gate 1 which they prefer.
- NEVER pass raw arrays to go.Box/go.Violin on large data — plotly
  serializes every point (a 20M-row run produced a 421 MB HTML).
  Precompute q1/median/q3/fences into Box(q1=, median=, q3=, lowerfence=,
  upperfence=) arrays; cap histogram/hexbin inputs at ~200k sampled rows.
  Target HTML size < 10 MB.
- Every chart has a title stating: metric, universe, date range, filter.
- Dark-readable default styling; no chat output of figures — paths only.

## HITL review CSV (`data/hitl_reviews.csv`)
Columns: run_id, phase, ticker, market, asof_date, horizon, mfe_pct, mae_pct,
duration_bars, verdict (shortlist/reject/watch), reviewer_note, reviewed_at.
Append-only; created in Phase 0 scaffold so all phases write the same schema.
