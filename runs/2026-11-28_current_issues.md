# Current issues — Phase 3 execution (2026-11-28)

Objective (locked this session): confirm Phase 3 readiness, then execute the
Gate-2 multi-family benchmark on the rebuilt store.

## Readiness verdict
**CONDITIONAL — one unresolved item before execution.** All Phase-3 entry-contract
pieces are on disk and verified; the post-rebuild screen rerun is incomplete.

## Entry contract — verified on disk (2026-11-28)
| Item | State | Evidence (path, mtime) |
|---|---|---|
| Loader + tests | PASS | `src/phase3_loader.py`; `tests/test_phase3_loader.py` + `tests/test_quarantine.py` = 12 passed |
| Quarantine mask | OK | `data/processed/quarantine/features_exclusion_mask.parquet` (7.4 MB) |
| Folds | OK | `data/processed/interim/folds.json` — 10 folds, 5136 cal-days |
| Purge/embargo | OK | `config/settings.yaml` modeling.purge_bars/embargo_bars = 120 |
| Gate 2 | CLOSED | `config/tuning_overrides.yaml` → phase2_gate_close_2026_11_26 |
| Target | C grid | `lbl_o_hit_{70,90,120}_{3,5,8,12}` (open t+1); A/B NO-GO |
| Store | OK | `data/processed/features.parquet`, 2026-11-27 03:13 (2.26 GB) |
| ML stack | OK | xgboost/catboost/torch/lightgbm (config ml_stack_2026_11_26) |

## Blocker (soft) — CLEARANCE IN PROGRESS 2026-11-28 04:32 UTC
Human chose (2026-11-28): finish the 4 forward stages on the rebuilt store first.
Launched `scripts/rerun_screen_fwd_2026_11_28.sh` (bg pid 379596; log
`logs/rerun_screen_fwd_2026_11_28.log`). Resumable — skips the 54 pers npz already on disk.
Order: pers → sign → pers volctrl → sign volctrl, n_jobs/threads=2. Pers confirmed
past the old 06:37 death point (65/102 at 04:37, ~950 MB free). Est. ~1.5 core-h total;
leave ≥30 min idle after. Original defect below.

**Screen rerun after the ret1 rebuild was incomplete.**
`logs/rerun_screen_rebuilt_2026_11_27.log`, last write 2026-11-27 06:37; no
screen process alive (checked 2026-11-28).
- DONE: `phase2_screen_v2.py` (rc=0, 06:05) and `--set dropped` (rc=0, 06:22).
  C-screen survivors on the rebuilt store exist (`reports/phase2_screen_summary_v2.csv`, 06:05).
- INCOMPLETE: `phase2_screen_fwd.py pers` halted at feature 54/102 (06:37, no END/rc line);
  `sign`, `pers volctrl`, `sign volctrl` never started. Fwd CSVs still carry 11-26 mtimes.
- Impact on Phase 3: LOW. The forward screens target the NO-GO A/B families; the C-grid
  work needs only the (completed) v2 screen. Finishing them is required only if A/B is revisited.

## Caveat (not a blocker)
- `features.parquet` carries 12 non-ratified columns beyond the ratified 92 kept
  (prune_v2.json, minus rvol_55_rk55): `t1_date, wd, mwf, mkt_usd, vol_reg, trd_reg,
  rvol_hi, atr_gap, gap_day, xs_ret1, xs_heat_21, xs_cmf_21`. The config's "exactly 92"
  wording is off. Phase 3 must pass the explicit 92-list to `load_store`; never train
  on "all non-label columns". `vol_reg`/`trd_reg` = full-sample regime (drop); `xs_*`/`mkt_usd`/
  `mwf`/`wd` = calendar/cross-section metadata.
- `kept_features_ratified.json` holds 98 names sourced from the *pre-rebuild archive*
  columns — not the ratified 92. Treat as a stale snapshot; the authoritative set is
  prune_v2.json (93 kept → 92 after the rvol pair ruling).

## Phase 3 atomic steps (≤3)
1. Resolve the screen gap: either finish the 4 fwd stages (~1.5 core-h, single job,
   n_jobs=2; >24h idle since the last heavy run) OR formally park A/B as NO-GO and proceed.
2. Build the Phase-3 runner (`src/phase3_*`): loader → `training_rows(df,mask)` →
   per-market view → `fold_splits`; fit C grid starting H90 U5 (ratified priority cell).
   Baseline = regularized linear + LightGBM; score out-of-sample precision@200/yr vs base
   rate + random ranking, lift, calibration, per-year stability; checkpoint per fold.
3. Gate 2 deliverables: `reports/03_model_exploration.md` +
   `reports/viz/phase_3_model_compare.html` (Precision@K/lift, calibration, year stability,
   SHAP drivers). Pause for human: pick family + threshold; write to tuning_overrides.yaml.

## Phase 3 probe — DONE 2026-11-28 06:30 UTC
- Precondition cleared: fwd screens pers/sign/±volctrl rc=0 (mutant survives 10/10).
- Probe run (`src/phase3_probe.py`, both arms): **CONDITIONAL / borderline NO-GO**.
  Only CAD/logistic/shortlist11 meets the unratified criterion (lift 1.33, 9/10, CI [1.13,1.55]);
  pooled AUC 0.49–0.51 everywhere → no global ranking skill; GBDT lift moved 1.27→1.06 on binning change
  (not robust); `best_iter=1` on ~half the folds.
- Artifacts: `reports/03_model_exploration.md`, `reports/viz/phase_3_model_compare.html`,
  `reports/03_probe_H90U5_{shortlist,all92}.csv`. Gate 2 NOT closed.

## Decisions (human 2026-11-28) — written to config/tuning_overrides.yaml phase3_decisions_2026_11_28
1. K = 300/yr TOTAL (200 CAD + 100 USD).
2. Run the volatility control before exhausting C H90 U5 (option A).
3. Full multi-family suite approved.

## K=300 re-score + volatility control — DONE 2026-11-28 20:27
- K=300 (CAD200/USD100): still only CAD/logistic/shortlist passes raw (lift 1.33, CI [1.12,1.55]).
- **Volatility control: that cell FAILS** → lift 1.112, CI [0.90,1.29] (includes 1). No cell passes.
  → C H90 U5 tested signal is a volatility-level proxy (pre-registered interpretation).
- CSVs: `reports/03_probe_H90U5_{shortlist,all92}{,_volctrl}.csv`. Report + viz updated.
- **Full suite launched** (`scripts/run_phase3_suite.sh`, bg persist): 12-cell C grid shortlist arm +
  92-feature priority cell. Resumable. Sequence models (torch, CPU) still pending.

## Parked / carried
- 15 unmatched quarantine events (zero-volume raw bars) mapped to next feature row.
- 637 special-bar figure retired (use 658). Survivorship out of scope.
- 47 pruned 0.90–0.95 = confirm_exclude; 48 default = keep partner.
