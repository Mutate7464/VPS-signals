# Split contamination isolation (2026-11-27)

Human direction: "remove/isolate split contamination" (handover 2026-11-26, next step 3).

## Decision
Isolate by mask, do not rewrite `features.parquet` (2.3 GB). Reversible; the store and the
quarantine list are untouched.

## Rule (src/quarantine.py: exclusion_mask)
For each quarantined split bar i of a symbol, in trading-bar order:
- exclude bar i (the split row itself);
- exclude feature rows t in [i, i+233] (lookback window contains the jump);
- exclude label rows t in [i-120, i) (forward window contains the jump).

## Result (scripts/build_quarantine_mask.py)
- Events: 97 across 34 symbols.
- Exact match to a features row: 82. Unmatched: 15.
- Unmatched events are zero-volume raw bars (volume 0, barCount 0) absent from
  `features.parquet`, verified in `projects/signals/data/raw_ohlcv`. They are mapped to the next feature row, which carries the jump in ret1. This is conservative. The cause of the absence (likely the ok=False filter) is inferred, not verified in code.
- Rows excluded: 15,211 of 4,443,416 (0.342%). Below the 97 x 355 ceiling because events cluster
  (ELE, RIO, SDE, BMNR each have several splits within months, so windows overlap).
- Mask: `data/processed/quarantine/features_exclusion_mask.parquet` (gitignored).

## Verification
- `tests/test_quarantine.py`: 5/5 (window bounds, edge clipping, symbol isolation, unsorted input, missing symbol).
- Full suite: 41 passed, 2 skipped.

## Redundancy recommendation (applied)
- 47 pruned features at |rho| 0.90-0.95 set to `confirm_exclude` in `config/screen_manual_review.yaml`:
  kept partner stays; pruned excluded from screen and model; columns retained.
- `cmf_144` stays pending (no-edge, not redundancy).
- Viz rebuilt: `reports/viz/phase_2_redundancy_review.html`, `reports/viz/phase_2_excluded_review.html`.

## Still open
- Phase 3 must call `training_rows(df, mask)` before any fit. Nothing in the Phase 3 path exists yet.
- 658 vs 163 symbol count untraced; 637 figure not reproduced; survivorship out of scope.
