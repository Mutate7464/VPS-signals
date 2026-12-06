# Phase 1: Target EDA & Expectation Profiling  [Gate 1]

- **Inputs:** `data/processed/market=*/symbol=*.parquet` (canonical bars) and `config/tuning_overrides.yaml`.
- **Outputs:** `reports/01_target_eda.md`, `reports/phase1_*_summary*.csv`, `reports/viz/phase_1_target_eda.html`, `reports/viz/phase_1_candles_extrema.html`, `reports/viz/phase_1_duration.html`.
- **Store:** `data/processed/excursions_ext.parquet` (per `market,ticker,date,H`) + `data/processed/swing_legs.parquet` (per confirmed leg). See **Data contract** below.

## Tasks

1. **Fibonacci horizons & MWF context.** Evaluate forward horizons `H` in `[3, 5, 8, 13, 21, 34, 55, 89, 144, 233]` bars across causal volatility/trend regimes. Mon/Wed/Fri entries are reported **only as a display qualifier** for swing expectations (MWF vs Tue/Thu excursion/duration comparison) — **not** a trading cadence or hard rule. (233 replaces the previous 250.)
2. **Causal MFE/MAE & drawdown bounds.** Compute forward `MFE` (`%` and `ATR`/Yang-Zhang volatility multiples), `MAE` (`%` and `ATR`), `MAE_before_Peak` ("heat"), net return, close giveback, and bar-`H` boundary hit rates — **no look-ahead leakage** (entry close `t`, forward window `t+1..t+H`; trailing metrics use bars `<= t`).
3. **Swing legs, path shape & duration/velocity.** Profile confirmed **bottom-to-top (up)** and **top-to-bottom (down)** swing legs (`L/R` pivots stamped at confirmation bar `index + R` for leak-free labeling; reversal legs for historical EDA). Per leg: duration (bars; explicitly compare bar-13 vs bar-21 timing shifts), `%` and `ATR` change, velocity (`%` and `ATR` per bar), and path efficiency `abs(net_move) / sum(|step_move|)` to separate straight-line trends from cyclical/choppy paths.
4. **Data mix & regime splits.** Quantify **bar shares and target expectations** for **turning-point zones (`~5%`, `10%`, `20%` around tops/bottoms)** versus **directional middle legs (`~60%–80%` up/down continuation)** and **chop**, segmented by volatility, trend, **volume regimes (high/low RVOL)**, and **gap days** (`|Open_t - Close_{t-1}| / ATR`).

## Data contract (pinned interface: metrics agent → viz agent)

### `data/processed/swing_legs.parquet` — one row per confirmed leg
| Column | Type | Definition |
|---|---|---|
| `market`, `ticker` | str | — |
| `leg_id` | i32 | sequential per symbol |
| `dir` | i8 | `+1` up (bottom→top), `-1` down (top→bottom) |
| `R` | i16 | pivot window (L=R); series = `horizon_bars` (3..233) so metrics compare scale-by-scale |
| `i_start`, `i_end` | i32 | bar indices of leg endpoints |
| `date_start`, `date_end` | date32 | — |
| `conf_bar` | i32 | `i_end + R` (leak-free confirmation) |
| `dur_bars` | i16 | `i_end - i_start` |
| `pct_chg` | f32 | signed leg move, `%` |
| `atr_chg` | f32 | signed leg move in ATR14 units |
| `vel_pct`, `vel_atr` | f32 | `pct_chg / dur_bars`, `atr_chg / dur_bars` |
| `path_eff` | f32 | `abs(pct_chg) / sum(\|bar-to-bar step\|)` (price units both sides) |
| `vol_reg`, `trd_reg` | i8 | trailing regime labels at `i_end` |

### `excursions_ext.parquet` — new per-`(market,ticker,date,H)` columns (added to existing schema)
| Column | Type | Definition |
|---|---|---|
| `zone` | i8 | bar-context: `2` top turning zone, `1` up middle leg, `0` chop, `-1` down middle leg, `-2` bottom turning zone (causal, from pivots confirmed at `t`) |
| `zone_prox_pct` | f32 | distance of `Close[t]` to nearest confirmed pivot as a fraction of trailing range (drives the 5%/10%/20% proximity bands) |
| `gap_day` | i8 | `1` if `\|Open_t - Close_{t-1}\| / ATR14[t]` exceeds the configured threshold |
| `atr_gap` | f32 | `\|Open_t - Close_{t-1}\| / ATR14[t]` |
| `rvol_hi` | i8 | `1` if trailing `rvol20` is in the high bucket, else `0` |

Existing columns (`mfe_pct/atr`, `mae_pct/atr`, `dd_before_peak_atr`, `mae_before_peak_atr`, `ret_pct`, `close_giveback`, `dur_peak/dur_bottom`, `vel_*`, `path_eff`, `ft_*`, `piv*_win/conf`, `vol_reg/trd_reg`, `rvol20`, `natr14`, `yz*`, …) are unchanged, now emitted for `H` up to **233**.

## Browser visuals (rev-C, 2026-11-23)
- `phase_1_target_eda.html` — **2×2 linked dashboard**, top-level dropdowns Horizon (3..233) / Units (% vs ATR) / Regime (All, Low/High Vol, Trend dn/flat/up, RVOL hi/lo, Gap, MWF) / Heat-selectivity (All, Low-heat `MAE_pre<0.75 ATR`, High-precision `<200 ev/yr`) / Market. Panels: **A** up/down leg duration (bars) + velocity density, fib marks 8/13/21.. & horizon cap; **B** turning (`≤5/5–10/10–20%` prox) vs middle (`>20%`) zone shares with hover events/yr; **C** 2D density of MFE (ATR) vs `MAE_before_Peak` (ATR) with the safe-bet region (MFE≥3 & drawdown<0.75 ATR) outlined; **D** `path_eff` violins by regime + events/yr bars.
- `phase_1_candles_extrema.html` — 2-row synchronized page (candlestick + extrema/zones/heat + ATR; volume colored by direction). Dropdowns: episode/archetype (clean low-heat up-leg, high-heat giveback trap, 5–10% turning reversal, middle 60–80% trend leg, gap/high-RVOL spike), zone overlay (5/10/20% turning vs middle 60/80%), annotation layer (leg duration/velocity connectors, `MAE_before_Peak` floor, lagged `index+R` pivots). Range slider off (`include_plotlyjs='cdn'`).
- `phase_1_duration.html` — **leg duration & horizon-scale page**. Leg duration in **bars** and in **calendar days** (`date_start→date_end`), cumulative share within N bars, bars-to-extreme (`dur_peak`/`dur_bottom` P50/P90) across horizons, the velocity-decay curve, **event supply vs the 200-trades/yr budget per pivot scale**, and **legs-per-year by scale** (thin/uncovered years). Dropdowns: market, direction, pivot R (series = `horizon_bars`: 3,5,8,13,21,34,55,89,144,233). No MWF cadence.
- Pre-aggregated payloads in `data/processed/viz_prep/{revC,duration}/`; runners `src/phase1_viz_revC.py` (+ `_html.py`) and `src/phase1_viz_duration.py`.

## Gate 1 pause
User confirms target expectations and updates `config/tuning_overrides.yaml` before Phase 2.
