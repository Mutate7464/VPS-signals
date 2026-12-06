## Recommendation

**§1 (lead).** Build Phase 2 as 17 dependency-ordered WIs, about 6.6 core-h estimated against the 8 core-h ceiling. The design has three load-bearing choices:

- **Labels before features.** Rebuild the label stores first (swing legs at R=35/45/60, zones at 0.20, Target C first-touch barriers at H=70/90/120 built fresh from OHLCV).
- **One leak-free screen, sliced by fold.** Run a single per-symbol float32 feature pass. Screen on **daily cross-sectional rank-IC series computed once, then sliced per fold**. That makes the per-fold, train-only screen (Decision 21) nearly free.
- **Gate on Target C.** Gate survival on Target C at (U≥5, −1.5 ATR) and H=90. Targets A and B are reported as context.

**Barrier side:** I pick the **lower floor (MAE avoidance)** as the side that carries the edge. Phase 1 found that heat, not location, discriminates. WI-13 tests this pick explicitly.

**Intake conflicts:** the five waived conflicts are ruled below, each with its reason, so the WIs are buildable.

## Goal

Adversarially review the Phase-2 feature/split build. Decompose it into at least 10 dependency-ordered WIs that produce:
- `data/processed/features.parquet`
- `reports/02_features_splits.md`
- `reports/viz/phase_2_features_regimes.html`, linked from `reports/viz/index.html`
- surviving features and threshold rules written to `config/tuning_overrides.yaml`

The objective is Precision@K under a binding budget of 200 trades/yr.

## Current conditions

**Host**
- 2 vCPU / 8 GB / no swap; `n_jobs=2`; float32 throughout.

**Data on disk**
- OHLCV: 1,184 symbols (USD 767, CAD 417), 4,470,815 daily rows, 2006-10 to 2026-11-20. Rows with `ok=False` are excluded downstream.
- `excursions_ext.parquet`: 43,627,630 rows × 55 cols. Horizons are `[3,5,8,13,21,34,55,89,144,233]`, so **H=70/90/120 are not in the store**.
- `swing_legs.parquet`: 1,857,974 rows. R=35/45/60 are absent.
- Target A medians and Target C H=90 hit rates come from an ad-hoc probe, not the main stores.
- Stale `features_labels.parquet`: 13 features at retired horizons H=10/5/10. It must be archived, not extended.
- No `features.parquet` exists.

**Fixed parameters**
- Purge and embargo: 120 bars.
- Walk-forward folds: test years 2017–2026; validation = Y−1; train = all years ≤ Y−2.
- Survival gate: beats the noise ceiling AND passes BH-FDR q=0.10 AND is sign-stable in ≥2 of 3 thirds of the fold's training bars.
- Global survivor rule: survives in ≥70% of folds.

## Ideal result

A buildable plan containing:
- the review (§1–2);
- at least 10 WIs, each with objective, inputs, outputs, Definition of Done, test command, depends_on, effort and owner (§3);
- a survivor/reject feature table with the multiplicity control stated (§4);
- a barrier-side pick with a change-my-mind condition (§5);
- threshold-rule candidates with a stability check (§6);
- a checkpointed execution order (§7);
- open questions (§8).

## Plan

### Review A — Rulings on the five intake conflicts (waived by requester; decided here)

| # | Conflict | Ruling | Why |
|---|---|---|---|
| R1 | Per-fold screen (D21) vs pooled screen (round 5) | **Per-fold.** Each fold screens only its own train bars (years ≤ Y−2). "Pooled" is read as "pooled across symbols within a fold's training bars", never across folds. | A cross-fold pool lets 2024 bars select features that are then scored on test year 2017. That is leakage. |
| R2 | K = 200 × test years pooled (D18) vs K = 200 per year averaged (addendum) | **K = 200 per test year, averaged over 2017–2025.** 2026 is reported separately with K pro-rated to 200 × (bars in 2026 / full-year bars). | The budget is per year. A pooled K lets one hot year fill most of the 1,800 slots and hides weak years. |
| R3 | A/B/C co-equal (D9) vs C primary (addendum) | **C is the gating target. A and B are computed and reported as context but do not gate survival.** | C is the tradeable event and the Precision@K positive class. B is a documented negative result (classes within ~0.3 ATR). Gating on A/B adds about 600 tests that only dilute FDR power. |
| R4 | 70% fold rule over 10 or 9 folds | **10 folds (2017–2026). Survive in ≥7 of 10.** | 2026's training fold (≤2024) is complete; only its test year is partial. ⌈0.7 × 9⌉ is also 7, so the ruling is robust to either reading. |
| R5 | RVOL>2 vs `rvol_hi` (>1.5×) | **Both are grid points of the same rule (RVOL ∈ {1.5, 2.0, 2.5}).** The 1.5 point reuses the existing flag definition. Every grid point is counted in the multiplicity. | It avoids picking a cut-point a priori, and the cost is three tests. |

### Review B — Correctness gaps found in the spec

**G1. A fixed 120-bar purge is not sufficient for Target A.**
- A leg label at bar t ends at the confirmation of the leg's end pivot, which is i_end + R.
- At R=60 the median leg is 84 bars, so the label end t1 can exceed t + 120.
- Fix: event-based purge. Drop any training row whose `t1` is at or after the boundary, and keep embargo ≥120 bars. This is never weaker than 120.

**G2. `MAE_before_Peak` is forward-defined in Phase 1.**
- It is the drawdown before the peak within the forward horizon.
- As a feature (Decision 7) it must be re-defined trailing, e.g. drawdown in ATR measured from the last swing high that was confirmed (index+R ≤ t).
- Using the Phase-1 column directly would be outright leakage.

**G3. Label-derived and full-sample columns cannot be features as stored.**
- `zone`, `zone_prox_pct` and the leg-level `vol_reg`/`trd_reg` are derived from labels, or possibly use full-sample cutoffs.
- `zone_prox_pct` sits in the label store, so it is presumed pivot- and label-derived (unconfirmed, see §8).
- Use them as labels or stratifiers only. Recompute regime terciles with trailing cutoffs.

**G4. Overlapping labels inflate significance.**
- H=90 labels overlap about 90-fold within a symbol, so naive pooled IC p-values are far too small and BH would pass noise.
- Fix: compute a daily cross-sectional rank-IC series and use a HAC (Newey–West, lag ≥ H) t-test on that series.
- For MI, use cross-sections sampled every 21 bars.

**G5. Target C labels do not exist in any store at H=70/90/120.**
- The H=90 hit rates (71.7 / 53.8 / 32.1 / 14.9%) are probe numbers.
- The labels need a fresh first-touch build, with ordering, from OHLCV.
- Reproducing those hit rates is the WI-04 acceptance test.

**G6. A single global survivor set cannot be used to backtest earlier folds.**
- The ≥7/10 set is informed by training data up to 2024.
- Config must carry per-fold survivor lists for Phase-3 backtests, plus the global set for live use.

**G7. IC screens the whole distribution, but the budget lives in the top ~0.09%.**
- Report top-percentile lift as context, with no new gate (keeping Decision 14 intact).
- Threshold rules (§6) are where tail behaviour is gated.

---

### §3 WI decomposition

Owner key: **QC** = quant-coder/OpenCode (implements); **OP** = operator (runs, watches RAM and idle); **RQ** = requester (approves). Paths for new scripts and tests are proposals. Effort is core-h at `n_jobs=2`.

#### Phase 1 — Store rebuild

**WI-00 — Archive stale artifacts**
- **Objective:** archive the stale build so nothing extends it.
- **Inputs:** `data/processed/features_labels.parquet`, `reports/02_features_regimes.md`, `reports/viz/phase_2_features_regimes.html` (17.9 KB).
- **Outputs:** the parquet moved to `data/processed/archive/`; the report and viz moved to `reports/archive/`.
- **DoD:** the originals are absent from their old paths; the archived copies' byte sizes match the originals.
- **Test:** `ls data/processed/archive/features_labels.parquet reports/archive/02_features_regimes.md && test ! -e data/processed/features_labels.parquet`
- **depends_on:** —
- **Effort:** 0.01 · **Owner:** QC

**WI-01 — Rebuild `swing_legs.parquet` with R=35/45/60**
- **Objective:** add R=35/45/60 to `target_eda.pivot_R`. Apply open action (c), strict-alternation re-compression of R=3, in the same pass since the file is rewritten anyway.
- **Inputs:** OHLCV dataset; `target_eda` config.
- **Outputs:** `swing_legs.parquet`, rebuilt and checkpointed per symbol.
- **DoD:**
  - R set = {3,5,8,13,21,34,35,45,55,60,89,144,233}.
  - R=60 medians are within ±5% of the probe (dur 84 bars, |ATR| 11.49, vel_atr 0.14, path_eff 0.27).
  - The R=60 minimum full year is 2007 with ≈528 legs.
  - No R∈{35,45,60} year has fewer than 200 legs.
  - Zero same-direction consecutive legs at R=3.
  - `conf_bar = i_end + R` holds for every row.
- **Test:** `.venv/bin/python -m pytest tests/test_swing_legs_rebuild.py -q`
- **depends_on:** WI-00
- **Effort:** 0.4 · **Owner:** QC

**WI-02 — Rebuild `excursions_ext` zone labels at band 0.20**
- **Objective:** rebuild the zone labels at the active 0.20 band (action a), keeping 5% as a secondary column.
- **Inputs:** `excursions_ext.parquet`, OHLCV.
- **Outputs:** `excursions_ext.parquet` with `zone` at 0.20, processed per symbol.
- **DoD:**
  - Classes are exactly {top_turn20, bot_turn20, mid_up, mid_down, chop}.
  - chop ≈ 0.4% of bars (±0.2 pp).
  - Middle-60% = `prox > 0.20` and middle-80% = `prox > 0.10` are reproducible.
  - Row count is unchanged at 43,627,630.
- **Test:** `.venv/bin/python -m pytest tests/test_zone_rebuild.py -q`
- **depends_on:** WI-00
- **Effort:** 0.5 · **Owner:** QC

#### Phase 2 — Labels (leak-free, each with an end time `t1`)

**WI-04 — Target C barrier labels**
- **Objective:** first-touch labels for H ∈ {70,90,120} × ladder [(3,−1.0), (5,−1.5), (8,−2.0), (12,−3.0)] ATR.
  - ATR is taken at t; entry is close(t). Next-open entry stays in the backlog.
  - Columns: `lbl_c_hit_{H}_{U}` (U touched before floor), `lbl_c_ufirst`, `lbl_c_floorfirst`, `lbl_c_t1_{H}`.
  - Built from forward windows `(t, t+H]` via sliding-window views.
- **Inputs:** OHLCV.
- **Outputs:** checkpoint parts in `data/processed/interim/labels_c/`.
- **DoD:**
  - H=90 P(MFE ≥ U) is within ±1.5 pp of 71.7 / 53.8 / 32.1 / 14.9%.
  - `t1 > t` holds on every row.
  - Same-bar double touches are flagged rather than silently resolved.
  - `mfe_atr > 100` rows are flagged.
- **Test:** `.venv/bin/python -m pytest tests/test_labels_c.py -q`
- **depends_on:** WI-00
- **Effort:** 0.4 · **Owner:** QC

**WI-05 — Target A and B bar-level labels**
- **Objective:**
  - **A:** for each bar t, take the leg in progress after t at R=35/45/60, labelled 70/90/120. Columns: `lbl_a_dir`, `lbl_a_atr_chg`, `lbl_a_vel_atr`, with `t1` = the end pivot's `conf_bar`.
  - **B:** zone class at the 0.20 band, with its t1.
- **Inputs:** WI-01, WI-02.
- **Outputs:** `data/processed/interim/labels_ab/`.
- **DoD:**
  - Every label has `t1 > t`.
  - The share of A labels with `t1 − t > 120` is reported (this sizes G1).
  - No A/B column contains information dated ≤ t.
- **Test:** `.venv/bin/python -m pytest tests/test_labels_ab.py -q`
- **depends_on:** WI-01, WI-02
- **Effort:** 0.2 · **Owner:** QC

#### Phase 3 — Features and metafeatures

**WI-06 — Feature engine and 20-symbol pilot**
- **Objective:** `src/phase2_features.py` computes the families × windows `[3..233] + [35,45,60]`.
  - Families: phase_2.md Task-1 plus KAMA, HMA, YZ, GK, Donchian, CMF, MFI, Amihud.
  - Trailing percentile ranks over windows [21, 55, 144].
  - Trailing heat feature (G2).
  - Every feature normalised by ATR, %, or a ratio; float32; NaN during warm-up.
  - Pilot on 10 USD + 10 CAD symbols.
- **Inputs:** OHLCV.
- **Outputs:** pilot parts plus `feature_manifest.yaml` (name, family, window, normaliser).
- **DoD:**
  - Manifest count ≤ ~300.
  - No 250 window.
  - Pilot RSS < 1.5 GB.
  - Per-symbol runtime is logged.
- **Test:** `.venv/bin/python src/phase2_features.py --pilot 20 && .venv/bin/python -c "import yaml;m=yaml.safe_load(open('data/processed/interim/feature_manifest.yaml'));assert len(m)<=320"`
- **depends_on:** WI-00
- **Effort:** 0.2 · **Owner:** QC

**WI-07 — Leakage and scale-invariance gate (blocks the full run)**
- **Objective:** three checks on the pilot.
  - **Truncation test:** for 500 random (symbol, t) pairs, features computed on the series truncated at t equal the full-series values at t.
  - **Scale test:** prices × 10 and volume ÷ 10 leave every feature unchanged to 1e-5 relative.
  - **Dtype test:** all feature columns are float32.
- **Inputs:** WI-06 pilot.
- **Outputs:** test report.
- **DoD:** 100% pass; any failing feature is fixed or dropped from the manifest.
- **Test:** `.venv/bin/python -m pytest tests/test_phase2_leakage.py tests/test_scale_invariance.py -q`
- **depends_on:** WI-06
- **Effort:** 0.05 · **Owner:** QC, RQ sign-off

**WI-08 — Full feature run**
- **Objective:** sequential per-symbol pass over 1,184 symbols. Skip rows with `ok=False`. Resume from a manifest of done symbols.
- **Inputs:** OHLCV, WI-07 pass.
- **Outputs:** `data/processed/interim/features_parts/market=*/symbol=*.parquet`
- **DoD:**
  - 1,184 parts.
  - Row total = the count of `ok=True` rows.
  - Killing the process and restarting resumes with no duplicates.
- **Test:** `.venv/bin/python scripts/check_parts.py --dir data/processed/interim/features_parts --expect 1184`
- **depends_on:** WI-07
- **Effort:** 1.5 · **Owner:** OP; **30 min idle after the run**

**WI-09 — Metafeatures**
- **Objective:**
  - Trailing-cutoff `vol_reg`/`trd_reg` terciles (G3).
  - `rvol_hi` (>1.5×), `gap_day`, `atr_gap`.
  - Same-date cross-sectional ranks of key features (leak-free: date t only).
  - Market flag.
  - MWF as a display-only column, excluded from screening.
- **Inputs:** WI-08 parts.
- **Outputs:** metafeature columns appended to the parts.
- **DoD:** the truncation test passes on the metafeatures; tercile cutoffs at t use data ≤ t only.
- **Test:** `.venv/bin/python -m pytest tests/test_metafeatures.py -q`
- **depends_on:** WI-08
- **Effort:** 0.3 · **Owner:** QC

**WI-10 — Collinearity prune and compaction into `features.parquet`**
- **Objective:** prune at |Spearman ρ| ≥ 0.90.
  - Computed on a 300k-row sample of **train bars ≤ 2015**, which is the earliest fold's training set and a subset of every fold's training set. That makes the prune leak-free for all folds without per-fold refits.
  - Keep the member of each cluster with the shorter window or simpler family.
  - Compact the parts plus labels (`lbl_*`, `lbl_*_t1`) into `features.parquet`, with row groups by symbol. No `noise_*` columns.
- **Inputs:** WI-04, WI-05, WI-09.
- **Outputs:** `data/processed/features.parquet`; prune log.
- **DoD:**
  - No retained pair has |ρ| ≥ 0.90 on the ≤2015 sample.
  - Zero `noise_*` columns.
  - The exact post-prune feature count N_f is logged.
  - Peak RSS < 5 GB.
- **Test:** `.venv/bin/python -c "import pyarrow.parquet as pq;s=pq.read_schema('data/processed/features.parquet');assert not any(n.startswith('noise_') for n in s.names)"`
- **depends_on:** WI-04, WI-05, WI-09
- **Effort:** 0.3 · **Owner:** QC

#### Phase 4 — Splits, screen, side and thresholds

**WI-11 — Fold builder and noise controls (alignment layer only)**
- **Objective:**
  - **Folds:** 10 folds, Y = 2017…2026; train ≤ Y−2; val = Y−1; test = Y.
  - **Purge:** event-based (`t1` ≥ boundary → drop) plus a 120-bar embargo at every boundary.
  - **Thirds:** each fold's training bars split into three equal-length thirds by date.
  - **Noise controls (5):** Gaussian iid; per-symbol random walk; within-symbol permuted-index feature; cross-sectionally shuffled feature; AR(1) with φ=0.98. Fixed seeds. Generated on the fly and never persisted.
- **Inputs:** `features.parquet`.
- **Outputs:** `data/processed/interim/folds.json`.
- **DoD:**
  - For every fold, max(train t1) < val start, and the gap is ≥ 120 bars.
  - The thirds have equal date spans (±1 day).
- **Test:** `.venv/bin/python -m pytest tests/test_folds_purge.py -q`
- **depends_on:** WI-10
- **Effort:** 0.2 · **Owner:** QC

**WI-12 — Survival screen**
- **Objective:**
  1. **IC series:** for each feature × target and each noise control, compute the daily cross-sectional rank-IC series once over the full history. This is leak-free because each day uses only that day's features and its forward labels.
  2. **Per fold:** slice the IC series to the fold's purged training dates. Compute mean IC, a HAC t-test (Newey–West lag = H), and IC sign in each third.
  3. **MI:** binned MI (20 quantile bins) on cross-sections sampled every 21 bars, with a G-test p-value.
  4. **Noise ceiling:** max |IC| and max MI over the controls, per target per fold.
  5. **BH:** q = 0.10 over the family of 2 × N_f gated tests (IC and MI on primary C).
  6. **Survival:** a feature survives a fold if it beats the ceiling AND passes BH on IC or MI AND is sign-stable in ≥2 of 3 thirds.
  7. **Context:** A/B and the other C rungs are run as separately BH-corrected reporting families.
- **Inputs:** WI-11, `features.parquet`.
- **Outputs:** `data/processed/viz_prep/phase2_screen.json`, containing per-fold survivor lists, the global set (≥7/10), and exact test counts.
- **DoD:**
  - The exact test count is stated.
  - Zero `noise_*` controls survive any fold (sanity).
  - Per-fold survivor counts are listed.
- **Test:** `.venv/bin/python -m pytest tests/test_screen.py -q` (asserts noise never survives and that test counts match the manifest)
- **depends_on:** WI-11
- **Effort:** 1.5 · **Owner:** OP; **30 min idle after the run**

**WI-13 — Barrier-side test (§5)**
- **Objective:**
  - Split the C event into two components: upper-touch (MFE ≥ U within H) and floor-hold (MAE never breaches the floor within H).
  - For each surviving feature and each per-fold top-200/yr selection, compute lift over the fold base rate for each component, net of the noise ceiling.
  - The side whose lift wins in ≥7/10 folds carries the edge.
- **Inputs:** WI-12, labels.
- **Outputs:** `viz_prep/phase2_barrier_side.json`
- **DoD:** a side is named per fold; the rung table covers H=70/90/120.
- **Test:** `.venv/bin/python -m pytest tests/test_barrier_side.py -q`
- **depends_on:** WI-12
- **Effort:** 0.3 · **Owner:** QC

**WI-14 — Threshold-rule scan (§6)**
- **Objective:**
  - Evaluate the candidate rules × grid points, per fold, on training bars only.
  - Metric: hit-rate lift over the fold base rate, against a ceiling = max over 5 random selections at the same selection rate.
  - Gate: BH over all rule × grid × fold tests, sign-stable in ≥2 of 3 thirds, survives ≥7/10 folds.
- **Inputs:** WI-12.
- **Outputs:** `viz_prep/phase2_thresholds.json`
- **DoD:** each rule has a pass/fail with the reason; the exact rule-test count is stated.
- **Test:** `.venv/bin/python -m pytest tests/test_thresholds.py -q`
- **depends_on:** WI-12
- **Effort:** 0.3 · **Owner:** QC

#### Phase 5 — Deliverables

**WI-15 — Dashboard and index link**
- **Objective:** build the dashboard from pre-aggregated JSON only (plotly via CDN).
  - Contents: 2×2 grid (IC by fold, survivors by family, barrier side, regime slices) plus a threshold view.
  - Dropdowns: H = 70/90/120 and R = 35/45/60, labelled 70/90/120.
  - The positive class is stated on every precision panel.
  - Linked from `reports/viz/index.html`.
- **Inputs:** `viz_prep/*.json`.
- **Outputs:** `reports/viz/phase_2_features_regimes.html`; updated `index.html`.
- **DoD:**
  - HTML < 5 MB.
  - No ticker-day arrays.
  - No 250 option.
  - The index link resolves.
- **Test:** `.venv/bin/python scripts/check_viz.py reports/viz/phase_2_features_regimes.html --max-mb 5 && grep -q phase_2_features_regimes reports/viz/index.html`
- **depends_on:** WI-13, WI-14
- **Effort:** 0.1 · **Owner:** QC

**WI-16 — Report `reports/02_features_splits.md`**
- **Objective:** write the Phase-2 report.
  - Fold table and purge proof.
  - Exact test counts and BH settings.
  - Per-fold survivor counts and the survivor/reject table.
  - Barrier side and threshold results.
  - 2026 reported separately.
  - R=35/45/60 ↔ 70/90/120 notation stated once.
  - Phase-1 caveats carried forward: no split/dividend check, no survivorship check.
- **Inputs:** WI-12 through WI-15.
- **Outputs:** the report.
- **DoD:** every metric is shown beside its noise ceiling; RQ approves.
- **Test:** `grep -c "noise ceiling" reports/02_features_splits.md` ≥ the number of metric tables
- **depends_on:** WI-15
- **Effort:** 0.05 · **Owner:** QC, RQ review

**WI-17 — Config write and gate check**
- **Objective:** write `config/tuning_overrides.yaml` with:
  - `phase2.survivors.global` (≥7/10);
  - `phase2.survivors.by_fold` (G6);
  - `phase2.thresholds` (passing rules only);
  - `phase2.target_primary` (C rung);
  - `phase2.barrier_side`;
  - a feature allow-list that excludes `lbl_*`.
- Then run the end-to-end check.
- **Inputs:** WI-12, WI-13, WI-14, WI-16.
- **Outputs:** the config.
- **DoD:**
  - The YAML parses.
  - Every listed feature exists in `features.parquet`.
  - No `lbl_*` or `noise_*` names appear in the allow-list.
  - The diff is reviewed by RQ.
- **Test:** `.venv/bin/python scripts/check_config_phase2.py config/tuning_overrides.yaml data/processed/features.parquet`
- **depends_on:** WI-16
- **Effort:** 0.02 · **Owner:** QC, RQ

**Effort total:** about 6.6 core-h estimated. The ~1.4 core-h of headroom is reserved for one rerun of WI-08 or WI-12.

---

### §4 Feature recommendation

These are priors. Final survivors are whatever WI-12 emits.

| Family | Status | Reason |
|---|---|---|
| Heat (trailing drawdown in ATR from last confirmed swing high) | **Expected survivor (strong prior)** | Phase 1: heat discriminates; the safe-bet region is 20.74% of the H=21 cell. |
| Volatility level/regime (ATR ratio, YZ, GK, compression ranks) | **Expected survivor** | Directly scales the probability of a floor breach. |
| Volume/flow (RVOL, CMF, MFI, dollar-volume z) | **Candidate** | `rvol_hi` already exists as a regime slice. |
| Trend/position (SMA ratios, KAMA, HMA slope, Donchian position, 52w position) | **Candidate**; expect heavy 0.90 pruning across windows | Many windows collapse into each other. |
| Momentum/oscillators (returns, RSI and its trailing ranks) | **Candidate** | Usually weak IC but tail-relevant; tested via §6 rules. |
| Liquidity (Amihud) | **Candidate feature, not a floor** | Decision 8: the floor stays null until Phase 3. |
| Bar structure (gap, range/ATR, close location) | **Candidate** | — |
| `noise_*` | **Rejected** (excluded from the parquet) | Decision 15. |
| Window 250 | **Rejected** | Retired. |
| MWF | **Rejected as a feature**; display only | Decision 6. |
| `zone`, `zone_prox_pct`, Phase-1 `MAE_before_Peak` as stored | **Rejected as features** | Label-derived or forward-defined (G2, G3). |
| Stale 13-feature build as-is | **Rejected** | Recomputed inside the families if scale-free. |
| Raw price/volume levels | **Rejected** | Not scale-normalised. |

**Multiplicity control**
- **Gated family per fold:** BH-FDR at q = 0.10 over 2 × N_f tests (IC and MI on the primary C label). N_f is the post-prune count, at most ~300, so the gated family has ≤ 600 tests. The exact count is written to the report.
- **Reporting families:** A, B and the non-primary C rungs are separately BH-corrected and do not gate.
- **Threshold rules:** their own BH family (WI-14).
- **Validity:** p-values come from HAC tests on daily IC series, which is what makes BH valid under overlapping labels (G4).

**Why this is adequate for 200/yr**
- The gate stacks four filters: BH, a noise ceiling that is the max over 5 controls, ≥2/3 sign stability, and ≥7/10 fold persistence.
- Expected false survivors are therefore well below the nominal 10%.
- Precision itself comes from Phase-3 Top-K on held-out folds (Decision 16). Tightening further would cost real weak signals.

### §5 Barrier-side recommendation

**Pick: the lower floor (MAE avoidance) carries the edge.**

*Evidence*
- Phase 1 shows that heat (pre-peak drawdown), not location, discriminates.
- The safe-bet region is defined by drawdown < 0.75 ATR.
- On the upper side, P(MFE ≥ U) is a smooth, steep function of U (71.7% to 14.9% at H=90), which looks like volatility scaling rather than selectable skill.
- Primary gating label: (U ≥ 5, −1.5) at H=90, the largest frontier share (21.9%). The other rungs are reported.

*Metric (WI-13)*
- Per-fold lift at a top-200/yr selection, net of the noise ceiling, for floor-hold versus upper-touch.
- The winning side must win in ≥7 of 10 folds.

**Change my mind if:**
- upper-touch lift exceeds floor-hold lift in ≥7/10 folds; or
- the floor-side advantage disappears at H=90/120 (the heat evidence is from H=21); or
- the advantage vanishes once `mfe_atr > 100` and penny outliers are excluded.

Either outcome flips `phase2.barrier_side` and the ladder emphasis: a floor-side win means tighter floors, an upper-side win means a higher U.

### §6 Threshold-rule candidates

Each rule is written to config only if it passes WI-14: lift above the matched-rate random ceiling, BH, sign-stable in ≥2/3 training thirds, ≥7/10 folds. At R=35/45/60 no training year is thin (R=60 minimum is 528 legs, in 2007).

| Rule | Grid (all counted in BH) | Hypothesis |
|---|---|---|
| RVOL_21 > x | 1.5 (= `rvol_hi`), 2.0, 2.5 | Participation spike before expansion |
| trailing heat < x ATR | 0.5, 0.75, 1.0 | Mirrors the safe-bet floor side |
| atr_ratio pct-rank_144 < x | 0.10, 0.20 | Volatility compression lowers floor-breach odds |
| RSI14 pct-rank_144 < x | 0.05, 0.10 | Oversold mean-reversion (long) |
| Donchian-55 position > x | 0.90, 0.95 | Breakout continuation |
| CMF_21 > x | 0.0, 0.1 | Accumulation |
| exclude `gap_day` with \|atr_gap\| > x | 1.0, 2.0 | Gap days inflate heat |

There are 16 grid points × 10 folds; the exact count goes in the report. The report shows per-third lift with signs, and the held-out years as context only.

### §7 Execute order and checkpointing

**Order**
1. WI-00
2. WI-01, WI-02 and WI-04, run sequentially (each per symbol, resumable)
3. WI-05
4. WI-06 then WI-07 (hard gate)
5. **WI-08** (1.5 core-h) → **idle ≥ 30 min**
6. WI-09
7. WI-10
8. WI-11
9. **WI-12** (1.5 core-h) → **idle ≥ 30 min**
10. WI-13 and WI-14
11. WI-15, WI-16, WI-17

**Checkpoints**
- **Per-symbol parts with a done-manifest** for WI-01, WI-02, WI-04 and WI-08 (`interim/<stage>/_done.txt`). WI-09 appends to WI-08's parts, so it reuses that manifest.
- **Per feature × target IC-series files** for WI-12 (`interim/ic_series/<feat>__<target>.npy`), so the screen resumes per feature.
- **Fold and threshold JSONs** are idempotent.

**Memory discipline**
- The full matrix would be about 4.47M × 300 × 4 B ≈ 5.4 GB, so it is **never loaded whole**.
- The screen reads one feature column (≈ 18 MB) plus dates, symbol and label via `pyarrow.dataset` column projection.
- The prune uses a 300k-row sample.
- `n_jobs = 2`.
- Log the RSS high-water mark per WI and abort if it exceeds 6 GB.

**Expected core-h by phase**

| Phase | Core-h |
|---|---|
| Store rebuild | ~0.9 |
| Labels | ~0.6 |
| Features | ~2.05 |
| Screen and scans | ~2.3 |
| Deliverables | ~0.17 |
| **Total** | **~6.6** |

No WI exceeds 1.5 core-h.

## Risks and mitigations

**§2 — Top 3 risks**

1. **Leakage through label horizons and derived columns.** The sources are: Target A t1 beyond 120 bars, forward `MAE_before_Peak`, full-sample regime terciles, label-derived zone columns, and a cross-fold pooled screen.
   - *Cheapest mitigation:* event-based t1 purge (WI-11); the truncation test as a hard gate (WI-07); the per-fold survivor lists in config (G6).

2. **Multiplicity and data-snooping with overlapping labels.** Naive p-values on 90-day-overlapping labels make BH pass noise. The threshold grids multiply the test count.
   - *Cheapest mitigation:* HAC t-tests on daily cross-sectional IC series; exact test counts per BH family; rule grids counted; the noise ceiling as the max over 5 controls, including an AR(1) control that mimics autocorrelation.

3. **2 vCPU / 8 GB / no swap.** A wide in-memory matrix triggers OOM, and per-fold refits blow the 8 core-h budget.
   - *Cheapest mitigation:* column-projected reads; compute IC series once and slice per fold; prune once on the ≤2015 subset; per-symbol resumable parts; RSS abort at 6 GB.

## Open questions

**§8 — The pack is silent on:**

- **Target A per bar:** the exact per-bar label (leg in progress vs next leg; direction vs |atr_chg|).
- **Target B horizon:** how zone class maps to H=70/90/120, given the store horizons are 55/89/144.
- **Same-bar ties:** ordering when U and the floor are both touched on one bar (daily OHLC cannot resolve this). Default: count as a floor-first loss (conservative).
- **Direction:** whether Target C is long-only, or the ladder is mirrored for shorts.
- **Label location:** whether labels may live in `features.parquet` (`lbl_*`, my default, guarded by the allow-list) or need a separate file outside the deliverable list.
- **`zone_prox_pct`:** whether it uses confirmed-future pivots (assumed yes, so excluded as a feature).
- **`vol_reg`/`trd_reg` cutoffs:** whether they are full-sample (assumed yes, so recomputed trailing).
- **Split/dividend and survivorship:** both are unchecked (backlog). A feature edge in penny or delisted names could be artifactual. They are flagged in the report, not fixed.
- **CAD vs USD calendars:** how to handle them in daily cross-sectional IC. Default: one cross-section per date over available symbols, with per-market IC as context.
- **WI format:** whether the requester wants signals-style kanban cards instead (Q-C default is plain markdown).

## What would change this plan

- **Per-fold screening is unwanted.** If the requester confirms "pooled across folds" literally, I would refuse it for evaluation use (leakage). It would be allowed only for the live-deployment set, with per-fold lists still required for backtests.
- **A/B must gate.** If the requester confirms co-equal A/B gating, the gated BH family grows to ~3 × 2 × N_f and power drops. Add about 0.5 core-h to WI-12.
- **The upper side wins WI-13.** Re-rank the ladder toward a higher U, and demote heat-family rules in §6.
- **Labels are much larger than expected.** If the WI-04/WI-05 outputs push compaction above 6 GB RSS, split `features.parquet` into a partitioned dataset at the same path, and ask whether that still counts as the deliverable.
- **WI-08 pilot timing implies more than 2.5 core-h for the full run.** Drop the [35,45,60] window additions from the indicator set (they remain as label scales) before cutting any families.