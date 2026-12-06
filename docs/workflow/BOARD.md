# BOARD — OHLCVchecker (pointer-only; WI cards in docs/kanban/)

| Status | WI | Title | Depends | Evidence |
|---|---|---|---|---|
| [DONE] | WI-001 | tune: unweighted, no cap, val-only summary, --smoke | — | docs/kanban/done/WI-001.md |
| [DONE] | WI-004 | run_throttled.sh (CPUQuota 110%, MemoryMax 6.5G) | — | docs/kanban/done/WI-004.md |
| [DONE] | WI-002 | tune: xs_rank models, baselines, precision@K, grid | WI-001 | docs/kanban/done/WI-002.md |
| [DONE] | WI-003 | label-end-date purge (t1), purge = H | WI-002 | docs/kanban/done/WI-003.md |
| [DONE] | WI-006 | hygiene: drop sklearn `n_jobs=2` warning in baselines | — | docs/kanban/done/WI-006.md |
| [DONE] | WI-007 | run_throttled.sh: flock guard replaces fragile pgrep heuristic | — | docs/kanban/done/WI-007.md |
| [DONE] | RUN-1 | full tune (systemd-run --user CPUQuota 110% MemMax 6.5G), then --summarize | 001–004 | logs/p2ml_tune_2026_12_04.log; reports/p2ml_tune_summary_2026_12_04.md (72 groups, 16 controls) |
| [DONE] | WI-005 | 10-fold walk-forward on Tier A (via `--folds all --families`) | RUN-1 | docs/kanban/done/WI-005.md |
| [DONE] | WI-008 | deferred targets: tb-binary, lvol, dist_ext, lmfemae, meta | WI-005 | docs/kanban/done/WI-008.md |
| [RUNNING] | RUN-2 | one continuous supervised run: wf_{USD,CAD} + ext_{USD,CAD} | 005,008 | systemctl --user status p2ml-continuous; logs/p2ml_continuous_<date>.log |

Source: reports/handover_p2ml_2026_12_03.md §9–10; decisions config/tuning_overrides.yaml → p2ml_decisions_2026_12_03.
Continuous run: `scripts/p2ml_continuous.sh` (stages, auto-restart, RAM purge) → launched detached as `p2ml-continuous.service`.
