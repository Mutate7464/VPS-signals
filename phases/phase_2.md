# Phase 2: Causal Indicators, Alignment & Leak-Free Splits
- **Status:** GATE CLOSED 2026-11-26. Decisions in `config/tuning_overrides.yaml` → `phase2_gate_close_2026_11_26`. Forward Target A (persistence + price sign) built as an addendum.
- **Target list:** `phases/phase_2_targets.md` (70/90/120-day windows; 20% turning top/bottom vs middle-60% up/down; MFE/MAE barrier frontier).
- **Inputs:** `data/processed/` partitioned dataset (`market=*/symbol=*.parquet`; there is no `ohlcv.parquet`), `reports/01_target_eda.md`, `phases/phase_2_targets.md`, and `config/tuning_overrides.yaml`.
- **Outputs:** `data/processed/features.parquet`, `reports/02_features_splits.md`, `reports/viz/phase_2_features_regimes.html`.
- **Tasks:**
  1. Compute strictly causal (`<= t`), scale-invariant indicators across Fibonacci windows: Trend/Adaptive MAs (`SMA/EMA/KAMA/HMA/ADX`), Momentum (`RSI/MACD/Stochastic/CCI/ROC`), Volatility/Range (`ATR/NATR/Bollinger/Donchian/Yang-Zhang`), Volume/Flow (`RVOL/OBV/CMF`), Location, and Bar Structure.
  2. Run a light redundancy check (Spearman correlation / `0.90+` collinearity pruning), lag-autocorrelation check, and train-fold target alignment (rank IC & top-decile lift) without over-pruning non-linear interactions.
  3. Build time-ordered train/validation/test splits with purging and embargoing around overlapping `H`-bar label windows.
- **Browser Visual (`phase_2_features_regimes.html`):** Feature correlation heatmap, lag autocorrelation decay, train-fold target lift, and edge vs. middle-50% distributions.
