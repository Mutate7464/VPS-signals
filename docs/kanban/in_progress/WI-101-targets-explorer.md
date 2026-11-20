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
