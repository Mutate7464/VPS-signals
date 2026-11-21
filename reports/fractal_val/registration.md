# D-031 Stage-1 registration sheet — FROZEN (Phase 0, WI-104)

**Plan:** `docs/plans/2026-11-21-fractal-swing-target-validation.md`
**Design / rulings:** `docs/workflow/designs/D-031-fractal-swing-target-validation.md`
**Frozen:** 2026-11-21 (admin rulings in chat, same day). **Commit hash:** PENDING — cite at commit.
**Gate layer:** 1 (predictive-only; no economic-magnitude framing at this layer).

> Any edit after Task A starts = a new commit with a logged reason. Every later
> evidence bundle cites this commit hash. The four waived ambiguities and the G1–G6
> answers below are frozen pre-registered values; they may not be resolved after
> Task A output (that would turn pre-registered gates into post-hoc ones).

This sheet is the `reports/<plan>/registration.md` artifact of plan Phase 0.2. It
combines the plan's Stage-1 registration sheet with the admin's gating rulings and
the frozen ambiguity resolutions from D-031.

## Data (from plan §Stage-1 registration sheet)
- Raw parquet only.
- Reads limited to `date ≤ 2025-08-20`, enforced by assert (`src/fractal_val/guard.py`).
- Universe = all raw symbols passing the WI-017 probe for each N.
- Manifest = commit hash plus probe output.
- Markets: USD and CAD.

## Event (Decision 4 / 33)
- Swing high at bar i means `high[i] = max(high[i−N..i+N])`. Swing low is symmetric on `low`.
- Significance: |extremum − prior opposite extremum| ≥ 0.75 × ATR(14) at bar i, in absolute ATR units.
- Confirmation and every tradeable or feature timestamp is i+N. Bar i is used for labels and measurement only.
- An event is admitted only if i+N ≤ 2025-08-20.

## Label (Decision 4 / 4b / 23 / 27)
- σ = `ewm(span=20, min_periods=20).std()` of daily log returns, trailing to the confirmation bar.
- The stated "~10-day half-life" is corrected to about 7 bars: α = 2/21, so half-life = ln 0.5 / ln(19/21) ≈ 6.9. Documentation only. The parameter is unchanged.
- Barriers are side-aligned from the confirmation close: +1 = 2σ profit first, −1 = 1σ adverse first, 0 = vertical timeout.
- Primary vertical = 21 for all N. Secondary vertical = N for N ∈ {55,89,144,233}.
- **Right-censoring:** an event whose vertical would end after 2025-08-20 is excluded. Censored counts are reported per (vertical, N).
- Binary collapse for gates: +1 vs not.

## Drop rules (per window, primary vertical, pooled within market)
- Fewer than 30 events per year: dropped to diagnostic.
- Pre-filter median swing below 0.5 ATR: dropped to diagnostic.
- +5% base-rate year-homogeneity χ² with p < 0.01: excluded from the primary model and named in the report.

## Target-level STOP (STOP-scope list governs)
1. Any class above 80% pooled.
2. A majority of post-drop surviving windows fail the year test.
3. A majority of the 10 ladder windows have fewer than 30 events per year.
4. A majority of the 10 ladder windows have pre-filter median below 0.5 ATR.
5. Zero windows survive. (Gap-fill: Stage 2 has nothing to run on.)

Single-window failures never STOP.

## Pooling across markets
- Drop rules are evaluated per market. USD verdicts govern Stage 2. CAD verdicts govern CAD replication.

## Stability gate (gap-filled)
- Slices per R6.
- A slice "fails" if its AUC is outside pooled OOS AUC ± 0.03.

| Outcome | Condition |
|---|---|
| PASS | 0–1 slices fail AND top-5 Jaccard ≥ 0.4 |
| FLAG | 2 slices fail, OR 0–1 fail with Jaccard < 0.4 |
| FAIL | 3 or more slices fail |

## Other fixed parameters
- Clustering threshold |ρ| 0.80.
- BH-FDR at q = 0.10.
- HLZ t > 3.0.
- DSR > 0.95.
- Costs of 5 and 10 bp one-way per leg.

---

## Admin rulings G1–G6 (verbatim, D-031; FROZEN)
- **G1 Barrier touch:** tested on intrabar high/low. Same-bar touch of both barriers → classified as stop (−1), the conservative reading. Barrier price = `close·exp(kσ)` (σ is computed on log returns).
- **G2 Prior opposite extremum:** previous opposite-type fractal at the same N, measured **pre-filter** (raw fractals). Consecutive same-type fractals → most recent prior one before i. Ties in the max/min → earliest bar.
- **G3 ATR(14):** Wilder smoothing (standard ATR).
- **G4 Vol-tercile basis:** ATR%(14) at the confirmation bar; thresholds pooled within market (time-series terciles, not cross-sectional per date).
- **G5 Year-split halves:** split at 2021-01-01 (≈ midpoint of the 2016-01 → 2025-08 usable window).
- **G6 Null-test threshold:** shuffled-label null pooled OOS AUC must stay ≤ 0.55; real-label results are void if the null exceeds it (Leakage row).

## Four frozen ambiguity resolutions (verbatim, D-031)
| Ambiguity | Resolution |
|---|---|
| Pre-filter median <0.5 ATR | drops that one window; STOP only if a majority of the 10 ladder windows fail |
| Decision 15 vs STOP-scope list | STOP-scope list governs STOPs; Decision 15 governs year-test granularity only |
| σ parameter | σ keeps `ewm(span=20)`; half-life corrected to ~7 bars in documentation only |
| Stability gate | 0–1 failing slices = PASS; 2 = FLAG; ≥3 = FAIL |

## Non-gating PM defaults (verbatim, D-031)
Non-gating items (answered later, do not block Task A): regime-slice definition →
reported "not run" if still undefined; χ² minimum year-cell size → merge sparse
years <10 events into a "sparse" cell (PM default, recorded in the registration
sheet); FLAG-band statistic → the t 2.0–3.0 band applies to the pooled OOS AUC
t-statistic when no new factor is claimed.
