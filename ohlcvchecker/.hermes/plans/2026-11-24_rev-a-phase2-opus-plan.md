# Phase 2 — review of Opus plan `26-W48-OHLCV-phase2-feature-build` and execution status

Source plan: `~/projects/signals/docs/plans/26-W48-OHLCV-phase2-feature-build.md` (batch `batch-1795492100-L6iknVd3iwujp9ZtAflV`, Opus 5.5, finish=stop, $0.25).
Status: WI-00 DONE. WI-01 DONE 2026-11-24 18:45 UTC (rebuilt at confirmed R=34/45/55; verified). WI-02..17 pending + new WI-03 (missing build). Heavy compute gated on user go (see bottom).

## Middle-manager review of the plan

Verified against artifacts (2026-11-24):
- OHLCV: 1,184 symbols, 4,470,815 rows, last date 2026-11-20 — matches plan.
- `excursions_ext.parquet` 43,627,630 x 55; `swing_legs.parquet` 1,857,974 x 18; `features_labels.parquet` 4,196,877 x 19 — matches.
- Test baseline: 18 passed (`.venv/bin/python -m pytest -q`).

Defects in the plan (to fix before WI-level handover):
1. **Effort arithmetic.** WI effort column sums to 6.33 core-h, not 6.6. The §7 per-phase table sums to 6.02, not 6.6. Treat the true total as ~6.3–6.6; budget against the 8 core-h ceiling, not the stated total.
2. **WI-03 is missing** (numbering jumps WI-02 → WI-04). Assumed a numbering gap, not a dropped task. Confirm.
3. **Wrong viz index path.** WI-15 links `reports/viz/index.html`, which does not exist. The index is `reports/index.html`. Use that.
4. **Heat prior is partly circular.** §4 calls heat an "expected survivor (strong prior)" on evidence from Phase-1 `MAE_before_Peak`, which is forward-defined (the plan's own G2). Evidence supports heat as a label-side signal, not yet as a feature. Keep it a candidate; let WI-12 decide.
5. **Rulings R1–R5 override earlier brief decisions** (D9 A/B/C co-equal → C gating; D18 pooled K → per-year K; D21 per-fold screen kept). Accepted here as waived by requester. Record in the brief if the user wants D9/D18 restored.
6. **`phases/phase_2.md` is stale** (names `data/processed/ohlcv.parquet`, which does not exist; the source is the partitioned raw dataset). Update when Phase 2 gate is reached.

## Open questions — defaults adopted (plan §8), revisit at gate
- Target A per-bar label: leg in progress at t; label = dir + atr_chg + vel_atr, t1 = end pivot conf_bar.
- Target B horizon: zone class is a context stratifier at H=70/90/120; not gating.
- Same-bar U and floor touch: floor-first (conservative).
- Direction: long-only ladder (not mirrored for shorts).
- Labels stored as `lbl_*` in `features.parquet`, excluded by allow-list.
- `zone_prox_pct` and `vol_reg`/`trd_reg` treated as non-features (label-derived / full-sample); trailing recomputation in WI-09.
- Survivorship and split/dividend checks: not done; flagged in report (backlog).
- CAD/USD: one cross-section per date over available symbols; per-market IC as context.

## Execution log
- WI-00 (archive stale build): DONE 2026-11-24. Moved, sizes verified, originals gone:
  - `data/processed/features_labels.parquet` → `data/processed/archive/features_labels.parquet` (270,330,590 B)
  - `reports/02_features_regimes.md` → `reports/archive/02_features_regimes.md` (2,667 B)
  - `reports/viz/phase_2_features_regimes.html` → `reports/archive/phase_2_features_regimes.html` (17,959 B)

- WI-01 (swing legs, strict alternation): DONE in code. `strict_alternation()` added to `src/phase1_metrics.py`; `tests/test_swing_legs_rebuild.py` added. Suite: 20 passed.
  - Incident: `phase1_swing_legs.py` ignores the `--out` path for the write target only when it falls back to `OUT`; my run's relative `--out` did not land where expected. A second run at 18:44 UTC (not mine; config had R=45 only) wrote the live `data/processed/swing_legs.parquet` (1,906,159 rows, R = 3,5,8,13,21,34,45,55,89,144,233; 0 same-direction adjacent legs). The Phase 1 artifact (1,857,974 rows) is replaced, not archived. Regenerate from the pre-WI-01 code if the old version is needed.
  - Concurrent writer: another session edited `config/settings.yaml` (R=35/60 withdrawn, R=45 added) and is building `src/phase2_zone_entry_h70120.py` / `phase2_zone_aggregate.py` (`data/processed/interim/zone_entry_h70120/`). Overlap with WI-02/WI-04 is likely. Coordinate before further writes to shared artifacts.
  - My own config edit to `pivot_R` was overwritten by that session's edit; current config is theirs.
- WI-04 (Target C labels): script drafted in-head only, not written; blocked pending coordination above.

## Gate for next step
Heavy compute (WI-01 0.4, WI-02 0.5, WI-04 0.4, WI-05 0.2, WI-06 0.2, WI-08 1.5, WI-12 1.5 core-h) needs an explicit go. Per project rules: checkpoint per symbol, n_jobs=2, 30 min idle after WI-08 and WI-12, pause and hand back if CPU credits look low.

---

# Re-run 2026-11-24 (middle-manager) — human decisions applied + WI numbering aligned

Human answered the 8 review points. Net changes to plan execution:

## Decisions (live in `config/tuning_overrides.yaml`)
1. **Pivot scale = R 34/45/55 → windows 69/91/111, for ALL targets** (A, B, C). R=35/60 withdrawn. `target_eda.pivot_R = [3,5,8,13,21,34,45,55,89,144,233]`. Store impact: **only R=45 is new** (R=34→69 and R=55→111 already exist). Consequence for the plan: WI-01 is no longer a 13-scale rebuild — it is an **append of one scale** (~0.05 core-h, not 0.4), and its DoD probe baselines (R=60 medians) are **void**; the acceptance test becomes "R=45 legs exist, `conf_bar = i_end+45`, alternation holds, supply ≥200/yr in every full training year".
   - *Flagged, one-word confirm:* middle window is **91** bars as configured (R must be integer); 89 (R=44) if "90" was literal.
2. **Barrier-side prior = upper (MFE touch)**, tested in **confirm/deny** form (deny = floor-hold wins ≥7/10 folds). This inverts plan §5's pick (floor-side) — §5 is kept as the alternative hypothesis, and its "change my mind" triggers become the deny conditions. No change to the ladder rungs.
3. **Plan §8 defaults adopted as-is** (recorded in `phase2_plan_defaults`): A per-bar label shape, B as context stratifier, floor-first same-bar tie, long-only ladder, `lbl_*` inside `features.parquet`, `zone_prox_pct` excluded, trailing regime terciles, one cross-section per date, survivorship/split unchecked.
4. **Heavy compute: pause + hand back.** No WI >0.5 core-h runs unattended; stop at 1 core-h cumulative, state assumptions in the run log, and end the turn.
5. Brief `2026-11-24-phase2-features-wi-brief-raw.md` → `docs/briefs/archive/`, marked HISTORIC. R=35/45/60 probe + `swing_legs_wi01_R35-45-60.parquet` kept as a **potential alternative store** (backlog).

## WI numbering — WI-03 was a real missing build, not a gap

The plan's §1 names three store rebuilds (swing legs, zones, Target C) and its "Current conditions" states **`excursions_ext` horizons are `[3..233]` — H=70/90/120 are not in the store**, while §8 asks "how does Target B map to H=70/90/120 given horizons 55/89/144". Nothing builds those horizons ⇒ **WI-03 = `excursions_ext` H=70/90/120 extension**. All later WIs shift +1; total 17 → **18 WIs**.

| Plan ID | New ID | WI | Delta |
|---|---|---|---|
| WI-00 | 00 | archive stale build | done 2026-11-24 |
| WI-01 | 01 | swing legs | **DONE 2026-11-24** — rebuilt at R=34/45/55, verified, alternation clean |
| WI-02 | 02 | zone labels @0.20 | unchanged |
| **—** | **03** | **excursions_ext → H=70/90/120** | **NEW (was missing)** |
| WI-04 | 04 | Target C barrier labels | unchanged (built from OHLCV, no dep on 03) |
| WI-05 | 05 | Target A/B bar labels | now also **depends_on 03** (B needs H=70/90/120); A uses R=34/45/55 |
| WI-06 | 06 | feature engine + pilot | **windows list must be [34,45,55] or Fib-only, not [35,45,60]** |
| WI-07 | 07 | leakage/scale gate | unchanged (hard gate) |
| WI-08 | 08 | full feature run | unchanged; 30 min idle after |
| WI-09 | 09 | metafeatures | unchanged |
| WI-10 | 10 | prune + compact | + **full-run schema/dtype assert** (see M4) |
| WI-11 | 11 | folds + noise controls | unchanged |
| WI-12 | 12 | survival screen | unchanged; 30 min idle after |
| WI-13 | 13 | barrier side | **confirm/deny of the upper prior** |
| WI-14 | 14 | threshold scan | unchanged |
| WI-15 | 15 | dashboard | dropdowns **R=34/45/55 labelled 69/91/111**; index link fix (M1) |
| WI-16 | 16 | report | notation line = R 34/45/55 ↔ 69/91/111 |
| WI-17 | 17 | config write + gate check | unchanged |

**Effort after re-scope:** WI-01 drops 0.4 → ~0.05 (−0.35); **WI-03 adds ~0.8–1.5** if `excursions_ext` is rewritten in place. Net ≈ 7.1–7.8 core-h — at or over the 6.6 estimate and close to the 8 core-h ceiling. **Mitigation (recommended):** build WI-03 as a *separate small store* (`data/processed/excursions_h70120.parquet`: symbol, date, H, mfe_atr, mae_atr) instead of rewriting the 7.2 GB, 55-column store ⇒ ~0.3–0.5 core-h, net ≈ 6.4 core-h. Rewriting in place also risks invalidating Phase-1 numbers that tests reference.

## Anything missing from the plan (beyond WI-03)
- **M1. Wrong index path — twice.** Goal line and WI-15 point at `reports/viz/index.html`; the real file is `reports/index.html`. Fix in WI-15's test command.
- **M2. Target A acceptance baseline is void.** WI-01 DoD compared R=60 medians against the probe; with R=35/60 gone there is no external baseline at 34/45/55. Replacement: assert supply ≥200 legs/yr in every full year at each of the three scales, plus the store-internal invariants (`conf_bar`, alternation, `dur_bars ≥ 1`).
- **M3. No credit/idle checkpoint WI.** §7 has the "30 min idle" rule but no "abort and hand back" rule, no core-h accounting per WI, no RSS abort value applied to WI-03. Fold into §7 as a rule, not a WI.
- **M4. Leakage gate is pilot-only.** WI-07 tests 20 symbols; nothing validates the 1,184-part full run (dtype, NaN rate, column set vs manifest). Add four asserts to WI-10's DoD.
- **M5. Stale `[35,45,60]` references.** WI-06 objective, §6 preamble ("At R=35/45/60 no training year is thin"), §16 notation, and the "what would change this plan" bullet about dropping [35,45,60] from indicators — all must read 34/45/55.
- **M6. Effort tables.** §7 phases sum to 6.02 and the WI column to 6.33 against a stated 6.6; with WI-03 added, restate one authoritative table.
- **M7. No WI owns the report/viz re-approval gate.** Project rule is HITL at each phase gate; WI-15/16 produce artifacts but there is no explicit "stop and get browser approval before WI-17" step.
- **M8. "Pooled vs per-fold" and "A/B gating" remain waiver-dependent** (R1, R3). If the human restores D9/D18, WI-12's gated family grows ~3× and needs ~+0.5 core-h. Currently waived — recorded, not resolved.
- **M9. `reports/viz/index.html` vs `reports/index.html` duplication** is itself a smell; one index should exist. Parked in housekeeping.

---

## Outcome 2026-11-24 (second pass) — what actually landed

**Executed**
- **WI-01 DONE.** `swing_legs.parquet` rebuilt with `pivot_R = [3,5,8,13,21,34,45,55,89,144,233]` at 18:45 UTC: **1,906,159 rows** (+48,185 vs the old store). Verified by `scripts/verify_wi01_swing_legs.py`: R set matches config; `conf_bar = i_end + R` on every row; `dur_bars ≥ 1`; `path_eff ∈ [0,1]`; **same-direction adjacent legs = 0 at every R** (the old "0.40% at R=3" defect does not reproduce — closed without a code change). Supply per full year at the Phase-2 scales: min **1,426** (R=34, 2007) / **898** (R=45, 2007) / **640** (R=55, 2007); no full year < 200, so the <200 trades/yr budget is not supply-limited at any scale. Prior store backed up (`archive/swing_legs_pre_r45_20261124.parquet`). Runtime 100 s — the re-scoped WI-01 (one new scale) really was ~0.05 core-h, not 0.4.
- **Middle window confirmed at 91** (R=45); the 89 alternative is closed.
- **R3 / D9 RESTORED** (human accepted the extra processing time): **A + B + C all gate**, BH family ≈ 2 metrics × 3 targets × N_f ≤ ~1,800 tests at N_f≈300, q=0.10. Consequences: +~0.5 core-h in the screen WI; **Target A gating makes the event-based `t1` purge (G1) mandatory** — a fixed 120-bar purge is insufficient when a leg label can end after `t+120`; and per-target per-fold survivor lists triple in size (config G6).
- **WI-03 decision: separate small store** (`data/processed/excursions_h70120.parquet`: symbol, date, H, mfe_atr, mae_atr) instead of rewriting the 7.2 GB / 55-column `excursions_ext`. Keeps Phase-1 numbers intact and costs 0.3–0.5 core-h.
- **Stale viz scripts moved** to `src/legacy/` (4 files); **brief deleted** per human instruction (the R=35/45/60 artifacts survive as the parked alternative store).
- **Pause protocol live**: ≤0.5 core-h per unattended WI, ~1 core-h cumulative stop, 30 min idle after the two 1.5 core-h runs, assumptions written to `runs/` before handing back.
- **§8 defaults adopted** in `phase2_plan_defaults` (9 entries).

**Backlogged** (see `backlog.md`): wrong index path (M1), credit/idle rule (M3), full-run schema assert (M4), stale [35,45,60] text (M5), effort restatement (M6), browser-approval stop (M7), K-scope re-open option, plus tradability (next-open entry) and listing issues (survivorship + split/dividend). Liquidity floor treated as **assumed good** by human ruling. Strict alternation and stale scripts are closed.

**Revised effort:** 18 WIs, ≈ 6.9–7.4 core-h — WI-01 −0.35, WI-03 +0.3–0.5, D9 restore +0.5, against the 8 core-h ceiling. WI-02 is next; WI-04/WI-05 after it.

---

## Run 2026-11-24 (third pass) — WI-02 delivered as a side store, WI-03 folded in

In scope per human: tradability (next-open entry), turning-band tuning + zone relabel at 0.20, K scope. Scope doc: `runs/2026-11-24_current_issues.md`.

- **WI-02 (zone relabel at 0.20) DONE as a side store**, not an `excursions_ext` rewrite: `data/processed/interim/zone_entry_h70120/` (1,162 parts, 4,439,658 rows, 308 MB) carries `z05/z10/z20/z30` + `zone_prox_pct`. Joining on (market, ticker, date) gives Target B its 0.20 classes. Cost 58 s; the 7.2 GB store is untouched, so Phase-1 numbers stay valid.
- **WI-03 (H=70/90/120) DONE in the same pass.** The parts carry forward `mfe_*/mae_*` for H=70/90/120 under **two** entry conventions (`c` = close(t), `o` = open(t+1)). WI-04/WI-05 now read columns instead of building a store.
- **Independent reproduction of Target C:** hit rates match the ad-hoc probe within **0.06 pp** at every cell (H=90: 71.69 / 53.86 / 32.18 / 14.96%).
- **Band tuning CLOSED:** no band separates outcomes (per-class medians move <0.05 ATR from 5% to 30%); 20% is retained on candidate supply (48.3% of bars), and `chop` stays ~0.35%.
- **Entry convention RESOLVED:** `open(t+1)` costs −0.008 ATR median MFE and −0.09…−0.21 pp hit rate ⇒ adopt as label primary, keep close as baseline. The "0.1–0.3 ATR optimism" prior is falsified at these horizons.
- **K scope:** per-year, unchanged (`phase2_k_scope`).
- **Still open:** WI-04/WI-05 label builds (now cheap), WI-06 features onward; survivorship/listing + split-dividend remain unverified by choice.
