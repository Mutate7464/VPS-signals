---
wi_id: WI-103
title: Catalog UI — feature browsing by intention + feature card + toggle alignment
status: draft
agent: surgical-builder
depends_on: [[WI-102]]
gate_layer: "0"
board_row: "Track A — design D-030"
write_files:
  - src/visualizer/views/catalog.py
  - tests/visualizer/test_catalog_view.py
  - docs/kanban/draft/WI-103.md
read_only_files:
  - state/viz/catalog/assoc.parquet
  - docs/visualizer/FEATURE_CATALOG.md
  - docs/workflow/designs/D-030-learning-workbench.md
test_command: uv run pytest tests/visualizer -q --tb=short --maxfail=1
---

## 1. Objective and invariant
Catalog view (D-030 §2 B1–B3): grouped table (intention → family), feature card
(formula, window, interpretation prose, histogram, alignment strip with FDR-survivor
markers), and a toggle panel where the user switches features on/off and tweaks
(k,h) levers with live single-symbol association recompute (≤1 s) shown alongside
the precomputed full-universe values.
- Invariants: standard visualizer rules; no cross-universe compute in the request
  path (precomputed tables only + single-symbol live stats).

## 2. I/O contract
- Read: state/viz/catalog/assoc.parquet, catalog.json, cached OHLCV/features.
- Write: nothing persisted.

## 3. Definition of Done (binary)
- [ ] Every panel feature is browsable with card + alignment strip.
- [ ] Toggle interaction recomputes single-symbol stats ≤1 s p95.
- [ ] Full suite green; view mounts via existing nav.
