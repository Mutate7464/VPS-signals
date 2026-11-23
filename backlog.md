# OHLCVchecker — Backlog

Deferred / tuning items. None block the current gate; picked up when relevant.

## Phase 1 → 2
- **Turning-band tuning.** Active band fixed at **20%** (`target_eda.zone_band_pct = 0.20`, 2026-11-23) for the Phase-2 target work. Revisit candidate bands (5% / 10% / 30%) once the 20% band's target behaviour is measured.
- **Rebuild `excursions_ext` `zone` labels at band = 0.20.** The Phase-1 store was written with the 5% band; fold the 0.20 relabel into the Phase-2 store build (`src/phase1_target_eda_ext.py` reads `zone_band_pct` from config).
- **Strict alternation for emitted legs.** 0.40% of R=3 legs (0% at R≥144) appear same-direction because a skipped leg (zero-length / end-pivot unconfirmed in-series) leaves two same-direction neighbours adjacent. Re-compress the emitted list after filtering.
- **Next-open entry variant.** The store assumes entry at close `t` (not tradable at a signal computed on that close). Build a next-open version.
- **Liquidity floor.** `universe.min_dollar_volume` is `null` (no floor in Phase 1/2) — revisit at Phase 3 gate.
- **Split/dividend + survivorship checks.** Not yet run; raw bars show extreme |return| events flagged in the Phase-0 audit.

## Housekeeping
- **Stale Phase-1 viz scripts** still hardcode the retired `*_h250` columns and will fail: `src/phase1_viz_prep_ext.py`, `src/phase1_dashboard_build.py`, `src/phase1_viz_build_ext.py`, `src/phase1_dashboard_html.py` (superseded by `src/phase1_viz_revC*.py`). Move to `src/legacy/` or delete.
- **Host browser backend** (`hermes tools` → Browser Automation) fails to start (`libnspr4.so` missing on the VPS). Visual checks currently use a locally extracted Chromium lib set; fix properly or keep the :8811 tunnel workflow.
