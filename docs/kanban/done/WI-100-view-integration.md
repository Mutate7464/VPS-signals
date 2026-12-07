---
wi_id: WI-100
title: View integration — mount View 1/2/3, family selector + navigation into app.py
status: draft
agent: surgical-builder
depends_on: [[WI-091]]
gate_layer: "0"
board_row: "Track A (visualizer workbench) — plan 26-W47 / design D-028; admin chat 2026-11-20 (plan-gap fix)"
write_files:
  - src/visualizer/app.py
  - tests/visualizer/test_layout.py
  - docs/kanban/draft/WI-100.md
read_only_files:
  - src/visualizer/views/v1_feature_target.py
  - src/visualizer/views/v1_family.py
  - src/visualizer/views/v2_sweep.py
  - src/visualizer/views/v3_ohlc.py
  - src/visualizer/controls.py
  - src/visualizer/kpi.py
  - src/visualizer/join.py
  - src/visualizer/loader.py
  - docs/workflow/DATA_CONTRACT.md
  - docs/plans/26-W47-visualizer-audit-workbench.md
  - docs/workflow/designs/D-028-visualizer-audit-workbench.md
test_command: uv run pytest tests/visualizer -q --tb=short --maxfail=1
---

## 1. Objective and invariant (plan-gap fix, admin chat 2026-11-20)
Mount the built view modules into the Dash app. WI-086..091 delivered tested view
modules (`views/v1_feature_target.py`, `views/v2_sweep.py`, `views/v3_ohlc.py`,
`views/v1_family.py`) plus `controls`/`kpi`/`join`, but NO plan WI owns the UI
assembly — `src/visualizer/app.py` still renders only the WI-085 scaffold, so the
served page shows no views. This card is the missing wiring step.
- Invariants: reads only via column-projected pyarrow; float32; n_jobs=2; UI server
  writes ONLY under `state/viz/`; data files opened read-only; no `dcc.Interval`;
  `debug=False`; 1 gunicorn worker. Keep the scaffold's existing elements
  (title, watermark, market dropdown, refresh/status, loader line) intact.

## 2. I/O contract and blueprint (literal)
- Edit `create_app()` in `src/visualizer/app.py`: add a navigation bar exposing the
  built views (View 1 legacy targets, View 1 family-namespace selector, View 2
  threshold sweep, View 3 OHLC drill-down), mounting each through its module's
  existing component/callback factory — do NOT duplicate view compute logic in
  app.py.
- Wire the global filter bar (`controls`) and KPI strip (`kpi`) so views consume the
  shared join index (`join.py`) through the single `VisualizerLoader`.
- Heavy view data loads lazily: only the active view reads panel columns (no
  upfront full-panel load at startup; the loader byte ledger still governs).
- New test file `tests/visualizer/test_layout.py` asserts: (a) the composed layout
  contains a nav element per view id; (b) every registered callback's Output ids
  exist in the layout tree; (c) module source still has `debug=False` and no
  `dcc.Interval` (scaffold-invariant regression guard).

## 3. Definition of Done (binary)
- [ ] `uv run python -c "from src.visualizer.app import app; print(len(app.layout.children))"` imports cleanly and the layout contains all view mounts.
- [ ] New layout test passes; full `tests/visualizer` suite green.
- [ ] No view compute logic duplicated in app.py (imports only).
- [ ] `timeout 15 uv run gunicorn --check-config src.visualizer.app:server` exits 0.

## 4. Telemetry footer (executor fills, <=3 lines)
- **Attempts:** 1/2 | **Commit:** PENDING (HEAD a1c04aab19d6c1cb755fcb901247ac1d2add568e; close commit follows) | **Status:** DONE
- **Test evidence:** `uv run pytest tests/visualizer -q --tb=short --maxfail=1` → 126 passed (45.11s)
- **DoD / notes:** import → 9 layout children; `timeout 15 uv run gunicorn --check-config src.visualizer.app:server` → exit 0; app.py 249 lines, wiring-only (build_view/figures reused), lazy per-tab join, debug=False, no dcc.Interval.
