# Phase 3 — model exploration (probe + tabular suite + volatility control) — updated 2026-11-30

**Status:** probe (2026-11-28) and the full tabular suite (2026-11-29/30) are complete. The suite ran rc=0 with no
exceptions. Gate 2 is NOT closed; the verdict below is a recommendation for human review. Sequence models
(1D-CNN/TCN/GRU) and SHAP are not run. The mutant check on the candidate cell has not been run.

**Scope:** the C grid `lbl_o_hit_{70,90,120}_{3,5,8,12}` (open(t+1) hit), 12 cells × 2 markets, with the
shortlist feature arm (per-cell |IC|≥0.01 & ≥7/10 folds), plus the H90 U5 cell on the ratified 92-feature arm.
Each arm has a raw and a volatility-controlled pass. Families: random baseline, L2/L1/ElasticNet logistic,
LightGBM, XGBoost, CatBoost.

## Method (leak-free)
- Path: `src/phase3_loader.py` → `load_store → load_mask → training_rows → market_view → fold_splits`
  (purge/embargo 120; 10 folds from `data/processed/interim/folds.json`). Quarantine mask applied before any fit.
- Per-market models (USD, CAD), own cross-section. Train rows capped at 1.2 M per fold (seeded subsample).
- Metric: precision@K with **K = 300/yr total = 200 CAD + 100 USD** (human 2026-11-28; pro-rated for partial
  years). Lift = prec@K / base rate, averaged over folds. Pooled AUC beside it.
- Volatility control (`--volctrl`): every feature replaced by its rank within (date, `natr_34` quintile).
- Suite CI: 2000-draw bootstrap over the 10 fold means (computed in `src/phase3_viz.py`). The probe CI in the
  section below comes from the earlier probe run and is not directly comparable.
- Completeness: shortlist raw and controlled 1,680 rows each (12 × 2 × 10 × 7); all92 120 rows each
  (1 × 2 × 10 × 6). Zero duplicate keys, zero NaNs, zero `!` fold exceptions in either log.

## Probe (C H90 U5, 2026-11-28) — superseded by the suite, kept for the record
| arm | control | market | model | prec@K | base | lift | 95% CI | AUC |
|---|---|---|---|---|---|---|---|---|
| shortlist11 | raw | CAD | logistic | 0.371 | 0.279 | 1.334 | [1.12, 1.55] | 0.507 |
| shortlist11 | volctrl | CAD | logistic | 0.308 | 0.277 | 1.112 | [0.90, 1.29] | 0.521 |
| shortlist11 | volctrl | USD | logistic | 0.353 | 0.289 | 1.224 | [0.94, 1.61] | 0.503 |

The one raw pass fell to lift 1.11 with CI including 1.0 under the volatility control. All probe AUC values
are 0.49–0.52.

## Suite results (shortlist arm, fold-mean lift, 95% fold-bootstrap CI, AUC)

Headline cell `lbl_o_hit_70_12`, volatility-controlled:

| market | model | lift | 95% CI | AUC | folds lift>1 | raw lift (CI) |
|---|---|---|---|---|---|---|
| CAD | linear_l2 | 2.31 | [1.84, 2.76] | 0.614 | 10/10 | 1.93 [1.58, 2.27] |
| CAD | linear_en / linear_l1 | 2.33 | [1.89, 2.74] | 0.614 | 10/10 | 1.90 / 1.95 |
| CAD | xgboost | 2.17 | [1.73, 2.65] | 0.615 | 9/10 | 2.24 [1.46, 3.10] |
| CAD | lightgbm | 1.87 | [1.18, 2.64] | 0.615 | 8/10 | 1.97 [1.47, 2.57] |
| CAD | catboost | 2.27 | [1.71, 2.96] | 0.618 | 10/10 | 2.14 [1.61, 2.67] |
| USD | catboost | 2.35 | [1.63, 3.11] | 0.581 | 9/10 | 2.76 [1.51, 4.42] |
| USD | linear_l2 | 2.16 | [1.32, 3.04] | 0.575 | 7/10 | 1.65 [0.86, 2.54] |
| CAD baseline (random) | — | 1.04 | [0.87, 1.18] | 0.500 | 6/10 | — |
| USD baseline (random) | — | 1.16 | [0.97, 1.38] | 0.501 | 6/10 | — |

Observations:
- CAD 70_12 controlled lift is at or above raw for linear and CatBoost; LightGBM and XGBoost are slightly lower,
  within CI. The volatility control does not remove the lift. AUC is 0.61–0.62 across families, so this is more
  than tail-only ranking.
- The USD 70_12 lift is comparable in size but the AUC is 0.58 and the folds are less consistent. The
  USD-only fold-level results (folds >1: 7–9/10) are weaker than CAD.
- Random-baseline CIs include 1.0 on this cell, so the lift is not a base-rate artefact here.

Grid-level counts (non-baseline rows; 144 per arm for shortlist, 10 per arm for all92):

| arm | control | rows | CI_lo > 1 | max AUC |
|---|---|---|---|---|
| shortlist | raw | 144 | 59 | 0.632 |
| shortlist | volctrl | 144 | 68 | 0.618 |
| all92 (H90 U5) | raw | 10 | 0 | 0.522 |
| all92 (H90 U5) | volctrl | 10 | 3 | 0.517 |

Reading the counts: every row with CI_lo > 1 also has AUC > 0.5, so the AUC clause does not discriminate on its
own. Of the 68 controlled passing rows, 37 have AUC < 0.55 (tail-only) and 13 have AUC ≥ 0.58. The 68 are drawn
from 144 comparisons with no multiple-comparisons correction, so the count alone is not evidence of an edge.

Second cluster on the controlled arm: `lbl_o_hit_90_12` CAD, all six families, lift 1.6–2.0, CI_lo 1.2–1.6,
AUC 0.59–0.60, 8–10 of 10 folds above 1. It is weaker than 70_12 CAD but independent of it in horizon and
threshold, so it is reported as a second candidate, not a duplicate.

The H90 U5 cell on the 92-feature arm does not pass in any form: the best controlled CI_lo is 1.06 (CAD
linear, AUC 0.517).

## Go-criterion (proposed 2026-11-26, NOT ratified)
`lift > 1 in ≥7/10 folds AND bootstrap CI excludes 1.0`, plus the AUC clause from the model-expert skill.
- Applied to `lbl_o_hit_70_12` CAD in the controlled arm: passes for linear, CatBoost, XGBoost, and LightGBM
  (≥8/10 folds, CI excludes 1.0, AUC ≥0.61).
- Applied across the grid: 68 rows pass the CI clause; 37 have AUC < 0.55. The criterion as written does not
  separate skill from tail effects. The AUC clause needs a threshold (proposed: AUC ≥ 0.58) before it can be used.

## Verdict and findings (recommendation for the human, not a gate close)
1. **Candidates, not results.** Two CAD cells show consistent lift across six families and AUC ≥ 0.59 on the
   controlled arm: `lbl_o_hit_70_12` (primary; AUC 0.61–0.62, 8–10/10 folds) and `lbl_o_hit_90_12` (secondary;
   AUC 0.59–0.60, 8–10/10 folds). Both were picked after viewing the grid, so they are findings, not
   confirmations. Both must be confirmed on a holdout or forward period.
2. **Conditions before any GO on this cell:** (a) mutant check (`mut_y_*` label) on 70_12 CAD must return
   lift ≈ 1 across folds; (b) a multiple-comparisons-aware threshold (e.g., Bonferroni over 144 rows, or a
   holdout fold set fixed before selection); (c) forward confirmation.
3. **USD cells: NO-GO on current evidence.** The one USD row with AUC ≥ 0.58 is CatBoost on 70_12 (AUC 0.581,
   lift 2.35, CI_lo 1.63, 9/10 folds); the other USD rows are weaker and their CIs are wider. Rows with AUC
   0.58–0.60 that pass the CI clause are listed in the counts above and are not yet examined for family consistency.
   All other CAD cells with AUC < 0.55: NO-GO.
4. **The probe H90 U5 raw signal stays NO-GO** (volatility proxy, unchanged from 2026-11-28).
5. **The GBDT instability noted in the probe still applies.** On 70_12 CAD, LightGBM is the least stable of the
   GBDTs (CI width 1.46 vs ~0.9 for linear).

## Decision needed (Gate 2)
- Accept or reject `lbl_o_hit_70_12` CAD and `lbl_o_hit_90_12` CAD as candidates for a confirmation run.
- Choose the multiple-comparisons rule and holdout design.
- Whether to run sequence models (recommendation: skip unless the candidate survives (a)–(c)).

## What would change the verdict
- Mutant check returns lift > 1 on 70_12 CAD or 90_12 CAD → treat as a leak artefact; NO-GO on the whole grid.
- Holdout or forward lift for 70_12 CAD falls below the CI of the controlled arm → NO-GO.
- A cell in the grid with AUC ≥ 0.58 that survives the control in both markets → reopen.

## Artifacts
- Suite CSVs: `reports/03_suite_shortlist{,_volctrl}.csv`, `reports/03_suite_all92_H90U5{,_volctrl}.csv`
- Probe CSVs: `reports/03_probe_H90U5_{shortlist,all92}{,_volctrl}.csv`
- Viz: `reports/viz/phase_3_model_compare.html` (regenerated 2026-11-30 from `src/phase3_viz.py`; 8 Plotly figures)
- Code: `src/phase3_{loader,probe,suite,viz}.py`; `scripts/run_phase3_{probe,k_volctrl,suite,suite_volctrl}.sh`
- Logs: `logs/phase3_suite_2026_11_28.log`, `logs/phase3_suite_volctrl_2026_11_28.log`

**Gate 2 verdict: CONDITIONAL, on two CAD cells only.** `lbl_o_hit_70_12` CAD (primary) and `lbl_o_hit_90_12`
CAD (secondary; controlled arm) are candidates for a confirmation run, pending the mutant check and holdout
design. USD cells, the remaining CAD cells, and the H90 U5 raw signal: NO-GO on current evidence. The human decides.

*Basis: the suite CSVs above (computed 2026-11-29/30; logs show rc=0 and no exceptions); fold-bootstrap CIs
computed in `src/phase3_viz.py` (2000 draws, seed 0). Assumptions: K=300 split as ruled 2026-11-28; the
Go-criterion is proposed, not ratified. Not verified: mutant check, holdout or forward performance, and the
multiple-comparisons correction.*
