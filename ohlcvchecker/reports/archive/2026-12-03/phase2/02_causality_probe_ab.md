# Phase 2 causality probe: Target A and Target B (2026-11-26)

Scope: top-3 features per target (6 targets, union = 10 features) from `reports/phase2_screen_summary_ab.csv`, checked on 12 seeded symbols (6 USD, 6 CAD). Script: `scripts/probe_causality_ab.py`. Output: `data/processed/interim/causality_probe_ab.json`. Log: `logs/probe_causality_ab.log`.

## Result
- **Target B: inputs and label are past-only.** PASS.
- **Target A: features are past-only; the label is not.** FAIL. A stays NO-GO.

## Probe results
| Probe | What it checks | Result |
|---|---|---|
| P1 truncation invariance | Feature at bar i unchanged when history after i is removed (3 cut points × 12 symbols × 10 features) | max abs diff 0.0 for all 10; 0 failures |
| P2 stored artifact | Recomputed feature = `features.parquet` value | 0 mismatches over 46,239 rows (9 of 10 in file; `rsi_55` is not in `features.parquet` and is merged from interim by the screen) |
| P3 Target A timing | `lbl_a{R}_dir` = direction of the latest pivot confirmed at or before t | **R34 85.7% match, R45 85.4%, R55 85.0%** (≈3.3k of 23k rows per R disagree) |
| P4 Target B definition | `lbl_o_mfe_{H}_3` recomputed from open[t+1], ATR[t-1], highs t+1..t+H | 100% match (H70 45,387; H90 45,147; H120 44,787) |

## Why A fails (P3, confirmed by diagnostic `scripts/diag_a_mismatch.py`)
`swing_legs_for_symbol` (`src/phase1_metrics.py`) compresses the full-sample pivot list with `strict_alternation`: consecutive same-type pivots keep the more extreme one. A high confirmed at bar t can therefore be superseded by a higher high confirmed later, and the leg in progress at t is then labelled as still running. Example, USD/RNG R=34: at 2015-10-06 the latest confirmed pivot is a high (20.83, idx 475, confirmed that day). The label still reads "up leg" because a higher high (25.53, idx 559) confirmed on 2016-02-05 replaces it. The label direction at t therefore depends on bars after t.

Pivot flags themselves are causal (`pivot_flags` confirms at i+R). The leak is in the compression step applied to the label.

## Caveats
- P3 measures agreement with a causal state. It does not show the IC is entirely leakage. The ~85% agreement means the A label is mostly a nowcast of the current swing direction, which is why trend features (sma_slope5, hma_slope) rank high. That nowcast is the likely source of the implausible IC ≈ 0.65. Not separately quantified.
- 12 symbols sampled. P1/P2 covered only the top-3 features per target, not the full 93-feature suite.
- P1 and P2 do not cover `xs_*` cross-sectional columns; these are not in the 93 kept set.

## Actions taken 2026-11-26
- 35 pruned features with |rho| > 0.95 set to `confirm_exclude` in `config/screen_manual_review.yaml`. 47 features in 0.90–0.95 and `cmf_144` left `pending`.
- Dropped `amihud_log10_233` and `rvol_233` (ρ > 0.95, present in `features.parquet`) from `features.parquet`: 250 → 248 columns, 4,443,416 rows unchanged. Pre-drop file hard-linked at `data/processed/archive/2026-11-26/features.parquet.pre_drop`.
- Recorded in `config/tuning_overrides.yaml` under `phase2_closeout_2026_11_26`.
- `pytest tests/test_phase2_leakage.py tests/test_screen.py`: 2 passed, 2 skipped.
- Not committed (gate still open).

## Open item found
- Kept-set/file mismatch: 3 of the 93 kept features are not in `features.parquet`: `rsi_55`, `rvol_144`, `ema_ratio_233`. The screen merges them from interim features, so results are unaffected, but `features.parquet` is not the full modelling set.
