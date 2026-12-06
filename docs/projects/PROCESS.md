# PROCESS — how to rebuild the data, features and models

Process only. Current run outputs are not kept as the source of truth. Anything generated can be rebuilt from this file plus the repos. Entry points below were confirmed to exist on 2026-12-06; the commands themselves were not re-run.

## 0. What is kept vs regenerable

| Class | Kept in place | Regenerable from |
|---|---|---|
| Raw daily OHLCV (signals) | `signals/data/raw_ohlcv/` (1,184 parquet, 178 MB) | IBKR Gateway download (Mac) |
| Canonical processed OHLCV (OHLCVchecker) | `OHLCVchecker/data/processed/market={CAD,USD}/` (1,184 parquet) | `src/phase0_audit.py` from raw |
| Live screener inputs (signals) | `signals/data/features/` (1.9 GB) | feature builders in §2 |
| Decision records and schemas | `*.json/*.yaml/*.csv/*.md` in `config/`, `data/processed/SCHEMA.md`, `interim/feature_manifest.yaml`, `interim/*.json` | in repo (kept) |
| Research bulk (archived) | `archive/2026-12-06_data-cold/` (40 GB) | this file, §2–§4 |
| Models, OOF, predictions (archived) | `archive/2026-12-06_data-cold/signals/` (5.9 GB) | `train_wi009c.py` etc. |
| Secrets and personal data | `signals/.env` (mode 600), `config/holdings.csv`. Never archived, never printed | not regenerable; keep local |

Restore any archived file by reversing its line in `archive/2026-12-06_data-inventory/moves.tsv` (src ← dst).

## 1. Raw OHLCV (signals)

- Runs on the Mac where IB Gateway is reachable. Not runnable on the VPS.
- `cd signals/IBKRDownload`
- `python build_all.py --dry-run` then `python build_all.py` (watchlist → download → sync). Use `--delta-only` for the daily update.
- Or step by step: `build_watchlist.py` → `ibkr_ingest.py --market USD|CAD|HOLDINGS` → `sync_back.py` (pushes to VPS).
- Pacing and calendar rules live in `settings.yaml` and `IBKR_Download_Optimization_Plan.md`.

## 2. Features and metadata (signals)

- Feature store `data/features/features_{market}.parquet` is the freshness spine for the screener.
- Rebuild helpers: `scripts/rebuild_targets.py`, `scripts/rebuild_wi013_metadata.py`, `scripts/build_l2_prepared.py`, `scripts/fib_event_features.py`.
- Metadata catalog: `scripts/rebuild_wi013_metadata.py` → `data/metadata_catalog_{CAD,USD}.json`.
- **Not verified in this pass:** which single script writes `features_{market}.parquet` end to end. Check before relying on the list above.

## 3. Models (signals)

- Training: `scripts/train_wi009c.py`, `scripts/train_contrastive.py`, `scripts/run_meta_label.py`, `scripts/fib_*_model.py`.
- Outputs go to `data/models/`, `data/oof_*`, `data/predictions_*_latest` and `data/train_meta_*`. All archived; regenerate, do not copy.
- Gate rule: Layer 1 (predictive, OOF AUC/IC + BH-FDR) and Layer 2 (overlay, economic) are judged separately. Do not cross-justify.

## 4. Daily screener (signals)

- `uv sync` then `uv run python scripts/wi014_screener.py --market CAD` (or USD).
- Reads `data/features/` and `data/raw_ohlcv/`. Does not read `models/` or `perfanalytics/` directly.
- Output is a shortlist for human review only. No order execution.

## 5. OHLCVchecker research pipeline

Each phase ends at a human gate (`.hermes.md`). Phase specs: `phases/phase_{0..4}.md`.

| Step | Entry point | Writes |
|---|---|---|
| 0 audit | `src/phase0_audit.py` | `data/processed/market={CAD,USD}/`, `audit_summary.parquet` |
| 1 targets/EDA | `src/phase1_metrics.py`, `src/phase1_swing_legs.py`, `src/phase1_target_eda.py` | `excursions*.parquet`, `swing_legs.parquet` |
| 2 features/labels | `src/phase2_features_labels.py`, `src/phase2_folds.py` | `features.parquet`, `interim/` |
| 3 models | `src/phase3_loader.py`, `scripts/run_phase3_suite.sh` | `reports/03_*`, `interim/` |
| P2-ML track | `scripts/write_phase2_config.py` → `scripts/p2ml_continuous.sh` (stages wf/ext, summarize) → `scripts/p2ml_leak_verify.py` | `reports/p2ml_*`, `logs/` |

- The P2-ML track reads raw bars from `~/projects/signals/data/raw_ohlcv` (read-only).
- Config: `config/settings.yaml` (paths), `config/tuning_overrides.yaml` (dated decisions; latest key `p2ml_gate_2026_12_05`).

## 6. Rules that apply to every rebuild

- Compute: `n_jobs=2`, float32 frames, no all-ticker uncompressed DataFrame. Long jobs are checkpointed and resumable.
- Credit pacing (Hostinger VPS): use `hostinger-vps-cpu-credits` skill. Pause and hand back to the human below 25% modeled balance.
- Human gate at every phase gate. Verdicts are provisional until ratified.
- No automated order execution.
- Never copy `.env` or print its contents. Keep `holdings.csv` local; do not commit it.

## 7. Environment

- Each repo has a `.venv` built with uv. The `.venv` folders have absolute paths to the old locations and must be rebuilt after a move: `uv sync` in each repo.
- Python is pinned by uv (`cpython-3.14`). Recreate, do not copy, the venv.
