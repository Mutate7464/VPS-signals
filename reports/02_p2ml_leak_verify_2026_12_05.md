# P2-ML RUN-2 — leak verification & model evidence (2026-12-05)

**Status:** run complete and structurally valid; leak probes PASS; verdicts unchanged (still human-decided).
**Page:** `reports/viz/phase_2_p2ml_evidence.html` (serve at `127.0.0.1:8811/viz/...`).
**Scripts:** `scripts/p2ml_leak_verify.py`, `scripts/p2ml_target_probe.py`, `scripts/p2ml_picks_export.py`,
`scripts/build_p2ml_evidence_viz.py`. **JSON:** `reports/p2ml_leak_verify_2026_12_05.json`,
`reports/p2ml_target_probe_2026_12_05.json`.

## 1. Grid completeness
| stage | rows | expected | dup | degenerate |
|---|---|---|---|---|
| tune | 160 | 160 | 0 | 0 |
| wf_USD / wf_CAD | 160 / 160 | 160 | 0 | 0 |
| ext_USD / ext_CAD | 420 / 380 | 420 / 380 | 0 | 0 |

Every `(market × fold(2017–2026) × H{70,120} × family)` group present with the exact config count.

## 2. Split integrity — 40/40 (market, fold, H) cells PASS
For each cell: train/val/test positional sets **disjoint**; **chronological**; every train label-end
`t1 < val start` and every val `t1 < test start` (the event-based purge that closes the gappy-ticker
leak); purge/embargo **bar gaps ≥ H**. `n_dropped_t1` rows removed as designed. Source: `fold_splits`
with `purge=embargo=H`, `t1 = t1_H`.

## 3. Target definition (P4) — 0 mismatches
Recomputed `targets.symbol_targets()` from clean raw bars for 3 symbols × 3 horizons per market and
compared to the store: 18 checks, **0 mismatches** across `fwd_ret, tb, volreg, rvol, vnr, lvol,
dist_ext, lmfemae, meta` (max abs diff < 1e-4, no NaN disagreement).
`xs_rank_H` == within-(market,date) rank of `fwd_ret_H` exactly (Spearman = 1.0 over 40 dates/market).

## 4. Feature causality
`tests/test_phase2_leakage.py` — truncation invariance on 500 (symbol, t) pairs — passes in the
56-passed/2-skipped suite. Target-side causality (forward-window tightness, trailing-threshold
independence, t1 = bar t+N) is covered by `tests/test_p2ml_targets.py`.

## 5. Controls
| control | expectation | result |
|---|---|---|
| `control_ridge_mutant` (label copy) | IC ≈ 1 | **0.996–0.999** all cells — harness detects a leak |
| `control_ridge_shuffled` (single seed) | \|IC\| ≈ 0 | max \|IC\| 0.109 (CAD_2022_H120) |
| `control_ridge_shuffled` (50 seeds) | — | **all single-seed values inside their own null** |

Multi-seed null std is **fold-dependent: 0.017–0.060** (CAD_2022 is the widest). CAD_2022_H120's
−0.109 sits inside its null (mean +0.003, std 0.060, max \|IC\| 0.131, 30% of seeds exceed 0.06).
**Conclusion: noise, not a leak.** The flat ±0.06 band was too tight for the noisy early/small CAD folds.

## 6. `xgb_tb_bin` (was degenerate; mask bug fixed this session)
Now finite (up-vs-down, vertical dropped). But **AUC 0.44–0.65 (≈ 0.5)** — the label is barely
learnable; the high PR-AUC (up to 0.86) is class-imbalance, not edge (up-rate 0.47–0.76). Read PR-AUC
against the up-rate, never alone. Not an edge.

## 7. Caveats (not leaks, but they bound every number)
- **Survivorship:** every sampled symbol's last bar is 2026-11-20 → survivors-only universe, tails optimistic.
- **No clean holdout:** walk-forward with every year a test year; once cell/label/features were chosen
  on full-sample screens there is no untouched holdout (Phase-3 pre-condition still parked).
- **Overlapping forward windows** (adjacent rows share H bars) shrink the independent sample.
- **USD `lgb_xs` `best_iter` = 1** (no convergence) → USD signal ≈ 0; CAD > USD (as the verdict states).

## 8. Recommendation (unchanged)
Tier A (`lgb_xs` first, CAD) stands as the carry into WI-005. Nothing is promoted to a candidate;
`tb_bin` is not an edge. Verdict remains a human decision; the parked pre-conditions still gate any use.
