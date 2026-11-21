# Phase 2 — Features & Regimes

Data refreshed on user instruction: raw now has **1,184 symbols** (was 1,068), bars through
**2026-11-20**. Phase 0/1 regenerated first. Feature+label matrix: **4,196,877 rows**
(1,184 tickers × daily, 200-bar warmup, complete label windows), float32, strictly causal.
Files: `data/processed/features_labels.parquet`, `reports/phase2_feature_corr.csv`,
`reports/phase2_yearly_drift.csv`, viz `reports/viz/phase_2_features_regimes.html`.

## 1. Features (13, all look-back only)
ret_{1,5,10,21}, vol_21, atr_ratio (ATR14/close), rsi14, sma50_ratio, sma200_ratio,
pos_52w, dv_z63 (dollar-volume z-score 63d), gap, vol_ratio (5d/63d volume).

## 2. Labels (all three per Gate 1)
- **A** triple-barrier ±1.5 ATR, H=10, first-touch: base rates **+1: 45.0%, −1: 38.8%, 0: 16.2%**
  (long-tilted: universe drifts up; model must beat 45% base + transaction costs).
- **B** tail (MFE ≥ 3 ATR within 5 bars): base rate **7.0%** — rare-event classification.
- **C** velocity H10 (net ret / ATR / √10): mean 0.069, std 0.775 — continuous ranking target.

## 3. Edge-vs-middle separation (decile 1 → decile 10 of each feature, label mean)
- labelA (net P(+1)−P(−1), overall ≈ +0.062): **ret_5 0.084→0.030** and **rsi14 0.092→0.035**
  (short-term mean reversion: hot names worse over next 10 bars); **sma50_ratio 0.029→0.090**
  (longer-term trend continuation). These oppose each other — classic reversal/tension, good
  feature mix for a model.
- labelB (P(tail), overall 7.0%): dv_z63 5.9%→8.7%, ret_21 5.6%→8.5% — tail events follow
  volume expansion + momentum, i.e. breakouts, not reversals.

## 4. Regime drift (yearly)
- labelA +1 rate: 0.35 (2008) → 0.46–0.48 (2009–13, 2019, 2024–25). Wide but bounded;
  purged/embargoed year-by-year OOS (Phase 3) is mandatory.
- labelB rate 4.5–8.3%; spikes 2020/2024/2026.
- labelC mean tracks regimes cleanly: −0.12 (2008), −0.03/−0.02 (2018/2022), +0.13..0.16 in
  bull years — a usable continuous regime barometer.
- Universe grows 38K → 284K rows/year (list additions); survivorship note for Phase 3.

## 5. Caveats
- No liquidity filter applied (Gate 1 decision: defer to Phase 3) — illiquid CAD names still in.
- labelA "both barriers touched same bar" resolved by nearer-barrier rule; sub-bar path ambiguity.
- Labels end at 2026-11-06 for H=10 (last complete window); features run to 2026-11-20.

**Gate 2 question:** review `phase_2_features_regimes.html` — confirm feature set / label
parameterization, then Phase 3 trains the model families (Linear/GBM/CNN-TCN/baselines)
with purged year-by-year OOS and precision@K comparison.
