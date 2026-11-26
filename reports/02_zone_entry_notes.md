# Phase 2 — zone bands & entry convention (working notes)

Scope: turning-band tuning (5/10/20/30%) and the next-open entry variant. Produced under
WI-02 (zone relabel at 0.20) with the WI-03 horizon set (H=70/90/120) folded in, so a single
per-symbol pass answers both questions. Run scope: `runs/2026-11-24_current_issues.md`.

## Method

- **Source:** partitioned raw OHLCV (`market=*/symbol=*.parquet`), `ok=True` rows, non-positive
  prices dropped, sorted by date. Universe = 1,184 symbols, 2006-10 → 2026-11-20.
- **Per-symbol pass:** `src/phase2_zone_entry_h70120.py` → one part per symbol in
  `data/processed/interim/zone_entry_h70120/`, with `_done.txt` resume manifest.
- **Zone:** existing causal classifier `phase1_metrics.zone_series(h, l, c, R=3, trail=20)` at bands
  **5 / 10 / 20 / 30 %**; classes `top_turn (+2)`, `bot_turn (−2)`, `mid_up (+1)`, `mid_down (−1)`,
  `chop (0)`. Pivots are used only once confirmed at `i + R ≤ t`; `zone_prox_pct` is
  band-independent (single column).
- **Forward outcomes:** window `t+1 … t+H` inclusive, H ∈ {70, 90, 120}, normalised by `atr14[t]`
  (ATR at the signal bar).
  - `mfe_c*/mae_c*` — base = `close[t]` (the convention every Phase-1/2 store uses).
  - `mfe_o*/mae_o*` — base = `open[t+1]` (tradable; the requested variant). The window still starts
    at `t+1`, so the entry bar's own high/low count after the open.
  - Rows whose forward window is incomplete (last H bars of each symbol) are NaN and excluded from
    aggregation.
- **Aggregation:** `src/phase2_zone_aggregate.py`, single column-projected pass over the parts.
  Metrics are exact medians over complete-window rows (no sampling).
- **Not covered:** survivorship/listing and split-dividend adjustment (parked); liquidity floor
  (assumed good by human ruling); shorts (long-only ladder).

## Validation performed

- Spot-checked one symbol (ABX, 4,837 bars) at four arbitrary `t` against a brute-force
  recomputation: `mfe/mae` for both entry conventions and H=90 match to 1e-6; the last H rows are
  NaN by construction (incomplete window).
- Class shares at band 20% on ABX: top 1,160 / bot 1,194 / mid_up 1,248 / mid_down 1,224 / chop 11
  (0.23% of bars) — consistent with the Phase-1 "chop ≈ 0.4%" claim.

## Results

Run: 1,162 symbol parts (22 symbols below the min-history floor → no part), **4,439,658 bar rows**,
**4,300,167 rows (96.9%)** with a complete H=120 forward window. Runtime 58 s build + 12 s aggregate.

### Independent cross-check on Target C (validates the probe *and* this build)

Close-entry hit rates here vs the ad-hoc probe in `phases/phase_2_targets.md`:

| H | U≥3 | U≥5 | U≥8 | U≥12 |
|---|---|---|---|---|
| 70 | **67.07** / 67.1 | **47.18** / 47.1 | **25.03** / 25.0 | **9.91** / 9.9 |
| 90 | **71.69** / 71.7 | **53.86** / 53.8 | **32.18** / 32.1 | **14.96** / 14.9 |
| 120 | **76.40** / 76.4 | **60.97** / 61.0 | **40.73** / 40.7 | **22.16** / 22.2 |

Agreement is ≤0.06 pp everywhere. The Phase-2 frontier is reproducible from raw OHLCV.

### Q1 — Turning band 5/10/20/30%

| band | top_turn | bot_turn | mid_up | mid_down | chop | MFE med H=90 (top / bot / mid_up / mid_down) | directional spread (H=70 / 90 / 120) |
|---|---|---|---|---|---|---|---|
| 5% | 6.4% | 5.2% | 42.1% | 46.0% | 0.39% | 5.576 / 5.300 / 5.478 / 5.469 | 0.203 / **0.275** / 0.370 |
| 10% | 13.1% | 10.7% | 36.2% | 39.7% | 0.38% | 5.577 / 5.305 / 5.478 / 5.476 | 0.203 / 0.272 / 0.374 |
| **20%** | 26.6% | 21.8% | 24.2% | 27.1% | 0.36% | 5.574 / 5.323 / 5.469 / 5.495 | 0.186 / 0.251 / 0.343 |
| 30% | 37.7% | 31.2% | 14.3% | 16.5% | 0.34% | 5.573 / 5.333 / 5.451 / 5.526 | 0.176 / **0.240** / 0.333 |

**Verdict: the band changes who is *called* turning, not what happens next.** Turning share goes
6.4% → 37.7% (5% → 30%) while per-class forward medians move by <0.05 ATR and the directional
spread *shrinks* as the band widens (0.275 → 0.240 ATR at H=90). No band separates outcomes;
this reproduces the Phase-1 negative result at the Phase-2 horizons. MAE medians are equally flat
(−3.39 … −3.65 ATR).
Consequence: keep **20%** as the operating band — chosen for *candidate supply* (48% of bars in turn
classes, which is what feeds a 200/yr Top-K screen), not for separation. Any band-scoring claim in
the report must be labelled as a supply choice. `chop` stays ~0.35–0.39% at every band and is a
near-empty residual (exclude from targets, as already ruled).

### Q2 — Entry convention: close(t) vs open(t+1)

| H | entry | MFE med | MAE med | MAE P10 | P(MFE≥3) | ≥5 | ≥8 | ≥12 |
|---|---|---|---|---|---|---|---|---|
| 70 | close | 4.694 | −3.184 | −9.238 | 67.07% | 47.18% | 25.03% | 9.91% |
| 70 | open(t+1) | 4.672 | −3.191 | −9.229 | 66.89% | 46.97% | 24.87% | 9.82% |
| 90 | close | 5.469 | −3.549 | −10.428 | 71.69% | 53.86% | 32.18% | 14.96% |
| 90 | open(t+1) | 5.447 | −3.557 | −10.425 | 71.54% | 53.69% | 32.03% | 14.86% |
| 120 | close | 6.539 | −4.019 | −11.947 | 76.40% | 60.97% | 40.73% | 22.16% |
| 120 | open(t+1) | 6.521 | −4.030 | −11.945 | 76.28% | 60.84% | 40.60% | 22.06% |

Delta (open − close): median MFE **−0.008 ATR**, median MAE **−0.008 ATR**, level hit rates **−0.09
to −0.21 pp**.

**Verdict: the feared 0.1–0.3 ATR close-entry optimism does not appear at H=70/90/120.** One day of
slippage costs ~0.8% of the median excursion and ≤0.2 pp of hit rate. So the existing stores' close
entry is *not* a material bias at these horizons; switching labels to `open(t+1)` is cheap insurance
(the columns already exist) rather than a correction. Recommendation: build WI-04/WI-05 with
`open(t+1)` as the primary and keep close-entry as the comparability baseline, since the cost is
zero now and the two differ only in the third decimal.
Caveat: this measures a *uniform* entry-day shift; it does not capture selection effects where the
screen systematically picks gap-up names — check that in Phase 3 (per-market and gap-day subsets).

## Artifacts

- Parts: `data/processed/interim/zone_entry_h70120/` (1,162 files + `_done.txt`)
- Tables: `reports/phase2_zone_bands.csv`, `reports/phase2_entry_variant.csv`
- Machine-readable: `data/processed/viz_prep/phase2_zone_entry.json`
- Code: `src/phase2_zone_entry_h70120.py` (build), `src/phase2_zone_aggregate.py` (aggregate)