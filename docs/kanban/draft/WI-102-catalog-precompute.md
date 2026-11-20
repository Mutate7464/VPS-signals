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
