# Handover: Phase 2 close-out, 2026-11-25

Read this first. Then `reports/02_gate_summary.md` (go/no-go) and `reports/viz/phase_2_gate_evidence.html`.
Supersedes `runs/handover_2026-11-25_phase2-screen.md` (its open items are answered below).

## Status
- **Phase 2 gate: NOT closed.** Human viz review not yet recorded.
- **Git: NOTHING COMMITTED this session.** 84 entries in `git status` (modified + untracked). Last commit `cc7b343`. Commit `phase-2: <summary>` only after the human closes the gate.
- Recommendation: **CONDITIONAL GO** for a limited Phase 3 probe on C cells (H90 U5 first). **NO-GO** for Target A and Target B as stated. Details: `reports/02_gate_summary.md`.
- Report server running: `127.0.0.1:8811` (from `reports/`, log `logs/reports_server.log`). Tunnel instructions: `docs/access.md`.

## Decisions CLOSED this session (human, 2026-11-25)
| Item | Decision | Where recorded |
|---|---|---|
| Shortlist floor | ≥7/10 folds AND \|mean IC\| ≥ 0.01, per cell | `config/tuning_overrides.yaml` `phase2_screen_ratified.shortlist_rule` |
| Priority cell | H90 U5 (11 features) | `phase2_screen_ratified.priority_cell` |
| Special bars | Primary = all rows; exclude-special sensitivity | `phase2_screen_ratified.special_bars` |
| Prune set | v2, 93 kept (sample-sensitive, ±3) | `phase2_screen_ratified` |
| z20 | Dropped from features.parquet (archive hard link in `data/processed/archive/2026-11-25/`) | `phase2_screen_ratified.features_file_cleanup` |
| t1_date | KEPT (event purge key for Target A; label metadata, never a feature) | same |
| Precision@K | Deferred to Phase 3 (not in screen) | `backlog.md` |
| Daily moves > 50% | Kept; SECONDARY target only | `data_decisions_2026_11_25` |
| Survivorship | Left in; assume stock-selection filter (caveat stays in report) | same |
| Moves > +100% | Kept | same |
| Penny prices | Kept | same |
| Split ratios, tier 1 (10 events) | REMOVED from training via `config/quarantine.yaml` | same |
| Browser backend | FIXED (`~/.hermes/tools/chromium-1248/…`, wrapper + NSS/NSPR libs) | `backlog.md` Housekeeping |

## NO-GO decisions (do not proceed without new evidence)
1. **Target A (up-leg direction, `lbl_a{R}_dir`), all R:** NO-GO as evidence. Gate IC ≈ 0.6–0.65 is implausible; leg direction may be partly visible at t. Not usable until the non-causal mutant test passes (see Next steps 1).
2. **Target B (open MFE ≥ 3 ATR, `lbl_o_mfe_H_3`):** NO-GO as edge. Top features are volatility measures (yz_8, natr_34; IC ≈ −0.10), same pattern as C. Not usable until the volatility-scale control runs.
3. **Full ML model suite:** NO-GO. Only the limited probe on C H90 U5 is recommended.
4. **Tier 2 split ratios (167 events):** NO-GO for removal. They look like ordinary moves; removal needs human review.
5. **Dropping the 35 redundant features with ρ ≥ 0.95, or the 47 in 0.90–0.95:** NO-GO without a decision. Pending human review.

## Open decisions (ask at start of next session)
1. Close the Phase 2 gate after viz review (`phase_2_gate_evidence`, `phase_2_excluded_review`, `phase_2_screen`, `phase_2_folds`, `phase_2_data_issues`). Then commit `phase-2: …`.
2. Approve the Phase 3 probe scope and the proposed second-probe go criterion (≥7/10 folds lift; bootstrap CI on precision@200/yr excludes zero). The criterion is a proposal, not ratified.
3. Which rvol member to keep: `rvol_34` or `rvol_55_rk55`. |ρ| = 0.900 (≤2015 check), 0.908 (random 20k sample). Viz: `phase_2_gate_evidence` §3.
4. Decision on the 82 redundant exclusions (per row in `config/screen_manual_review.yaml`; defaults `pending`).
5. Approve the A mutant test and the B volatility control (both cheap, roughly 10–20 min each; see Next steps).

## Next steps (in order)
1. **A mutant test.** Build a feature that reads bar t+1 (non-causal). Run it through the A gate. It must flag as a survivor; if it does not, the gate is broken. Then rerun A on real features and read the IC only if the mutant is caught.
2. **B volatility control.** Rank within volatility buckets (e.g., natr quintiles) and rerun the B gate. If B survivors collapse, B is a volatility proxy.
3. **Incremental value of redundant features.** Partial IC of each pruned feature over its kept partner. Not run.
4. **Phase 3 probe** (after the gate is closed and the 1–2 checks above are done): C H90 U5, 11 features, linear baseline + LightGBM (`n_jobs=2`), existing 10 purged folds, 120-bar purge, precision@200/yr per fold vs base rate and a random-ranking baseline.
5. **Reconcile counts.** Register says 658 events / 159 symbols; reconcile says 658 bars / 163 symbols (≥250 bars). Trace the symbol filter. The 637 figure in `reports/02_survivorship_check.md` is not reproducible; source unknown.
6. **`features.parquet` cleanup.** Still contains `vol_reg`, `trd_reg` (full-sample regimes, not kept). Drop on next rebuild.
7. `features.parquet` now has 250 columns (was 251). `scripts/verify_phase2_dod.py` was updated to read `prune_v2.json` and to join the 3 parts-only features. Re-run it after any feature change.

## Key numbers (all from computed artifacts)
- Features: 93 kept of 175 candidates; 82 pruned redundant (ρ 0.901–0.992; 35 at ρ ≥ 0.95). Max |ρ| kept (≤2015 sample) 0.900 (`rvol_34` vs `rvol_55_rk55`), borderline.
- C gate: 12 cells, global survivors 17–83 out of 93. Priority H90 U5: 11 with |IC| ≥ 0.01.
- Redundant set through same gate: 21–74 survivors per cell (similar to kept). Redundancy is not weakness.
- B gate: H70 69, H90 63, H120 64 global survivors (of 93).
- A gate: R34 85, R45 86, R55 82 (of 93). Top IC ≈ 0.65, unverified.
- Split audit: 177 rule matches at 3%; tier 1 = 10 (strict: integer k:1 / 1:k, or fraction with a term ≥ 10).
- Special bars: 658 bars > 50% |ret|, 163 symbols with ≥ 250 bars (reconcile); 0 store-only / screen-only differences.
- DoD (`reports/02_dod_checks.md`): N_f 93, noise cols 0, purge/gap PASS, G3 clean (vol_reg/trd_reg still present, not kept).

## Files
- Gate summary and recommendation: `reports/02_gate_summary.md`
- Screen brief / thresholds: `reports/02_screen_brief.md`, `reports/02_threshold_options.md`
- DoD: `reports/02_dod_checks.md`
- Special-bar reconcile: `reports/02_special_bar_reconcile.md`
- Split audit: `reports/02_split_ratio_audit.md`; quarantine list: `config/quarantine.yaml`
- Screens: `src/phase2_screen_v2.py` (C, 93 kept; `--set dropped --tag dropped` for the 82), `src/phase2_screen_ab.py` (A and B). Outputs in `data/processed/viz_prep/phase2_screen_v2*.json`, `phase2_screen_ab.json`; CSVs in `reports/phase2_screen_summary*.csv`.
- Viz builders: `scripts/build_screen_viz.py`, `scripts/build_excluded_review_viz.py`, `scripts/build_gate_evidence_viz.py`, `scripts/build_fold_viz.py`, `scripts/build_data_issues_viz.py`.
- Scripts added: `scripts/reconcile_special_bars.py`, `scripts/drop_feature_cols.py`, `scripts/split_ratio_audit.py`, `scripts/verify_phase2_dod.py`.
- Config: `config/tuning_overrides.yaml` (ratifications, data decisions), `config/screen_manual_review.yaml` (83 decisions, all `pending`), `config/quarantine.yaml`.
- Backlog: `backlog.md` (Phase 2 open items).

## Session notes for the next agent
- Do not trust any IC on A until the mutant test is recorded.
- The 0.01 floor is a judgement, not a statistic. Say so in any report.
- Gate/viz review is the human's; do not commit before the human closes the gate.
- The earlier backlog write was blocked by the approval hold once; the user later asked to continue, and the write was done via the patch tool. Check `backlog.md` is intact before editing.
- Background screen runs take ~15–20 min each; `terminal(background=true, notify_on_complete=true)` works, `nohup` is rejected.
- Memory budget: one process at a time (2 vCPU / 8 GB). The dropped-82 run peaked at ~6.5 GB.
