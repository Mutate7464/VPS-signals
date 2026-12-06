# Handover: split isolation and redundancy recommendation applied (2026-11-27)

Read first: `reports/02_split_contamination_2026_11_27.md`, then `config/tuning_overrides.yaml` → `phase2_decisions_2026_11_27`.

## Status
- Redundancy recommendation applied (47 → confirm_exclude). cmf_144 pending.
- Split contamination isolated by mask (src/quarantine.py). 15,211 rows / 0.342% excluded.
- Phase 3 NOT started.

## Next steps
1. Phase 3 loader must call `training_rows(df, mask)` before any fit.
2. Decide whether cmf_144 stays pending or is confirmed.
3. Phase 3 precision@200/yr on the decided feature set.

## Carried
- 658 vs 163 symbol count untraced; 637 figure not reproduced; survivorship out of scope.
- Inferred, unverified: features store drops zero-volume bars (cause of 15 unmatched events).
