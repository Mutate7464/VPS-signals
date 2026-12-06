# Handover: Phase 2 gate closed + forward Target A (2026-11-26)

Read first: `runs/2026-11-24_current_issues.md` (section "Forward Target A results"), then
`config/tuning_overrides.yaml` → `phase2_gate_close_2026_11_26`.

## Status
- Phase 2 gate CLOSED 2026-11-26 (human instruction). Verdict as in `reports/02_gate_summary.md`.
- Forward Target A built and gated: option 1 persistence, option 2 price sign, H=70/90/120.
- Phase 3 probe NOT re-run on forward targets. No ML model suite run on them.
- Git: see commit `phase-2:` below.

## Results (computed artifacts)
| Family | Target | Global survivors (of) | Own label-copy mutant | Volctrl survivors |
|---|---|---|---|---|
| persistence | lbl_fp34_70/90/120 | 88 / 77 / 50 (of 102) | 10/10 folds | 71 / 64 / 44 |
| persistence | lbl_fp45_70/90/120 | 94 / 94 / 74 | 10/10 | 92 / 83 / 53 |
| persistence | lbl_fp55_70/90/120 | 94 / 94 / 89 | 10/10 | 93 / 93 / 59 |
| sign | lbl_fs_70/90/120 | 18 / 17 / 23 (of 96) | 10/10 | 44 / 39 / 32 |

- Persistence base rate P(state_{t+H}=state_t) ≈ 0.49–0.52 (12-symbol dry run). Naive persistence is a coin flip.
- Persistence top features (volctrl): trend slopes sma_slope5_*, hma_slope_* (IC +0.04 to +0.08) and heat_* (IC −0.05 to −0.12). Heat and hma causality checked: truncation diff 0.0 (4 symbols).
- Sign top features: natr_34, yz_8, yz_144, natr_3 (IC ≈ −0.10 to −0.12 plain; −0.03 volctrl). Low-volatility ordering survives the within-bucket control.

## Reading (what it means)
- Gate sensitivity is verified: own label-copy mutant survives in every target. The gate is not blind.
- Persistence gate is non-selective (50–94 of 102 pass). Most passes are trend and heat structure, not a narrow edge. Survival does not establish predictive value. Option 1 needs a precision-at-K test to show lift over the 0.5 baseline.
- Sign gate is narrower (17–23 of 96 plain). The survivors are volatility measures. Consistent with the low-volatility anomaly, not swing-leg edge. Not verified as tradable.
- No forward target has been shown to beat its baseline in precision@200/yr. This is the missing step.

## Ruled-out dead ends
- Treating the A nowcast IC (~0.65) as edge: leaky (legacy label reads later pivots). Retired.
- Reading sign survivors as swing-leg edge: volatility factor. Not separate from B.
- Treating persistence survival count as edge: gate non-selective at 102 features.

## Next steps (for the human to choose)
1. Precision@200/yr probe on the best persistence and sign cells (per-fold lift vs base rate, bootstrap CI, random baseline). Same go criterion as the H90 U5 probe (proposal, not ratified).
2. Partial IC of persistence features over the nowcast state (controls for trend).
3. Decide whether forward A joins Phase 3 scope.

## Open items carried
- 658 vs 163 symbols count not traced. 637 figure not reproduced. Survivorship and split-dividend unverified.
- 82 redundant features still pending (default: not dropped).
- The probe go criterion is still a proposal.
