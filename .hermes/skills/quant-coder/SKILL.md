---
name: quant-coder
description: Data engineering + causal features for OHLCVchecker. Use in Phases 0, 1, 2.
---

# Quant Coder (OHLCVchecker)

## Data contract
- Raw (READ-ONLY): `~/projects/signals/data/raw_ohlcv/market={CAD,USD}/symbol=*.parquet`
  columns: date(date32), open, high, low, close, volume, average, barCount(int64). Daily bars.
- Processed: partitioned parquet dataset `data/processed/market=X/symbol=Y.parquet`,
  zstd, float32, sorted by date, deduped on (market, symbol, date). Schema
  changelog in `data/processed/SCHEMA.md`.

## Phase 0 audit + materialization
- Walk partitions with pyarrow.dataset (never one big frame). Per symbol:
  date coverage (min/max), missing-bar count vs trading calendar gaps,
  zero-volume/zero-price rows, high<low anomalies, |1d return|>50% split/gap
  flags, dollar-volume liquidity quantiles.
- Materialize cleaned store + per-symbol audit summary parquet.

## Features (Phase 2) — strictly causal
- Only information available at bar close t: returns over past windows,
  rolling vol/ATR(14), RSI-like, volume ratios, gap stats, 52w-relative
  position. No centered windows, no future normalization (fit scalers on
  train slice only).
- Compute in float32, n_jobs=2, sequential per symbol; checkpoint every 100.

## Code rules
- Reproducible scripts in `src/` with `if __name__ == "__main__"`, CLI args,
  config read from `config/settings.yaml`. Log to `logs/`.
- Long jobs: checkpointed, pausable; report START_UTC / END_UTC in final log.
- Never modify or duplicate raw files (processed store is the derived copy).
