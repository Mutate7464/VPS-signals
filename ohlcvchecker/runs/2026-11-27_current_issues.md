# Current issues — Phase 3 entry (2026-11-27)

Objective (locked this session): rerun the Phase-2 screen suite on the rebuilt
(ret1-fixed) features store, prep the Phase-3 loader, then commit.

## Done
- Stale screen checkpoints + outputs archived to
  `data/processed/archive/screen_pre_rebuild_2026_11_27/` (they resume automatically
  and would have silently reused pre-fix IC series).
- Phase-3 loader built: `src/phase3_loader.py` (+ `tests/test_phase3_loader.py`,
  12 passed with `tests/test_quarantine.py`). Wires mandatory `training_rows(df, mask)`,
  per-market views (USD/CAD), purged/embargoed folds from `folds.json` + `settings.modeling`.
- `scripts/rerun_screen_rebuilt.sh` runs the suite sequentially, logs to
  `logs/rerun_screen_rebuilt_2026_11_27.log`.

## In progress
- Screen suite rerun on the rebuilt store (background job):
  `phase2_screen_v2` (kept) → `--set dropped` → fwd `pers|sign` (plain + volctrl).

## Phase-3 entry contract (must hold before any fit)
1. `load_store(features, targets)` — features.parquet in file order (mask alignment).
2. `load_mask(df)` then `training_rows(df, mask)` — drop split-contaminated rows.
3. `market_view(df)` — separate USD and CAD models, own per-date cross-section.
4. `fold_splits(sub)` — purge/embargo 120 bars before val and test.
5. Feature set = ratified kept 92 (`prune_v2.json`); `cmf_144` in the ML sensitivity run only.
6. Target for the gate = C grid `lbl_o_hit_{70,90,120}_{3,5,8,12}` (open(t+1)); A/B remain NO-GO.

## Parked / carried
- 15 unmatched quarantine events (zero-volume raw bars) mapped to next feature row.
- 637 special-bar figure retired (use 658). Survivorship out of scope.
- Redundant 0.90–0.95: 47 applied `confirm_exclude`; 48 default = keep partner.
