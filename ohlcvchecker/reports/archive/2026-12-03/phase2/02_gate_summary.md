# Phase 2 gate summary and Phase 3 go / no-go (2026-11-25)

Status: Phase 2 gate NOT closed. Verdict below is a recommendation for human review.

## Recommendation
**CONDITIONAL GO for a limited Phase 3 probe on the C cells, starting with H90 U5.**
**NO-GO for Target A** until the non-causal mutant check passes.
**NO-GO for Target B** until the volatility-scale control is run.

Phase 3 should not run a full model suite on A or B, and should not treat any IC here as predictive edge.

## Evidence (all from computed artifacts)
| Item | Result | Source |
|---|---|---|
| Feature set | 93 kept (prune v2), max \|rho\| 0.900 on ≤2015 check (borderline) | `reports/02_dod_checks.md` |
| Leakage DoD | Purge 120 bars, gap rule PASS all 10 folds; z20 removed; t1_date kept as A purge key | `reports/02_dod_checks.md`, `config/tuning_overrides.yaml` |
| C gate (12 cells, ratified floor) | Global survivors 17–83 per cell; priority H90 U5 = 11 features with \|IC\| ≥ 0.01 | `reports/02_threshold_options.md` |
| Redundant set (82 pruned) | Passes gate at similar rates to kept (21–74 per cell) → redundant, not weak | `data/processed/viz_prep/phase2_screen_v2_dropped.json` |
| B gate (open MFE ≥ 3 ATR, H70/90/120) | 69 / 63 / 64 of 93 global survivors; top features are volatility measures (IC ≈ −0.10) | `reports/phase2_screen_summary_ab.csv` |
| A gate (up-leg direction, event purge) | 85 / 86 / 82 of 93 survivors; **top IC ≈ 0.65, implausible, unverified** | same |
| Split-ratio audit | Tier 1 (split-type): 10 events. Tier 2 (small-integer ordinary moves): 167 | `reports/02_split_ratio_audit.md` |
| Precision@K at 200/yr | **Not computed.** This is Phase 3's first deliverable | backlog |

## Data decisions (human, 2026-11-25)
- Daily moves > 50%: kept; secondary target only.
- Survivorship: left in; universe filter assumed to be the stock-selection rule. Caveat stays in the report.
- Moves > +100%: kept.
- Penny prices: kept.
- Split ratios: tier 1 (10 events) removed from training via `config/quarantine.yaml`. Tier 2 pending review.

Discrepancy to resolve: the register says 658 events in 159 symbols; the reconcile count is 658 bars in 163 symbols (≥250 bars filter). Likely a different symbol filter, not a different event set. Not yet traced to source.

## Why not an unconditional GO
1. **A's IC is implausible** (~0.65). The leg direction is partly visible at t. Until a non-causal mutant test (a feature built from future bars, which must pass) and a control confirm the gate is not reading the current move, A has no usable evidence.
2. **B's top features are volatility measures**, the same pattern as C. ATR-normalised labels can make these look predictive mechanically. A volatility-matched control is needed before reading B as edge.
3. **The gate is not selective.** Most features pass in most cells. Effect size (|IC| ≥ 0.01) does the work, and the 0.01 floor is a judgement, not a statistic. Incremental value over partners is not tested.
4. **Precision@K is unknown.** Rank IC does not establish that a top-200/yr selection beats the base rate.
5. **Phase 2 gate not closed.** The human review of the viz pages has not been recorded.

## Conditions before the Phase 3 probe may read results
1. Human closes the Phase 2 gate (viz review, `reports/viz/phase_2_gate_evidence.html`, `phase_2_excluded_review.html`).
2. A mutant test: build a deliberately non-causal feature (reads bar t+1) and confirm the A gate flags it. Only then read the A IC.
3. Volatility control for B: rank within volatility buckets, rerun the B gate.
4. Decision on the rvol pair (keep one, or both).
5. Decision on the 82 redundant exclusions (ρ ≥ 0.95: 35 features; 0.90–0.95: 47 features).

## Proposed Phase 3 probe (scope and cost)
- Targets: C H90 U5 first; then the other C cells.
- Features: the 11-feature shortlist for H90 U5 (`reports/viz/phase_2_screen.html`, section D).
- Model: one regularised linear baseline and one GBDT (`lightgbm`, `n_jobs=2`). No sequence models yet.
- Splits: the existing 10 purged folds (`data/processed/interim/folds.json`), 120-bar purge.
- Metric: out-of-sample precision at top-200/yr, per year, against base rate and a random-ranking baseline.
- Go criterion for a second probe (proposed, needs human ratification): lift over base rate in ≥7 of 10 folds, and precision@200/yr above base rate with a bootstrap 95% interval that excludes zero.
- No-go criterion: if the baseline fails both, return to features; do not move to the model suite.
- Cost estimate: low (small feature set, linear + one GBDT). Run as a single job, checkpointed per fold. Exact core-hours to be measured.

## What would change this recommendation
- Mutant test flags nothing → A is an artifact; drop A and document.
- Mutant test flags A → A's IC is leakage; its gate evidence is void.
- Volatility control removes most B survivors → B is a volatility proxy, not a separate target.
- Probe precision@200/yr at or below base rate in most folds → no-go for ML on these features; revisit targets or features.

Basis: `reports/02_dod_checks.md`, `reports/phase2_screen_summary_v2.csv`, `reports/phase2_screen_summary_v2_dropped.csv`, `reports/phase2_screen_summary_ab.csv`, `reports/02_split_ratio_audit.md`, `config/quarantine.yaml`. Assumption: 0.01 floor and H90 U5 priority as ratified 2026-11-25.
