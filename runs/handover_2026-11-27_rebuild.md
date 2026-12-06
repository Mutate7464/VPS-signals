# Handover: features rebuilt (ret1 fix, ratified store) (2026-11-27)

Read first: `config/tuning_overrides.yaml` → `phase2_rebuild_2026_11_27`.

## Status
- Features rebuilt on the raw-sequence fix. features.parquet = ratified kept set (92). Pytest 43 passed, 2 skipped.
- Dual listings: keep both; separate models per market.
- Screen NOT rerun on the rebuilt store. Phase 3 NOT started.
- Work is uncommitted. Commit only on request.

## Next steps
1. Rerun the screen (src/phase2_screen_v2.py, fwd screens) on the rebuilt store. Est. ~1.5 core-h, single job. Needs go-ahead.
2. Per-market model split: USD and CAD models, each with its own cross-section.
3. Phase 3 loader applies training_rows(df, mask) (src/quarantine.py) per market.

## Carried
- 637 special-bar figure retired.
- Survivorship out of scope.
- cmf_144 learn_include (ML sensitivity).
