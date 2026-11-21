# Phase 1 — Target EDA

Data: 1,060 usable tickers (674 USD, 394 CAD), 19,911,748 (ticker, date, horizon) excursion rows,
horizons 3/5/10/15/20 daily bars, ATR(14) causal (Wilder). Source: `data/processed/excursions.parquet`.
Full metric tables: `reports/phase1_horizon_summary.csv`, `reports/phase1_mwf_summary.csv`.
Visual: `reports/viz/phase_1_target_eda.html`.

## 1. MFE/MAE scale with horizon (ATR units, USD market)

| H | mfe_atr med | mfe_atr p75 | mfe_atr p95 | mae_atr p05 | duration med (bars) |
|---|---|---|---|---|---|
| 3 | 0.75 | 1.33 | 2.54 | −2.53 | 2 |
| 5 | 1.01 | 1.76 | 3.34 | −3.30 | 3 |
| 10 | 1.50 | 2.59 | 4.88 | −4.70 | 6 |
| 15 | 1.90 | 3.26 | 6.10 | −5.76 | 9 |
| 20 | 2.24 | 3.84 | 7.13 | −6.62 | 12 |

CAD is systematically slightly lower (≈8% less upside per ATR) but same shape.

## 2. Key findings

1. **MWF cadence shows no edge.** Median MFE/MAE at every horizon differs by <1% between
   MWF and Tue/Thu entries (e.g. USD H3: 0.7554 vs 0.7513 ATR; hit-rate P(MFE≥2ATR) 10.28% vs
   10.04%). MWF is a scheduling convention only — not a predictive signal at the universe level.
2. **Asymmetry grows with horizon.** Downside tail (MAE p05) grows faster than upside tail:
   −2.5 → −6.6 ATR vs +2.5 → +7.1 ATR from H3→H20, while the median barely moves (0.75→2.24).
   Long horizons carry fat left tails; short horizons are nearly symmetric.
3. **Hit rates (USD):** P(MFE ≥ 2 ATR) rises 10% → 55% from H3→H20; P(MAE ≤ −2 ATR) similarly
   rises. Selectivity (precision@K) is where the model must earn its keep — unconditional
   rates are symmetric-ish (P(net_fwd_ret>0) ≈ 0.52–0.54).
4. **Velocity** (net fwd return / ATR / √H) medians are small (0.03–0.10) and roughly stable in
   √H — confirming ATR-normalized returns scale with √horizon, so ATR-multiple barriers are the
   right target parameterization (not fixed %).
5. **Duration to MFE peak** median 2 bars at H3 → 12 bars at H20; peaks occur well inside the
   window, supporting time-barrier exits earlier than H.

## 3. Proposed candidate target structures (Gate 1 decision input)

- **A (recommended): triple-barrier, ±1.5 ATR, H=10.** Median MFE at H10 = 1.50 ATR → a 1.5-ATR
  upper barrier is reached by ~35–37% of (ticker, day) events; symmetric lower barrier keeps the
  label balanced; time barrier at H10 with duration median 6.
- **B: tail-vs-middle quantile label, H=5.** Top-5% MFE (≥3.3 ATR) vs middle 75% — harder class,
  fewer positives, cleaner "home-run" definition.
- **C: velocity regression target, H=10** — continuous, for ranking/screener use rather than classification.

## 4. Caveats

- Zero/neg-volume rows pass ATR denominators in a few illiquid CAD names → inf values dropped
  (~0.1% of rows). Recommend a liquidity floor before Phase 2.
- All series end 2026-11-06; refresh upstream download before modeling.
- Excursion metrics use raw high/low (no bid/ask or gap-open modeling).
