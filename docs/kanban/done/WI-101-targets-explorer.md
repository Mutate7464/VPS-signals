---
wi_id: WI-101
title: Targets (L1) explorer — primer + live lever panel
status: draft
agent: surgical-builder
depends_on: [[WI-100]]
gate_layer: "0"
board_row: "Track A — design D-030"
write_files:
  - src/visualizer/views/targets_explorer.py
  - tests/visualizer/test_targets_explorer.py
  - docs/kanban/draft/WI-101.md
read_only_files:
  - src/visualizer/app.py
  - src/visualizer/loader.py
  - src/visualizer/join.py
  - docs/workflow/designs/D-030-learning-workbench.md
  - docs/workflow/designs/D-022-three-binary-first-touch.md
test_command: uv run pytest tests/visualizer -q --tb=short --maxfail=1
---

## 1. Objective and invariant
New view module (D-030 §1): (a) static target primer (three-binary first-touch
decomposition b_profit/b_stop/b_hold, swing at-bottom/at-top geometry, barrier grid
k∈{1.5,2.0} h∈{21,55}); (b) INTERACTIVE lever panel: symbol, swing state, k slider,
h slider; live label-geometry recompute on cached OHLCV, p95 ≤1 s per interaction;
(c) readout: class balance, event count, first-touch outcome distribution for the
selected symbol; manifest AUC/IC for nearest precomputed (k,h).
- Invariants: standard visualizer rules (float32, writes only under state/viz/,
  no dcc.Interval, debug=False, no compute logic duplicated — reuse D-022 geometry
  from existing label/event code where importable; if geometry is not importable,
  reimplement minimal barrier-first-touch math in src/visualizer/ with a unit test
  asserting it reproduces a small frozen case from the committed label code).

## 2. I/O contract
- Read: cached OHLCV via loader; manifests via existing schema helpers.
- Write: nothing persisted.

## 3. Definition of Done (binary)
- [ ] Lever change recomputes labels for the selected symbol ≤1 s p95 (test asserts runtime budget on a fixture symbol).
- [ ] Class balance + outcome distribution match the frozen-reproduction case.
- [ ] Full tests/visualizer suite green; view mounts via existing nav (WI-100 pattern).

## Execution Telemetry (WI-101)
- STATUS: DONE | evidence: `uv run pytest tests/visualizer -q --tb=short --maxfail=1` -> 130 passed in 50.49s
- START_UTC: 2026-11-20T23:39:21Z | END_UTC: 2026-11-20T23:41:40Z
- model: opencode/big-pickle | gate_layer: "0"
- Files: src/visualizer/views/targets_explorer.py (new, 247L), tests/visualizer/test_targets_explorer.py (new), docs/kanban/draft/WI-101.md (draft).
- Geometry: reimplemented minimal first-touch math in view module (committed label code at src/swing_bsh/events.py is outside read manifest); pinned by frozen-case test reproducing D-022 geometry (profit/stop/hold + short-side).
- DoD: p95 recompute budget asserted on 4k-bar fixture (10 reps <1s); class balance/outcome counts exact; suite green; mounts via `register(app)` (app.py untouched).
- Manifest AUC/IC: tolerant nearest-(k,h) reader over state/viz manifests; graceful n/a when absent (no committed metrics artifact read).
- Commit: PENDING (HEAD f2b85857501422b3b53f90c762e5d58a505b7d9c; close commit follows)
