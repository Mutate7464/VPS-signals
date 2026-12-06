# Handover: Phase 2 impact / redundancy / split review (2026-11-26)

Read first: `runs/2026-11-24_current_issues.md` (section "Impact, redundancy and split review").

## Status
- Phase 2 gate closed 2026-11-26, committed as `d2a23dd`.
- Post-gate work is UNCOMMITTED: quarantine additions, edge definition, redundancy viz, split scan, forward-A screens. Commit only on request.
- Phase 3 NOT started.

## Decisions on record
- Edge definition (stage only, not tradability): `config/tuning_overrides.yaml` → `phase2_edge_definition_2026_11_26`.
- Split quarantine: 87 integer-ratio events added to `config/quarantine.yaml` (human: "quarantine the 87"). File now 97 rows; all match a bar.
- Pending, human decides per item: 48 pruned features at |rho| 0.90–0.95. Default until decided: keep the kept partner, do not drop.

## Key numbers
- Kept 92: 91 pass the C gate in ≥1 of 12 cells. Pruned 83: 83 pass in ≥1 cell. The gate does not separate real from random at N≈4.4M.
- Median best |IC| (C family): pruned 0.029, kept 0.021.
- Split scan: 201 integer tier-1 moves at |ret|≥20%; 114 reversing (bad-print pattern, excluded); 87 quarantined; 28 tickers, mainly RIO 19, SDE 15, BMNR 9, ELE 7.

## Ruled-out dead ends
- Fractional ratio rules (p/q at 3% tolerance) for split detection at 20%: match ordinary moves (e.g. 7/10 = −30%). Rejected.
- Using "impact any cell" as a selection rule: non-discriminating (see Key numbers).
- Leaky A nowcast IC (~0.65): retired earlier.

## Next steps
1. Per-item decisions on the 48 pending pairs (viz: `reports/viz/phase_2_redundancy_review.html`, table §2).
2. Quarantine-aware loader: apply `config/quarantine.yaml` before any Phase 3 fit.
3. Decide whether to treat the ±233-bar feature window after each split as contaminated (≈0.05% of rows).
4. Commit the post-gate work on request (`phase-2: post-gate ...`).
5. Phase 3 precision@K on the decided feature set.

## Open / carried
- Forward-A persistence and sign: gated, no precision@K test yet.
- 658 vs 163 symbol count untraced; 637 figure not reproduced.
- Survivorship: out of scope per human.
