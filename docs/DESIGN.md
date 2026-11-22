# OHLCVchecker — Design Reference (human-facing)

> Living design doc for the swing-trading screener / target-research project.
> Agent-facing rules live in `.hermes.md` and `.hermes/skills/`; this file is for humans.
> Original concept (`IDEA.md`) — a dataset-integrity checker — evolved into this
> research pipeline; integrity checking survives as the Phase 0 audit.

## Purpose
Identify swing-tradeable setups across ~1,200 US/CAD tickers (~20y daily OHLCV) by
modeling forward price excursions, then shortlist tickers/dates for human review —
NOT automated trading. Output is a research shortlist with a human gate at every phase.

## Architecture / data flow

```
~/projects/signals/data/raw_ohlcv/   (READ-ONLY upstream, market=/symbol= parquet)
        │  src/phase0_audit.py        audit + clean + float32
        ▼
data/processed/market=*/symbol=*.parquet   canonical derived store (+ audit_summary)
        │  src/phase1_target_eda.py   forward excursions (causal ATR14)
        ▼
data/processed/excursions.parquet          22.3M rows: MFE/MAE/duration/velocity
        │  src/phase2_features_labels.py   13 causal features + 3 labels
        ▼
data/processed/features_labels.parquet     4.2M rows modeling matrix
        │  Phase 3 (next)                   model families, purged year-by-year OOS
        ▼
reports/ + data/hitl_reviews.csv           shortlists → human review
```

## Phase map & gates (each phase STOPS for human review)
| Phase | Artifact | Viz | Status |
|---|---|---|---|
| 0 data audit | `reports/00_data_audit.md` | `viz/phase_0_data_audit.html` | done |
| 1 target EDA | `reports/01_target_eda.md` | `viz/phase_1_target_eda.html` | done |
| 2 features/regimes | `reports/02_features_regimes.md` | `viz/phase_2_features_regimes.html` | done |
| 3 model compare | `reports/03_*.md` | `viz/phase_3_model_compare.html` | pending |
| 4 HITL viewer | `data/hitl_reviews.csv` | `viz/phase_4_hitl_viewer.html` | pending |

## Decision log
| Gate | Decision |
|---|---|
| Gate 1 | Liquidity floor: NONE in Phase 2 — revisit at Phase 3 |
| Gate 1 | Labels: compute ALL THREE (A triple-barrier ±1.5 ATR H10; B tail ≥3 ATR H5; C velocity H10) — compare in Phase 3 |
| Gate 1 | Dashboards: plotly.js via CDN (small files, needs internet) |
| Gate 1 | Data refresh on demand (executed 2026-11-21: 1,184 symbols thru 2026-11-20) |

## Key empirical findings so far
- MWF entry cadence shows **no predictive edge** (Δ<1% at every horizon) — scheduling only.
- Excursions scale ~√horizon in ATR units → ATR-multiple barriers are the right targets.
- Short-horizon reversal vs longer-term continuation tension in the features.
- Material year-to-year regime drift → purged/embargoed year-by-year OOS required.

## Environment & operations
- Host: 2 vCPU / 8 GB / no-swap Hostinger KVM with CPU credits. `n_jobs=2`, float32,
  per-symbol iteration. Credit pacing = soft guardrail: size jobs, checkpoint, pause-and-ask.
- Python: `.venv/` (uv). Run: `.venv/bin/python src/phase<N>_*.py` from project root.
- Config: `config/settings.yaml` (all tunables; gate decisions annotated).
- Raw data is never modified; processed stores are derived copies (zstd parquet).
- Git: data dirs gitignored; commit per gate.

## Zero-leakage invariants (non-negotiable)
Features/indicators use only bars ≤ t; forward metrics use only bars > t; scalers fit
on train slice only; modeling uses purged + embargoed time splits.
