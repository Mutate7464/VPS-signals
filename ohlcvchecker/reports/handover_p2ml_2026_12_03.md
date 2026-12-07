# Handover — Phase 2 restart (P2-ML), 2026-12-03 (rev 2, reviewed)

Status: **Phase 2 gate OPEN. Decisions ratified (§12). Next: dispatch WI-001 (§10 runbook).** The old tuning run is superseded because of the weighting defect (R1) and the missing primary target (R3). Nothing is committed. The Phase 3 gate closed earlier today (`2579684`).

Rev 2 (review, same day): verified targets against the built store, reran pytest, and found 3 process defects and 4 gaps (section 3). Added the ML options matrix (section 6), the VPS operating procedure (section 8) and opencode work items with the Hermes PM loop (sections 9–10).

## 1. Summary

- Phase 3 closed with no cell promoted. `lbl_o_hit_70_12` CAD and `lbl_o_hit_90_12` CAD are parked as unconfirmed (`backlog.md`, `config/tuning_overrides.yaml` → `phase3_gate2_close`).
- P2-ML horizons are 70 / 90 / 120 trading bars (ratified 2026-12-03).
- Ratified 2026-12-03:
  - Triple barrier: 4 / 5 / 6 ATR14 at H = 70 / 90 / 120.
  - RVOL: window-mean forward volume > 2× trailing MA20. The max-window version is kept only as the audit column `rvol_max_N`.
- Targets are logically sound and leak-free at the per-ticker level. The built store matches the ratified widths (section 4).
- The one completed fit scored worse than the prior (val logloss 1.060 vs 1.018). **Most of that gap is the |R| sample weighting, not missing skill** (R1). Treat it as uninformative.
- The tests pass: 55 passed, 2 skipped, rerun 2026-12-03 after the barrier and RVOL edits (134 s).

## 2. Decisions and their basis

| Decision | Value | Status / basis |
|---|---|---|
| Horizons | 70, 90, 120 bars | Ratified 2026-12-03 |
| Triple barrier | 4 / 5 / 6 ATR (H70 / H90 / H120) | Ratified. H90 is now measured: USD 33/17/50 % down/vert/up (section 4) |
| RVOL | window-mean vs 2× MA20 | Ratified. Max-window fires on 82–95% of rows |
| Cross-section | per (market, date), 30/40/30 | DEFAULT (attachment) |
| Models per market | USD and CAD separate | Ratified 2026-11-27 |
| Compute | n_jobs=2, float32, train cap 1.2M rows | Host rules |
| Purge = embargo | 120 bars (all horizons) | DEFAULT. See R4 |

Not separately ratified (DEFAULT in `config/settings.yaml` → `phase2_ml`): `atr_window` 14, `sigma_window` 20, `vol_ref_window` 60, `vol_regime_q` 0.75, `rvol_window` 20, `winsor` [0.01, 0.99], meta rule SMA10 crossing above SMA50, `meta_cost` 0.

## 3. Review findings (2026-12-03, verified by tool output)

| # | Severity | Finding | Evidence | Fix |
|---|---|---|---|---|
| R1 | **High (blocks tuning)** | The classifiers are trained with weight = \|fwd_ret\|, but they are scored with unweighted logloss against an unweighted prior. The weighting shifts the class mix the model learns. Vertical (tb=0) rows have small \|R\|, so they are down-weighted. | USD train (to mid-2017), H70, tb down/vert/up: unweighted 36.1/13.5/50.4 %, weighted 35.2/**6.2**/58.5 %. On 2018 val, the weighted prior alone scores logloss 1.039 vs 0.997 for the unweighted prior. That is about the whole 0.04 gap seen in the fit. The same weighting doubles the RVOL positive rate (2.6% → 4.9%) and raises volreg from 38% to 42%. | WI-001: train unweighted by default. Keep \|R\| weighting only as an explicit variant that is scored with weighted metrics against a weighted prior. |
| R2 | Medium | Every config writes test metrics to the JSONL. The docstring says test is reported for the selected config only. This invites test-set peeking at selection time. | `src/phase2_ml_tune.py` `emit()` stores `test` for every fit | WI-001: keep test in the JSONL, but the summary step must select on val and print test for the selected config only. |
| R3 | Medium | Cross-sectional targets (`xs_rank_H`, `qb_H`) are named as primary (because they remove market beta), but no model in the grid uses them. They are loaded and then ignored. | `load_targets()` vs `run_job()` | WI-002: add `ridge_xs` and `lgb_xs` (regression on `xs_rank_H`), scored by daily IC and top-K precision. |
| R4 | Medium | Purge and embargo are fixed at 120 *market-calendar* bars for every horizon. (a) At H70 this removes 50 more bars of val than needed: val 2018 is only about Jan–mid-Jul, so Q4 2018 is never validated (n_val 78k vs n_test 159k). (b) Purge counts market dates, but labels count each ticker's own bars. Gappy tickers can see past the purge. | Rows whose N-bar forward window spans more than N×1.4+14 calendar days: USD 6.9k (H70) / 8.6k (H120), out of 2.98M rows. CAD 39k / 61k out of 1.46M (2.7% / 4.1%; illiquid names and preferreds) | WI-003: purge rows by each label's actual end date (t1 = date of bar t+N): drop a training row if t1 ≥ val start. Optionally set purge = H. |
| R5 | Low | `src/targets.py` docstring still describes `rvol_N` as max-window. The code is correct (mode `mean`). | lines 18–19 | WI-001 (one-line edit) |
| R6 | Low | Baselines are missing. Volatility clustering makes `volreg` and `rvol` partly predictable from trailing vol and volume alone. Without a one-feature baseline, a good PR-AUC proves nothing. | grid in section 7 | WI-002: add a trailing-stat baseline per binary target (trailing 20-bar std percentile; trailing RVOL) |
| R7 | Low | Metrics do not follow the project rule: selectivity < 200 trades/yr, so precision@K must sit beside AUC. Only top-decile precision is computed. | `fit_xgb_bin` | WI-002: add per-day top-K precision/return for K giving ≈200 picks/yr per market |

Checked and OK: forward windows read t+1..t+N only; trailing stats read bars ≤ t only; the same-bar double barrier hit counts as −1 (conservative); the cross-section is computed per (market, date) after the forward returns; winsor and Ridge scaling use train data only; the mutant and shuffled controls are wired correctly. Val→test is purged the same way as train→val (`phase3_loader.fold_splits`). RVOL positives are not concentrated: the top 10 tickers hold 7.7% (USD) and 8.3% (CAD) of positives, so the label is not split-driven. The LightGBM `eval_set` deprecation warning is harmless.

## 4. Targets: logic and data alignment

All targets are in `src/targets.py`. Per-ticker forward windows read t+1..t+N. Thresholds read bars ≤ t.

| Column | Definition | Sanity vs data |
|---|---|---|
| `fwd_ret_N` | close[t+N]/close[t] − 1 | Up-share 60–62%. **Survivors-only universe** (`reports/02_survivorship_check.md`: 0 delisted names), so raw direction is biased up and learns beta |
| `xs_rank_N`, `qb_N` | percentile rank of fwd_ret_N per (market, date); +1 top 30%, −1 bottom 30% | Beta-neutral. Boundary ties about 950 per horizon (negligible) |
| `dist_ext_N` | (close_t − min low) / (max high − min low) over t+1..t+N, clipped to [0,1] | **Low value = good entry** (close sits near the bottom of the forward range). Document this sign in the gate report |
| `lvol_N` | log std of forward daily log returns | Continuous; not modeled yet |
| `volreg_N` | 1 if forward std > 75th pct of trailing 60-bar std | Base rate 38–42% (> 25%). Expected: the threshold is a local quantile of a slow-moving std, and the forward window is 70–120 bars long. It reads as "forward vol rises above recent". Year-to-year swing is 5–75% |
| `rvol_N` | 1 if mean forward volume > 2× MA20 at t | USD 3.2%, CAD 7.7% at H70. Rare but spread across 749/761 and 412/413 tickers |
| `tb_N` | first touch of ±k·ATR14_t; 0 at expiry | Built store, down/vert/up %: USD H70 36/12/52, H90 33/17/50, H120 31/19/51; CAD H70 35/15/50, H90 31/20/49, H120 29/22/49. Vertical share rises with H as intended. Random-walk check: k·ATR ≈ 0.55–0.7×√N·σ, so a 10–20% vertical share is the expected range |
| `vnr_N` | fwd_ret_N / sigma20_t | Unit-free score for the daily IC |
| `lmfemae_N` | log(MFE/MAE), floors 1e-4 | Not modeled yet |
| `meta_N` | on SMA10↑SMA50 fire bars: 1 if fwd_ret_N > 0 | 38.7k USD / 18.6k CAD rows, about 59–62% wins (the survivorship bias inflates this) |

Effective N (rows / H): USD 41.8k / 32.4k / 24.1k; CAD 20.5k / 15.8k / 11.8k at H 70 / 90 / 120. Regime risk is still the main data risk: the H70 up-share by year ranges 32–79%. Full tables: `reports/p2ml_dataset_audit_2026_12_03.md`. That audit's "4 ATR at H120" and "6 ATR at H70" rows were exploratory and are superseded by the ratified widths above.

## 5. Files

| Path | Purpose |
|---|---|
| `config/settings.yaml` → `phase2_ml` | horizons, barriers, rvol mode, winsor, smoke, model defaults |
| `src/targets.py` | target generators |
| `src/phase2_ml_build.py` | target store builder (resumable; per-symbol + xs pass, about 80 s) |
| `data/processed/interim/p2ml/targets/market=M/symbol=T.parquet`, `xs_{USD,CAD}.parquet` | target store (1,174 symbols; 10 short-history symbols skipped). Built 03:20, after the settings edit at 03:19 |
| `src/phase2_ml_tune.py` | tuning run (resumable JSONL). **Needs WI-001..003 before resuming** |
| `reports/p2ml_tune_2026_12_03.jsonl` | 1 fit (weighted; superseded once WI-001 lands, move to `reports/archive/`) |
| `src/phase2_ml_smoke.py`, `reports/p2ml_smoke_2026_12_03.md` | **stale** (uses 2 ATR and max-window RVOL). Do not cite |
| `scripts/p2ml_dataset_audit.py`, `reports/p2ml_dataset_audit_2026_12_03.{md,json}` | dataset audit |
| `scripts/p2ml_memprobe.py` → `reports/p2ml_memprobe_2026_12_03.json` | memory probes (peak RSS 3.9 GB with USD features loaded) |
| `tests/test_p2ml_targets.py` | 5 leakage and brute-force tests |
| `logs/p2ml_*_2026_12_03.log` | run logs |

## 6. ML options matrix

| Target | Model(s) | Primary metric | Baseline it must beat | Status |
|---|---|---|---|---|
| `tb_H` 3-class | LightGBM multiclass | val logloss vs **unweighted** train prior; macro AUC | class prior | in grid (fix R1) |
| `tb_H` binary up-vs-down (drop vertical) | LightGBM binary | logloss vs prior, AUC, precision@K | prior | **option**: use if the 3-class model stays at the prior |
| `volreg_H` | XGBoost binary | PR-AUC, precision@K | trailing-vol percentile (one feature) | in grid; baseline missing (R6) |
| `rvol_H` | XGBoost binary | PR-AUC, precision@K | trailing RVOL (one feature) | in grid; baseline missing (R6) |
| `vnr_H` | Ridge (α grid), LightGBM Huber | mean daily IC | 0 (shuffled control) | in grid |
| `xs_rank_H` / `qb_H` | Ridge, LightGBM regression (LambdaRank optional later) | mean daily IC, top-K spread | 0 | **missing (R3)**. The primary target |
| `lvol_H` | Ridge / LightGBM regression | daily IC, R² vs trailing vol | trailing log vol | option (cheap) |
| `dist_ext_H`, `lmfemae_H` | Ridge / LightGBM regression | daily IC | 0 | option, after the gate |
| `meta_H` | LightGBM binary (USD only) | precision vs base win rate | base rate | option. CAD is underpowered (18.6k rows) |
| Controls | label-copy mutant (IC ≈ 1), shuffled target (IC ≈ 0) | sanity | — | in grid |

Recommended first pass (Gate input): `tb` (unweighted), `volreg` + baseline, `rvol` + baseline, `vnr` ridge, `xs_rank` ridge + LightGBM, and the controls. Defer `lvol`, `dist_ext`, `lmfemae` and `meta` until one primary target shows val skill.

## 7. Tuning protocol (after WI-001..003)

Folds come from `data/processed/interim/folds.json` via `phase3_loader.fold_splits`. The quarantine mask is applied (`quarantine.training_rows`). Tuning folds: 2019 (train to 2017-12-31, val 2018, test 2019) and 2023 (train to 2021-12-31, val 2022, test 2023). Selection uses val only.

| Family | Target | Grid | Fits per job |
|---|---|---|---|
| `lgb_tb` | `tb_H`, unweighted | num_leaves {15, 63} × min_child {500, 2000}, λ=10 fixed, cap 400 trees | 4 |
| `xgb_volreg` / `xgb_rvol` | binary | max_depth {3, 5} | 2 + 2 |
| `base_volreg` / `base_rvol` | one trailing feature, logistic | — | 2 |
| `ridge_vnr` | `vnr_H` winsorised | α {0.1, 1, 10, 100} | 4 |
| `lgb_huber_vnr` | `vnr_H` | fixed | 1 |
| `ridge_xs` / `lgb_xs` | `xs_rank_H` | α {1, 100}; LightGBM fixed (31 leaves, min_child 1000) | 3 |
| controls | mutant, shuffled | α=1 | 2 |

That is 22 fits per (market, fold, H) and 176 fits in total (2 markets × 2 folds × H {70, 120}). **Train set = all purged train rows, no subsample cap (ratified).** Measured on the store: USD about 1.33M (fold 2019) and 1.97M (fold 2023) rows; CAD about 0.62M and 0.94M. Cost model: a LightGBM fit takes 142 s on 1.2M rows (measured), and the mean row count across jobs is about 1.2M, so the full run is about **5–7 core-h** (estimate; WI-001 `--smoke` and the first job measure it). Memory: Ridge moves to chunked normal equations (WI-001), so no float64 copy of X is made. On an OOM under MemoryMax=6.5G, fall back to a 1.6M cap and log it.

After tuning: refit the selected config per target on the 10-fold walk-forward, with per-fold metrics and controls, and score precision@K at ≈200 picks/yr per market.

## 8. Working on the VPS (Hostinger KVM 2)

Limits: 2 vCPU, baseline 60% (1.2 cores) earns credits indefinitely. A full balance covers about 3 h at 100%. The house rule is **sustained ≤ 60%, or a sprint of ≤ 2 h at 100%, then ≥ 30 min idle**. 8 GB RAM, no swap. The user accepts long wall-clock times.

Procedure:
1. **Default for any job modeled > 2 core-h: throttle, never sprint.** Run it in a user cgroup scope under the baseline. Verified on this host: the cgroup `cpu` controller is delegated to user scopes.
   `systemd-run --user --scope -p CPUQuota=110% -p MemoryMax=6.5G -- .venv/bin/python src/phase2_ml_tune.py > logs/p2ml_tune_<date>.log 2>&1`
   Use `scripts/run_throttled.sh` (WI-004), which wraps exactly this. At 1.1 cores (55% of 2 vCPU, ratified ≤ 60%) the 5–7 core-h run takes about **5–7 h wall** and spends no credits.
2. Jobs ≤ 2 core-h (builds, audits, single-fold refits) may run at full speed with `n_jobs=2`, followed by ≥ 30 min idle.
3. Run one heavy job at a time. Do not run pytest (about 135 s at about 1 core) or other compute during a sprint.
4. Memory: one market's features take about 3.9 GB RSS. Load one market at a time. `MemoryMax=6.5G` makes a runaway job fail cleanly instead of OOM-killing the host.
5. Credit model: **installed 2026-12-03** as a 1-minute user cron: `credit_monitor.py --vcpus 2 --state ~/.hermes/cache/credit/cm_state.json`, logging to `~/.hermes/cache/credit/credit.log`. Check it with `tail -1 ~/.hermes/cache/credit/credit.log`. Pause any un-throttled sprint if the balance falls to ≤ 25%.
6. Every long job stays resumable (JSONL per fit). On a stall, OOM or low balance: stop it, record it in `runs/<date>_current_issues.md`, and hand back to the human. Never truncate the grid silently.

## 9. Action items for opencode (coding)

The cards live in `docs/kanban/` (≤ 400-token bodies, with exact line ranges and a `write_files` manifest), so the builder reads only its card plus the listed lines, not this handover. The board is `docs/workflow/BOARD.md` and locks are in `.hermes/locks.json`. Opencode edit rights now include `scripts/*`, `tests/*` and `docs/kanban/*` (`opencode.json`).

| WI | Card | Scope | Depends |
|---|---|---|---|
| WI-001 | `docs/kanban/ready/WI-001.md` | unweighted classifiers, no train cap, chunked Ridge, `--smoke`, `--summarize` (R1, R2, R5) | — |
| WI-004 | `docs/kanban/ready/WI-004.md` | `scripts/run_throttled.sh` (CPUQuota 110%, MemoryMax 6.5G, credit log) | — |
| WI-002 | `docs/kanban/ready/WI-002.md` | `ridge_xs`/`lgb_xs`, trailing baselines, precision@K (200/yr), revised grid (R3, R6, R7) | WI-001 |
| WI-003 | `docs/kanban/ready/WI-003.md` | `t1_N` in the store, label-end purge with purge = H, tests, store rebuild (R4) | WI-002 |
| WI-005 | `docs/kanban/draft/WI-005.md` | 10-fold walk-forward; PM finalises it after the tune summary | RUN-1 |

The stale smoke report (`reports/p2ml_smoke_2026_12_03.md`) is dropped from the citation list; no WI is needed for it.

## 10. Takeover runbook (Hermes PM on the flash model)

Read order: this §10 → `docs/workflow/BOARD.md` → the next card. Do not reread §3–§8 unless a card fails.

**Per WI (WI-001 → WI-004 → WI-002 → WI-003):**
1. `pgrep -af 'opencode run'`: if a builder is live, wait. Never run two at once.
2. Lock: add the card's `write_files` under its ID in `.hermes/locks.json` (Python JSON rewrite), then `mv docs/kanban/ready/WI-00N.md docs/kanban/in_progress/`.
3. Dispatch from the repo root, detached, logging to `logs/WI-00N.out`:
   `/home/yycuser/.opencode/bin/opencode run --agent surgical-builder --auto --format json "Execute docs/kanban/in_progress/WI-00N.md strictly within its write_files. Run long commands in the FOREGROUND and wait for them. Fill the telemetry footer only after the DoD checks pass."`
4. Audit when it exits: `git status --short` (only manifest files changed vs the pre-dispatch snapshot), `git diff --stat`, then rerun the card's `test_command` and its smoke DoD yourself. A builder's self-report is not evidence.
5. Pass: fill the Commit field, `mv` the card to `done/`, release the lock, update the BOARD row. Commit only if the human asks (no commits before the gate).
   Fail: strike 1 = re-dispatch with the failing command and its error tail in the prompt. Strike 2 = revert, move the card to `blocked/`, and write the failure plus 2 options to `runs/2026-12-0X_current_issues.md`. STOP and ask the human.

**RUN-1 (after WI-001..004 are done):**
1. Run full `pytest -q` first (about 135 s) and confirm it is green.
2. Launch detached: `scripts/run_throttled.sh logs/p2ml_tune_<date>.log .venv/bin/python src/phase2_ml_tune.py`. Expect about 5–7 h.
3. Check every 1–2 h, reading only these: `tail -3` of the log; `wc -l` of the JSONL (target 176); `tail -1 ~/.hermes/cache/credit/credit.log`. Stall = no new JSONL line for more than 3× the median fit time. On a stall or `EXIT ≠ 0`: stop, log it, and hand back. On OOM: rerun with `--train-cap 1600000` (ratified fallback) and note it in the summary.
4. Then `--summarize` and post a chat summary of ≤ 15 lines. Per market × target: selected config, val vs baseline/prior, test (selected config only), mutant/shuffled controls pass/fail, and the measured core-h. Flag any val skill that does not hold on test.
5. Draft a GO / CONDITIONAL / NO-GO per target, with blank `human decision` columns. STOP for human review, then finalise WI-005 from the summary.

**Stop rules:** a failing control (mutant IC < 0.9 or shuffled |IC| > 0.02) invalidates the run, so report it and do not interpret any metric. Never change thresholds, grids or definitions without a ruling in `config/tuning_overrides.yaml`.

## 11. Known risks (carried)

- Survivors-only universe: raw direction labels and meta win rates are upper bounds.
- Regime dependence: base rates swing widely by year, and val is a single year per fold.
- The CAD meta-label is underpowered. Ten short-history symbols are excluded.
- No target has shown edge. Nothing in this handover is a GO.

## 12. Decisions (ratified 2026-12-03, `config/tuning_overrides.yaml` → `p2ml_decisions_2026_12_03`)

1. Opencode may edit `tests/*`, `scripts/*` and `docs/kanban/*`. WIs are token-lean cards in `docs/kanban/`.
2. Largest dataset within host limits: no train cap (all purged train rows); fall back to 1.6M on OOM, logged.
3. Long runs are allowed at ≤ 60% CPU (CPUQuota 110%), one heavy job at a time.
4. Label-end-date purge with purge = embargo = H.

Also done PM-side today: the credit-monitor cron was installed; `docs/kanban/`, `docs/workflow/BOARD.md` and `.hermes/locks.json` were created.

*Basis: `src/targets.py`, `src/phase2_ml_tune.py`, `src/phase3_loader.py`, `config/settings.yaml`, `reports/p2ml_tune_2026_12_03.jsonl`, logs; pytest 55 passed / 2 skipped (2026-12-03); target-store scans (tb class shares, RVOL concentration, gap spans); the weighted vs unweighted prior check on USD H70 (train cut at 2017-06-01 and the full 2018 val, approximating the fold's purged windows, so the values differ slightly from the run's 1.018). systemd-run CPUQuota tested on this host. Not verified: tuning cost after the grid changes (estimate); any target carrying edge.*
