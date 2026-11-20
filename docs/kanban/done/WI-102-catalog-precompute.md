---
wi_id: WI-102
title: Catalog precompute — feature×target association tables + FEATURE_CATALOG.md
status: draft
agent: surgical-builder
depends_on: [[WI-091]]
gate_layer: "0"
board_row: "Track A — design D-030"
write_files:
  - tools/visualizer/build_catalog_tables.py
  - docs/visualizer/FEATURE_CATALOG.md
  - tests/visualizer/test_catalog_tables.py
  - docs/kanban/draft/WI-102.md
read_only_files:
  - src/visualizer/loader.py
  - docs/workflow/designs/D-030-learning-workbench.md
test_command: uv run pytest tests/visualizer -q --tb=short --maxfail=1
---

## 1. Objective and invariant
Offline job (D-030 §2 precompute): per-feature × per-target OOF association tables
(rank IC + AUC proxy) over the full universe → parquet under state/viz/; plus the
source-of-truth doc `docs/visualizer/FEATURE_CATALOG.md`: per feature — name,
intention tag (entry-setup / stop-risk / exit-timing / volatility-state /
cross-sectional context), one-line formula, window, source module, "how to read
it" prose. Catalog rows must be generated FROM the doc (parsed), not hand-coded.
- Invariants: n_jobs=2, float32, column-projected reads only; job ≤2.5 core-h
  (ML credit rules apply: it is a long run); checkpointed, pausable.

## 2. I/O contract
- Read: features panel (columns via loader), manifests.
- Write: state/viz/catalog/{assoc.parquet, catalog.json}.

## 3. Definition of Done (binary)
- [ ] Association tables cover every family in the panel; spot-check 3 values against a pandas reference.
- [ ] FEATURE_CATALOG.md covers 100% of panel feature columns; doc→table consistency test passes.
- [ ] Full suite green.

## Execution Telemetry (surgical build, 2026-11-20)
- START_UTC: 2026-11-20T23:34:00Z
- END_UTC: 2026-11-20T23:43:09Z
- TEST_COMMAND: `uv run pytest tests/visualizer -q --tb=short --maxfail=1`
- TEST_RESULT: exit 0 — 138 passed (126 pre-existing + 12 new), 48.27 s foreground.
- PROJECTED_CORE_H: 1.5 (full-universe job: 2 markets × 5 targets; sized < 2.5 cap).
- ACTUAL_CORE_H: ~0.0 — only `--smoke` + fixture tests ran; full-universe precompute NOT run per WI (PM runs at close-out).
- NEXT_ALLOWED_RUN_UTC: n/a (no heavy run this session). PM: cap ≤2.5 core-h; ≥30 min idle after any ≥1 core-h burst.
- ARTIFACTS: `tools/visualizer/build_catalog_tables.py` (n_jobs=2, column-projected, float32, checkpointed, `--smoke`), `docs/visualizer/FEATURE_CATALOG.md` (89 doc-parsed rows), `tests/visualizer/test_catalog_tables.py`.
- COMMIT_SHA: 5a30727e5f15b10f725ded4c3600d5cdfa818a37
- STATUS: DONE | evidence: uv run pytest tests/visualizer -q --tb=short --maxfail=1 -> 138 passed in 48.27s (exit 0)
