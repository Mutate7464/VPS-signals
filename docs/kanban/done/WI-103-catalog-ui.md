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

## Execution Telemetry (surgical build, 2026-11-21)
- START_UTC: 2026-11-21T03:15:00Z
- END_UTC: 2026-11-21T03:17:35Z
- SCOPE: RESUME — single-defect fix; corrected `test_rank_ic_auc_reference_and_degenerate`
  expected Spearman IC for the step target to `pytest.approx(0.8659, abs=1e-3)` and added a
  strictly monotone target (`y = arange(100)`) assertion requiring IC `approx(1.0, abs=1e-6)`,
  preserving degenerate-case coverage. No `src/` edits.
- TEST_COMMAND: `uv run pytest tests/visualizer -q`
- TEST_RESULT: exit 0 — 144 passed in 60.78 s.
- PROJECTED_CORE_H: ~0.02 (test-only run, well under 2.5 cap).
- ACTUAL_CORE_H: ~0.02.
- NEXT_ALLOWED_RUN_UTC: n/a (no heavy run).
- STATUS: DONE | evidence: uv run pytest tests/visualizer -q -> 144 passed in 60.78s (exit 0)

## PM close-out (2026-11-21)
- **Commit:** a8bdb2c — test-only resume committed by PM after admin ratified the strike-2 test-only fix.
- **Test Status:** PASS — `uv run pytest tests/visualizer -q` → 144 passed (PM re-ran independently).
- **Index Updated:** N (no exported signature changed).
