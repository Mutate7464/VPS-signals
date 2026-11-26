# Phase 2 — Target list (from Phase 1 EDA)  ·  [Gate 1 → Gate 2]

Provenance: Phase 1 rev-C EDA (`reports/01_target_eda.md`, `reports/phase1_target_frontier.csv`,
`reports/phase1_pivot_scale_summary.csv`) plus a focused probe at the 70/90/120-day windows
(`src/phase2_targets_probe.py` → `data/processed/viz_prep/phase2_targets_probe.json`).
All numbers below are causal (entry at close `t`, forward window `t+1..t+H`, trailing use `<= t`;
pivots confirmed at `index+R`). Universe = 1,184 symbols, 2006-10 → 2026-10, ~20.0 yrs, 5-day weeks.

**Scope decision:** Phase 2 focuses on **70 / 90 / 120-bar windows** for the high/low check
(≈3.5 / 4.5 / 6 months). The same three lengths serve as the forward horizons `H = 70 / 90 / 120`
for the MFE/MAE targets.
**Confirmed by human (2026-11-23):** 70/90/120 are **window lengths**, *not* ± spans.
**Revised by human (2026-11-24):** pivot scales are **R = 34 / 45 / 55** for **all targets** (pivot windows 69/91/111; the middle window is 91 because R must be an integer). `target_eda.pivot_R` therefore carries 34/45/55, R=60 is out, and R=35 is out. The R=35/45/60 rows below are ad-hoc probe output (`src/phase2_targets_probe.py`) and are **historic**, not store scales — see `backlog.md` → "Alternative swing-leg store".

---

## Target A — High/low (swing-leg) targets at 70/90/120

Label every confirmed leg at each window. Supply and shape (exact, whole universe):

| window (2R+1) | R | legs | legs/yr | thin full yr | dur med (bars) | dur med (days) | \|%\| med | \|ATR\| med | \|vel_ATR\| med | path_eff med |
|---|---|---|---|---|---|---|---|---|---|---|
| 71 | 35 | 64,937 | 3,247 | 1,354 (2007) | 51 | 74 | 28.0 | 9.00 | 0.18 | 0.34 |
| 91 | 45 | 49,858 | 2,493 | 900 (2007) | 64 | 94 | 31.9 | 10.11 | 0.16 | 0.31 |
| 121 | 60 | 36,707 | 1,835 | 528 (2007) | 84 | 123 | 36.7 | 11.49 | 0.14 | 0.27 |

- **Meets the <200-trades/yr budget comfortably**: thinnest full year is **528 legs (R=60, 2007)**; R=35/45 never dip below 1,354 / 900. No thin/uncovered years.
- Monotone: wider window ⇒ fewer, longer, larger, slower legs. Up legs run ~1 bar longer than down legs.
- **Target objects:** per leg `{dir, dur_bars, pct_chg, atr_chg, vel_atr, path_eff, vol_reg, trd_reg}` at R∈{35,45,60}.
- **Action item — DONE 2026-11-24 (quant-coder):** `swing_legs.parquet` rebuilt at the confirmed scales **R = 34/45/55** (windows 69/91/111) → 1,906,159 rows, R = {3,5,8,13,21,34,45,55,89,144,233}. Supply per full year at the Phase-2 scales: min **1,426** (R=34, 2007) / **898** (R=45, 2007) / **640** (R=55, 2007); no full year below 200. Verified `conf_bar = i_end+R`, `dur_bars ≥ 1`, `path_eff ∈ [0,1]`, and zero same-direction adjacent legs at every R (`scripts/verify_wi01_swing_legs.py`). The R=35/45/60 rows above remain **historic probe output** (parked as a potential alternative store in `backlog.md`).

## Target B — Zone classes: 20% turning (top/bottom) vs middle 60% (up/down)

Causal classification per bar `t` from pivots confirmed at `t`, **20% proximity band** (`zone_prox_pct ≤ 0.20` of trailing range), R=3 confirmation. **Confirmed by human (2026-11-23): the 20% band is the active definition for now; band tuning is parked in `backlog.md`.**

| class | rule |
|---|---|
| `top_turn20` | nearest confirmed pivot is a **high**, prox ≤ 0.20 |
| `bot_turn20` | nearest confirmed pivot is a **low**, prox ≤ 0.20 |
| `mid_up` | interior of an up middle leg (last confirmed pivot = low), prox > 0.20 |
| `mid_down` | interior of a down middle leg, prox > 0.20 |
| `chop` | <1 pivot of each type confirmed (warm-up / degenerate) |

Forward medians by class (MFE / MAE in ATR; ret %):

| H | top_turn20 | bot_turn20 | mid_up | mid_down | chop |
|---|---|---|---|---|---|
| 70 | 4.79 / −3.32 (+3.2%) | 4.61 / −3.06 (+3.5%) | 4.70 / −3.18 (+3.5%) | 4.73 / −3.28 (+3.3%) | 3.81 / −2.37 (+1.2%) |
| 90 | 5.62 / −3.71 (+4.1%) | 5.37 / −3.40 (+4.5%) | 5.46 / −3.54 (+4.4%) | 5.52 / −3.65 (+4.2%) | 4.34 / −2.72 (+1.8%) |
| 120 | 6.79 / −4.20 (+5.6%) | 6.45 / −3.86 (+5.9%) | 6.50 / −4.04 (+5.6%) | 6.65 / −4.14 (+5.6%) | 4.92 / −3.20 (+2.6%) |

- **Negative result (carry forward honestly):** the 20%-turning-vs-middle-60% split does **not** separate forward MFE/MAE — the four directional classes are within ~0.3 ATR of each other at every window. Only `chop` differs (lower). ⇒ Use this classification as a **context / stratification feature**, not a standalone target gate. The real discriminator found in Phase 1 is the **heat axis** (`MAE_before_Peak`), not location.
- **Sorting the target list** (as requested): rank candidate events by *(class, then intensity)* — keep `top_turn20`/`bot_turn20` and `mid_up`/`mid_down` as four separate ledgers, sorted by forward MFE within each; `chop` is a near-empty residual (~0.4% of bars), exclude from targets.
- **Action item — MEASURED 2026-11-24 (band tuning done):** bands 5/10/20/30% compared at H=70/90/120 on the full universe (`reports/02_zone_entry_notes.md`, `reports/phase2_zone_bands.csv`). Turning share moves **6.4% → 37.7%** (5% → 30%) while per-class forward MFE/MAE medians move **<0.05 ATR** and the directional spread *shrinks* with a wider band (0.275 → 0.240 ATR at H=90). **No band separates outcomes** — the Phase-1 negative result holds at the Phase-2 horizons. **20% is retained on candidate supply (48.3% of bars in turn classes), not on separation**; 5% would give 11.5%. `chop` is 0.34–0.39% at every band. Zone classes at 0.20 were materialised in the same pass (`data/processed/interim/zone_entry_h70120/`, column `z20`), so the `excursions_ext` 5%→20% relabel is now a join, not a 7.2 GB rewrite.

## Target C — MFE / MAE frontier (H = 70/90/120)

**Hit rate** P(MFE ≥ U ATR) within H (exact, universe):

| H | U≥2 | U≥3 | U≥5 | U≥8 | U≥12 |
|---|---|---|---|---|---|
| 70 | 78.0% | 67.1% | 47.1% | 25.0% | 9.9% |
| 90 | 81.2% | 71.7% | 53.8% | 32.1% | 14.9% |
| 120 | 84.3% | 76.4% | 61.0% | 40.7% | 22.2% |

**Clean frontier** = P(MFE ≥ U **and** MAE ≥ −floor), the tradeable breakouts (share / universe ev/yr):

| H=90 | floor −1.0 | −1.5 | −2.0 | −3.0 |
|---|---|---|---|---|
| U≥3 | 16.5% | 23.7% | 30.3% | 41.7% |
| U≥5 | 15.6% | 21.9% | 27.4% | 36.0% |
| U≥8 | 11.9% | 16.0% | 19.4% | 24.2% |
| U≥12 | 6.5% | 8.4% | 10.0% | 12.0% |

(Full H=70 and H=120 matrices: `data/processed/viz_prep/phase2_targets_probe.json → frontier`.)

**Probe reproduced independently (2026-11-24):** a fresh per-symbol OHLCV build (`src/phase2_zone_entry_h70120.py`, 4,300,167 complete-window bars) returns close-entry hit rates within **0.06 pp** of every cell above — H=90: 71.69 / 53.86 / 32.18 / 14.96%. The frontier is real, not a probe artifact. The same build also carries an `open(t+1)` entry variant: median impact **−0.008 ATR MFE / −0.008 ATR MAE**, hit rates **−0.09…−0.21 pp** — close-entry optimism is immaterial at H=70/90/120 (`reports/02_zone_entry_notes.md`).

- **Recommended frontier test-point ladder** (Phase 2 label set, one per precision tier), e.g. at H=90:
  `(U≥3, −1.0)` 16.5% · `(U≥5, −1.5)` 21.9% · `(U≥8, −2.0)` 19.4% · `(U≥12, −3.0)` 12.0% — all ≫ 200/yr at universe level (13k–52k ev/yr), so the <200/yr portfolio budget is the model's Top-K job, not the label's.
- **MAE floor convention:** recommend expressing the floor in **total MAE (ATR)** for the barrier label and keeping `MAE_before_Peak` (heat) as a separate continuous **feature**, since heat — not the MAE floor — was the Phase-1 discriminator.

## Leakage / split requirements (non-negotiable)
- Forward windows use bars `> t`; all features `<= t`; pivots confirmed at `index + R`.
- Purge + embargo **≥ H bars** around overlapping label windows (`modeling.purge_bars/embargo_bars` currently 5 → set to the max window in use, i.e. **≥120** if H=120 is used).
- Time-ordered splits by year; report year-by-year OOS stability (thinnest supply years are 2007 and 2019).

---

## Other Phase-1 findings — summary for human review

1. **MWF has no edge** (MFE 2.32 vs 2.30, boundary rates equal) — demoted to a display qualifier, not a cadence.
2. **Turning zones are ~11.6% of bars** (5% proximity); the 20% band is ~48%. Turning-vs-middle location does not separate outcomes (Target B negative).
3. **Velocity is not constant** — it decays with leg length (Spearman(dur, |vel_ATR|) = −0.74; 0.94→0.30 ATR/bar). Constant ~0.5 ATR/bar only for 4–21-bar legs.
4. **Leg duration is right-skewed**: median 6 bars / 8 cal-days, mean 11.4 days, P90 22 d, P99 45 d.
5. **High-precision tier** (top ~0.09% by MFE at H=21, MFE≥22.4 ATR) = cleanest profile: median ret +31%, `MAE_pre/MFE` 0.03, `path_eff` 0.53 — the "ideal point" for frontier design.
6. **Safe-bet region** (MFE≥3 ATR & pre-peak drawdown <0.75 ATR) = 20.7% of the H=21 cell; 42.9% within the low-heat subset.
7. **Legs are straighter than excursions**: leg `path_eff` median ≈0.74 vs excursion 0.20 (H=21) / 0.06 (H=233).
8. **Supply vs the 200/yr budget**: R ≤ 55 never below 200/yr in any full year; R=233 dips under 200 in 6 years (2007–2010, 2012, 2019) — binding years **2007 and 2019**.
9. **Data caveats**: penny-price outliers inflate ATR-normalised tails (use medians; high-precision threshold excludes `mfe_atr>100`); no split/dividend or survivorship check yet; extreme |return| events flagged in Phase 0.
10. **Known minor defect**: alternating invariant holds at pivot level, but 0.40% of *emitted* R=3 legs appear same-direction (skipped leg removed); 0% at R≥144.

## Open questions for the human (Gate 1 → Phase 2)
**Decided 2026-11-23:** windows are 70/90/120 **lengths**; **20% band** is the active turning definition (tuning parked in `backlog.md`).
**Revised 2026-11-24:** pivot scale = **R 34/45/55 → windows 69/91/111, all targets** (91 confirmed); store rebuilt. 70/90/120 remain forward horizons.
1. Barrier frontier ladder — *start point; side prior = upper/MFE, confirm/deny in WI-13.*
2. Purge/embargo — *closed 2026-11-24: 120/120.*
3. Target A pivot scale — *closed 2026-11-24: R=34/45/55, built.*
4. Gating targets — *closed 2026-11-24: **A+B+C co-equal (D9 restored)**; gated BH family ≈ 2 × 3 × N_f ≤ ~1,800 tests; Target A gating requires the event-based `t1` purge.*
