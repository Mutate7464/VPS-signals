# Phase 2 — middle-manager handover and review of the Opus W48 plan (2026-11-24, 19:05 UTC)

Supersedes the status section of `2026-11-24_rev-a-phase2-opus-plan.md`. Human rulings
(`config/tuning_overrides.yaml` → `phase2_gate1_close`, `phase2_plan_defaults`, `phase2_k_scope`;
`runs/2026-11-24_current_issues.md`) take precedence over the Opus plan wherever they conflict.

## Status by WI (Opus W48 numbering)

| WI | Scope | Status | Evidence |
|---|---|---|---|
| 00 | Archive stale build | DONE | `data/processed/archive/features_labels.parquet`, `reports/archive/` |
| 01 | Swing legs | DONE at **R = 34/45/55** (human revision; Opus said 35/45/60) | `swing_legs.parquet` 1,906,159 rows, R = 3,5,8,13,21,34,45,55,89,144,233; verified by `scripts/verify_wi01_swing_legs.py`. Pre-rebuild store: `archive/swing_legs_pre_r45_20261124.parquet` (1,857,974 rows) |
| 02 | Zone relabel at 0.20 | DONE as a **join**, not an `excursions_ext` rewrite | `zone_entry_h70120/` column `z20` (+ z05/z10/z30) |
| 03 | (absent in Opus) | n/a | — |
| 04 | Target C barrier labels | **DONE 2026-11-24 (this session)** | `src/phase2_labels_c.py` → `data/processed/interim/labels_c/` (1,174 symbol parts, 4,443,416 rows); `scripts/verify_wi04_labels.py`: FAILS none |
| 05 | Target A / B bar labels | NOT STARTED | B = zone classes (`z20`) + forward MFE/MAE already in `zone_entry_h70120`. A (leg labels at R 34/45/55) needs a definition (see Decisions) |
| 06–17 | Features, pilot, leakage gate, full run, metafeatures, prune, folds, screen, barrier side, thresholds, dashboard, report, config write | NOT STARTED | `data/processed/features.parquet` does not exist |

## WI-04 verification (this session)

- Close- and open-entry `lbl_*_mfe_{H}_{U}` equal `(mfe_{c|o}{H} >= U)` from the independent zone build on all 1,162 overlapping symbols. The only exceptions are exact-boundary float ties (|MFE−U| < 1e-6 ATR, 3 cells in the universe); the verifier tolerates these.
- `hit ⊆ mfe`, `hit` and `floorfirst` mutually exclusive, `samebar` implies both touches, `res ∈ [1,H]`. All pass.
- Universe rates reproduce the probe: close P(MFE≥3, H=90) 71.70% vs 71.69%; P(MFE≥12, H=120) 22.16% vs 22.2%.
- New number: first-touch **barrier win** (upper before floor, ladder pairs U3/F1, U5/F1.5, U8/F2, U12/F3): H=90 close 29.5% / 21.2% / 12.4% (U3 / U8 / U12). This is not the probe's "clean frontier" (16.5% at U3/floor 1.0), because that counts paths that never touch the floor, a stricter condition.
- Rows at min history 250 bars that fall short of the zone build's floor (250 + 120 + 2) are kept; they are null for H=120 and have no zone part.

## Review of the Opus W48 plan against the latest proposal

Accepted as written: the leakage rules (forward `> t`, features `<= t`, pivots confirmed at `i+R`), the checkpoint-per-symbol design, the `n_jobs=2` memory discipline, and the feature/screen design for WI-06 onward.

Superseded by human rulings: R = 35/45/60 → 34/45/55; excursions rewrite → `z20` join; close-only entry → both entries, open(t+1) primary; A+B+C co-equal gating (D9 restored); purge/embargo 120/120.

Defects still open (carried from `backlog.md`):
1. Compute estimate. Opus said about 6.6 core-h. Measured: swing legs 100 s, zone+entry build 58 s, labels about 1 min. The heavy stages are features and the screen, not the labels. Budget is still the estimate until WI-08 is measured.
2. No pilot-to-full leakage assertion. WI-07 tests 20 symbols only. Add a full-run check over 1,174 parts (dtype, NaN rate, column set vs manifest) before WI-08 is trusted.
3. Survivorship and split/dividend checks are unverified. With A+B+C gating co-equal, inflated MFE tails from delisted or unadjusted names could drive the threshold rules. Recommend a check before WI-12 (screen), not before WI-06.
4. Credit/RSS guardrail not applied. The 6 GB RSS abort and the cumulative core-h ledger are not yet in code. Host CPU-credit state is unverified; use the hostinger-vps-cpu-credits skill before WI-08.
5. Browser gate. The host browser backend is broken, so the visual check at the Phase 2 gate needs the :8811 workflow.

## Decisions needed before WI-05 / WI-06

1. **Target A label definition.** Proposal: one row per confirmed leg at each R in {34,45,55}, with `t1 = conf_bar` (event-based purge). Label = leg's realised `vel_atr` and `atr_chg`, which is known only after `conf_bar`, so it is an event label, not a bar label. Confirm.
2. **Barrier side.** Default upper/MFE (current decision). WI-13 confirms or denies. Confirm the default stands.
3. **Survivorship check timing.** Run before WI-12 (recommended) or before WI-06 (stricter).

## Concurrency note

Another session wrote to `config/settings.yaml`, `phases/phase_2*.md` and `data/processed/interim/zone_entry_h70120/` in the same repo during this window. No process was running at 18:55 UTC. Before any further shared-artifact write, check `ps` and `git status`, and record ownership in `runs/`.

## Update 2026-11-24 19:30 UTC — WI-05 to WI-08 done, WI-12 gated

| WI | Result | Evidence |
|---|---|---|
| 05 (Target A) | DONE. Per-leg labels, leg in progress at t, `t1 = conf_bar`, R in {34,45,55}. 6,593,466 rows in 1,172 parts. Spot check: 6,926 legs, rows = dur − R on every leg. | `src/phase2_labels_a.py` → `interim/labels_a/` |
| 06 (features) | DONE. 175 features (11 windows 3..233 incl. 34/45/55, families trend/volatility/location/momentum/volume/liquidity/heat/rank/bar). Manifest ≤ 320. KAMA dropped; heat is a trailing-window drawdown, not pivot-anchored (both noted in the module). | `src/phase2_features.py`, `interim/feature_manifest.yaml` |
| 07 (gate) | PASS. Truncation test 500 (symbol, t) pairs; scale test (price ×10, volume ÷10); float32 dtype. Negative control: a centred rolling mean fails the truncation test. | `tests/test_phase2_leakage.py`, `tests/test_scale_invariance.py` |
| 08 (full run) | DONE. 1,174 parts, 4,443,416 rows, 226 s, peak RSS 199 MB. Full-run asserts: column set = manifest, float32, no inf, date keys = labels_c, NaN max 10.7%. | `scripts/verify_wi08_features.py` |
| 09–11 | Not started. Metafeatures, prune/compaction and folds are cheap; not run yet. | — |
| Survivorship check (pre-WI-12) | **Finding:** no delisted names (all 1,174 symbols end in 2026); 637 |ret| > 50% events in 163 symbols, 93 events > +100% (likely unadjusted actions or bad prints). AAPL is split-adjusted. | `reports/02_survivorship_check.md` |
| 12 (screen) | **Blocked on a decision** (options in the report). | — |

Test status: 23 passed.

Pending decisions (WI-12 gate): survivorship option 1 (caveat only), 2 (new delisted data), or 3 (quarantine |ret| > 50% events, which I recommend now, plus option 1 in the report).
