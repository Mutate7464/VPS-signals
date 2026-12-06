# Phase 3: Multi-Family Model Exploration & Benchmarking
- **Status:** PROBE + VOLATILITY CONTROL DONE 2026-11-28 (Gate 2 open). Entry contract met; loader + tests (12 pass);
  post-rebuild screen suite complete. Probe on C H90 U5 at K=300/yr (200 CAD+100 USD): the one raw pass
  (CAD/logistic/shortlist, lift 1.33) FAILS the volatility control (lift 1.11, CI includes 1) → tested signal is a
  volatility-level proxy. Full tabular suite (12-cell shortlist grid + 92-feature priority cell) RUNNING
  (`scripts/run_phase3_suite.sh` → `reports/03_suite_*.csv`); sequence models pending.
  Detail: `reports/03_model_exploration.md`, `reports/viz/phase_3_model_compare.html`.
- **Inputs:** `data/processed/features.parquet`, purged/embargoed splits, and `config/tuning_overrides.yaml`.
- **Outputs:** `reports/03_model_exploration.md`, `reports/viz/phase_3_model_compare.html`.
- **Entry contract (mandatory):** load via `src/phase3_loader.py` — `load_store` → `load_mask` → `training_rows(df, mask)` (split-contamination mask) → `market_view` (separate USD/CAD models, own cross-section) → `fold_splits` (purge/embargo 120). Gated target = C grid `lbl_o_hit_{70,90,120}_{3,5,8,12}` (open(t+1)); Targets A/B are NO-GO.
- **Tasks:**
  1. Train and compare on identical leak-free splits and locked high-selectivity edge/excursion/velocity targets: Linear/Regularized baselines, GBDTs (`xgboost`, `lightgbm`, `catboost`), sequence models (`1D-CNN` / `TCN` / `GRU` on rolling windows where data/compute fits), and regime/similarity groupings.
  2. Score out-of-sample **Precision@K** calibrated to `< 200 trades/yr` (~1–2 setups/MWF day; low false positives, higher false negatives acceptable), lift over base rate, probability/quantile calibration, and multi-year/regime stability.
  3. Diagnose errors via SHAP/feature drivers and iterate targets/features via `config/tuning_overrides.yaml` only on validated findings.
- **Browser Visual (`phase_3_model_compare.html`):** Precision@K / lift curves, calibration plots, year-by-year stability bars, and SHAP/importance driver comparison across model families.
- **Gate 2 Pause:** User selects candidate model family/threshold and updates `config/tuning_overrides.yaml` before Phase 4.
