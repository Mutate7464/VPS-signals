# Handover: Phase 2 screen (written 2026-11-25, end of long session)

Purpose: continue in a fresh session without re-deriving anything. Read this first, then `reports/02_screen_brief.md`.

## Decisions in force (ratified 2026-11-25, in `config/tuning_overrides.yaml` → `phase2_screen_ratified`)
1. Feature set = prune v2, 93 kept (`data/processed/interim/prune_v2.json`). Kept count is sample-sensitive (v1 100, v2 93, earlier recheck 90).
2. Excluded elements go to manual review: `config/screen_manual_review.yaml` (83 excluded, all `pending`). Decisions: `pending | confirm_exclude | learn_include`.
3. Gate scope: 12 open(t+1) C cells gated. A and B deferred (no open variant built; NOT ratified as gated).
4. Special cases: include all rows primary; exclude-special sensitivity run.

## Proposed, NOT ratified
- Shortlist rule: per cell, ≥7/10 folds AND |mean IC| ≥ 0.01. Reasoning and options: `reports/02_threshold_options.md`. Ask the human to confirm the 0.01 floor.
- Priority cell H90 U5 (11 features pass both conditions). Ask the human to confirm.

## Key numbers
- Screen: 93 features × 12 cells × 10 folds; family 186 per cell-fold; BH q=0.10; HAC lag = H per cell.
- Pass gate (all rows): 17–83 per cell. Material (|IC|≥0.01) in H90 U5: 11, led by yz_8, natr_3, natr_34, yz_144, don_width_233.
- Special cases: symmetric difference of survivor sets ≤4 per cell.
- Gate is not selective at U=12. The effect floor does the work.

## Files
- Brief (SCQA: target, gate, special, prune): `reports/02_screen_brief.md`
- Cell glossary (SCQA per cell, base rates): `reports/02_cell_glossary.md`
- Threshold options and reasoning: `reports/02_threshold_options.md`
- Dashboard (A prunes, B correlation, C alignment grid, D verdicts, E special cases, F manual review): `reports/viz/phase_2_screen.html` (rebuild with `scripts/build_screen_viz.py`)
- Fold dashboard: `reports/viz/phase_2_folds.html` (`scripts/build_fold_viz.py`)
- Screen code: `src/phase2_screen_v2.py` (checkpoints `data/processed/interim/ic_series_v2/`); prune `scripts/phase2_prune_v2.py`; DoD checks `scripts/verify_phase2_dod.py` → `reports/02_dod_checks.md`
- Outputs: `data/processed/viz_prep/phase2_screen_v2.json`, `reports/phase2_screen_summary_v2.csv`, `data/processed/viz_prep/threshold_options.json`, `data/processed/viz_prep/cell_base_rates.json`
- Logs: `logs/phase2_screen_v2.out` (full run, pre-HAC-fix numbers in the first pass; the stats rerun 04:19 is current), `logs/phase2_screen_v2_stats.out`

## Open items (in priority order)
1. Human confirms or changes the 0.01 floor and the priority cell.
2. Human reviews the 83 excluded elements in `config/screen_manual_review.yaml` (confirm_exclude / learn_include).
3. Reconcile special-bar counts: survivorship check says 637 events in 163 symbols, screen says 658 bars with |ret1|>0.5. Not reconciled.
4. A and B: decide whether to build open(t+1) variants (`lbl_b_mfe_pre_*`, `lbl_a*`), or keep them deferred. The 2026-11-24 ruling said A+B+C co-equal; this run deviates.
5. Precision@K at the 200/yr budget is not computed. It belongs in the ML stage.
6. `features.parquet` still holds `z20` and `t1_date` (label-derived; not used by the screen). Remove on the next rebuild.
7. Dashboard not checked visually (browser backend broken: missing `libnspr4.so`). JS syntax checked with node only.
8. `reports/index.html` card text is stale; add cards for phase_2_folds and phase_2_screen.
9. Git: nothing committed this session. Project rule: commit `phase-2: <summary>` after the gate. Phase 2 gate not closed.
10. `reports/02_dod_checks.md` still shows the v1 prune FAIL. Re-run `scripts/verify_phase2_dod.py` against prune v2 to update.

## Tool and process notes
- Background jobs: use `terminal(background=true, notify=["EXIT:"])`. Foreground `&` is rejected. Foreground sleeps over 600 s are promoted to background. Stale `EXIT:` notifications re-arrive after rewrites; check the log's last line before acting.
- Tool outputs were very large this session. Start the next session with the files above, not with the chat.
- The `signals-workflow-execution` skill targets a different repo (signals). Do not use it here.
- The middle-manager skill applies: SCQA per open question, REC first, PROVISIONAL until ratified, Layer-1 is predictive-only (no economic claims).

## Next step once items 1–2 are answered
Build the ML input set: for each ratified cell, the shortlist features, then precision@K on a purged fold (K = 200/yr), per the middle-manager Layer-1 rules.
