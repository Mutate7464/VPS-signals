# Current issues — 2026-12-04

## P2-ML RUN-1 (unit p2ml-run1-20261204) — watchdog FAILURE (short jsonl)

- Wake at 2026-12-04 06:02 UTC, state FINISHED.
- Unit state: inactive. Log: RUN1_EXIT=0 ELAPSED_S=13690, "DONE elapsed 13683s fits 160 rss 5202MB", END 2026-12-04T05:42:37Z EXIT 0.
- Target was 176 fits (2 markets x 2 folds x H{70,120} x 22). reports/p2ml_tune_2026_12_03.jsonl has 160 lines, so it is short by 16.
- No OOM markers in log (grep oom = 0). No Traceback. No '"error"' entries in jsonl.
- Metrics NOT interpreted, per watchdog rule 3. No --summarize run.
- Credit at wake: bal=8636/8640 (100%), burst_left=3.00h@100%.
- Unit stop attempt was blocked by the cron approval gate. Unit was already inactive, so no process was running.
- Open question: whether the 176 target or the 160 line count is wrong (grid count vs. actual completed fits). Needs human check before any rerun.
- No OOM, so the --train-cap 1600000 fallback does not apply.
- Hand-back: human decides whether to rerun (resumable JSONL) or accept 160 fits.

## RESOLVED 2026-12-04 (PM) — accept 160; summarize + verdict done

- **176-vs-160 question RESOLVED:** the 176 figure came from handover §7's pre-WI-002 estimate (22 fits/group).
  The implemented grid is 20 fits/group; 8 groups × 20 = 160 = exactly complete. No rerun.
- **`--summarize` RUN** on `reports/p2ml_tune_2026_12_03.jsonl` → `reports/p2ml_tune_summary_2026_12_04.{md,json}`
  (72 groups, 16 controls). The prior 12-04 00:36 summary was a smoke-run artifact; archived as
  `reports/p2ml_tune_summary_smoke_2026_12_04.{md,json}`.
- **Per-target verdict drafted:** `reports/02_p2ml_verdict_2026_12_04.md` (rev 2). Keep rule (human 2026-12-04):
  any signal stays. Tier A (carry to WI-005): `lgb_xs`, `xgb_volreg`, `xgb_rvol`. Tier B (keep, revisit):
  `lgb_tb`, `lgb_huber_vnr`, `ridge_xs`, `ridge_vnr`. Nothing dropped.
- **Controls — multi-seed shuffle PASS.** `reports/p2ml_shuffle_multiseed_2026_12_04.json`
  (`scripts/p2ml_shuffle_multiseed.py`, 50 seeds/group; seed 0 reproduces the tune control exactly). Shuffled
  null: mean ≈0, std 0.017–0.029, 20–50% of seeds exceed |IC|>0.02 → the 2 "failing" 2019/H120 cells are noise;
  the 0.02 single-seed threshold was too tight (correct band ≈ ±0.06). All 8 cells valid.
- **Data size:** no train cap; all purged rows (USD ≤1.94M). **Limiting factor = RAM** (8 GB, no swap; full USD
  matrix 4.39 GB, peak RSS 5.2 GB under the 6.5 G cap). CPU/wall time not the limit.
- Cost: 3.80 h wall / ≈4.2 core-h at CPUQuota 110%; credit stayed 100%.
- **STOP for human review** before finalising WI-005 (runbook §10 step 5).

## Continuous-run infra (2026-12-04, PM) — for WI-005 and later

- `src/phase2_ml_tune.py`: added `--market {USD,CAD}` (one process per market → full RAM release on exit)
  and `trim()` (gc + `malloc_trim`) after each market.
- `scripts/p2ml_continuous.sh`: supervisor — resumable stage table, auto-restart on error (backoff, MAX_ATTEMPTS),
  auto-advance on completion, best-effort RAM purge between stages, summarize at end. Verified: dry run (stages
  already complete → skip → summarize → exit 0) and `SELFTEST=1` (rc=1 → retry → rc=0 → COMPLETE → exit 0).
- Detached start: `systemd-run --user --unit=p2ml-continuous --collect -p CPUQuota=110% -p MemoryMax=6.5G bash scripts/p2ml_continuous.sh`.
- **Deferred targets are BUILT in the store** (`data/processed/interim/p2ml/targets/` has `dist_ext`, `lvol`,
  `rvol_reg`, `rvol_max`, `lmfemae`, `meta` for H70/90/120) but are **not in the model grid** — adding them
  (`lvol`, `dist_ext`, `lmfemae`, `meta`, tb-binary) is a code WI (proposed WI-008), prerequisite to a true
  all-target continuous run.
- Tests: 56 passed, 2 skipped after the tune edits.

## RUN-2 continuous run (2026-12-04, PM) — LAUNCHED

- `scripts/p2ml_continuous.sh` chains: tune (complete, skipped) → **wf_USD, wf_CAD** (WI-005, Tier A, 10 folds,
  160 fits/market) → **ext_USD, ext_CAD** (WI-008, deferred targets, 420/380 fits). Auto-restart on error,
  RAM purge between stages, per-market process isolation, summarize at end.
- Launched detached: `p2ml-continuous.service` (systemd --user, CPUQuota 110%, MemoryMax 6.5G, **MemorySwapMax 1G**).
- Start 2026-12-04T21:53Z; peak RSS 5.3 GB at fold 2017 — no OOM. ETA ≈20 h (wf ~8 h, ext ~12 h).
- Stop: `systemctl --user stop p2ml-continuous`. Log: `logs/p2ml_continuous_2026_12_04.log`.
- WI cards done: `docs/kanban/done/WI-005.md`, `WI-008.md`. Tests 56 passed / 2 skipped.
- Deferred targets (store already built): `lvol`, `dist_ext`, `lmfemae` (ridge+huber, daily IC), `meta` (USD,
  XGB, PR-AUC), `tb` binary up-vs-down (XGB).

## RUN-2 continuous run — COMPLETE + leak-verified (2026-12-05)

- `p2ml-continuous.service` ended `SUPERVISOR END fail=0` at 2026-12-05T10:38Z (start 2026-12-04T21:53Z, ≈12.8 h).
  All 4 stages rc=0 with the exact expected fit counts: wf_USD 160, wf_CAD 160, ext_USD 420, ext_CAD 380
  (`reports/p2ml_{wf,ext}_{usd,cad}_2026_12_04.jsonl`). Summaries written for all 5 tags.
- **Bug found & fixed (2):** (a) `xgb_tb_bin` was all-NaN — `tb` is +1/0/−1, not {0,1,2}, so WI-008's mask
  `tb != 1` + `y = (tb == 2)` was degenerate every fold; corrected to `tb != 0` + `y = (tb == 1)`, 80 fits
  recomputed (`scripts/rerun_ext_tbbin.sh`, unit `p2ml-ext-tbbin`). (b) `summarize()` crashed on an empty
  candidate list (`max()` on empty) — guarded.
- **tb_bin verdict:** finite but weak — test AUC 0.44–0.65 (≈0.5); high PR-AUC (≤0.86) is class imbalance
  (up-rate 0.47–0.76). Keep on file per the any-signal rule; not an edge.
- **Leak verification PASS** (`reports/02_p2ml_leak_verify_2026_12_05.md`): splits 40/40 (disjoint, chronological,
  event-based t1 label-end purge, bar gap ≥ H); target-definition recompute 18/18 match (`p2ml_target_probe`);
  feature truncation invariance passes; label-copy mutant IC 0.996–0.999; shuffled single-seed values all inside
  their per-fold multi-seed null (CAD_2022_H120 −0.109 is inside its null: mean +0.003, std 0.060, max 0.131).
- **Evidence page:** `reports/viz/phase_2_p2ml_evidence.html` (candles + picks, IC by fold×H, GBDT vs baseline,
  controls, leak table). Linked from `reports/index.html`.
- **Still open:** the ext targets (`lvol`, `dist_ext`, `lmfemae`, `meta`) are not yet ranked into Tiers — the
  verdict table is RUN-1 tune only. Caveats: survivors-only universe (last bars 2026-11-20), no clean holdout,
  overlapping windows, USD `lgb_xs` best_iter=1 (USD ≈ 0; CAD > USD).
- Nothing committed; gate open.

## RULING 2026-12-05 — recommendations accepted ("okay with marginally useful models")

- Recorded in `config/tuning_overrides.yaml` → `p2ml_gate_2026_12_05`.
- **WI-005 finalised**: Tier A carry = `lgb_xs` (primary, `xs_rank_H`, **CAD-first**) + `lgb_huber_vnr`. The
  RUN-2 `wf_*` stages are accepted as WI-005's output.
- **USD dropped** from the P2-ML carry (`lgb_xs` `best_iter=1` on H70/H120, IC ≈ 0).
- **Ext targets ranked and kept as Tier B on file** (verdict rev 3): `lvol_H` (forward realised vol — **GATED**,
  its 0.9 IC is vol persistence and needs a trailing-log-vol baseline before ranking), `dist_ext_H`, `lmfemae_H`,
  `meta_H` (USD), `tb_H` up-vs-down (not an edge). Nothing promoted.
- **K scope**: 200 picks/yr **per market** for P2-ML (unchanged); Phase-3's 300/yr total is a Phase-3-gate number.
- **Candidate mutant check PASS** (2026-12-06): `xs_rank_H` label-copy mutant IC +1.0000 on all 8 cells, shuffled
  within ±0.05 → `reports/p2ml_mutant_check_2026_12_06.json`. Pre-condition (1) of 4 closed.
- **Still open before any use**: multiple-comparisons rule; holdout/forward confirmation; AUC threshold.
  Cards drafted: `docs/kanban/ready/WI-009.md` (lvol trailing-vol baseline), `WI-010.md` (pre-conditions spec).
- **WI-009 DONE (2026-12-06)**: `base_lvol` (2-feature trailing-vol baseline) added; `lgb_huber_lvol` beats it
  **20/20 cells** (val IC USD 0.858 vs 0.744; CAD 0.907 vs 0.837); `ridge_lvol` (92 feat) is *worse* than the
  baseline. `lvol` stays Tier B — a volatility target, not a return edge. Page panel F.
  `reports/p2ml_ext_lvol_base_{usd,cad}_2026_12_06.jsonl`.
- Nothing committed; gate open.
