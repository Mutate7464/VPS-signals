# OHLCVchecker — Master Index (`idea.md`)

## Core Context & Constraints
- **Root:** `~/projects/signals/ohlcvchecker/` | **Raw OHLCV (Read-Only):** `~/projects/signals/data/raw_ohlcv/` (500+ tickers, ~10 yrs).
- **Cadence & Selectivity:** Swing trading — Mon/Wed/Fri is a **display qualifier only** (shows where swing expectations sit), **not** a trading cadence; target **< 200 trades/yr** (~top 0.15% of ticker-days; prioritize **high precision / minimal false positives**, accepting higher false negatives).
- **Human-in-the-Loop (HITL):** Every phase outputs fast pre-aggregated/sampled browser HTML charts (`reports/viz/`) for human visual confirmation before advancing; parameter edits live in `config/tuning_overrides.yaml` and review logs in `data/hitl_reviews.csv`.
- **Token Hygiene:** Load only the active phase doc below; write full outputs to `reports/` and `src/`. Use Hermes for batch data/modeling and OpenCode via file-path handoffs for multi-file code/UI refactoring.

## Phase Index (Load Active Phase Only)
- **Phase 0 (`phases/phase_0.md`):** Data hygiene, split/gap/liquidity audit -> `data/processed/ohlcv.parquet`, `reports/00_data_audit.md`, `reports/viz/phase_0_data_audit.html`.
- **Phase 1 (`phases/phase_1.md`) [Gate 1]:** Fibonacci horizons (`[3..233]` bars), causal MFE/MAE + drawdown bounds, middle 50%/75% vs. edge/tail quantiles, confirmed up/down swing legs (duration, velocity, path efficiency), data-mix turning vs. middle-leg regime splits -> `reports/01_target_eda.md`, `reports/viz/phase_1_target_eda.html`, `reports/viz/phase_1_candles_extrema.html`.
- **Phase 2 (`phases/phase_2.md`, targets: `phases/phase_2_targets.md`):** Causal classic + modern indicators across Fibonacci windows, correlation/autocorrelation/train-fold target alignment, purged walk-forward splits; targets anchored on the **70/90/120-day windows** (20% turning top/bottom vs middle-60% up/down, MFE/MAE barrier frontier) -> `reports/02_features_splits.md`, `reports/viz/phase_2_features_regimes.html`.
- **Phase 3 (`phases/phase_3.md`) [Gate 2]:** Multi-family benchmark (Linear/Regularized, XGBoost, LightGBM, CatBoost, 1D-CNN/TCN/GRU, Regime/Similarity) scored on Top-K precision (<200/yr budget), lift, calibration, and regime stability -> `reports/03_model_exploration.md`, `reports/viz/phase_3_model_compare.html`.
- **Phase 4 (`phases/phase_4.md`):** HITL candidate chart pack + SHAP drivers + `data/hitl_reviews.csv` feedback loop -> `reports/04_hitl_summary.md`, `reports/viz/phase_4_hitl_viewer.html`, `reports/viz/index.html`.
