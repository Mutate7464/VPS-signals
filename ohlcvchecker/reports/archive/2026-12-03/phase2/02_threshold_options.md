# Phase 2 threshold options: SCQA and selection reasoning (2026-11-25)

## S
The gate says a feature is stable across folds, but at this sample size almost any feature with a non-zero effect passes. The next step needs a shortlist that a model can use, and the shortlist rule is a choice, not a statistic.

## C
The noise ceiling is about 0.005 (max |mean IC| over controls). A gate built on significance alone passes 17–83 features per cell. U=12 cells pass most features. Effect size is the only lever that separates them.

## Q
Which combination of fold survival and effect-size floor should select the ML shortlist, per cell?

## A (recommendation)
Use **≥7 of 10 folds AND |mean IC| ≥ 0.01** per cell (option B below). It keeps 11 features in the priority cell H90 U5, and 66 in H90 U12. Use the per-cell count as the selection evidence, not a pooled count.

## Options

Pass counts from `data/processed/viz_prep/threshold_options.json` (all-row primary case; of 93 kept features).

| Cell | A: ≥7 folds, IC≥0 | B: ≥7 folds, IC≥0.005 | **C: ≥7 folds, IC≥0.01 (rec)** | D: ≥7 folds, IC≥0.015 | E: ≥7 folds, IC≥0.02 | F: ≥9 folds, IC≥0.01 | G: all 10 folds |
|---|---|---|---|---|---|---|---|
| H70 U3 | 67 | 60 | **18** | 5 | 4 | 18 | 49 |
| H70 U5 | 26 | 17 | **10** | 6 | 6 | 10 | 18 |
| H70 U8 | 70 | 68 | **54** | 25 | 11 | 51 | 59 |
| H70 U12 | 82 | 79 | **64** | 48 | 36 | 62 | 70 |
| H90 U3 | 69 | 61 | **20** | 5 | 4 | 20 | 49 |
| **H90 U5** | 38 | 28 | **11** | 6 | 4 | 10 | 27 |
| H90 U8 | 56 | 54 | **32** | 12 | 9 | 28 | 38 |
| H90 U12 | 82 | 82 | **66** | 50 | 34 | 64 | 71 |
| H120 U3 | 67 | 60 | **21** | 5 | 4 | 21 | 49 |
| H120 U5 | 43 | 39 | **14** | 5 | 4 | 13 | 30 |
| H120 U8 | 17 | 17 | **13** | 8 | 7 | 11 | 14 |
| H120 U12 | 83 | 83 | **68** | 53 | 40 | 65 | 73 |

## Reasoning for each option
- **A (IC≥0, fold gate only):** the gate as built. Passes 17–83 per cell. Not selective; rejected as a shortlist rule.
- **B (IC≥0.005):** removes the weakest effects but keeps most U=12 features. Still magnitude-thin: 0.5 pp of rank IC is small against cross-sectional noise.
- **C (IC≥0.01, 7 folds) — recommended:** trims U=12 to 64–68 and U=3 to 18–21, and keeps 11 in H90 U5. The 0.01 floor is a judgement, not a statistical threshold: a rank IC of 0.01 explains 0.01² = 0.01% of cross-sectional rank variance.
- **D/E (IC≥0.015 / 0.02):** very selective. H70 U3 and H90 U3 drop to 4–5 features. The shortlist for the priority cell becomes 4–6 features, which is thin for an ML input set. Keep as the sensitivity check, not the default.
- **F (9 folds):** nearly identical to C (11 vs 10 in H90 U5). Shows the fold rule is not the binding constraint once effect size is applied.
- **G (all 10 folds):** strictest fold rule. Gives 27 in H90 U5 without an effect floor; a fallback if the effect floor is rejected.

## Selection choice and why
- Use the **per-cell** count, not a pooled union across cells. A feature that passes only in U=12 cells mostly restates volatility; the screen tiers show this.
- **Priority cell H90 U5** is the Phase-2 probe cell and the one the 200-trades/yr budget is most likely to test. The ML shortlist starts there and widens only with a stated reason.
- **Falsifiers (what would change this):** if the 0.01 floor pushes the shortlist below ~8 features in the priority cell, lower to 0.005 and accept more features. If a shortlisted feature's sign flips in the 2026 partial test fold, drop it and record why. If special-case exclusion (sensitivity) changes the shortlist by more than 2 features, re-check before ML.

## Not decided here
- Whether IC is the right metric for a high-precision target. Precision@K at the 200/yr budget is not yet computed; it belongs in the ML stage.
- Whether to weight folds. Equal weight used.

Basis: `reports/phase2_screen_summary_v2.csv`, `data/processed/viz_prep/phase2_screen_v2.json`, `data/processed/viz_prep/threshold_options.json`. Assumption: option C is a judgement floor, not derived from the data.
