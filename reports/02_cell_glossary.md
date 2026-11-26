# Phase 2 cell glossary (SCQA per cell), 2026-11-25

Status: descriptive. Base rates from `data/processed/features.parquet` (4,443,416 rows), computed by hand in this session; script output in `data/processed/viz_prep/cell_base_rates.json`.

## What one cell means (applies to all 12)
- **Entry:** open of bar t+1 (tradable). Signal information is up to close of t.
- **Upper barrier:** open(t+1) + U × ATR14(t−1). **Floor:** open(t+1) − F × ATR14(t−1), with the ladder (U, F) = (3, 1.0), (5, 1.5), (8, 2.0), (12, 3.0).
- **Window:** bars t+1 … t+H, daily high/low.
- **Outcomes per cell:** HIT = upper touched strictly before the floor (the positive class). FLOOR-FIRST = floor touched first, or both on the same bar (conservative tie). NEITHER = window ends with neither barrier touched.
- **Positive class for the screen:** HIT = 1.

## SCQA per cell

| Cell | Question it answers | Base-rate HIT (all rows) | FLOOR-FIRST | NEITHER | Yearly HIT range | Pass gate (all, of 93) | Material (\|IC\|≥0.01) | Read as |
|---|---|---|---|---|---|---|---|---|
| H70 U3 | Does the stock move +3 ATR before −1 ATR within 70 bars? | 0.289 | 0.707 | 0.004 | 0.19–0.34 | 67 | 18 | short-horizon, low-bar; common event |
| H70 U5 | +5 ATR before −1.5 ATR within 70 bars? | 0.267 | 0.692 | 0.041 | 0.12–0.34 | 26 | 10 | shortest meaningful "big winner" test |
| H70 U8 | +8 ATR before −2 ATR within 70 bars? | 0.178 | 0.650 | 0.172 | 0.06–0.24 | 70 | 54 | rare event; magnitude-driven |
| H70 U12 | +12 ATR before −3 ATR within 70 bars? | 0.085 | 0.522 | 0.393 | 0.02–0.14 | 82 | 64 | very rare; NEITHER is large |
| H90 U3 | +3 ATR before −1 ATR within 90 bars? | 0.290 | 0.708 | 0.002 | 0.19–0.34 | 69 | 20 | as H70 U3 with longer window |
| **H90 U5** | +5 ATR before −1.5 ATR within 90 bars? | 0.278 | 0.699 | 0.023 | 0.13–0.36 | **38** | **11** | **proposed priority cell (Phase-2 probe cell)** |
| H90 U8 | +8 ATR before −2 ATR within 90 bars? | 0.210 | 0.673 | 0.117 | 0.06–0.29 | 56 | 32 | mid-rare |
| H90 U12 | +12 ATR before −3 ATR within 90 bars? | 0.123 | 0.559 | 0.318 | 0.03–0.20 | 82 | 66 | rare; mostly restates volatility |
| H120 U3 | +3 ATR before −1 ATR within 120 bars? | 0.290 | 0.708 | 0.002 | 0.19–0.34 | 67 | 21 | as H70 U3 |
| H120 U5 | +5 ATR before −1.5 ATR within 120 bars? | 0.285 | 0.704 | 0.011 | 0.14–0.38 | 43 | 14 | longest window at U5 |
| H120 U8 | +8 ATR before −2 ATR within 120 bars? | 0.239 | 0.692 | 0.069 | 0.07–0.33 | 17 | 13 | few survivors; mostly real effects |
| H120 U12 | +12 ATR before −3 ATR within 120 bars? | 0.169 | 0.597 | 0.234 | 0.03–0.26 | 83 | 68 | wide barriers; magnitude-driven |

## How to read this
- **Pass gate** counts features passing the gate (≥7 of 10 folds) in that cell, on primary (all-row) data. Passing is not selection; see the effect tier.
- **Material** counts those that also clear |mean IC| ≥ 0.01. This is the decision column (see `reports/02_threshold_options.md`).
- **Why the base rates are high:** most windows end in a touch of the floor or the upper barrier. The floor (−F ATR) is close, so FLOOR-FIRST dominates everywhere. A high FLOOR-FIRST rate means a long signal needs the upper barrier to be reached before the floor, which is harder than the base rate alone suggests.
- **Regime dependence:** the yearly HIT range is wide (e.g. 0.13–0.36 for H90 U5). Any single-cell result is regime-dependent. The fold-level gate exists for this reason.
- **Assumptions:** NEITHER = 1 − HIT − FLOOR-FIRST − same-bar (same-bar is ≤0.001 everywhere, so NEITHER is approximately 1 − HIT − FLOOR-FIRST). The same-bar tie is counted as FLOOR-FIRST, per the plan default.

Basis: `src/phase2_labels_c.py` (ladder, ATR convention, tie rule), `data/processed/viz_prep/cell_base_rates.json`, `reports/phase2_screen_summary_v2.csv`.
