# OHLCVchecker — Backlog

Deferred / tuning items. None block the current gate; picked up when relevant.

## Closed 2026-11-24 (kept for the record)
- **Target A pivot scale — CLOSED.** **R = 34/45/55 (windows 69/91/111) confirmed by human (91 bars, not 89).**
  `swing_legs.parquet` rebuilt 2026-11-24 18:45 UTC: 1,906,159 rows, R = {3,5,8,13,21,34,45,55,89,144,233}.
  Supply per full year at the Phase-2 scales: min **1,426** (R=34, 2007) / **898** (R=45, 2007) / **640** (R=55, 2007); no full year under 200.
  Verified (`scripts/verify_wi01_swing_legs.py`): `conf_bar = i_end + R` on every row, `dur_bars ≥ 1`, `path_eff ∈ [0,1]`.
  Prior store backed up at `data/processed/archive/swing_legs_pre_r45_20261124.parquet`.
- **Strict alternation for emitted legs — CLOSED by rebuild (verified, no code change).** The earlier 0.40% R=3 figure does not reproduce: same-direction adjacent legs per symbol/R = **0 at every R** in the rebuilt store (R=3 through 233). Re-open only if a future store build shows non-zero.
- **Stale Phase-1 viz scripts — CLOSED (moved).** `phase1_dashboard_build.py`, `phase1_dashboard_html.py`, `phase1_viz_build_ext.py`, `phase1_viz_prep_ext.py` → `src/legacy/`. They hardcode retired `*_h250` columns; superseded by `src/phase1_viz_revC*.py`. Nothing imports them (only a docstring mention in `phase1_viz_verify_ext.py`).
- **Phase-2 brief — DELETED at human request.** `docs/briefs/` removed. The R=35/45/60 figures it carried survive only as probe output (below).

## Phase 2 — parked, do not block
- **Alternative swing-leg store (R=35/45/60 probe) — potential store only.** `data/processed/archive/swing_legs_wi01_R35-45-60.parquet` (2,007,801 rows) + `data/processed/viz_prep/phase2_targets_probe.json`. Use only if a later gate prefers near-round windows (71/91/121) over 69/91/111.
- **Tradability (next-open entry).** All stores/labels enter at close `t`, which is not tradable at a signal computed on that close. Build an `entry = open(t+1)` variant; expect ~0.1–0.3 ATR of optimism on gap days. Human: assume the filtered list is good for now.
- **Listing issues (survivorship + split/dividend).** Not checked: delisted-name coverage and corporate-action adjustment are unverified; Phase-0 flagged extreme |return| bars. Risk is inflated MFE labels and an artifact-rich high-precision tail.
- **Liquidity floor.** Assumed acceptable: `universe.min_dollar_volume = null` (no floor) — human ruled the filtered list is already good. Revisit only if Phase-3 fills look unfillable.
- **Turning-band tuning.** Active band 20% (`target_eda.zone_band_pct`). **Measured 2026-11-24** at bands 5/10/20/30% on H=70/90/120 — see `reports/phase2_zone_bands.csv` and `reports/02_zone_entry_notes.md`. Reopen only if the 20% band's class separation is materially worse than an alternative.
- **Next-open entry variant — BUILT 2026-11-24.** `data/processed/interim/zone_entry_h70120/` carries forward MFE/MAE at H=70/90/120 for both close-entry (`mfe_c*`, existing convention) and `open(t+1)` entry (`mfe_o*`). Optimism measured in `reports/phase2_entry_variant.csv`. Remaining work: swap the label build (WI-04/WI-05) to the open variant, which is now a column choice rather than a new build.
- **`excursions_ext` zone relabel at band 0.20.** Phase-1 store still carries 0.05 labels. Owned by renumbered WI-02.
- **Barrier side prior = upper (MFE touch)**, decided 2026-11-24 (`phase2_gate1_close.q1_barrier_side_prior`). WI-13 runs confirm/deny; deny (floor-hold wins ≥7/10 folds) flips `phase2.barrier_side`. Ladder stays unlocked.

## Phase 2 — plan defects backlogged (from the 2026-11-24 middle-manager re-run)
- **Wrong index path in the source plan** (`reports/viz/index.html` at the Goal line and in WI-15; real file is `reports/index.html`). Fix the plan text; also `reports/` has no `viz/index.html`, so one index should eventually win.
- **No credit/idle checkpoint rule** in §7 of the plan: no cumulative core-h accounting, no "abort and hand back" clause, no RSS abort value applied to the new WI-03.
- **Leakage gate is pilot-only**: WI-07 tests 20 symbols; no full-run assert on 1,184 parts (dtype, NaN rate, column set vs `feature_manifest.yaml`).
- **Stale `[35,45,60]` references** in the plan (WI-06 objective, §6 preamble, §16 notation, "what would change this plan"). Must read 34/45/55.
- **Effort tables disagree** (WI column 6.33, §7 phases 6.02, stated 6.6). Restate one table after WI-03 and the D9 restore.
- **No explicit browser re-approval stop** between the dashboard/report WIs and the config-write WI, although Phase-2 is a HITL gate.
- **K scope (R2/D18)** stays per-year (200/yr averaged) — restored only on request; pooled K is a leakage-free but weak-year-hiding option.

## Housekeeping
- **Host browser backend** — FIXED 2026-11-25. Chromium at `~/.hermes/tools/chromium-1248/chrome-linux64/` lacked NSS/NSPR/ALSA libs. Copied the Ubuntu noble .so files in (no root) and wrapped `chrome` to set LD_LIBRARY_PATH (binary kept as `chrome.real`). Re-run the same extraction if a Hermes update breaks it (`apt-get download libnspr4 libnss3 libasound2t64`, `dpkg-deb -x`).

## Phase 2 gate — open items after the 2026-11-25 review
- **Precision@K at the 200/yr budget** — deferred to the ML stage (human ruling 2026-11-25).
- **Target A/B gate — RUN 2026-11-25** (`src/phase2_screen_ab.py`, `reports/phase2_screen_summary_ab.csv`). B = `lbl_o_mfe_H_3`, A = `lbl_a{R}_dir` (up leg), A with per-fold event purge. Results: B 63–69 of 93 global survivors; A 82–86 of 93. **A's IC (~0.6–0.65) is implausibly large** and is unverified: the leg direction is partly observable at t, so the label may read the current move. Needs a non-causal mutant check before any A feature is used. Not an edge claim.
- **Open(t+1) variant for A** — identical to close entry by construction (direction label does not read the entry bar). The magnitude form is not built.
- **Dropped-82 diagnostic** — run 2026-11-25 (`--set dropped --tag dropped`). The redundant candidates pass the gate at similar rates to the kept set (59–73 per cell at U=8/12). Gate survival is not incremental value; partial IC over the partner is not yet run.
- **rvol pair (rvol_34 vs rvol_55_rk55)** — |ρ| = 0.900 on the ≤2015 check; 0.908 on a random 20k-row sample of the full period. Above the prune threshold on one sample. Decision pending (visualised in `reports/viz/phase_2_gate_evidence.html`, not dropped).
- **Special-bar count** — the 637 in `reports/02_survivorship_check.md` is not reproduced. Current rule gives 658 bars / 163 symbols on both store and screen (`reports/02_special_bar_reconcile.md`). Source of 637 unknown.
- **Volatility-scale effect** — the top B features are volatility measures (yz_8, natr_34, natr_3), as in the C cells. ATR-normalised labels can make these look predictive mechanically. Needs a control check (ATR-scale-matched or rank-within-volatility-bucket) before reading it as edge.
- **`vol_reg`, `trd_reg`** — full-sample regime columns still in features.parquet, not kept. Drop on the next rebuild.

## Phase 2 — parked 2026-11-27 (from ticker reconciliation; SCQA in reports/02_open_items_scqa_2026_11_27.md)
- **[FIXED 2026-11-27] `ret1` spans removed bars (defect).** Rebuilt: one-step quantities use the raw previous session (src/phase2_features.kept_with_prev). See config phase2_rebuild_2026_11_27.
- (superseded, kept for record) `ret1` original note: features.parquet drops `ok=False` bars (7,349 in 7 sampled symbols), so `ret1` on the row after a removed bar is a multi-session return. 100 of 658 jumps affected. Count of affected rows across all ret-based features not yet measured. Fix: compute `ret1` on raw bars before filtering, or mask rows whose prior raw bar is ok=False. Touches the feature build; needs a rebuild and re-gate.
- **[DECIDED 2026-11-27] Dual-listed tickers (93).** Keep both listings; separate models per market. No dedupe.
- (superseded, kept for record) dual-listing note: 78 are the same security by return correlation > 0.9 (double-count in the per-date cross-section). 14 are different securities sharing a ticker (corr < 0.5). Median CAD/USD price ratio 0.01–19, unexplained. Options: (a) keep both, dedupe the 78; (b) keep USD only for the 78 and key the 14 collisions separately. Default: keep both.
- **[MEDIUM] 637 special-bar figure** — retired; not reproducible from any tested rule. Use 658 (features ret1).


## Phase 3 — parked at gate close 2026-12-03 (Gate 2 closed by human; verdict in reports/03_model_exploration.md)
- **[OPEN, required before any use] Mutant check on `lbl_o_hit_70_12` CAD and `lbl_o_hit_90_12` CAD.** A `mut_y_*` label-copy must score lift ≈ 1 under the suite. Not run.
- **[OPEN] Multiple-comparisons rule.** 144 comparisons per arm; 68 controlled rows pass the CI clause. Choose Bonferroni or a holdout set fixed before selection.
- **[OPEN] Holdout / forward confirmation** for `lbl_o_hit_70_12` CAD (controlled-arm CI lower bound 1.9 on linear/CatBoost). Required before GO.
- **[OPEN] AUC threshold for the go-criterion** (proposed ≥ 0.58, not ratified).
- **[OPEN] Sequence models (1D-CNN/TCN/GRU)** — not run. Recommendation: skip unless a candidate survives the mutant and holdout.
- **[OPEN] SHAP** not installed; gain importance used as proxy.
- **[NOTE] Probe LightGBM on 11 features** stopped after 1–13 trees in early probes; the suite uses fixed budgets. Treat GBDT instability as open until a robustness check is run.
