# D-031 — Decision-4 fractal-swing target validation (staged pipeline Task 0 → A → B–E)

**Status:** ACTIVE (admin rulings 2026-11-21; cards WI-104..110 staged in `docs/kanban/draft/`)
**Source plan:** `docs/plans/2026-11-21-fractal-swing-target-validation.md` (batch-collected 2026-11-21)
**Sprint goal:** mechanically determine whether the Decision-4 target (fractal swing 0.75×ATR(14) filter, confirmation at i+N; asymmetric 2σ/1σ triple barrier, primary vertical 21) has OOS discriminative power under the pre-registered gate ladder — USD/CAD, data ≤ 2025-08-20, hold-out and virgin windows excluded.

## Admin rulings (2026-11-21, in chat — FROZEN, cannot change after Task A starts)

Gating open questions (plan §Open questions):
- **G1 Barrier touch:** tested on intrabar high/low. Same-bar touch of both barriers → classified as stop (−1), the conservative reading. Barrier price = `close·exp(kσ)` (σ is computed on log returns).
- **G2 Prior opposite extremum:** previous opposite-type fractal at the same N, measured **pre-filter** (raw fractals). Consecutive same-type fractals → most recent prior one before i. Ties in the max/min → earliest bar.
- **G3 ATR(14):** Wilder smoothing (standard ATR).
- **G4 Vol-tercile basis:** ATR%(14) at the confirmation bar; thresholds pooled within market (time-series terciles, not cross-sectional per date).
- **G5 Year-split halves:** split at 2021-01-01 (≈ midpoint of the 2016-01 → 2025-08 usable window).
- **G6 Null-test threshold:** shuffled-label null pooled OOS AUC must stay ≤ 0.55; real-label results are void if the null exceeds it (Leakage row).

Plan's four waived ambiguities — frozen with the plan's own resolutions:
| Ambiguity | Resolution |
|---|---|
| Pre-filter median <0.5 ATR | drops that one window; STOP only if a majority of the 10 ladder windows fail |
| Decision 15 vs STOP-scope list | STOP-scope list governs STOPs; Decision 15 governs year-test granularity only |
| σ parameter | σ keeps `ewm(span=20)`; half-life corrected to ~7 bars in documentation only |
| Stability gate | 0–1 failing slices = PASS; 2 = FLAG; ≥3 = FAIL |

Non-gating items (answered later, do not block Task A): regime-slice definition → reported "not run" if still undefined; χ² minimum year-cell size → merge sparse years <10 events into a "sparse" cell (PM default, recorded in the registration sheet); FLAG-band statistic → the t 2.0–3.0 band applies to the pooled OOS AUC t-statistic when no new factor is claimed.

## Slice structure (cards)
| WI | Slice | Lock scope | Depends |
|---|---|---|---|
| WI-104 | Phase-0 freeze: registration sheet + loader date-guard + trials ledger | new `src/fractal_val/` guard+ledger modules, `reports/fractal_val/registration.md` | — |
| WI-105 | Task-0 reconciliation (five items; HORIZON=8 hash+line already PM-verified 2026-11-21) | `reports/fractal_val/recon.md` (+ small read-only script) | WI-104 |
| WI-106 | Task A event generator + label engine (synthetic tests) | `src/fractal_val/events.py`, `labels.py` | WI-104 |
| WI-107 | Task A census + mechanical drop rules + STOP check (smoke subset; full-universe = PM-owned) | `src/fractal_val/census.py`, `scripts/fractal_val_census.py` | WI-106 |
| WI-108 | Task B tear sheets (features + per-feature sheets, H ladder) | `src/fractal_val/features.py`, `tear_sheets.py` | WI-107 |
| WI-109 | Task C+D overlap map + incremental power (SFI/MDA/clustered MDA, null) | `src/fractal_val/overlap.py`, `incremental.py` | WI-108 |
| WI-110 | Task E model card + gate table (no promotion) | `src/fractal_val/model_card.py`, `scripts/fractal_val_card.py` | WI-109 |

Stage-gate: WI-107's keep/drop verdict is an in-card mechanical result; a STOP halts the chain (no later card dispatch) pending the re-registration memo. Task D compute blowout → cut to top-5 R6 slice windows per the plan's mitigation, recorded on the card.

## Correctness invariants (not budget knobs)
Data-cutoff assert `max(date) ≤ 2025-08-20` on every read (WI-104 guard, reused by all loaders); unshifted-extremum labels with confirmation-shifted publication; right-censoring at the cutoff; float32; symbol-sequential reads; n_jobs=2; PurgedWalkForwardSplit embargo = max(20, H, longest lookback); BH-FDR q=0.10 decision line (q=0.05 reported); one trials-ledger row per evaluated combination including failures. Gate layer: all cards gate_layer 1 (predictive-only; no economic-magnitude framing).
