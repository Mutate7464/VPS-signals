# WI-099 (draft): Family-eval horizon exploration — pinned h=8 vs h=21

**Status:** DRAFT (parked 2026-11-20; not scheduled, admin to prioritize)
**Origin:** Stray edit found on `scripts/family_eval_ext.py` after WI-098 closed (uncommitted, reverted 2026-11-20). The edit's rationale is preserved here verbatim in substance:

- At HORIZON=21, b_hold prevalence collapses to 0.07–0.59% per family — the 21-bar vertical barrier swallows nearly all exits, so R12 is barely scorable.
- A pinned vertical barrier at **h=8** is the only candidate horizon where b_hold prevalence is high enough to score R12 meaningfully.
- WI-098 closed GREEN on the committed HORIZON=21 code (1 FDR survivor: nr_flags / USD xsec_vol_rank_bin). This WI would re-run the family eval at h=8 as a separate, pre-registered read-out — NOT a re-litigation of WI-098.

**Scope if picked up:**
1. Pre-register h=8 read-out (freeze + hash before any EVAL burn; virgin window `date >= 2026-08-21` still untouched).
2. Re-run `scripts/family_eval_ext.py` with HORIZON=8 (event-level, checkpointed, n_jobs=2).
3. Report per-family FDR survivors at h=8 alongside the h=21 results; compare.

**DoD (sketch):** new report path (do not edit frozen WI-098 reports), board row, PM_LOG bullets, EVAL window untouched.
