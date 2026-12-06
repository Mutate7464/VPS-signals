# Phase 4: HITL Shortlist Visualizer & Refinement Loop
- **Inputs:** Top-ranked out-of-sample / MWF candidates, `data/processed/features.parquet`, `data/hitl_reviews.csv`, and `config/tuning_overrides.yaml`.
- **Outputs:** `reports/04_hitl_summary.md`, `reports/viz/phase_4_hitl_viewer.html`, `reports/viz/index.html`, updated `data/hitl_reviews.csv`.
- **Tasks:**
  1. Surface top-ranked high-precision candidates with projected excursion/barrier zones, model score, and top SHAP feature drivers.
  2. Support browser review and log dispositions (`approve`, `reject`, `watch`, `regime_tag`, `notes`) in `data/hitl_reviews.csv`.
  3. Feed confirmed false-positive patterns (e.g., earnings gaps, choppy ranges, illiquidity) into `config/tuning_overrides.yaml` for targeted next-cycle refinement.
- **Browser Visuals:** `phase_4_hitl_viewer.html` (interactive candlestick + indicators + barriers/SHAP drivers + HITL tags) linked from `reports/viz/index.html`.
