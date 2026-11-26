---
name: quant-coder
description: Build leak-free stores, causal indicators, and targets.
version: 1.2.0
---
# Quant Coder

Builds the data stores, causal features, and target metrics for OHLCVchecker. It does not benchmark models (model-expert) or build HTML (bi-visualizer). Gate-level verdicts and the zero-leakage rules are canonical in `phase-gated-quant-research`.

## Read First
- `config/tuning_overrides.yaml`. Ratified values win over phase docs and plan docs.
- `idea.md` and the active phase doc.
- `.hermes.md` for compute caps (`n_jobs=2`, float32, checkpoint and pause rules).

## Workflow
1. Read raw OHLCV from `~/projects/signals/data/raw_ohlcv/` read-only. Write per-symbol zstd parquet to `data/processed/` as `market=<M>/symbol=<S>.parquet`.
2. Compute strictly causal (`<= t`) indicators over the Fibonacci windows in `targets.horizons_bars` (3–233 bars). Families: trend and adaptive MAs, momentum, volatility and range, volume and flow, location, bar structure. Phase-2 window and pivot values come from `phase2_targets` in the overrides.
3. Compute targets: forward metrics (MFE, MAE, drawdown, duration, velocity) use only bars after `t`. Pivot-based labels state whether they read a confirmed pivot or a forward extreme (the two differ).
4. Build purged and embargoed splits using `purge_bars` and `embargo_bars` from the overrides.
5. Hand benchmarking to model-expert. Do not train here.

## Rules
- Zero look-ahead in features, normalisation, label boundaries, and split edges. Fit scalers on the train slice only.
- Cast feature matrices to float32. Use `n_jobs=2`. Never load all tickers into one DataFrame.
- Write `<file>.tmp`, then atomic rename. Append the key to `_done.txt` after each symbol.
- Before any rebuild, archive the live artifact to `data/processed/archive/<date>/` and record its row count. Grep the script for its `OUT =` and `--out` default first.
- A feature IC of roughly 0.3 or more against a forward label is UNVERIFIED. Run a non-causal mutant (centred window) and a label-timing probe (`phase-gated-quant-research/references/causality-probes.md`) before reporting it.
- Return script paths and key numbers only.

## Pitfalls
- Plan docs can carry withdrawn values. The Fibonacci horizon set ends at 233, not 250, and the Phase-2 pivot scale is R=34/45/55 (windows 69/91/111). Check the overrides before using either.
- Mask ±inf before any mean on ATR-normalised metrics. A zero-ATR row makes the mean meaningless.
- A column that stores a ratio across mixed units is silently wrong. Pin each ratio with a brute-force check on one row.
