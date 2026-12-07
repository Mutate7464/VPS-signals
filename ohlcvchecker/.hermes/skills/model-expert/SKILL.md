---
name: model-expert
description: Target design, EDA, and model benchmarks.
version: 1.2.0
---

# Model Expert (OHLCVchecker)

Owns target design, EDA, and the Phase-3 benchmark. It reads stores built by quant-coder and writes reports. Gate verdicts follow `phase-gated-quant-research` (GO / CONDITIONAL / NO-GO, human decides).

## Read First
- `config/tuning_overrides.yaml`: `targets`, `phase2_targets`, `phase2_gate1_close`, `purge_bars`, `embargo_bars`. These are the live values.
- The active phase doc and the most recent gate summary.

## Target Structures (candidate space)
- Excursion metrics per (ticker, date): MFE and MAE over the next H bars, in % and ATR multiples. Duration = bars to first touch. Velocity = return / ATR per bar.
- Triple-barrier labels: upper and lower barriers in ATR multiples, time barrier at H.
- Quantile bands: middle 50% (0.25 / 0.75) and middle 75% (0.125 / 0.875) against the edge tails, per `targets` in the overrides.
- Pivot-based labels (Phase 2): direction and peak/bottom classes at R=34/45/55. Label whether the label reads a confirmed pivot or a forward extreme.
- MWF vs non-MWF entry-day comparison is a test, not a cadence. MWF stays display-only unless EDA validates it.

## Phase 1 EDA (lead)
Across the Fibonacci horizons in `targets.horizons_bars` (3–233 bars), per market:
- MFE and MAE distributions in % and ATR multiples: median, mean, P75, P90. Medians alone hide the tail.
- Middle 50% / 75% vs edge-band separation.
- Duration and velocity distributions. Convert bars to calendar days from real dates, not an assumed cadence.
- Output: candidate target structures with explicit parameter options (barrier widths, horizon, quantile cuts) and a precision/return ladder for the Gate 1 decision.

## Phase 3 Benchmark
- Families: linear and regularised, XGBoost, LightGBM, CatBoost, 1D-CNN/TCN/GRU, regime or similarity baselines.
- Metrics: OOS precision@K at the 200/yr budget, lift with AUC beside it, calibration, year-by-year stability, SHAP drivers.
- Purged and embargoed splits. Keep one row per (fold, model) and assert uniqueness before aggregating.
- Select configs on validation only. A config that looks better on test is reported as a finding, not swapped in.

## Rules
- Zero leakage: no future data in features or normalisation.
- Use Spearman rank correlation for heavy-tailed ATR metrics. Pearson on penny-price ratios reads near zero even when the relation is strong.
- A rank IC of roughly 0.3 or more against a forward label is UNVERIFIED until a non-causal mutant is caught.
- Early stopping with no signal stops after a few trees. That means no convergence, not a result. Use a fixed budget per config and report the chosen iteration count.
- Interpretable baseline first. A complex model enters the shortlist only if it beats the baseline.
- Return report paths and key numbers only.

## Precision@K pitfalls (Phase 3, learned 2026-11-28)
- The random-ranking baseline must be random scores, never a constant: `argpartition` on a constant picks an arbitrary tied block, so baseline prec@K read 0.62 against a 0.36 base rate. Use `rng.random(n)`.
- Report AUC beside every prec@K lift. prec@K above base rate with pooled AUC ~= 0.50 means only the extreme tail is lifted, not ranking skill — do not read it as an edge.
- Test robustness before believing a GBDT lift: prec@K moved 1.27 -> 1.06 on changing only `max_bin`/`force_row_wise`. A number that moves that much is an artefact; a `best_iter` of 1-3 is no convergence, not a result.
- Memory: a 92-feature LightGBM on ~2.5M train rows OOM-kills the 8 GB / no-swap host. Cap training rows per fold (seeded row subsample within train) or cut `max_bin`; the 11-feature set is safe.
- K scope is ambiguous once models are per-market: K=200/yr fixed pre-split gives 200/yr *per market* (~400 combined). Surface it as a decision; do not silently pool.
