# D-030 — Learning workbench: L1 target explorer + L0 feature catalog (targets ↔ features alignment)

- Opened: 2026-11-20, admin chat. Status: DRAFT.
- Purpose: personal learning + manual check of vibecoded (builder) work. NOT a gate —
  evidence-only views; no verdicts, no FDR machinery in the UI.

## 0. Admin rulings on record (chat, 2026-11-20)
- Interactive recompute IS allowed on the VPS: the lever/slider interaction must be
  fast enough to interact with (~<1s per change on a cached symbol). VPS credit
  pacing rules apply ONLY to long runs (xgboost/ML training); UI recompute is exempt.
- Overall intention: correlate (a) what events/targets are readily available with
  (b) what technical indicators say w.r.t. the target — and see what can be
  added / subtracted / modified for alignment.

## 1. Section A — Targets (L1 explorer)
- A1 Target primer (static prose/diagram): three-binary first-touch decomposition
  (b_profit / b_stop / b_hold), swing-event geometry (at-bottom / at-top), barrier
  grid k ∈ {1.5, 2.0}, h ∈ {21, 55}; L2-TB sigma profiles {1.0, 1.5, 2.0} noted as
  future lever extension. Links to D-021/D-022.
- A2 Lever panel (INTERACTIVE, live recompute): symbol selector, swing state,
  k slider, h slider, sigma (stub). Label geometry recomputed on the cached
  OHLCV panel per change; budget: ≤1 s p95 per interaction on one symbol.
- A3 Per-target readout at the current lever: class balance, event count, and the
  first-touch outcome bars for the selected symbol (live), plus manifest-level
  AUC/IC for the nearest precomputed (k, h) (from WI-040/048 manifests).

## 2. Section B — Features (catalog by intention)
- B1 Catalog table: top level = intention (entry-setup / stop-risk / exit-timing /
  volatility-state / cross-sectional context), sub-grouped by family. Columns:
  name, one-line formula, window, source module, OOF IC/AUC vs each L1 target.
- B2 Feature card: formula + window + "how to read it" prose, distribution
  histogram, event-study path plot (avg path around swing events at the current
  lever), alignment strip vs each target with FDR-survivor markers.
- B3 Toggle alignment: user switches individual features on/off and tweaks lever
  parameters; association stats (rank IC, AUC proxy) recompute live for the
  selected symbol; precomputed values shown alongside for the full universe.

## 3. Compute split (per ruling)
- Live (UI thread, per-symbol, cached): label geometry, single-symbol association
  stats, histograms. No cross-universe scans in the request path.
- Precomputed (job, ≤2.5 core-h, ML-rule-compliant): per-feature × per-target OOF
  association tables over the full universe, written to state/viz/ as parquet.

## 4. Invariants
- Evidence-only watermark; writes only under state/viz/; read-only data; float32;
  n_jobs=2; no dcc.Interval; debug=False; 1 gunicorn worker.

## 5. WI batch
- WI-101: Target primer + lever panel + live label geometry (UI + tests).
- WI-102: Catalog precompute job (association tables) + FEATURE_CATALOG.md source doc.
- WI-103: Catalog UI (B1-B3) reading the precomputed tables.
