# Phase 0: Data Hygiene & Universe Audit
- **Inputs:** Read-only OHLCV files in `~/projects/signals/data/raw_ohlcv/` (~500+ tickers, ~10 years) and `config/tuning_overrides.yaml`.
- **Outputs:** `data/processed/ohlcv.parquet`, `reports/00_data_audit.md`, `reports/viz/phase_0_data_audit.html`.
- **Tasks:**
  1. Inventory files, schemas, date ranges, ticker counts, and sort chronologically (`ticker`, `date`).
  2. Flag missing bars, zero/negative prices, zero volume, split/dividend jumps, and thin liquidity (`Close * Volume` / Amihud illiquidity).
  3. Materialize canonical cleaned Parquet data without mutating raw source files.
- **Browser Visual (`phase_0_data_audit.html`):** Ticker date-coverage heatmap, anomaly/spike scatters, and dollar-volume liquidity quantiles to tune universe filters.
- **Gate Check:** Confirm clean universe & liquidity cutoff before Phase 1.
