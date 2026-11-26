# Phase 2 screen: SCQA brief (2026-11-25)

Status: compute complete. Verdicts are PROVISIONAL until you ratify the four asks at the bottom.
Dashboard: `reports/viz/phase_2_screen.html` (prunes, alignment grid, verdicts, special-case comparison).

## What is being evaluated, and why (client summary)
- **Evaluated:** 93 non-redundant features (from 175 candidates) against 12 barrier cells at open(t+1) entry. A cell asks: within H bars, does the bar reach +U ATR before a floor (floor per ladder: U3→1.0, U5→1.5, U8→2.0, U12→3.0 ATR)? H ∈ {70, 90, 120}, U ∈ {3, 5, 8, 12}.
- **Why:** the next step is ML. Before any model, we need the inputs that carry information about these outcomes, stated per cell and checked across time. Redundant inputs add noise to a model and hide which inputs matter.
- **Intention:** produce a shortlist per target cell, with the reason each feature was kept or dropped, so the ML input set is chosen on evidence.

## Target (S/C/Q/A)
- **S:** Phase 2 needs a high-precision, tradable entry (budget <200 trades/yr).
- **C:** we do not know which features carry edge at which barrier geometry. 175 candidates are heavily collinear, and the earlier screen used close entry, which is not tradable.
- **Q:** which features, at which cells, show a rank IC or MI that is stable across folds and above noise? Which are redundant?
- **A (recommendation):** screen all 93 features against all 12 open(t+1) cells. Show each prune with its partner and ρ. Report per-cell survivors with per-fold reasons. Isolate with the effect-size tier (see Gate).

## Gate (S/C/Q/A)
- **S:** the gate decides which features enter each cell's shortlist.
- **C:** the earlier gate tested only C at close entry, and the 2026-11-24 ruling said A+B+C co-equal. The screen as built gates the 12 open C cells only.
- **Q:** what passes, per fold, and how strong is it?
- **A:** a fold passes when mean daily rank IC beats the noise ceiling, passes BH (q=0.10, family 186 per cell per fold) on IC or MI, and keeps its sign in ≥2 of 3 thirds. Global pass = ≥7 of 10 folds. Purge = 120 bars on the calendar index.
- **Finding, read this first:** the gate is not selective at U=12. Median |IC| is 0.018 against a ceiling of ~0.005, so most features pass on magnitude. Significance is cheap at ~4.4M rows. The decision variable is effect size, so the dashboard tiers each cell's best IC: material |IC|≥0.01, small 0.005–0.01, negligible <0.005.

## Special cases (S/C/Q/A)
- **S:** 658 bars have |ret1| > 50%, the largest at +1,444%. These look like bad prints or unadjusted actions. Their label windows cover 34,880 rows.
- **C:** a spike in a label window can make a feature look predictive.
- **Q:** include or exclude these rows?
- **A:** primary = include all rows (per ruling). Sensitivity = exclude the 34,880 rows whose label window contains an event. Survivor sets differ by at most 4 features per cell (symmetric difference; e.g. 90_5: 38 vs 36, with 3 primary-only and 1 excl-only). Special cases do not drive the result. The dashboard section E lists the changed features.
- **Caveat (unverified):** the earlier survivorship check counted 637 events in 163 symbols. My count is 658 bars. I have not reconciled the two counts.

## Prune (S/C/Q/A)
- **S:** a simpler model needs non-redundant inputs.
- **C:** v1 pruned with median-imputed warm-ups, which hid one collinear pair (amihud_3 vs amihud_233, ρ 0.961 complete-case).
- **Q:** which candidates were removed, and by what?
- **A:** pairwise-complete Spearman, greedy in (window, family, name), ρ ≥ 0.90 dropped. Result: 93 kept, 82 dropped (trend 22, volatility 18, momentum 12, liquidity 10, location 9, volume 7, heat 3, rank 1). Every drop lists its partner and ρ in the dashboard.
- **Sensitivity (unresolved):** the kept count depends on the sample. v1 = 100 (defect), v2 = 93 (this run), my earlier recheck = 90 (different sample). Expect ±3 features. A full-data correlation would remove the sample dependence; it costs more compute and has not been run.

## What aligns with the targets (provisional)
- **Priority cell (proposed): H90 U5**, the Phase-2 probe cell. 38 features pass the gate; 11 of those have material |IC|. Top: yz_8 (−0.042), natr_3 (−0.041), natr_34 (−0.041), yz_144 (−0.038), don_width_233 (+0.020), natr_55_rk55 (−0.017), don_width_13/8/21/5/34 (−0.010 to −0.015). Volatility-scale and channel-width features dominate.
- **Wider cells (U=12):** 82–83 pass, most at material magnitude. Real but weakly selective; they mostly restate volatility.
- **Abandoned at H90 U5 (55 features):** close_loc, gap_atr, range_atr, rsi/cmf/mfi at short windows, most heat features, and most longer-window hma/rsi features. Most fail the noise ceiling (354 fold failures at this cell; 142 BH; 20 sign stability).

## Not yet done
- A and B targets are not gated. Their open(t+1) variants are not built (`lbl_b_mfe_pre_90` and `lbl_a*` are close-entry).
- HAC lag is H per cell (70/90/120). The earlier lag of 90 for all cells changed survivor counts by ≤1.
- Two folds read the 2026 partial test year (data ends 2026-11-20).

## Ratification asks (reply with the numbers)
1. **Feature set:** accept prune v2 (93 kept) as the ML candidate set? Yes / no.
2. **Gate scope:** gate the 12 open C cells now and defer A/B until open variants are built? Yes / no.
3. **Shortlist rule (my proposal, not a gate):** a feature enters a cell's ML shortlist if it passes the gate AND |IC| ≥ 0.01 in that cell. Accept the 0.01 floor? Yes / no / other value.
4. **Special cases:** include all rows as primary with the exclusion case as sensitivity? Yes / no.

Basis: `data/processed/viz_prep/phase2_screen_v2.json`, `data/processed/interim/prune_v2.json`, `reports/phase2_screen_summary_v2.csv`, `logs/phase2_screen_v2.out`. Assumptions: rank IC against a binary label; normal approximation on Newey-West t; MI on 20 per-date rank bins every 21 bars. Nothing committed.
