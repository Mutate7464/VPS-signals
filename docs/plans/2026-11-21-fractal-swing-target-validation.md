# Decision-4 Fractal-Swing Target Validation: Staged Automated Pipeline (Task 0 → A → B–E)

## Recommendation
Run the pipeline as specified: Task 0, then the Task A census on both markets, then Tasks B–E on USD with CAD as replication. Two things must happen first:

1. **Admin answers the gating open questions in one sitting before kickoff.** These cover barrier-touch mechanics, the prior-extremum rule, the vol-tercile basis and the null-test threshold. Without them the gates cannot be scored mechanically.
2. **The four waived ambiguities are frozen with the resolutions below.** They go into a committed registration sheet before any census number exists.

The resolutions for the four ambiguities:

| Ambiguity | Resolution |
|---|---|
| Pre-filter median <0.5 ATR | Drops that one window. It is a target-level STOP only if it fails in a majority of the 10 ladder windows. |
| Decision 15 vs the STOP-scope list | The STOP-scope list governs which conditions STOP. Decision 15 governs year-test granularity only. |
| σ parameter | σ keeps `ewm(span=20)`. The half-life is corrected to about 7 bars in the documentation only. |
| Stability gate | 0–1 failing slices = PASS. 2 = FLAG. 3 or more = FAIL. |

**Reasoning.**
- Each resolution is the more conservative reading. Where the source text conflicts, it adds STOP or FAIL triggers rather than removing them. It also leaves the admin-ratified label parameters unchanged.
- Freezing them before results is the only way the gates stay pre-registered.
- Prior evidence predicts a modest outcome:
  - WI-016 CAD reached AUC 0.51–0.53.
  - WI-009 found XGBoost added nothing at the old labels.
  - A FLAG on discrimination is therefore the most likely Task-E result.
  - That is acceptable, and it is not a reason to change the plan.

## Goal
Determine, mechanically and with leakage control, whether the Decision-4 target has out-of-sample discriminative power under the pre-registered gate ladder:

- **Event:** fractal swing, 0.75×ATR(14) filter, confirmation at i+N.
- **Label:** asymmetric triple barrier, 2σ profit / 1σ stop, primary vertical 21 bars.
- **Windows:** N ∈ {3,5,8,13,21,34,55,89,144,233}.
- **Data:** USD/CAD, through 2025-08-20 only.

## Current conditions
- **Raw OHLCV in-repo:**
  - USD 608 files, CAD 378 files.
  - Columns: `date, open, high, low, close, volume, average, barCount`.
  - Raw data extends to at least 2026-11-06. The L2 prepared panel ends 2026-09-23 (USD) and 2026-09-22 (CAD).
- **Usage limits:**
  - Data use stops at 2025-08-20.
  - The hold-out (2025-08-21 → 2026-08-20) is excluded.
  - The virgin window (≥2026-08-21) is excluded from everything.
- **Existing machinery to reuse:**
  - D-016 symmetric ±k·ATR engine. It is live and separate, and is not re-scored here.
  - PurgedWalkForwardSplit with the embargo fix.
  - WI-017 window definitions, probe and symbol-sequential machinery.
  - The existing XGBoost trainer.
  - `config/sector_map.csv`.
- **Status of prior work items:**
  - WI-098 driver repair is committed as `5da20a7` (HORIZON=8) and needs verification only.
  - WI-084's `l2_rebuild_eval_2026_11_16` split is SPENT.
  - WI-081 `swing_levels` is a feature set, not the Decision-4 event.
- **What does not exist:** the fractal-event generator, the Stage-1 census, tear sheets, clustered-MDA work, and any SPY or VIX series. SPY is replaced by an equal-weight panel index. The VIX feature is dropped.
- **Compute:** 2 vCPU / 8 GB, n_jobs=2, float32, symbol-sequential, no all-ticker frame.

## Ideal result
- **Stage-1 census:** per window and pooled, both markets, with mechanical keep/drop verdicts.
- **Stage-2 outputs:**
  - Tear sheets.
  - Overlap map with clustered importance.
  - Shuffled-label null.
  - BH-FDR results.
  - A complete trials ledger.
- **Task-E model card:** PASS/FLAG/FAIL for each gate, with the measured value beside the threshold, aggregated per R6b. The hold-out row is marked DEFERRED.
- **Evidence bundles:** every output is frozen, containing code hash, manifest (commit hash plus probe output), config, tables, charts and a one-page summary.
- **Terminal artifact:** either the Task-E card or a Stage-1 re-registration memo plus the census.

## Plan

Owner conventions:
- "Agent" means the pipeline-driving agent under the routing ladder (default glm-5.3-flash, fallback claude-haiku-5.5). Python/XGBoost perform every calculation.
- "Admin" means the human.
- Effort figures are planning estimates, not measured values.

### Phase 0: Pre-kickoff freeze
| Step | Owner | Cost / effort | Done when |
|---|---|---|---|
| 0.1 Answer the gating open questions (marked G below) | Admin | About 20 min | Written answers in the issue thread |
| 0.2 Commit the Stage-1 registration sheet (below) with admin answers and the four frozen resolutions as `reports/<plan>/registration.md` | Agent | About 1 h | Commit hash exists. Every later bundle cites it. Any edit after Task A starts must be a new commit with a logged reason. |
| 0.3 Add a loader date-guard: hard assert `max(date) ≤ 2025-08-20` on every read, and reject reads ≥2025-08-21 | Agent | About 1 h plus a pytest | Test passes. Assert failures abort the run. |
| 0.4 Add a trials-ledger append inside the shared evaluation call, not per script | Agent | About 1 h | Unit test confirms one row per evaluated combination, including failures |

### Task 0: Reconciliation (five items only)
| Step | Owner | Cost | Done when / gate |
|---|---|---|---|
| (a) Verify `5da20a7` is present and that `scripts/family_eval_ext.py` line 68 reads `HORIZON = 8` | Agent | 10 min | Hash and line recorded |
| (b) Check board and PM_LOG rows for WI-016/017/081/084/098 against frozen reports | Agent | 1–2 h | Per-row match table. Mismatches listed. |
| (c) List SPENT splits, including `l2_rebuild_eval_2026_11_16` | Agent | 30 min | Table committed |
| (d) Confirm the virgin window is untouched: no artifact reads ≥2026-08-21. Record the exact count of virgin trading days from the probe. | Agent | 30 min | Statement with evidence |
| (e) Write one paragraph mapping D-016 to Decision 4 | Agent | 30 min | Paragraph committed |

Item (e) covers:
- **Reused:** the 3-class scheme, the purged splitter and the embargo fix.
- **New:** 2σ/1σ asymmetric barriers, σ = span-20 EWM log-return std versus D-016's ATR scaling, side-aligned classes, and confirmation-bar entry.

**Gate:** all five items are complete and accurate. Otherwise Task A does not start.

### Task A: Event census (no model)
| Step | Owner | Cost | Done when |
|---|---|---|---|
| A1 Run the WI-017 probe on all USD/CAD raw symbols, with spans clipped at 2025-08-20, to get per-window eligibility (2N+1 bars plus label room) | Agent | Under 1 h compute | Probe output is the manifest part |
| A2 First cheap pass, per date: equal-weight panel mean return series and any per-date cross-sectional items | Agent | About 1 h compute | Date-indexed parquet. Truncation-tested. |
| A3 Build the fractal generator. Labels use the unshifted extremum. The published series is shifted by N. Apply the significance filter. Write unit tests on synthetic series. | Agent | 4–6 h | Tests pass, including the truncation test on the shifted series |
| A4 Build the label engine: σ, side-aligned 2σ/1σ barriers from the confirmation close, verticals 21 and N (for N ∈ {55,89,144,233}), right-censoring at the cutoff | Agent | 3–4 h | Tests pass. Censored-event counts are reported. |
| A5 Produce the census per §B (full metric list below) | Agent | Several hours compute, symbol-sequential | All tables and visuals in the bundle |
| A6 Apply the mechanical rules: per-window drops, year χ² test, STOP check | Agent | 30 min | Verdict table |

A5 covers, per window and pooled, per market, and split by vol tercile, sector, year and (if defined) regime:
- Counts, events per year and overlap rate.
- Duration.
- Swing size pre- and post-filter, in % and ATR units.
- Middle-50% and middle-75% shares.
- Base rates (±5% and ±10%).
- Class balance per (vertical, N).
- Pre-event profile at bars −20…0.
- MFE/MAE and time to barriers.
- Ljung–Box at lags 20–40.
- ADF and KPSS tests.

**Gate:** keep/drop per window with measured values. If a STOP condition fires (see the sheet), the pipeline halts and emits the re-registration memo: one window, one direction, one vol regime. That memo plus the census is the terminal artifact.

### Task B: Single-indicator tear sheets (USD first, CAD replication after a clean USD read)
| Step | Owner | Cost | Done when |
|---|---|---|---|
| B1 Build the 12–18 priority features. All are trailing-only and truncation-tested. They include fractal-relative features computed on the shifted (i+N) series. | Agent | 1 day | Truncation test passes for every feature. Any failure means the feature is excluded and logged. |
| B2 Compute per-feature tear sheets for H ∈ {8,21,55,89,144,233} | Agent | Hours of compute | One sheet per feature, including failures. Every row is in the ledger. |

B2 contents:
- Rank IC mean, sd, t-statistic and IR.
- Quintile returns and top−bottom spread.
- Turnover and rank autocorrelation.
- Pearson, Spearman and mutual information.
- BH-FDR at q=0.10. Both q=0.05 and q=0.10 are reported, and q=0.10 is the decision line.
- Purge = max(21, H). Embargo = max(20, H, longest lookback).

**Gate:** the discrimination and multiple-testing rows, reported as intermediate results.

### Task C: Overlap map (publish-only)
| Step | Owner | Cost | Done when |
|---|---|---|---|
| C1 Compute the Spearman matrix over the priority list, the repo pool families and the build-worthy candidates. Cluster hierarchically at \|ρ\| 0.80. Verify the known identities. | Agent | 2–4 h | Heatmap, dendrogram and membership table |
| C2 Choose the keeper per cluster by best Task-B IR. Ties go to the cheapest or most stable feature. Untested members are keepers only if their cluster has no tested member. | Agent | 1 h | Reason recorded per cluster. Admin may veto retroactively. Nothing blocks. |

### Task D: Incremental power
| Step | Owner | Cost | Done when |
|---|---|---|---|
| D1 Run SFI, purged MDA and clustered MDA (all on log-loss) per surviving primary window | Agent | Largest compute block: about 1–2 days wall time | Importance heatmap by feature and fold |
| D2 Run drop-column on the top 5 by MDA | Agent | Several hours | Reversals of Task-C keepers are logged |
| D3 Compute top-5 Jaccard across walk-forward folds (mandatory). Run CPCV only if the D1 runtime leaves budget; otherwise the card records "skipped". | Agent | Included | Values recorded |
| D4 Run the full pipeline with shuffled labels | Agent | About D1 again on the reduced set | Null score beside the threshold |
| D5 Apply the reading table to each feature | Agent | 1 h | Pattern matched per feature |

**Gate:** stability and leakage rows. A null result above threshold voids the real-label results and halts the pipeline until the leak is found.

### Task E: Model card (no promotion)
| Step | Owner | Cost | Done when |
|---|---|---|---|
| E1 Walk-forward OOS per window, tercile, sector (unmapped grouped), year and regime. Include ROC and PR curves with base rate, recall and n; calibration; gross and net at 5 and 10 bp per leg; and turnover as pooled certified events per year. | Agent | 1 day | Tables and charts |
| E2 Render the gate table. Report the trial count from the ledger, the HLZ t-hurdle, and DSR only where a strategy number is quoted. Add the likelihood-ratio arithmetic if any precision approaches about 66%. Mark the hold-out row DEFERRED. | Agent | 2–4 h | Card with overall verdict per R6b |
| E3 Adopt the card, or not | Admin | Review | Separate decision. Nothing enters the shortlist before adoption. |

## Stage-1 registration sheet (frozen before results)

**Data**
- Raw parquet only.
- Reads limited to `date ≤ 2025-08-20`, enforced by assert.
- Universe = all raw symbols passing the WI-017 probe for each N.
- Manifest = commit hash plus probe output.
- Markets: USD and CAD.

**Event (Decision 4 / 33)**
- Swing high at bar i means `high[i] = max(high[i−N..i+N])`. Swing low is symmetric on `low`.
- Significance: |extremum − prior opposite extremum| ≥ 0.75 × ATR(14) at bar i, in absolute ATR units.
- Confirmation and every tradeable or feature timestamp is i+N. Bar i is used for labels and measurement only.
- An event is admitted only if i+N ≤ 2025-08-20.

**Label (Decision 4 / 4b / 23 / 27)**
- σ = `ewm(span=20, min_periods=20).std()` of daily log returns, trailing to the confirmation bar.
- The stated "~10-day half-life" is corrected to about 7 bars: α = 2/21, so half-life = ln 0.5 / ln(19/21) ≈ 6.9. Documentation only. The parameter is unchanged.
- Barriers are side-aligned from the confirmation close: +1 = 2σ profit first, −1 = 1σ adverse first, 0 = vertical timeout.
- Primary vertical = 21 for all N. Secondary vertical = N for N ∈ {55,89,144,233}.
- **Right-censoring:** an event whose vertical would end after 2025-08-20 is excluded. Censored counts are reported per (vertical, N).
- Binary collapse for gates: +1 vs not.

**Drop rules (per window, primary vertical, pooled within market)**
- Fewer than 30 events per year: dropped to diagnostic.
- Pre-filter median swing below 0.5 ATR: dropped to diagnostic.
- +5% base-rate year-homogeneity χ² with p < 0.01: excluded from the primary model and named in the report.

**Target-level STOP (STOP-scope list governs)** fires on any of:
1. Any class above 80% pooled.
2. A majority of post-drop surviving windows fail the year test.
3. A majority of the 10 ladder windows have fewer than 30 events per year.
4. A majority of the 10 ladder windows have pre-filter median below 0.5 ATR.
5. Zero windows survive. This one is a gap-fill: Stage 2 has nothing to run on.

Single-window failures never STOP.

**Pooling across markets:** drop rules are evaluated per market. USD verdicts govern Stage 2. CAD verdicts govern CAD replication.

**Stability gate (gap-filled)**
- Slices per R6.
- A slice "fails" if its AUC is outside pooled OOS AUC ± 0.03.

| Outcome | Condition |
|---|---|
| PASS | 0–1 slices fail AND top-5 Jaccard ≥ 0.4 |
| FLAG | 2 slices fail, OR 0–1 fail with Jaccard < 0.4 |
| FAIL | 3 or more slices fail |

**Other fixed parameters**
- Clustering threshold \|ρ\| 0.80.
- BH-FDR at q = 0.10.
- HLZ t > 3.0.
- DSR > 0.95.
- Costs of 5 and 10 bp one-way per leg.

## Risks and mitigations
1. **Look-ahead through timing: extremum vs confirmation bar, labels crossing the cutoff, or the panel index reading future rows.** A leak would void every Stage-2 number.
   - Cheapest mitigation: the loader date-guard assert (0.3), right-censoring in A4, and the truncation test on the shifted fractal and on the per-date index before Task B starts.
   - The shuffled-label null is the backstop, not the first line.
2. **Spec ambiguities resolved after seeing results.** Today's ambiguities include barrier touch on high/low vs close, prior-extremum definition, tercile basis and null threshold. Resolving any of them after Task A output turns pre-registered gates into post-hoc ones.
   - Cheapest mitigation: the 20-minute admin answer session and the registration-sheet commit hash cited in every bundle. Any post-freeze edit is a logged new commit.
3. **Task D compute blowout on 2 vCPU / 8 GB.** The multiplier is MDA × folds × windows × the null rerun.
   - Cheapest mitigation:
     - Run Task D on USD only, on surviving primary windows only.
     - Run clustered MDA on keepers only.
     - Make CPCV opt-in and record a skip on the card.
     - Time D1 on one window first and extrapolate before launching the rest.

## Open questions
Questions marked G gate mechanical scoring and are needed before Task A freezes. The others can be answered later.

- **G1 Barrier touch:** are barriers tested on intrabar high/low or on close? How is a same-bar touch of both barriers classified? Is the barrier price `close·exp(kσ)` or `close·(1+kσ)`? The pack is silent on all three.
- **G2 Prior opposite extremum:** is it the previous opposite-type fractal at the same N, measured pre-filter or post-filter? How are consecutive same-type fractals and ties in the max/min handled? The pack is silent.
- **G3 ATR(14) construction:** Wilder smoothing or simple mean of true range? The pack is silent.
- **G4 Vol-tercile basis:** which variable defines the terciles (e.g., ATR% at confirmation), and are they cross-sectional per date or pooled? This matters because terciles pad the R6 stability slices.
- **G5 Year-split halves:** where is the split point? This also feeds R6 padding.
- **G6 Null-test threshold:** what numeric bound counts as "materially above chance" for the shuffled-label run? It is needed for the Leakage row.
- **Regime slice definition:** the pack names a "market regime" split but never defines it. It is not a gating input, so it is reported as "not run" if undefined.
- **χ² cell construction for the year test:** what is the minimum events-per-year cell, and are sparse years merged? The pack is silent.
- **Multiple-testing FLAG band:** which statistic does the t 2.0–3.0 band apply to when no new factor is claimed? The pack is silent.

## What would change this plan
- **If admin rules that Decision 15 governs STOP exclusively,** remove triggers 3–4 from the STOP list and treat those conditions as per-window drops only. This is the competing reading I rejected. I would switch if admin says the STOP-scope list was drafting error.
- **If admin rules that 3 failing slices is FLAG,** or that Jaccard below 0.4 is FAIL, update the stability row before Task A starts. This is not allowed after Task A starts.
- **If admin prefers re-specifying σ to a true 10-bar half-life** (span of about 28), this changes the label and must be decided before the freeze. I recommend against it because span=20 is the ratified parameter.
- **If the D1 timing probe projects more than about 3 days of wall time,** cut Task D to the top-5 R6 slice windows only and record the reduction on the card.
- **If the census shows a majority of windows censored or dropped at N ≥ 89,** that is the intended demotion mechanism. Proceed on the survivors, not a STOP, unless trigger 5 fires.