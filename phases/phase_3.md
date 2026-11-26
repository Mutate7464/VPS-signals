# Phase 3: Multi-Family Model Exploration & Benchmarking
- **Inputs:** `data/processed/features.parquet`, purged/embargoed splits, and `config/tuning_overrides.yaml`.
- **Outputs:** `reports/03_model_exploration.md`, `reports/viz/phase_3_model_compare.html`.
- **Tasks:**
  1. Train and compare on identical leak-free splits and locked high-selectivity edge/excursion/velocity targets: Linear/Regularized baselines, GBDTs (`xgboost`, `lightgbm`, `catboost`), sequence models (`1D-CNN` / `TCN` / `GRU` on rolling windows where data/compute fits), and regime/similarity groupings.
  2. Score out-of-sample **Precision@K** calibrated to `< 200 trades/yr` (~1–2 setups/MWF day; low false positives, higher false negatives acceptable), lift over base rate, probability/quantile calibration, and multi-year/regime stability.
  3. Diagnose errors via SHAP/feature drivers and iterate targets/features via `config/tuning_overrides.yaml` only on validated findings.
- **Browser Visual (`phase_3_model_compare.html`):** Precision@K / lift curves, calibration plots, year-by-year stability bars, and SHAP/importance driver comparison across model families.
- **Gate 2 Pause:** User selects candidate model family/threshold and updates `config/tuning_overrides.yaml` before Phase 4.
