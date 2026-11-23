# Phase 1 — Target EDA (rev-c, 2026-11-23)

Status: **Gate 1 reopened — pending human re-approval.** Phase 2 waits for it.

## rev-b changes (vs previous report)

1. **Horizon 250 → 233.** Every horizon table below ends at H=233 (config `targets.horizons_bars` in `config/tuning_overrides.yaml`). The old H=250 rows are retired.
2. **New artifacts folded in:** `data/processed/swing_legs.parquet` (1,139,879 confirmed legs) and the `excursions_ext` store columns `zone`, `zone_prox_pct`, `gap_day`, `atr_gap`, `rvol_hi` (Tasks 3–4 below).
3. **Swing-leg `path_eff` fix:** now a bounded Kaufman-ER ratio in [0,1] (`abs(net move)/sum(|step moves|)`, price units both sides). Verified in the parquet: 0 out-of-range rows, median 0.74, P95 = 1.00 (max 1.00).
4. No other headline-table changes: same MFE/MAE %, ATR multiples, duration, velocity, path_eff, boundary-rate, giveback, gap-share, regime, MWF and pivot tables, recomputed on the rev-b store.

## Scope and data

- Source: `data/processed/excursions_ext.parquet` — **43,627,630 rows**, 55 columns, modified-Fibonacci horizons 3, 5, 8, 13, 21, 34, 55, 89, 144, 233 bars (verified via parquet metadata). Entry at close *t*, forward window *t+1..t+H*, ATR(14) Wilder, causal.
- Universe (from previous rebuild, not recomputed): 1,184 raw symbols, raw bars through 2026-11-20. Rows at H=233: USD 2,800,795; CAD 1,364,578 (`reports/phase1_horizon_summary_ext.csv`, column `n`).
- Swing legs: `data/processed/swing_legs.parquet` — 1,139,879 rows (USD 772,891; CAD 366,988), leg endpoints 2006-11-02 → 2026-11-17 (columns `date_start`/`date_end`).
- Metric definitions: `phases/phase_1.md` data contract. Summary tables: `reports/phase1_horizon_summary_ext.csv`, `reports/phase1_regime_summary_ext.csv`, `reports/phase1_pivot_summary_ext.csv`, `reports/phase1_metrics_summary.csv`.
- Conventions from the previous report still apply: `vel_atr = MFE_ATR / max(Bars_to_Peak, 1)` is primary (`vel_atr_net` kept as the net-move variant); MAE sign kept negative (MAE ≤ 0); dashboard Yang-Zhang scale is `mfe_pct / yz20` (1-bar YZ, no sqrt(H) scaling).
- **Penny-price caveat for legs:** 3,026 legs (0.27%) have |`pct_chg`| > 100% (58 above 100,000%), with sane `atr_chg` (≈14 ATR) — near-zero base prices from raw data flagged in Phase 0. All leg statistics below are **medians**, which are essentially unaffected (median |pct| 8.82% excluding those rows vs 8.85% including them); means are not reported.

## Task 1 — Fibonacci horizons & MWF context

Upside/downside by horizon (USD; MAE negative as stored). Source: `reports/phase1_horizon_summary_ext.csv`.

| H | MFE med (ATR) | MFE P25–P75 | MFE P5–P95 | MAE med (ATR) | MAE P5–P95 | MFE med % | MAE med % | Net ret med % | P(MFE ≥ 1.5 ATR) |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 0.76 | 0.34–1.33 | −0.12–2.52 | −0.68 | −2.53–0.16 | +1.97% | −1.80% | +0.20% | 0.20 |
| 5 | 1.01 | 0.46–1.76 | −0.05–3.31 | −0.89 | −3.29–0.11 | +2.64% | −2.38% | +0.34% | 0.32 |
| 8 | 1.32 | 0.62–2.28 | 0.01–4.26 | −1.14 | −4.18–0.06 | +3.46% | −3.05% | +0.54% | 0.44 |
| 13 | 1.75 | 0.83–2.99 | 0.08–5.57 | −1.45 | −5.34–0.00 | +4.59% | −3.93% | +0.82% | 0.56 |
| 21 | 2.31 | 1.11–3.93 | 0.16–7.24 | −1.84 | −6.75–−0.05 | +6.09% | −5.02% | +1.21% | 0.67 |
| 34 | 3.07 | 1.49–5.20 | 0.26–9.51 | −2.33 | −8.48–−0.11 | +8.07% | −6.38% | +1.85% | 0.75 |
| 55 | 4.11 | 2.01–6.91 | 0.39–12.58 | −2.91 | −10.68–−0.18 | +10.74% | −8.08% | +2.90% | 0.81 |
| 89 | 5.50 | 2.71–9.24 | 0.55–17.26 | −3.60 | −13.52–−0.25 | +14.35% | −9.93% | +4.47% | 0.86 |
| 144 | 7.40 | 3.66–12.60 | 0.76–24.30 | −4.44 | −16.78–−0.32 | +19.21% | −12.38% | +6.97% | 0.90 |
| 233 | 10.13 | 4.96–17.67 | 1.04–35.15 | −5.43 | −20.63–−0.40 | +26.15% | −15.41% | +11.57% | 0.93 |

CAD runs ≈2–4% lower on medians (e.g. H=21 MFE 2.20 vs 2.31 USD; H=233 9.93 vs 10.13).

**MWF vs Tue/Thu** (source: `reports/phase1_metrics_summary.csv`, regimes `mwf`/`tue_thu`): USD MFE_ATR median at H=21 is 2.32 (MWF) vs 2.30 (Tue/Thu), +0.8%; boundary rate 0.145 both. At H=233: 9.93 vs 9.95 (−0.3%), boundary 0.0595 both. Conclusion unchanged: scheduling convention only, no measurable excursion or duration edge.

**Confirmed pivots** (source: `reports/phase1_pivot_summary_ext.csv`): USD mean confirmed pivots per window — H=13: 1.24, H=21: 2.00, H=233: 22.24. P(≥1 confirmed pivot, R=3) is saturated beyond H≈21 (0.999 at H=21, 1.00 at H=233); P(≥2) reaches 1.00 at H≥55. Pivots remain Phase-2 event features, not targets.

## Task 2 — Causal MFE/MAE, drawdown bounds, duration / velocity / path quality

Middle bands (USD, ATR units; source `reports/phase1_horizon_summary_ext.csv`):

| H | Middle 50% MFE [P25,P75] | Middle 75% MFE [P12.5,P87.5] | Middle 50% MAE | Middle 75% MAE |
|---|---|---|---|---|
| 21 | [1.11, 3.93] | [0.54, 5.37] | [−3.38, −0.81] | [−4.81, −0.37] |
| 233 | [4.96, 17.67] | [2.54, 24.76] | [−10.35, −2.35] | [−14.90, −1.10] |

Duration, velocity and path quality (USD, all regimes; boundary rate exact, medians from ≤200k samples per cell). Source: `reports/phase1_metrics_summary.csv`; `dur_peak`/`dur_bottom` from `phase1_horizon_summary_ext.csv`.

| H | Boundary rate | Med bars-to-peak | Med bars-to-bottom | Vel_ATR med | Vel_% med | Path eff med | MAE_before_Peak med (ATR) | Payoff med | Close_Giveback med | Gap_Share med |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 0.389 | 2 | 2 | 0.396 | 1.02% | 0.600 | −0.43 | 1.83 | 0.70 | 0.246 |
| 13 | 0.181 | 8 | 6 | 0.275 | 0.73% | 0.255 | −0.66 | 2.59 | 0.72 | 0.262 |
| 21 | 0.145 | 13 | 9 | 0.232 | 0.62% | 0.200 | −0.79 | 2.79 | 0.71 | 0.266 |
| 34 | 0.117 | 21 | 14 | 0.194 | 0.51% | 0.157 | −0.96 | 3.00 | 0.70 | 0.269 |
| 89 | 0.080 | 57 | 32 | 0.131 | 0.34% | 0.097 | −1.53 | 3.32 | 0.64 | 0.272 |
| 144 | 0.068 | 96 | 49 | 0.107 | 0.28% | 0.077 | −1.96 | 3.53 | 0.60 | 0.272 |
| 233 | 0.060 | 165 | 74 | 0.088 | 0.23% | 0.064 | −2.50 | 3.79 | 0.54 | 0.272 |

Reading: peaks sit early relative to the window; the boundary rate falls from 0.39 (H=3) to 0.06 (H=233), so time-barrier exits should sit well inside H. Vel_ATR declines with H (0.40 → 0.09). Path efficiency collapses with H (0.60 → 0.06). Adverse excursion before the peak grows with H (−0.79 ATR at H=21, −2.50 at H=233). Gap share is stable (0.25–0.27). Up/down bar-ratio medians sit near 1.0 at long horizons (≈1.04 at H=233) and 2.0 at H=3 (`reports/phase1_metrics_summary.csv`).

**Regime conditioning** (source: `reports/phase1_regime_summary_ext.csv`; H=21, USD, median ATR): vol tercile 0 (low) MFE 2.47 / MAE −2.10; tercile 2 (high) 2.18 / −1.62 — in ATR terms low-vol reaches more upside (denominator effect; in % terms high-vol names move more). Trend state barely changes the marginal excursion (down 2.28, flat 2.29, up 2.33) — any regime value must come from conditional modelling. At H=233 the same ordering holds with larger spread (vol-low MFE 11.93 vs vol-high 8.66; source `reports/phase1_metrics_summary.csv`).

## Task 3 — Swing legs, path shape & duration/velocity

Confirmed bottom→top (up, `dir=+1`) and top→bottom (down, `dir=-1`) legs. Source: `data/processed/swing_legs.parquet`, 1,139,879 rows (up 571,965; down 567,914). Medians; signed columns are signed, magnitudes noted in reading.

| Group | n | Duration med (P25–P75) | \|% chg\| med | \|ATR chg\| med | \|Vel_%\| med /bar | \|Vel_ATR\| med /bar | path_eff med |
|---|---|---|---|---|---|---|---|
| Up (all R) | 571,965 | 6 (4–11) | +9.66% | 3.20 | 1.50%/bar | 0.50 | 0.74 |
| Down (all R) | 567,914 | 6 (3–9) | −8.12% | −2.96 | 1.44%/bar | 0.52 | 0.75 |
| Up, R=3 | 350,743 | 5 (3–9) | +8.71% | 2.90 | — | 0.54 | 0.77 |
| Down, R=3 | 347,572 | 5 (3–8) | −7.41% | −2.69 | — | 0.56 | 0.79 |
| Up, R=5 | 221,222 | 8 (5–14) | +11.35% | 3.70 | — | 0.43 | 0.68 |
| Down, R=5 | 220,342 | 7 (5–12) | −9.33% | −3.40 | — | 0.46 | 0.70 |

Signed medians: up `pct_chg` +9.66%, `atr_chg` +3.20, `vel_pct` +1.50%/bar, `vel_atr` +0.50; down −8.11%, −2.96, −1.44%/bar, −0.52 (same parquet, columns `pct_chg`, `atr_chg`, `vel_pct`, `vel_atr`). Down legs are shorter and slightly faster (P75 duration 9 vs 11; |vel_atr| 0.52 vs 0.50). Leg moves are much straighter than excursion paths: leg `path_eff` median 0.74 vs excursion `path_eff` medians 0.20 (H=21) and 0.06 (H=233).

**Bar-13 vs bar-21 timing shift.** Leg duration sits well below both Fibonacci marks: median 6 bars; 86.0% of legs ≤13 bars, 96.2% ≤21 bars, only 0.5% >34 bars (1,139,879 legs, `dur_bars`). The timing shift that *is* supported is the confirmation window: R=5 legs run **2–3 bars longer** than R=3 (up median 8 vs 5; down 7 vs 5) with larger moves (+11.35% vs +8.71% up) but lower velocity and lower `path_eff` (0.68 vs 0.77 up). Since `conf_bar = i_end + R`, an R=5 pivot needs 2 extra bars before the leg is label-tradable. Excursion peaks show the same lesson at H=13 vs H=21: median bars-to-peak 8 vs 13, boundary rate 0.181 vs 0.145, MAE_before_Peak −0.66 vs −0.79 ATR.

**Leg regime composition** (same parquet): up legs are almost twice as likely as down legs to sit in `trd_reg=+1` (61.5% vs 38.6%); `vol_reg` is roughly uniform across terciles 0–2 for both directions; no leg carries `vol_reg=-1` (the low-vol flag bucket).

## Task 4 — Data mix & regime splits

Zone is causal, from pivots confirmed at *t* (`excursions_ext.zone`: 2 = top turning zone, 1 = up middle leg, 0 = chop, −1 = down middle leg, −2 = bottom turning zone; `zone_prox_pct` = distance of Close[t] to nearest confirmed pivot as a fraction of trailing range). Bar shares below are from the H=21 slice (4,407,951 rows; zone repeats across H, so this is the bar sample). Source: `data/processed/excursions_ext.parquet` filtered `H=21`, columns `zone`, `zone_prox_pct`.

| Zone | Share | n | `zone_prox_pct` med | Forward MFE med (ATR) | MAE med (ATR) | Ret med |
|---|---|---|---|---|---|---|
| −2 bottom turning | 5.20% | 229,190 | 0.025 | 2.25 | −1.75 | +1.2% |
| −1 down middle | 46.01% | 2,028,263 | 0.236 | 2.27 | −1.83 | +1.0% |
| 0 chop | 0.37% | 16,526 | 0.500 | 2.21 | −1.23 | +2.2% |
| +1 up middle | 42.07% | 1,854,422 | 0.229 | 2.29 | −1.81 | +1.1% |
| +2 top turning | 6.34% | 279,550 | 0.025 | 2.26 | −1.85 | +0.9% |

Key structural facts: turning zones are exactly the `zone_prox_pct ≤ 0.05` bucket (max 0.0500, median 0.025; 100% of turning-zone bars, 11.54% of all bars). Middle legs live beyond 5% proximity (median ≈23%). The 5/10/20% proximity bands by share: ≤5%: 11.57%, 5–10%: 12.24%, 10–20%: 24.65%, >20%: 51.55% — but forward MFE/MAE medians are nearly identical across bands (2.25/2.26/2.28/2.28 and −1.81/−1.82/−1.81/−1.82). Chop is a **tiny residual bucket (0.37%)**: 61% of its bars carry `vol_reg=-1` (10,113 of 16,526) vs <0.03% elsewhere, and its MAE med (−1.23) is much shallower — consistent with a low-vol flag bucket, not a true market state. Shares are stable across markets (USD: top 6.43%, up-mid 41.88%, down-mid 46.32%, bottom 5.00%; CAD: 6.16% / 42.45% / 45.38% / 5.61%).

Regime splits of the mix (same H=21 slice): turning share is higher in-trend contexts (`trd_reg=+1`: bottom 3.1%, top 8.4%; `trd_reg=-1`: bottom 8.2%, top 3.6%) and flat across vol terciles (bottom 4.7–5.8%, top 6.3–6.4%). `rvol_hi` share is 10–13% in every zone (chop 0.8%); `gap_day` share is 12.4–15.0% in every zone.

Do these regimes pay? A small honest test on the same slice: conditioning on `rvol_hi` or `gap_day` barely moves forward medians (e.g. up-middle-leg MFE 2.29 without vs 2.28 with high RVOL; turning-zone MFE within ±0.04 ATR with/without a gap day), except the tiny chop bucket on gap days (MFE med 3.14, n≈2.5k). `gap_day` overall share is 13.15%; `atr_gap` median 0.18, P90 0.57, P95 0.78 ATR. Turning-vs-middle placement does **not** separate forward MFE/MAE at the median (all zones 2.21–2.29 MFE / −1.23…−1.85 MAE); it is not validated as a target gate in this EDA.

## Gate 1 status

- Reopened. Candidate target structures (triple-barrier, tail label, velocity regression) from the previous report are **not re-confirmed** here; they need re-evaluation on the corrected metrics before Gate 1 closes. ("P(net return > 0) ≈ 0.52–0.54" from the earlier report was not recomputed in rev-b — **not computed**.)
- What rev-b adds for the decision: a 233-bar horizon profile (median 10.13 ATR MFE / −5.43 MAE, peaks 165 bars in, `path_eff` 0.06), confirmed-leg expectations (median 6-bar legs, ≈3 ATR, `path_eff` 0.74), and a data-mix breakdown whose main finding is negative — zone/proximity/RVOL/gap splits do not separate forward excursion medians, so they should not gate targets without a Phase-2 conditional test.

## Caveats

- Quantiles for MFE_ATR/MAE_ATR in the horizon table are exact (full arrays). Other metrics and all regime cells use ≤200k samples per cell (`n_samp` in the CSVs).
- Overlapping forward windows inflate dependence. Fine for EDA; Phase 2 uses purged, embargoed splits.
- No split/dividend adjustment check and no survivorship check were run. Raw bars show 713 events with |return| > 50% (Phase-0 audit). Verify before locking any tail threshold.
- Entry at Close[t] is not tradable for a signal computed at that close. A next-open variant is not built.
- Leg `pct_chg` extremes (near-zero penny prices) are excluded from interpretation by using medians only; the Phase-0 audit-flagged raw bars are the cause (see penny caveat above).
- Liquidity tiers from the previous report were not recomputed — no liquidity column exists in the rev-b summaries (`reports/phase1_*`): **not computed**.

## rev-c dashboard (2026-11-23) — spec-aligned 2×2 + candles

Artifacts: `reports/viz/phase_1_target_eda.html` (5.7 MB, 2×2 linked dashboard) and `reports/viz/phase_1_candles_extrema.html` (0.56 MB, archetype candlestick page), both `include_plotlyjs='cdn'`; payloads in `data/processed/viz_prep/revC/`. Runner: `src/phase1_viz_revC.py` (+ `_html.py`). Filters: Horizon (3..233), Units (%/ATR), Regime (13), Heat/selectivity (All / Low-heat / High-precision), Market. Distribution panels use a 400k/H sample (seed 20261123); zone shares are exact full-slice counts; leg panels are exact full-data.

### Zone mix — turning vs middle (H=21, Both, exact)
| Band (prox to nearest confirmed pivot / trailing range) | share | n | events/yr |
|---|---|---|---|
| Turning ≤5% | 11.57% | 508,740 | 25,435 |
| Turning 5–10% | 12.24% | — | 26,930 |
| Turning 10–20% | 24.65% | — | 54,208 |
| Middle (>20%) | 51.55% | — | 113,398 |
Near-invariant across H (zone is a per-bar property of `t`): ≤5% = 11.57% (H=13) → 11.56% (H=233). Top-turning (zone=2) 279,550 vs bottom (−2) 229,190 bars. Middle 80% (prox>10%) = 23.80%; middle 60% (prox>20%) = 48.45%. Turning × RVOL-high 58,493; turning × gap 66,894 (of 508,740).

### Swing legs (exact, Both, R=3)
| dir | n | dur med | \|%\| med | \|vel_ATR\| med | path_eff med |
|---|---|---|---|---|---|
| up | 350,743 | 5 | 8.71% | 0.54 | 0.77 |
| down | 347,572 | 5 | 7.41% | 0.56 | 0.79 |
Legs are far straighter than excursion paths: leg `path_eff` median ≈0.74 (all R) vs excursion 0.20 (H=21) / 0.06 (H=233).

### Leg duration in bars and calendar days (rev-c, `reports/viz/phase_1_duration.html`)
Calendar span = actual `date_start→date_end` (market bars ≈1.33 cal-days/bar at 5 days/week); no MWF cadence assumed.

| group | n | P25 | P50 | P75 | P90 | P95 | P99 | mean |
|---|---|---|---|---|---|---|---|---|
| R=3 up — bars | 350,743 | 3 | 5 | 9 | 13 | 17 | 24 | 6.7 |
| R=3 down — bars | 347,572 | 3 | 5 | 8 | 12 | 14 | 21 | 5.9 |
| R=5 up — bars | 221,222 | 5 | 8 | 14 | 21 | 27 | 39 | 10.8 |
| R=5 down — bars | 220,342 | 5 | 7 | 12 | 18 | 22 | 32 | 9.2 |
| **All — calendar days** | 1,139,879 | 6 | **8** | 14 | 22 | 29 | 45 | 11.4 |

The median (6 bars / 8 days) understates the swing: the distribution is right-skewed — mean 7.8 bars / **11.4 days**, P75 14 d, P90 22 d, P99 45 d. 86.0% of legs finish within 13 bars / 96.2% within 21; 59.0% within 10 calendar days, 86.8% within 20, 95.8% within 30. Realization of forward extremes (H=21): bars-to-peak P50 12 / P90 21, bars-to-bottom P50 9 / P90 20 — peaks sit earlier than the time barrier. Velocity is **not** constant: amplitude grows sub-linearly with duration (Spearman +0.66) while velocity falls (Spearman(dur, |vel_ATR|) = −0.74; 0.94 → 0.30 ATR/bar from 1–3-bar to 22–55-bar legs).

### Horizon-scale pivot series (R = `horizon_bars`) + event supply
Pivot window `R` now runs on the **same series as the forward horizons** (`target_eda.pivot_R = [3,5,8,13,21,34,55,89,144,233]`), so a leg scale can be compared directly to an expectation horizon. Leg store rebuilt 2026-11-23: **1,857,974 legs** (was 1,139,879 at R∈{3,5}). `R` widened to i16 (144/233 overflowed i8). Window = 2R+1 bars; confirmation lag = R.

| R | window | legs | legs/yr | /ticker/yr | dur med (bars) | dur med (days) | \|%\| med | \|ATR\| med | \|vel_ATR\| med | path_eff med |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 7 | 698,315 | 34,916 | 29.74 | 5 | 7 | 8.03 | 2.80 | 0.55 | 0.78 |
| 5 | 11 | 441,564 | 22,078 | 18.81 | 8 | 12 | 10.28 | 3.54 | 0.44 | 0.69 |
| 8 | 17 | 282,075 | 14,104 | 12.01 | 12 | 18 | 13.07 | 4.45 | 0.36 | 0.60 |
| 13 | 27 | 175,852 | 8,793 | 7.49 | 20 | 28 | 16.72 | 5.64 | 0.29 | 0.50 |
| 21 | 43 | 109,090 | 5,454 | 4.65 | 31 | 45 | 21.30 | 7.06 | 0.23 | 0.42 |
| 34 | 69 | 66,890 | 3,344 | 2.85 | 49 | 72 | 27.57 | 8.88 | 0.18 | 0.34 |
| 55 | 111 | 40,370 | 2,018 | 1.72 | 77 | 113 | 35.23 | 11.04 | 0.15 | 0.28 |
| 89 | 179 | 23,592 | 1,180 | 1.00 | 123 | 180 | 44.58 | 13.71 | 0.12 | 0.23 |
| 144 | 289 | 13,019 | 651 | 0.55 | 210 | 307 | 57.75 | 17.24 | 0.09 | 0.18 |
| 233 | 467 | 7,207 | 360 | 0.31 | 335 | 490 | 72.07 | 21.27 | 0.07 | 0.15 |

Monotone as expected: coarser R ⇒ fewer, longer, larger-amplitude, slower legs (median duration 5 → 335 bars; \|vel_ATR\| 0.55 → 0.07).

**Does each year supply the <200-trades/yr budget?** Universe-wide legs/year (full years 2007–2025):

| scale | any year <200 legs? |
|---|---|
| R ≤ 55 | **none** — every year supplies ≥ 200 (thin min R=55 = 1,613 in 2007) |
| R = 89, 144 | only **2007** (198 / 32 legs) |
| R = 233 | **6 years** below 200: 2007 (1), 2008 (143), 2009 (167), 2010 (182), 2012 (169), 2019 (192) |

Reading: at swing scales **R ≤ 55** the raw candidate pool never falls below the 200/yr budget in any full year (it is 1.7–35k legs/yr). At the **multi-year scales R ≥ 89** the universe pool gets thin — R=233 supplies only ~360 legs/yr on average and dips under 200 in 6 of 19 years, with per-ticker supply of ~0.31/yr (one 233-scale swing per name roughly every 3 years). So a 200-trade/yr portfolio is not constructible from R=233 alone in thin years; it is comfortably supplied by R ≤ 55. **2019 and the 2007–2010 window are the binding years to watch.** Supply also trends up over time (more tickers listed later).

### Low-heat quality & "safe bet" (Both, H=21)
| set | n (sample) | MFE_ATR med | MAE_pre med | ratio(MAE_pre/MFE) med | path_eff med |
|---|---|---|---|---|---|
| All setups | 400,000 | 2.28 | 0.79 | 0.33 | 0.20 |
| Low heat (MAE_pre<0.75 ATR) | 193,462 | 2.57 | — | — | 0.23 |
| High precision (MFE≥22.4 ATR) | 3,999 | 13.60 | low (ratio 0.03) | 0.03 | 0.53 |
Safe-bet region (MFE≥3 ATR & drawdown-before-peak<0.75 ATR) = **20.74%** of the H=21 cell → **42.9%** within the low-heat subset (16.5% H=13, 21.8% H=55, 15.6% H=233). The high-precision tier is the cleanest profile: median MFE 13.6 ATR, pre-peak giveback ratio 0.03, path_eff 0.53, median net return +31%.

### Annualized frequency (H=21, Both, universe-wide, 20.0 yrs)
All 220,398 ev/yr · trend-up 111,468 · vol-low 73,459 · RVOL-high 27,271 · gap 28,987 · MWF 130,431.

### Charting conventions that resolve the earlier "negative" finding
Turning-vs-middle placement and the prox/RVOL/gap splits still do **not** separate forward MFE/MAE at the median (report §Task 4). What the rev-c dashboard adds is the **heat axis**: conditioning on drawdown-before-peak (not location) is what isolates the safe-bet/high-precision profiles above. That is the Gate-1 hook to carry into Phase 2.

### Gate 1 tuning questions
1. **Horizon length** `targets.horizons_bars` / `selected_horizons`: peaks sit early (median bars-to-peak 8 at H=13, 13 at H=21; boundary rate 0.06 at H=233). Keep 233 for the tail profile, or cap the modelling set at `[8, 13, 21]` where the leg/velocity structure lives?
2. **Heat gate** `targets.low_heat_mae_before_peak_atr = 0.75` and `targets.precision_events_per_yr = 200`: adopt "MAE_before_Peak < 0.75 ATR" as a hard setup filter, and define the model's Top-K budget from the high-precision tier (MFE≥22.4 ATR @ H=21)?
