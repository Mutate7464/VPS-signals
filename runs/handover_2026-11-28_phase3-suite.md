# Handover: Phase 3 suite (Gate 2), 2026-11-28

Read first: `reports/03_model_exploration.md` (probe + volatility-control verdict) and the viz
`reports/viz/phase_3_model_compare.html`. Config values: `config/tuning_overrides.yaml` →
`phase3_decisions_2026_11_28` (these override any plan doc).

## Status
- **Gate 2: OPEN.** Verdict so far: C H90 U5 raw signal FAILS the volatility control → volatility proxy.
- **Git:** last commit `5f981c3`; ~40 entries uncommitted (do NOT commit before the gate closes).
- **Compute: two background jobs, both resumable + persist.**
  - Raw tabular suite: `scripts/run_phase3_suite.sh` → log `logs/phase3_suite_2026_11_28.log`
    (started 2026-11-28 20:27 UTC; ~1.35 h/cell → ETA ~2026-11-29 ~10:30 UTC).
  - Controlled pass (waits for the raw suite, then runs): `scripts/run_phase3_suite_volctrl.sh`
    → log `logs/phase3_suite_volctrl_2026_11_28.log`.
- **Report server:** open the HTML viz directly, or `python -m http.server 8000` from the repo root.

## Decisions CLOSED (human 2026-11-28)
| Item | Decision | Recorded in |
|---|---|---|
| K scope | 300/yr TOTAL = 200 CAD + 100 USD | `config/tuning_overrides.yaml` → `phase3_decisions_2026_11_28.k_scope` |
| Volatility control | Run on the passing cell before exhausting C H90 U5 | same → `.volatility_control` |
| Full suite | Approved (tabular + sequence) | same → `.model_suite` |
| Screen rerun on rebuilt store | Done (v2 kept + dropped + fwd pers/sign ±volctrl) | same → `.screen_status` |

## NO-GO decisions (do not proceed without new evidence)
1. **Targets A and B:** NO-GO at the Phase-2 gate (2026-11-26); the rebuilt fwd screens reproduce it.
2. **C H90 U5 raw signals:** the one raw pass (CAD/logistic/shortlist, lift 1.334) is NO-GO as edge —
   it fails the volatility control (lift 1.112, CI [0.90,1.29]).

## Ruled-out dead ends (DO NOT REPEAT)
- **92-feature LightGBM without a row cap:** OOM-killed (rc=137) at ~2.5 M train rows on this 8 GB / no-swap
  host. Fix: `--max-train-rows 1200000` (seeded row subsample within train). Artifact: `logs/phase3_probe_2026_11_28.log`.
- **Constant-score baseline for prec@K:** `argpartition` on a constant picks an arbitrary tied block
  (baseline prec@K read 0.62 vs a 0.36 base rate). Fix: random scores (`rng.random(n)`).
- **Reading prec@K lift without AUC:** every probe cell has AUC ≈ 0.50 → the lift is tail-only, not ranking skill.

## Open decisions (ask first next session)
1. **Promote any cell?** Only if a (cell, market, family) shows raw lift CI excluding 1 **and** survives the
   controlled pass **and** AUC materially > 0.5. Recommendation: likely NO-GO for the C grid; decide after Step 3.
2. **Sequence models** (1D-CNN/TCN/GRU): class-imbalanced binary, torch is CPU-only (2 threads) — scope to a
   subsample or skip? Recommendation: skip unless a tabular cell survives the control.
3. **SHAP** is not installed → use native gain/importance as the driver proxy, or install `shap`?

## Next steps (in order)
1. **Wait for the raw suite**, then verify completeness:
   `grep -c 'phase3 suite done' logs/phase3_suite_2026_11_28.log` → `1`;
   `wc -l reports/03_suite_shortlist.csv` → ~1681 lines (12 cells × 2 markets × 10 folds × 7 models,
   ± extra rows where a test window spans two calendar years); count against `grep -c 'END .* rc=0'` in the log.
2. **Wait for the controlled pass** (`logs/phase3_suite_volctrl_2026_11_28.log`), then check
   `reports/03_suite_shortlist_volctrl.csv` and `reports/03_suite_all92_H90U5_volctrl.csv`.
3. **Analyze raw vs controlled** per (cell, market, family): mean lift, 95% bootstrap CI over folds, AUC,
   years >1. Deliverable = update `reports/03_model_exploration.md` + the viz. Pass = CI excludes 1 **and**
   AUC > 0.5 in the controlled arm. Verifier: a cell with controlled CI_lo > 1.
4. **Sequence stage** only if Step 3 leaves a survivor (or the human says run it).
5. **Close Gate 2**: record family/threshold to `config/tuning_overrides.yaml`, one commit `phase-3: <summary>`,
   then Phase 4.

## Key numbers (source in parentheses)
- CAD/logistic/shortlist, K=300: raw lift **1.334**, CI [1.12,1.55]; **control 1.112, CI [0.90,1.29]**
  (`reports/03_probe_H90U5_shortlist{,_volctrl}.csv`).
- Pooled AUC 0.49–0.52 in every probe cell (`same`).
- Suite partial (H70_3/5/8, raw, 10 folds each): lifts 1.20–1.49; **CatBoost CAD H70_8 AUC 0.562**
  (`reports/03_suite_shortlist.csv`, still growing).
- Mutation gate intact: `mut_y_*` survives 10/10 folds in every fwd screen (`reports/phase2_screen_summary_fwd_*.csv`).

## Files
- Report: `reports/03_model_exploration.md`  · Viz: `reports/viz/phase_3_model_compare.html`
- Probe CSVs: `reports/03_probe_H90U5_{shortlist,all92}{,_volctrl}.csv`
- Suite CSVs: `reports/03_suite_shortlist.csv`, `reports/03_suite_all92_H90U5.csv` (+ `_volctrl` counterparts)
- Code: `src/phase3_loader.py`, `src/phase3_probe.py`, `src/phase3_suite.py`, `src/phase3_viz.py`
- Scripts: `scripts/run_phase3_{probe,k_volctrl,suite,suite_volctrl}.sh`
- Config: `config/tuning_overrides.yaml` (phase3_decisions_2026_11_28) · Backlog: `backlog.md` (29 open bullets)
- Ledger: `runs/2026-11-28_current_issues.md`

## Notes for the next agent
- **Leak-free path is mandatory:** `src/phase3_loader.py` — `load_store → load_mask → training_rows →
  market_view → fold_splits` (purge/embargo 120). Never fit "all non-label columns" — the store carries 12
  non-ratified columns (`vol_reg`, `trd_reg`, `xs_*`, `mwf`, `wd`, `mkt_usd`, `t1_date`, `rvol_hi`, `atr_gap`, `gap_day`).
  Feature set = ratified 92 (`prune_v2.json`, minus `rvol55_rk55`) or a per-cell shortlist.
- **Join on (market, ticker, date);** per-market models with their own cross-section.
- **MWF stays display-only** unless EDA validates it.
- Compute: ~2.5 core-h (fwd screens) + ~0.5 core-h (probes) + the two suite jobs running. Leave ≥30 min idle
  after any ≥1 core-h burst. n_jobs/threads = 2 everywhere.
