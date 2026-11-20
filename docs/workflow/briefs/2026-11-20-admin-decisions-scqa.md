# Admin decision briefs — 2026-11-20 (SCQA, one per open admin-owned item)

Prepared by PM cycle 46. Each brief carries a REC (adopt/reject/defer) with confidence and
falsifier. All factual claims cite the frozen reports / PM_LOG entries named inline.
Ratification rule: verdicts are PROVISIONAL until admin answer in chat; record rulings in
BOARD + PM_LOG cycle 46.

---

## 1. WI-098 PROVISIONAL verdict ratification (nr_flags survivor)

**Situation** — WI-098 closed GREEN 2026-11-19: all 7 families × USD/CAD ran, every stage
EXIT:0, reports frozen in `reports/l0ext_eval/` (`nr_flags_summary.md`, cells table, m=4 BH
family per market). The chain is predictive-only (D-023 layer 1) — no trading claim.

**Complication** — the one FDR survivor is a *significant harm*, not a benefit: adding the
`nr4` family column makes every cell worse (USD `xsec_vol_rank_bin` delta −0.0014, p
0.00864, FDR YES; USD `b_hold` −0.0030; CAD −0.0008 / −0.0028). Cross-market min delta is
negative on both targets. Integrating the survivor would degrade the L1 library.

**Also found (new, this cycle)** — provenance defect: the chain ran at h=8 via an
*uncommitted* working-copy edit of `scripts/family_eval_ext.py` (HORIZON 21→8, mtime 18:14
on 2026-11-19, 3 min after the driver commit `f21bf23` at 18:11, before the 18:19–20:22
chain runs). The committed driver pins `HORIZON = 21` (line 68, no CLI override) and cannot
reproduce the frozen h=8 reports; the working copy was reverted on 2026-11-20, so the repo
state diverges from the evidence path. The verdicts themselves are unaffected (reports are
frozen), but reproducibility is broken.

**Question** — ratify or reject the PROVISIONAL verdict, and how to repair the driver
provenance?

**Answer (REC): REJECT the survivor integration; accept the WI-098 chain as a null result
with a committed driver repair.**
1. All deltas are negative — the FDR "survivor" flags degradation, not edge; adopting it
   would weaken both targets in both markets (evidence: `nr_flags_summary.md` cells table).
2. The other six families are null by construction (delta ≡ 0, no kept columns, no fits —
   `swing_levels_summary.md` et al.), so there is nothing else to integrate.
3. The h=8 driver state must be committed so the repo reproduces the frozen verdicts — a
   scoped fix commit (HORIZON 21→8 + one-line provenance note), gate re-run
   `uv run pytest tests/scripts/test_family_eval_ext.py -q`, no report edits.

**Confidence:** high on the REJECT (the sign is unambiguous across all four cells and both
targets). Medium on the exact repair shape — if the h=8 edit changed more than HORIZON
(the diff was ~217 lines), the honest fix is to reconstruct the chain-time script from the
reports rather than a one-line constant flip.
**What would change this:** any cell with a positive delta + FDR YES overlooked in the
frozen reports; or evidence the chain ran at h=21 (none found — every report table says h 8).

---

## 2. WI-084 G2 EVAL burn (L2-TB engine)

**Situation** — the L2-TB triple-barrier engine is built and green (commit `9e64a36`, 9
tests passed, fixed_h55 reproduction green pre-2022). G2 was ratified build-only 2026-11-19:
the EVAL burn is deferred, virgin window `date >= 2026-08-21` untouched. Data ends 2026-09-23
(USD) / 2026-09-22 (CAD), so the virgin window is ~24 trading days ≈ 500 entries.

**Complication** — the standing ruling already covers this: a future L2 EVAL needs a NEW
prereg + NEW split (D-027 closure; the `l2_rebuild_eval_2026_11_16` split is SPENT). The
open question is only *when* to freeze the prereg and burn.

**Question** — confirm the deferral (burn at the ~end-Dec-2026 ingest refresh) or burn now
on the thin window?

**Answer (REC): DEFER — hold the burn until the ingest refresh (~end of Dec 2026) grows the
virgin window; freeze the prereg (hash + commit) at burn time.**
1. A ~500-entry, 24-trading-day window risks an underpowered INCONCLUSIVE — a one-way door
   spent on weak evidence (the proposal's own sizing note: 120/60-entry folds are thin).
2. The draft prereg in `docs/workflow/briefs/2026-11-19-g2-l2tb-prereg-proposal.md` (4-block
   split, pre-burn amendments legitimate) is ready to freeze at burn time — no work is lost
   by waiting.
3. Nothing downstream consumes the L2-TB labels yet; the adopted L2 exit rule remains
   fixed_h55 unsized (WI-071-EVAL, ratified ADOPT).

**Confidence:** high — this re-affirms the existing G2 ratification rather than reversing it.
**What would change this:** an admin decision to prioritize an L2-TB read-out now despite the
thin window (option (a) in the proposal), or a new consumer of the labels appearing.

---

## 3. WI-081 l1-swing-levels full-universe eval

**Situation** — WI-081 closed GREEN (code `af55d25`); the full-universe feature build was
completed PM-side (`swing_levels_{USD,CAD}.parquet`, USD 2,593,425 / CAD 1,401,504 rows,
~0.05 core-h). Cycle 45 flagged the `l1-swing-levels` BH-FDR eval as an open PM-owned job.

**Complication** — WI-098 subsequently evaluated the swing_levels family: delta ≡ 0 by
construction on all four cells (no kept family columns → no fits run;
`swing_levels_summary.md`). The eval obligation is already answered by the frozen WI-098
reports.

**Question** — does the l1-swing-levels eval still need a separate run?

**Answer (REC): CLOSE — record the eval obligation as answered by WI-098 (null family, no
kept columns); no new burn, no new prereg.**
1. The family was built full-universe and evaluated under the same gate design (m=4 BH per
   market, predictive-only) — a second run would duplicate the frozen evidence.
2. The arm's design matrix (44 feats) vs baseline (45) confirms the family added no columns
   — there is no fit to run.
3. Only bookkeeping remains: board row + PM_LOG note that WI-081's eval tail is closed via
   WI-098.

**Confidence:** high. **What would change this:** if the admin wants a *different* target set
or learner for swing_levels than WI-098 used (xgboost, h8, `b_hold` + `xsec_vol_rank_bin`) —
that would be a new prereg, not a re-run.

---

## 4. WI-099 draft (h=8 R12 horizon follow-up)

**Situation** — WI-099 was drafted 2026-11-20 to preserve the stray-edit rationale: at
HORIZON=21 b_hold prevalence collapses to 0.07–0.59%, so h=8 is the only scorable R12
horizon. Parked for prioritization.

**Complication** — WI-098 already ran the entire family-eval chain at h=8 (via the
uncommitted working copy; every `reports/l0ext_eval/*_summary.md` cell table says h 8, with
`b_hold` as a scored target). WI-099's premise — an h=8 scoring read — is therefore already
satisfied at layer 1; the surviving content of WI-099 is the driver provenance repair named
in brief 1.

**Question** — keep WI-099 as a separate prereg'd WI, or fold it into the WI-098 repair?

**Answer (REC): FOLD IN and close the draft — the h=8 scoring question is answered by
WI-098's frozen reports; the only actionable residue is committing the h=8 driver state.**
1. WI-098 at h=8 already scored `b_hold` and `xsec_vol_rank_bin` across all 7 families with
   BH-FDR — a standalone WI-099 run would duplicate that evidence.
2. What is genuinely missing is repo reproducibility (HORIZON=21 vs the h=8 evidence), which
   is a one-commit fix, not a research WI.
3. If a future *EVAL-layer* read at h=8 is wanted, it belongs to the WI-084 burn decision
   (brief 2) — a new prereg there, not a new WI here.

**Confidence:** medium-high — hinges on the assumption that the ~217-line stray edit was
mostly the h=8 re-parameterization; if it contained substantive logic changes beyond the
horizon, the driver repair needs a careful reconstruction instead.
**What would change this:** evidence that the chain ran at h=21 (none found), or an admin
want for an h=8 EVAL-layer burn as a distinct prereg.

---

## Removed from scope (checked, already resolved)

- **PM CALIB prep `r` definition** — resolved 2026-11-15 (admin ruling): `r` =
  `t10_s5_d39_close` gross; panel built (`scripts/build_l2_prepared.py`, USD 62,782 / CAD
  22,289 rows). No decision needed.
- **WI-069/070 (sector map / sector pairs)** — D-027 sprint closed; superseded by the
  ratified D-027 outcome. Not re-opened here.
- **WI-083 (conditional on View 4)** — condition unmet; remains parked in draft/.
