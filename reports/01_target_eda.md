# Phase 1 — Target EDA (extended run, Fibonacci horizons)

Data: 1,060 usable tickers (674 USD, 394 CAD), 43,608,192 (ticker, date, horizon) excursion rows,
horizons **3/5/8/13/21/34/55/89/144/250** daily bars, ATR(14) causal (Wilder), entry at close t,
forward window t+1..t+H. Source: `data/processed/excursions_ext.parquet` (2.1 GB, zstd).
Compute: 130 s single-pass sequential per symbol, float32.
Full tables: `reports/phase1_horizon_summary_ext.csv`, `reports/phase1_regime_summary_ext.csv`,
`reports/phase1_pivot_summary_ext.csv`. Visuals (spec-compliant rebuild, pre-aggregated
prep layer in `data/processed/viz_prep/`, 0.93 MB; builders
`src/phase1_viz_prep_ext.py` + `src/phase1_viz_build_ext.py`):
`reports/viz/phase_1_target_eda.html` (1.6 MB) — 2×2 grid, dropdowns for
H ∈ 3..250 × unit (%/ATR) × regime (all/vol/trend/MWF) × market (USD/CAD/Both);
`reports/viz/phase_1_candles_extrema.html` (0.4 MB) — 12 curated episodes
(AAPL/SMCI/RY/HUT × median-move/tail-breakout/MAE-spike), candlestick+volume
2-row synced viewer, horizon overlay 5/13/34/89/250, as-of-t confirmed pivots
(R=3, zero look-ahead) with layer toggles.
(The original Gate-1 run with horizons 3/5/10/15/20 is preserved at git `7492c9e`;
its `excursions.parquet` and CSVs are untouched.)

## 1. Upside / downside scale with horizon (USD market, ATR units)

| H | MFE med | MFE P25–P75 | MFE P5–P95 | MAE med | MAE P5–P95 | %Ret med | P(MFE≥1.5 ATR) |
|---|---|---|---|---|---|---|---|
| 3 | 0.76 | 0.34–1.33 | −0.12–2.52 | −0.68 | −2.53–−0.28 | +0.20% | 0.20 |
| 5 | 1.01 | 0.46–1.76 | −0.05–3.31 | −0.89 | −3.29–−0.38 | +0.34% | 0.32 |
| 8 | 1.32 | 0.62–2.28 | 0.01–4.26 | −1.14 | −4.18–−0.49 | +0.54% | 0.44 |
| 13 | 1.75 | 0.83–2.99 | 0.08–5.57 | −1.45 | −5.34–−0.64 | +0.84% | 0.56 |
| 21 | 2.31 | 1.11–3.93 | 0.16–7.24 | −1.84 | −6.75–−0.81 | +1.22% | 0.67 |
| 34 | 3.07 | 1.49–5.20 | 0.26–9.51 | −2.33 | −8.48–−1.03 | +1.86% | 0.75 |
| 55 | 4.11 | 2.01–6.91 | 0.39–12.58 | −2.91 | −10.68–−1.29 | +2.93% | 0.81 |
| 89 | 5.50 | 2.71–9.24 | 0.55–17.26 | −3.60 | −13.52–−1.59 | +4.45% | 0.86 |
| 144 | 7.40 | 3.66–12.60 | 0.76–24.30 | −4.44 | −16.78–−1.95 | +6.97% | 0.90 |
| 250 | 10.62 | 5.19–18.58 | 1.09–37.19 | −5.59 | −21.29–−2.42 | +12.3% | 0.93 |

CAD mirrors USD with ~5–8% lower medians. Median MFE grows ≈ linearly in H (consistent with
diffusive scaling under roughly constant ATR-relative vol).

## 2. "Happens frequently" thresholds (largest barrier reached by ≥50% of events)

| H | 3 | 5 | 8 | 13 | 21 | 34 | 55 | 89 | 144 | 250 |
|---|---|---|---|---|---|---|---|---|---|---|
| upside (ATR) | 0.75 | 1.00 | 1.25 | 1.50 | 2.25 | 3.00 | 4.00 | 5.00 | 5.00* | 5.00* |
| downside (ATR) | 0.50 | 0.75 | 1.00 | 1.25 | 1.75 | 2.25 | 2.75 | 3.50 | 4.25* | 5.00* |

*grid capped at 5 ATR — at H≥144 the ≥50% point sits at/above the cap.
Frequent-upside ≈ 1.3× frequent-downside at every horizon.

## 3. Middle bands vs tails (USD)

- Middle 50% [P25,P75] at H=21: MFE [1.11, 3.93] ATR; MAE [−3.38, −0.81].
- Middle 75% [P12.5,P87.5] at H=21: MFE [0.54, 5.37]; MAE [−4.81, −0.37].
- Edge/tail P5/P95: MFE [0.16, 7.24]; MAE [−6.75, −0.81].
- Tail dominance grows with H: absolute band width grows ~5× from H3 to H21 while the
  median grows 3×. Long horizons are tail-variance dominated; the middle band is where a
  swing target lives.

## 4. Duration, velocity, path quality (USD medians)

| H | bars→peak | bars→bottom | vel (ATR/bar) | path eff (Kaufman ER) | DD-before-peak med / P75 (ATR) |
|---|---|---|---|---|---|
| 3 | 2 | 2 | 0.028 | 0.014 | 1.03 / 1.33 |
| 5 | 3 | 3 | 0.027 | 0.011 | 1.16 / 1.50 |
| 8 | 5 | 4 | 0.027 | 0.008 | 1.31 / 1.74 |
| 13 | 8 | 6 | 0.026 | 0.006 | 1.54 / 2.10 |
| 21 | 13 | 9 | 0.023 | 0.005 | 1.87 / 2.62 |
| 34 | 21 | 14 | 0.021 | 0.004 | 2.33 / 3.30 |
| 55 | 34 | 21 | 0.021 | 0.003 | 2.99 / 4.24 |
| 89 | 57 | 32 | 0.020 | 0.003 | 3.87 / 5.55 |
| 144 | 96 | 49 | 0.019 | 0.002 | 5.11 / 7.40 |
| 250 | 178 | 78 | 0.019 | 0.002 | 7.16 / 10.36 |

1. **Bars-to-peak ≈ H/2 at short horizons**, drifting to ~0.6–0.7×H beyond H≈55 — peaks are
   back-loaded at long horizons; time-barrier exits should sit well inside H.
2. **Velocity is flat in H** (0.019–0.028 ATR/bar): per-bar edge does not compound with
   horizon; ATR/bar, not %/bar, is the stable parameterization.
3. **Path efficiency collapses with H** (0.014 → 0.002): longer windows are mostly noise
   around the drift; realized path is ~500× the net move at H=250.
4. **Drawdown before peak scales ~linearly** (1.0 → 7.2 ATR median). Even the typical H=21
   winner endures ~1.9 ATR adverse excursion first — stops tighter than ~2 ATR amputate the
   median winning path.

## 5. Confirmed L/R pivots (R=3, confirmation at index+3 — causal)

Per forward window (USD): mean confirmed pivot-highs 0.29 (H3) → 2.0 (H21) → 23.9 (H250);
P(≥1 confirmed pivot either side) = 0.53 (H3), 0.91 (H8), 0.999 (H21). Confirmation-count ≈
occurrence-count (the R=3 lag only matters at the window's last bars). Pivots are
near-saturated beyond H≈21 — useful as *event features* (Phase 2), not as targets.

## 6. Causal regime conditioning (H=21, USD, medians in ATR)

| Regime | MFE med | MAE med | MFE P75 | MAE P25 |
|---|---|---|---|---|
| vol: low / mid / high | 2.47 / 2.29 / 2.18 | −2.09 / −1.89 / −1.62 | 4.29 / 3.88 / 3.65 | −3.89 / −3.43 / −2.93 |
| trend: down / flat / up | 2.28 / 2.29 / 2.33 | −1.72 / −1.84 / −1.98 | 3.82 / 3.93 / 4.04 | −3.18 / −3.39 / −3.58 |

- **Volatility regime moves ATR-unit excursions inversely** (low-vol entries reach *more*
  ATR both ways — denominator effect; in % terms high-vol names move more). ATR-unit
  barrier labels are self-normalizing; % labels would need vol as a feature.
- **Trend regime barely moves unconditional excursion size** (≤3% spread) — regime value
  must come from conditional modeling (Phase 3), not the marginal target.

## 7. Carry-over from the original Gate-1 run (horizons 3/5/10/15/20)

- **MWF cadence shows no edge**: median MFE/MAE differ <1% between MWF and Tue/Thu entries
  at every horizon — scheduling convention only, not a predictive signal.
- Asymmetry grows with horizon (downside tail grows faster than upside tail) — confirmed
  again in this extended run (MAE P05 reaches −21.3 ATR at H250 vs MFE P95 +37.2).
- Unconditional P(net_fwd_ret>0) ≈ 0.52–0.54: selectivity is the model's job, not the target's.

## 8. Candidate target structures (Gate 1 input, updated)

- **A (recommended): triple-barrier ±1.5 ATR, H=8–13.** Median MFE at H13 = 1.75 ATR;
  P(upper barrier) ≈ 0.44–0.56; median duration-to-peak 8 bars ≪ H; the "frequent" threshold
  (1.5 ATR) sits right at the barrier → balanced classes with meaningful positive rate.
- **B: tail "home-run" label, H=21, MFE ≥ P95 (≈7.2 ATR)** — rare (5%), cleaner extreme.
- **C: velocity regression, H=8–13** — flat ATR/bar scaling makes it horizon-robust.
- New: **pivot-confirmation events** as Phase-2 features (counts in trailing k bars), not targets.

## 9. Caveats

- Quantiles for mfe_atr/mae_atr are exact (full arrays); other metrics from 200k-per-group
  samples (`n_samp` column in CSVs). Regime tables from 200k samples per cell.
- Zero/neg-ATR rows dropped at summary stage (~0.1%); Phase-0 `ok=False` rows excluded.
- Overlapping windows inflate dependence; fine for EDA, handled by purged splits in Phase 2+.
- Processed store ends 2026-11-06; raw now thru 2026-11-20 — refresh before Phase 3.
