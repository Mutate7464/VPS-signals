# Raw brief — fractal-swing target & indicator validation (expanded fib suite, fully automated)

Provenance: facts gathered from repo artifacts 2026-11-21. Handover pack ("Hermes handover —
target and indicator validation", attached in chat 2026-11-21) inlined in full per admin
direction "incl everything" — pack narration compressed only where it described a
Hermes-takeover operating model that does not apply to this repo; no number, table, gate, or
spec dropped. Repo facts cite their artifacts inline.

---

## GOAL

One sentence: A fully automated, staged validation pipeline (Stage 1 event census → Stage 2
indicator testing → gated model card) that confirms or denies the **pack-spec
fractal-swing triple-barrier target (asymmetric 2.0σ/1.0σ barriers, Decision 4 — not the
D-016 symmetric ±k·ATR engine)** — with the Fibonacci window suite expanded to the project
grid including ≥90-day windows (144, 233) — on the repo's existing USD/CAD panels, with
every gate PASS/FLAG/FAIL reported mechanically from frozen evidence bundles.

## PRODUCT OBJECTIVE

The metric the plan optimises, before any item list: **out-of-sample discriminative power of
features against a correctly-specified, leakage-free target** — operationalised as the
acceptance-gate ladder in CONTEXT PACK §I (AUC 0.52–0.58, precision 1.5–3× base rate at
recall ≥10%, net-positive at 10 bp). The plan does NOT optimise AUC, accuracy, or win rate
directly; it optimises surviving those gates. Realistic effect size is Gu–Kelly–Xiu scale:
monthly OOS R² ≈ 0.3–0.5% for boosted trees. Any result an order of magnitude larger is a
leakage suspect first, a discovery second.

## CURRENT CONDITIONS (verified, from artifacts)

**Data (all present in-repo — no acquisition blockers):**
- `data/raw_ohlcv/market=USD/` = 608 parquet files; `market=CAD/` = 378 (D-016 live probe
  2026-10-29). Cols `date, open, high, low, close, volume, average, barCount`. Per-ticker
  coverage varies. **Raw OHLCV extends to at least 2026-11-06** (direct read 2026-11-21,
  Decision 29); the **L2 prepared panel** ends 2026-09-23 (USD) / 2026-09-22 (CAD) — those
  dates describe the prepared panel, not raw parquet. This plan touches nothing after
  2025-08-20 (Decision 26).
- Virgin window `date >= 2026-08-21` (~55–70 trading days by the raw read; the exact count comes from the probe; the earlier
  24-day estimate came from the prepared panel) is reserved for the L2 EVAL burn — untouched by
  everything in this plan.
- `features_CAD.parquet` = 701,599 × 92 (90 feature cols, 315 symbols) — a stale
  feature-build artifact (Decision 24), not the census universe.
- No 300-ticker manifest exists and none is needed: the universe is the repo's existing
  post-quarantine panel = all raw-OHLCV parquet symbols passing the per-symbol
  minimum-history probe per window (Decision 24; the WI-017 probe step covers spans).
  Admin ruled 2026-11-21: "all data can be included" — the pack's blocker list (target
  decision, manifest, VPS/SSH verification, data contract) is DESCOPED; this plan only
  aligns target metrics and features on existing data.

**Standing machinery this plan reuses (do not re-derive):**
- **D-016 (accepted 2026-10-29):** triple-barrier labels — profit `+k·ATR_t`, stop `−k·ATR_t`,
  k ∈ {1.5, 2.0} probed, one ships per horizon; vertical barrier ∈ fib ladder {8, 21, 55,
  144, 233}; 3-class outcome (profit-take / stop / time± sign-of-return); legacy `y_*`
  labels retired to legacy-baseline (rebuildable, never deleted). Meta-labeling on E5
  primary (top-decile rank per date/market, long side; top-2-decile training expansion).
- **Unified window grid (D-016, measured 2026-10-29):** smooth families use every-other-fib
  {3, 8, 21, 55, 144, 233} — adjacent-window |ρ| measured 0.89–0.99 on dense grids; ratio
  ≥2.6 decorrelates. Fast families (kama_er, hurst, entropy, vwap_zscore) keep dense windows.
- **PurgedWalkForwardSplit** gains per-target `embargo_td = max(20, horizon)` (D-016
  precondition fix — 20 is insufficient at h≥55).
- **WI-017 (spec confirmed 2026-10-31):** brute-force USD study, full Fibonacci 3–233 = 17
  windows (pure-fib 3,5,8,13,21,34,55,89,144,233 ∪ 3×fib 3,6,9,15,24,39,63,102), base
  targets = peak/bottom + ±10% barrier touch + ±5% stay band per window; run 2 =
  triple-barrier/velocity family on run-1 outputs. Isolation: `src/wi017/`,
  `reports/wi017/`, descriptive only, no frozen-path writes.
- **WI-016 (DONE, re-gated ACCEPT 2026-10-31):** CAD triple-barrier meta shortlist, 133
  TRADE / 15 NO_TRADE @ 20+5 bps; OOF precision 0.568, AUC 0.51–0.53 (discrimination
  ceiling already observed — consistent with the pack's realistic-targets table).
- **WI-098 (closed GREEN 2026-11-19, verdict PROVISIONAL-REJECT on the one FDR survivor):**
  7-family eval chain null; `nr_flags` survivor is a significant harm (all deltas negative).
  Driver provenance defect: chain ran at h=8 via uncommitted edit; committed driver pins
  HORIZON=21. **RESOLVED 2026-11-21 (verified in-repo):** repair committed as `5da20a7`
  ("fix(WI-098): commit driver at h=8 … REJECT nr_flags survivor integration; close WI-099
  draft"); `scripts/family_eval_ext.py` line 68 now reads `HORIZON = 8` with the
  provenance comment. Task 0(a) verifies and records this; no repair work remains.
- **WI-081:** closed; swing_levels full-universe build done (`swing_levels_{USD,CAD}.parquet`,
  USD 2,593,425 / CAD 1,401,504 rows); eval obligation answered by WI-098 (null).
  **Relation to this plan (intake resolution):** the WI-081 swing_levels family is a
  swing-derived FEATURE set from the WI-016-era machinery — it does not implement the
  Decision-4 fractal event spec (0.75×ATR filter, confirmation at i+N, triple-barrier from
  the confirmation bar). Task A implements that generator fresh; Task 0(e) documents the
  relationship; whether any swing_levels columns join the Task-B feature list is decided by
  the §C priority list and Task-C clustering, not by assumption.
- **WI-084 / L2-TB engine:** built and green (commit `9e64a36`); G2 EVAL burn deferred to
  ~end-Dec ingest refresh; `l2_rebuild_eval_2026_11_16` split is SPENT — any new EVAL needs
  a NEW prereg + NEW split (D-027 closure).
- **Sector map exists (verified 2026-11-21):** `config/sector_map.csv` (WI-073
  consolidation; USD 631/674 panel symbols non-blank, CAD 378/394); 59 panel symbols blank
  (candidate: ETF/trust) with conflicts recorded in `data/sector_map_conflicts.csv` — the
  Task-E sector slice uses this map, blank-sector symbols grouped as "unmapped".
- Standing verdict to test against: WI-009 series triple-confirmation — "the E5 factors
  themselves are the signal"; XGB on the 89-feature pool added nothing at the old labels.
  WI-015 first positive alignment: long-horizon vol/range features (`bb_width@233`,
  `range_width@233`, `amihud@89`, `yangzhang@144`, `atr_pct@233`) — the aligned family was
  *out of pool* until D-016 admitted it.
- Constraints carried by AGENTS.md: n_jobs=2, float32, symbol-sequential (~608 USD parquet
  read one symbol at a time, no all-ticker frame), 2 vCPU/8 GB, point-in-time trailing-only
  features, daily shortlist + human gate, **no order execution ever**.

**What does not exist yet:** the fractal-swing event definition (swing high/low with ATR
significance filter, confirmation at bar i+N) as a target/event generator; the Stage 1
census; the Alphalens-style per-feature tear sheets; the clustered-MDA importance work. No
published census of Fibonacci swing windows on US equities exists, and no published
pre-event volume profile at fractal peaks/bottoms was found — both numbers must come from
this plan's census, not from a blog or a different market.

## IDEAL RESULT

A staged, fully automated execution plan with these properties:

1. **Stage 1 — event census (no model):** fractal swing events for the EXPANDED window
   ladder, per-window and pooled census, truncation leakage test, base rates, triple-barrier
   class balance — with per-window drop/keep verdicts applied mechanically.
2. **Stage 2 — indicator testing:** one tear sheet per cluster keeper, overlap/redundancy
   map, SFI + purged MDA + clustered MDA + drop-column, shuffled-label null, BH-FDR,
   Harvey–Liu–Zhu t-hurdle, Deflated Sharpe — every feature tried reported, including failures.
3. **Model card:** PASS/FLAG/FAIL against the acceptance gates as written; FLAGS reported
   with their narrowing ("works at N=144 only, high-vol tercile only").
4. **Older-WI reconciliation:** an explicit up-to-date check that WI-016/017/081/084/098,
   D-016, and the board reflect current information before Stage 1 runs (statuses, spent
   splits, reserved windows, the WI-098 driver repair).
5. Every completed task returns a frozen evidence bundle: code revision, data manifest
   version, config, output tables, charts, one-page Markdown summary with the decision rule
   applied and the gate outcome. Reports PASS / FLAG / FAIL with measured value beside
   threshold — never a number not in the bundle.
6. No XGBoost promotion inside this plan. Promotion is a separate admin decision after the
   Task-E report.

## CONSTRAINTS

- Research shortlist only. No automated order execution, ever. Human gate unchanged —
  it governs EXECUTION; this run emits research artifacts only (Decision 2 boundary), and
  the two human checkpoints inside the run are the Stage-1 re-registration STOP and the
  Task-E card adoption.
- The Gu–Kelly–Xiu monthly OOS R² (~0.3–0.5%) is a DIAGNOSTIC scale reference for any
  return-model diagnostic run inside Stage 2; no acceptance gate assigns it — this plan's
  gates are the classification/ladder rows of the gate table.
- n_jobs=2, float32, symbol-sequential; no all-ticker frame. 2 vCPU / 8 GB.
- Point-in-time trailing-only features; embargo_td = max(20, horizon); random splits
  prohibited; final 12-month hold-out untouched until feature set + thresholds frozen.
- Data: raw OHLCV reaches ≥2026-11-06 (Decision 29); the 2026-09-23/2026-09-22 ends
  describe the L2 PREPARED panel only. This plan touches nothing after 2025-08-20. Virgin
  window `date >= 2026-08-21` reserved for the L2 EVAL burn — off limits to this plan.
- Frozen artifacts untouched: `reports/l0ext_eval/`, WI-016 shortlist, G2 prereg drafts.
- No dashboard build authorized — static exports (CSV/Parquet tables, chart images,
  Markdown summary).
- **"All data can be included" vs the 2025-08-20 cutoff — not a contradiction:** the
  admin ruling descopeS the pack's DATA-AVAILABILITY blockers (everything needed is
  in-repo); the 2025-08-20 cutoff exists because hold-out SCORING is deferred (R4) and
  thresholds must not read rows they will be judged against. Both stand together:
  availability is full; usage is disciplined.
- New EVAL-layer claims need a new prereg + new split (D-027 closure).
- Cost: pipeline runs on existing VPS; no new data purchases required for Stage 1/2.

## DECISIONS ALREADY MADE (numbered — do NOT re-propose)

1. **Window ladder EXPANDED (admin 2026-11-21, "at least 90 days+"):** fractal swing events
   are defined for N ∈ {3, 5, 8, 13, 21, 34, 55, 89, 144, 233} (pure fib, superset of the
   pack's {3,5,8,13,21} and reaching the project grid's 144/233). Full window = 2N+1 bars.
   The pack's drop rules (<30 events/year pooled → diagnostic; median swing <0.5 ATR → drop)
   decide which windows survive to the primary model — at N=144/233 the census will likely
   show few events per ticker; pooled counts across ~315+ symbols decide, not intuition.
   Vertical barriers are governed by Decision 4b (primary = 21 bars for all N; N-matched
   secondary pre-registered for N ∈ {55, 89, 144, 233}) — this supersedes the D-016
   vertical ladder for THIS plan's labels only.
2. **Fully automated progression (admin 2026-11-21):** tasks run sequentially WITHOUT
   intermediate human sign-off between tasks; every gate is applied mechanically from the
   evidence bundle. The human gate exists at (a) the execution boundary (no orders ever),
   and (b) target re-registration — if Stage 1 rejects the target outright, the pipeline
   STOPS and emits a re-registration memo for admin (a re-registered target is a human
   decision, per the pack). Task C's keeper map is PUBLISH-ONLY: keepers are selected
   mechanically by the Task-C rule (Decision 22: best Task-B information ratio; ties
   cheapest/most stable), the map lands in
   the evidence bundle, and admin may veto retroactively — it does not block. The
   automation boundary: this plan emits RESEARCH ARTIFACTS ONLY — nothing is emitted into
   the daily shortlist pipeline until admin adopts the Task-E model card; the standing
   "daily shortlist + human gate" constraint governs execution, not this research run.
   The two human checkpoints inside the run are the Stage-1 re-registration STOP (if
   triggered) and the Task-E card adoption.
3. **No blockers (admin 2026-11-21):** the pack's four blockers are descoped. All data is
   in-repo; the plan only aligns target metrics and features. The 300-ticker manifest is
   replaced by the repo's existing post-quarantine universe; "data manifest version" in
   each evidence bundle = the repo commit hash + the WI-017 probe output (per-symbol spans).
4. **Event spec (pack, admin-ratified 2026-11-21):** swing high at bar i where high[i] is
   the max over bars i−N to i+N (symmetric for swing low); significance filter = swing from
   prior opposite extremum ≥ 0.75 × ATR(14) as % of price; confirmation at bar i+N — every
   feature/signal/tradeable timestamp uses i+N; extremum bar i is for labelling/measurement
   only. Primary label = triple-barrier from the confirmation bar (profit-take 2.0 × trailing
   σ, stop 1.0 × σ, σ = 20-day exponentially weighted; vertical barrier — see Decision 4b)
   → classes +1/−1/0. Fixed-horizon +10% and time-to-±10% are DIAGNOSTIC ONLY, never the
   training target. **Barrier-scale note (intake resolution):** this pack spec is
   deliberately distinct from the D-016 L2-TB engine spec (symmetric ±k·ATR, k ∈ {1.5, 2.0}).
   Both exist in the repo; Task 0's reconciliation note documents the relationship; no
   relitigating either. **Direction:** the census reports long-at-bottom and short-at-peak
   descriptively; the Stage-2+ primary is the meta-label variant (fractal direction sets
   the side; the model predicts only P(trade profits)), per Decision 8 / D-016 §4.
4b. **Vertical barrier (pre-registered here, resolving intake Q1):** PRIMARY vertical =
    21 bars for all N (pack Decision 4 unchanged). PRE-REGISTERED window-matched SECONDARY
    variant: vertical = N for N ∈ {55, 89, 144, 233} (admin 2026-11-21 "project parameters,
    at least 90 days+"). Both are reported in the Task-A census per (vertical, N) pair;
    Stage-1 drop rules apply to the primary. 89 is admitted as a pre-registered VERTICAL
    only — the D-016 feature-window ladder {3, 8, 21, 55, 144, 233} is unchanged.
5. **Leakage rule (pack, absolute):** a centred fractal at bar t uses N future bars — the
   unshifted version is for LABELS ONLY; every feature uses the version shifted by N
   (published at t+N). ZigZag last leg repaints → descriptive only, may emit an event only
   on its confirmation bar. Every feature passes a truncation test: value at t computed on
   data cut at t must equal its value on the full dataset.
6. **"Middle of the move" metrics are descriptive only** (computable only in hindsight) —
   never live features.
7. **Relation to WI-017:** complementary, not a replacement. WI-017 sweeps all fib windows
   on fixed-horizon barrier/stay base targets (descriptive brute-force confirmation); this
   plan builds the fractal-swing EVENT + triple-barrier LABEL target on the same panel.
   Reuse WI-017's window definitions, probe outputs, and symbol-sequential machinery.
   Where this plan's Stage-1 census overlaps WI-017 run-1 outputs, reuse the frozen
   artifacts instead of recomputing.
8. **Meta-labelling** (side from fractal direction, model predicts only P(profit)) is the
   model stage after gates pass — per D-016 §4.
9. **Model routing:** current default z-ai/glm-5.3-flash, fallback anthropic/claude-haiku-5.5
   (2026-10-18). This governs the LLM agents DRIVING the pipeline (Hermes/OpenCode task
   execution), not the statistical pipeline itself — Python/XGBoost do every calculation
   regardless of routing. The pack's DeepSeek-vs-GLM conflict is resolved in favour of the
   routing ladder; the product document's DeepSeek reference is superseded.
10. **σ definition (intake assumption made explicit):** σ in Decision 4 = 20-day
   exponentially weighted standard deviation of daily log returns, trailing-only.
11. **Census scope vs hold-out and virgin window (intake resolution, supersedes the
    earlier draft):** the virgin window (dates ≥ 2026-08-21) is excluded from EVERYTHING in
    this plan — census included. The final 12-month hold-out is
    2025-08-21 → 2026-08-20 (Decision 26) and is likewise untouched by the Stage-1 census,
    the drop
    rules, and all Stage-2 training: the census and its base rates run on data through
    **2025-08-20 only**, so the thresholds the plan "freezes in advance" cannot be
    contaminated by rows they will be judged against. Scoring the hold-out remains
    deferred (R4). Cost: the census loses ~12 months of events (~6% of a 20-year panel) —
    acceptable for a leakage-clean freeze.
12. **Units (intake resolution):** all window/barrier N values are TRADING BARS (as
   everywhere in this repo), not calendar days — admin's "at least 90 days+" means the
   ladder extends to ≥90 trading bars, i.e. 144 and 233. **89 is included** as the fib
   predecessor of 144 (it is a pure-fib ladder member and one bar short of the 90-bar wording
   threshold; the drop rules — not the wording — decide whether it survives).
13. **Label-ship rule (intake resolution):** this plan scores ONLY the Decision-4
   asymmetric fractal target. The D-016 symmetric engine is separate machinery, unchanged,
   and is not re-scored here; no dual-primary conflict exists. A Task-E PASS does not ship
   anything — per Decision 6, promotion is a separate admin decision; the card's PASS is
   the input to that decision, and nothing enters the daily shortlist until admin adopts.
14. **Meta-labelling scope (intake resolution):** this plan's meta-label variant uses the
   FRACTAL direction as the side. The D-016 E5-primary event definition is NOT a second
   setup run in this plan; it remains D-016's shipped machinery. No parallel meta-labelling
   experiment.
15. **Base-rate year-variation threshold (intake resolution):** per window, test
   homogeneity of the +5% base rate across years with a chi-square test; p < 0.01 → that
   window's base rates are not poolable → the window is EXCLUDED from the primary model
   (stays a diagnostic) and is named in the Stage-1 report. A target-level STOP with
   re-registration memo triggers only if the class-balance rule (any class >80%, R7) fires
   or a MAJORITY of surviving windows fail the year test — one unstable window does not
   stop the pipeline.
16. **Task 0(a) is verification-only (intake resolution):** the WI-098 repair is already
   committed (`5da20a7`, verified in-repo 2026-11-21). Task 0 records the commit hash; if
   it had been absent, the repair (scoped commit + pytest gate re-run) would be Task 0's
   first action — it is not needed.
23. **Side-aligned classes (intake resolution):** classes are SIDE-ALIGNED. For a swing
   LOW (long side), +1 = the upward profit barrier (2σ above the confirmation close) is
   touched first; for a swing HIGH (short side), +1 = the downward profit barrier (2σ
   below) is touched first; −1 = the 1σ adverse barrier; 0 = vertical timeout. The binary
   collapse for the AUC/precision gates is "+1 (side-aligned profit-take first) vs not".
   **Stage vs stage (supersedes the "Stage-2+ primary" phrasing in Decision 4):** Tasks
   B–E operate on the 3-class/binary-collapse learner (Decision 21). The meta-label
   variant is the POST-ADOPTION model stage (Decision 8/14) — it is not a Stage-2 run.
24. **Census universe (intake resolution):** Stage 1 runs on ALL raw-OHLCV parquet symbols
   (USD 608 / CAD 378 files) that pass the per-symbol minimum-history probe for a given
   window — NOT the 315 legacy features_CAD symbols (a stale feature-build artifact) and
   not the sector-map panel count. Features in Stage 2 run on whatever symbol set the
   Stage-1 census certifies per window.
25. **Net-of-cost gate object (intake resolution):** no strategy is claimed, so the cost
   gate is applied as a DIAGNOSTIC on the naive event rule implied by the binary collapse:
   at the operating point, enter one unit at the confirmation-bar close of each predicted
   +1 event, exit at first barrier touch or the vertical barrier; per-event gross return
   minus 5 and 10 bp one-way per entry and exit. Turnover = certified events/year, POOLED across the certified universe (per-ticker rates
   reported descriptively beside it). This
   measures whether the per-event edge survives round-trip costs — it is not a sized
   strategy and makes no Sharpe claim without the Deflated-Sharpe hurdle. **Cost
   semantics (pack-faithful):** 5 and 10 bp are ONE-WAY PER LEG — entry and exit are each
   charged, so 10 bp/leg = 20 bp round trip. The pack's "net at 10 bp" therefore means
   20 bp round-trip deduction.
26. **Hold-out span (intake resolution):** extended to a full 12 months backward from the
   virgin-window edge: **2025-08-21 → 2026-08-20** (supersedes the earlier 2025-09-23
   start everywhere in this brief). Census, drop rules, and all training use data through
   **2025-08-20 only**.
27. **σ decay parameter (intake resolution):** σ = pandas-convention `ewm(span=20,
   min_periods=20)` standard deviation of daily log returns, trailing-only — i.e. decay
   α = 2/(20+1), effectively a ~10-day half-life over a 20-bar span.
28. **Equal-weighted panel index is a date series, not a feature frame (intake
   resolution):** the "no all-ticker frame" constraint bars materialising per-symbol
   feature matrices for all tickers at once; a per-date cross-sectional MEAN series
   (one row per date, computed from raw parquet in a first cheap pass) is a market series,
   permitted as precompute. Cross-sectional ranks/z-scores likewise compute per-date from
   raw OHLCV in the same first pass, then join per-symbol in the sequential pass.
29. **Data end (intake resolution, CORRECTED 2026-11-21 by direct read):** raw OHLCV
   parquet extends BEYOND the previously assumed end — sampled USD file (`symbol=A`)
   reaches **2026-11-06**. The "2026-09-23/2026-09-22" ends describe the L2 PREPARED
   panel (2026-11-20 admin brief), not raw parquet. Ruling: the virgin window
   (≥2026-08-21) remains RESERVED regardless of its true size (~70 trading days, larger
   than the 24-day estimate); the census/hold-out dates (Decision 26) are UNCHANGED —
   everything in this plan still stops at 2025-08-20. Post-2026-09 raw rows are simply
   not touched by this plan.
30. **Decision 21 wording fixed:** the 3-class SCHEME (+1/−1/0 = profit-take / stop /
   timeout) is shared with D-016; the barrier CONSTRUCTION (2σ/1σ asymmetric vs ±k·ATR
   symmetric) is deliberately distinct. Same scheme, different barriers — no contradiction.
31. **Task-B horizon H=8 (intake resolution):** intentional. H is the set of FORWARD
   RETURN horizons at which rank IC is measured (IC decay view); it includes 8 because the
   D-016 ladder uses it and short-horizon IC decay is diagnostic gold. H-membership is a
   measurement choice, NOT a claim that 8 is a vertical barrier of this plan's label.
32. **Pre-event profile anchor (intake resolution):** bars −20…0 are anchored at the swing
   EXTREMUM bar i, all measurements trailing-only (data ≤ i). The confirmation bar i+N
   carries the tradeable timestamp; the profile describes what preceded the extremum and
   must not read forward.
33. **Significance filter unit (intake resolution):** the 0.75 threshold is in ABSOLUTE
   ATR units: swing magnitude (|price at extremum − price at prior opposite extremum|) ≥
   0.75 × ATR(14) at the extremum. The pack's "as a percentage of price" phrasing means
   ATR-relative sizing (scales with the instrument), not a percentage-threshold filter;
   the census also reports the swing in % of price and in ATR units (both, as specified).
34. **Sector slice universe (intake resolution):** Task E slices the CENSUS universe
   (Decision 24) by sector; sector-map symbols with no raw parquet are ignored, and
   blank-sector census symbols group as "unmapped".
17. **Window grid scope (intake resolution):** pure-fib only — N ∈ {3, 5, 8, 13, 21, 34,
   55, 89, 144, 233}. The 3×fib ladder (3, 6, 9, 15, 24, 39, 63, 102) was WI-017's
   brute-force grid, measured adjacent-|ρ| 0.89–0.99 near-clones; it is OUT of this plan's
   ladder. Where useful, the census notes comparisons against frozen WI-017 outputs (R8).
18. **Stage-2 model class (intake resolution):** XGBoost via the repo's existing trainer
   machinery (n_jobs=2, float32, symbol-sequential) — for tear-sheet-adjacent fits, SFI,
   MDA, clustered MDA, drop-column, and the AUC/PR numbers. The pack's own promotion path
   names XGBoost; no new learner is introduced.
19. **Stability-gate reference (intake resolution):** "AUC within ±0.03" is measured
   around the POOLED out-of-sample AUC for the frozen feature set.
20. **SPY/VIX features (intake resolution — repo fact):** no SPY or VIX series exists in
   `data/raw_ohlcv/` (verified 2026-11-21), and the plan acquires no external data.
   SPY-relative 20-day return is replaced by the market-relative return vs the
   EQUAL-WEIGHTED PANEL INDEX (cross-sectional mean return, computed in-repo, point-in-time)
   — same construction intent, zero acquisition. The 5-day VIX-change feature is DROPPED;
   its slot is covered by the volatility-regime interaction already in the priority list.
   Cross-sectional ranks/z-scores (already priority features) provide the market-relative
   centreing.
21. **Class scheme and Stage-2 learner target (intake resolution):** the label classes
   +1/−1/0 (Decision 4) ARE the D-016 three-class scheme (profit-take / stop / vertical
   timeout) — same construction, different notation; no second scheme exists. The Stage-2
   learner is XGBoost (Decision 18) fit to the 3-class label under log-loss; the
   DISCRIMINATION and OPERATING-POINT gates read on the binary collapse "profit-take first
   (+1) vs not (−1 or 0)", whose prevalence is the stated base rate — AUC, precision, and
   recall are all on that binary event. The fractal-side META-LABEL variant (Decision 8/14)
   is the post-adoption model stage, not a Stage-2 run.
22. **Decision 2 keeper wording amended:** keepers are selected mechanically at Task C from
   Task-B results only (best information ratio; ties → cheapest/most stable) — the pack's
   "best Q1+Q3" rule cannot run at Task C because Q3 does not exist yet; Task D supplies
   Q3 and its drop-column check can reverse a keeper (logged, never hidden).

## RESOLVED AT INTAKE (2026-11-21 — was OPEN QUESTIONS; answers derivable from admin
## direction and prior rulings, recorded so the planner does not re-open them)

**R1 — Vertical barrier:** Decision 4b. Primary vertical = 21 bars for all N;
window-matched vertical = N pre-registered for N ∈ {55, 89, 144, 233} as a SECONDARY
census variant. (RESOLVED, admin direction "project parameters, at least 90 days+".)

**R2 — Task C checkpoint vs full automation:** Decision 2 as amended — keeper map is
publish-only, keepers chosen mechanically, admin veto is retroactive, nothing blocks.
(RESOLVED, admin "fully automat".)

**R3 — Barrier-scale conflict pack vs D-016:** Decision 4 barrier-scale note. This plan's
label is the pack spec (2.0σ/1.0σ asymmetric); D-016's symmetric ±k·ATR is the existing
L2-TB engine, untouched. Task 0 documents the relationship. (RESOLVED.)

**R4 — Hold-out / EVAL timing:** Task E reports purged walk-forward OOS ONLY. The final
12-month hold-out is **2025-08-21 → 2026-08-20** (this pair governs everywhere — Decision
26); it is untouched by the
census, drop rules, and all training; its SCORING is
deferred — it happens after the ~end-Dec-2026 ingest refresh under a NEW prereg + NEW split
(D-027 closure; the
`l2_rebuild_eval_2026_11_16` split is SPENT). The virgin window ≥2026-08-21 is excluded
from everything in this plan. (RESOLVED, consistent with the 2026-11-20 WI-084 deferral
ruling.)

**R5 — Universe/markets:** Stage 1 census runs BOTH markets (USD 608 + CAD 378 parquet —
admin 2026-11-21 "all data can be included"). Stage 2 tear sheets run USD primary, CAD as
replication after the USD read is clean (`--market` parametrisation exists). (RESOLVED.)

**R6 — Stability-gate slices definition:** "5 windows or slices" = the top-5 PRIMARY
windows by pooled event count among those surviving Stage-1 drops (ties broken by longer
window N first, then alphabetical); if fewer than 5 survive,
pad to 5 with volatility-tercile slices of the pooled sample (pre-registered order:
tercile-high, mid, low, then year-split halves). Named here so the gate is mechanical.

**R6b — Card aggregation rule (intake resolution):** the Task-E card's overall verdict is
mechanical: overall PASS = every gate row PASS; overall FLAG = no row FAILs and at least
one row FLAGs (reported with its narrowing); overall FAIL = any row FAILs. No judgement
step between rows and verdict.

**R7 — Trials ledger and class-dominance threshold:** every task appends each evaluated
(feature × window × threshold × variant) combination to a machine-readable
`trials_ledger.jsonl` in its evidence bundle; "total trial count" = ledger row count.
"One class dominates balance" (target-viability FAIL) = any class share >80% pooled.

**R8 — WI-017 reuse scope:** reuse window definitions, per-symbol span/probe outputs, and
symbol-sequential machinery ONLY. WI-017's fixed-horizon base-rate outputs are NOT reused
as this plan's base rates — the event definitions differ (fractal swing + ATR filter +
triple-barrier vs fixed-horizon barrier/stay touch). Where numbers coincide, the census
recomputes under its own definition and notes the comparison.

**R9 — N=233 feasibility:** full window = 467 bars; symbols with insufficient history
contribute no events at that N (handled by the census, verified per-symbol by the existing
WI-017 probe step). Not an assumption — a census output.

## ALREADY PLANNED — do NOT re-propose

- D-016 label machinery, probe-first gate (BH-FDR + same-sign clause + 5-seed placebo),
  meta-labeling on E5, actions path into the WI-014 shortlist artifact.
- WI-017 full-fib window grid, base-target sweep, redundancy-relaxed prune policy.
- WI-098 family-eval chain results (null); its only residue is the driver commit.
- WI-084 L2-TB engine + deferred G2 EVAL burn (end-Dec refresh, new prereg).
- PurgedWalkForwardSplit embargo fix; cost overlay at probe stage (~200 trades/yr ≈
  1 action/day, NO_TRADE default).
- The harness for evidence bundles and the daily shortlist + human-gate pipeline.

## CONTEXT PACK

### A. Best-practice patterns to copy (pack, in full)

| Pattern | What it does | What to copy for this project |
|---|---|---|
| Alphalens tear sheet | Judges one factor at a time | IC, quantile spread, turnover, rank autocorrelation |
| López de Prado importance triptych | Separates real power from substitutes | Single-feature, purged MDA, clustered MDA |
| Triple-barrier + meta-labelling | Labels by first barrier touched | Volatility-scaled label, side separated from sizing |
| Gu–Kelly–Xiu benchmark | Sets the realistic scale of success | Monthly OOS R² near 0.3–0.5% is strong |

- **Alphalens-style tear sheet:** quantile-sorted forward returns per factor; predictive
  factor shows a MONOTONE quantile spread, not one good bucket. Report IC (rank correlation
  of factor vs forward return) as mean, sd, t-stat, information ratio; quintile turnover;
  rank autocorrelation. Screening guides: mean IC >0.05 good, >0.10 excellent; IR >0.5
  good; turnover >~50%/period needs very strong returns to survive costs. These are guides;
  the pass marks are the acceptance gates (§I).
- **López de Prado importance (AFML 2018):** MDI is in-sample and splits credit between
  correlated substitutes (six copies of one signal can each rank below a weaker unique
  feature). MDA — permute one feature, measure OOS score drop, scored by log-loss under
  purged CV — is the honest ranking. SFI (one feature alone) answers standalone power.
  Clustered MDA (permute whole correlation clusters) is the prescribed fix for substitution;
  one multi-market replication found clustered MDA did not reliably beat plain MDA and
  top-feature overlap across validation paths ranged ~0.26–0.58. **Lesson: report
  stability; never trust a single ranking.**
- **Triple-barrier + meta-labelling:** profit-take, stop-loss, and time barriers scaled to
  trailing volatility; label = first barrier touched. Meta-labelling: primary rule decides
  direction; secondary model decides only whether to act.
- **Realistic scale:** Gu–Kelly–Xiu monthly OOS R² ≈ 0.34% (boosted trees), 0.40% (best
  neural net), OLS negative. Note: published GKH values differ between paper and later
  summaries (~0.34–0.70%); this plan uses the conservative end. Results an order of
  magnitude larger = leakage suspect first.

### B. Stage 1 — census calculations (commission exactly; no model involved)

Run per window N, per ticker, then pooled; split by volatility tercile, sector (if mapped),
year, and market regime:

- **Event census:** event count; events per year; share of events with a same-direction
  event within 21 bars (overlap rate).
- **Duration:** bars from prior opposite extremum to this extremum — median, IQR.
- **Swing size:** in % and in ATR units — median, IQR, share of swings under 0.5 ATR.
- **Middle of the move:** bars from 25%→75% of the swing (middle 50%) and 12.5%→87.5%
  (middle 75%), each as a share of total duration. Tests whether moves accelerate in the
  middle. Hindsight-only — descriptive of the target, never a live feature (Decision 6).
- **Base rates:** share reaching +5% and +10% before −5%/−10%; triple-barrier class balance
  (+1/−1/0 shares), per window and horizon.
- **Pre-event profile inputs** (bars −20→0, trailing-only): volume ratio vs 60-bar median;
  volume z-score; ATR(14)%; realised vol at 5/10/20 days. Stage-1 measurements of the
  event; whether they predict anything is Stage-2's question.
- **Post-event (label side only):** MFE/MAE, time to each barrier, triple-barrier outcome.
- **Dependence checks:** autocorrelation of returns and squared returns, lags 20–40,
  Ljung–Box. Expected: weak in raw returns, strong persistent in squared returns (vol
  clustering). Strong raw-return autocorrelation = data-error suspect (splits/stale prices)
  before alpha suspect.
- **Stationarity:** ADF and KPSS on log returns (not prices) for any series fed to an
  autoregression.

**Stage-1 decision rules:** drop a window from the primary model if <30 events/year pooled
or median swing <0.5 ATR — **the median-swing drop rule is measured on the PRE-filter
distribution (all detected fractal swings, before the 0.75×ATR(14) significance filter);
the target-viability gate's "median swing ≥1 ATR" is measured on ADMITTED events
(post-filter)** — the census reports both distributions so neither rule is unreachable.
The two thresholds intentionally measure different distributions: the 0.5-ATR drop rule
screens whether the window detects meaningful swings at all (pre-filter); the 1-ATR
viability gate tests the admitted target (post-filter).
Keep dropped windows as diagnostics. Expected: the drop rules threaten N=3/5 on noise and
N≥89 on event count; N=144/233 are in the ladder by admin order and the drop rules make
their demotion to diagnostics cheap (census-only cost) — that is the intended mechanism,
not a defect. Reject the target outright if class balance is
so extreme a constant prediction scores well (any class share >80% pooled, R7), or base
rates vary so much by year no pooled
number is honest — in that case STOP, emit a re-registration memo (one window, one
direction, one vol regime proposed), and re-register before proceeding (Decision 2, re-registration clause).
**Year-homogeneity granularity (Decision 15 governs — this paragraph's blanket
"varies so much by year" STOP wording is superseded):** a single window failing the
chi-square year test is EXCLUDED from the primary model only; the target-level STOP
fires solely on the R7 class-balance rule or a MAJORITY of post-drop SURVIVING windows
failing the year test (denominator = windows that survived the per-window drop rules). **STOP scope (intake resolution):** ANY target-viability FAIL row
(pre-filter median <0.5 ATR, majority of windows under 30 events/yr, class dominance,
majority year-test failure) fires the same re-registration STOP — they are all
instances of "the target as registered is not viable"; per-window drops (single window
<30/yr, single window year-test) do NOT stop the pipeline.
A Stage-1 STOP is a valid terminal outcome of this plan: the deliverable is then the
re-registration memo plus the full census (the census itself is never wasted).

### C. Stage 2 — three questions, kept separate, in order

**Q1 — Dependence (does it move with the target at all?):** Pearson (linear only; U-shapes
score zero; first screen, never verdict), Spearman rank (default dependence number; the
tear-sheet IC), mutual information (catches non-monotone/magnitude relationships), distance
correlation where available (zero only under full independence — confirms near-zero
Pearson/Spearman really means no dependence). No dependence in-sample AND OOS → no
predictive claim. In-sample only → data-mining claim. Neither goes forward. **Enforced
warning:** low correlation ≠ useless (suppressor/interaction effects exist) — that earns
one extra test in Q3, not a pass.

**Q2 — Overlap (does it duplicate a kept feature?):** Spearman matrix across all candidate
features, hierarchical clustering at |ρ| 0.80–0.85, one keeper per cluster (best Q1+Q3
results, or cheapest/most stable). Check identities first — measured redundancies on this
universe to verify: Bollinger middle band = 20-day SMA; 5-day ROC = 5-day return (ρ=1.0);
EMA vs close ρ>0.99; MACD line vs signal ~0.95; Stoch %K vs %D ~0.91. D-016 additionally
measured: adjacent fib windows |ρ| 0.89–0.99; amihud_* windows 0.95–0.99; CAD 68 pairs
>0.7 → effective unique count ~25–30. Cluster map goes in the model card — it determines
what any later importance ranking can mean.

**Q3 — Incremental power (the only definition of "more powerful"):** SFI under purged CV;
purged MDA (out-of-fold log-loss increase on permutation); clustered MDA; drop-column for
the final shortlist (slow, definitive); SHAP for direction/shape only (explanation, never
substitutes for MDA). Reading table:

| Pattern | Meaning | Action |
|---|---|---|
| Dependent, unique cluster, MDA cost high | Real, non-duplicated power | Keep |
| Dependent, duplicate cluster, single MDA ≈ 0, cluster MDA high | Substitutes sharing one signal | Keep one per cluster |
| Dependent in-sample, no OOS MDA cost | Overfit / regime artefact | Drop |
| No marginal dependence, MDA cost high | Interaction or suppressor | Keep, flag, verify by drop-column |
| No dependence, no MDA cost, no cluster cost | No signal | Drop |
| High MDI rank, no MDA cost | MDI substitution bias | Drop; trust MDA |

**Feature priority (test 12–18, one per cluster):** multi-horizon lagged returns + 5-day
reversal; ATR(14)%, realised vol (21d), ATR z-score vs 60d; volume ratio (20d) + volume
z-score; price vs 50d and 200d SMA; MACD histogram only; RSI(14) as the single oscillator
+ %B; market-relative 20-day return vs the equal-weighted panel index (substitutes the
pack's SPY-relative feature — no SPY series in repo, Decision 20); bars since last
confirmed fractal + last
completed swing in ATR units. (The pack's 5-day VIX-change feature is dropped — no VIX
series in repo, Decision 20.) **Deprioritise/exclude:** extra MA lengths as separate
features, MACD line+signal together, Stoch %K+%D together, Bollinger bands as price levels,
raw price, candlestick dummies, Ichimoku. **Worth build cost:** returns ÷ ATR, distances in
ATR units, cross-sectional ranks/z-scores within the daily panel, market-relative returns,
volatility-regime interactions (e.g. RSI × vol z-score), event-relative features (bars
since last fractal).

**Validation protocol (every Stage-2 number):** expanding/rolling walk-forward, purged
(remove training rows whose label window overlaps the test window; purge span ≥ 21-bar
vertical barrier, scaled up by embargo_td = max(20, horizon) per D-016 — **horizon here
means the label's vertical barrier in bars: 21 for the primary label, or the N-matched
vertical (55/89/144/233) for pre-registered secondaries; NOT the swing window N — plus
embargo ≥ the longest FEATURE lookback**, minimum 20 trading days);
random splits prohibited. **Hold-out mechanics:** the
final 12 months (**2025-08-21 → 2026-08-20**, Decision 26) are
excluded from ALL training folds
in this plan, and
their SCORING is deferred (R4) — walk-forward covers only the data before them. CPCV runs
where compute allows; the WALK-FORWARD-FOLD Jaccard of top-5 sets (≥0.4, per the stability
gate) is mandatory regardless; if CPCV is skipped, the model card states so and any
strategy-level claim still clears the R7 trial-count-adjusted hurdles. **Null test
mandatory:** shuffle labels,
rerun the full pipeline; anything materially above chance on shuffled labels = leaking,
real-label results void until found. **Multiple testing:** count every feature/window/
threshold tried including failures (R7 ledger); BH-FDR q=5–10%; t > 3.0 for any claimed new
factor (Harvey–Liu–Zhu); Deflated Sharpe > 0.95 for any strategy-level claim. **Costs:**
report
gross and net at 5 and 10 bp one-way; turnover is the documented failure mode for boosted
trees — gross-only is a FAIL.

### D. Visualisations (each answers one question; deliver view + numbers + reading)

| View | Confirms | Denies |
|---|---|---|
| Swing histograms per window, % and ATR | Median swing ≥1 ATR, real right tail | Median <0.5 ATR — window is noise |
| Duration + middle-50%/75% distributions | Middle takes a stable, interpretable share | Uniform share — metric adds nothing |
| Pre-event volume/volatility profile, bars −20→0 | Consistent signature across years and windows | Flat profile, or driven by one year |
| Base-rate table per window, horizon, vol tercile | Stable base rates a model can beat | Near 0% or 50% — trivial or impossible |
| IC time series + IC decay across horizons | IC same sign across years, decays smoothly | IC flips sign by year — regime artefact |
| Quantile return bars per feature | Monotone spread, top−bottom > 0 | One bucket drives everything |
| ROC + precision–recall curves, OOS | P–R clearly above base-rate line | On the base-rate line — no discrimination |
| Calibration plot by score bucket | Buckets rise monotonically near diagonal | High scores realise no better than low |
| Correlation heatmap + cluster dendrogram | Few large clusters, keepers identifiable | One giant cluster — one signal repeated |
| Importance heatmap, feature × fold (MDA, SFI) | Same 3–5 features top in most folds | Rank churn, Jaccard < 0.4 |
| Walk-forward fold map with purge/embargo gaps | Gaps ≥ label horizon everywhere | Any fold trained on overlapping labels |
| Net-vs-gross at 5 and 10 bp | Edge survives 10 bp | Gross-only — turnover artefact |

Two emphasized: the **pre-event profile** is the only direct test of the climax-volume /
volatility-expansion story — a flat median profile with IQR band falsifies it for this
universe regardless of famous single examples. The **importance heatmap** is the only
honest summary of feature power — a ranked bar chart conceals fold-to-fold churn.

### E. Realistic targets (pre-registered, not negotiated after results)

| Metric | Target | Notes |
|---|---|---|
| OOS AUC | 0.52–0.58 | Above 0.60 = leakage suspect first |
| Precision at operating point | 1.5–3× base rate; recall ≥10% | State base rate, recall, n with every precision |
| Precision–recall AUC | 1.3–2× base rate | Base rate is the no-skill line |
| Monthly OOS R² (return models) | ~0.3–0.5% | Gu–Kelly–Xiu scale |
| Triple-barrier win rate at 2:1 | 35–45% can be profitable | Breakeven ~33% pre-cost; target expectancy, not win rate |
| Net Sharpe after costs | Positive at 10 bp; Deflated Sharpe > 0.95 for claims | Gross-only = FAIL |

The original ideal (≈66% precision on a +10% move) is NOT a standing target: at 10% base
rate it needs LR ≈ 17; at ~1.2% 20-day index base rate, LR ≈ 160; published AUCs near 0.55
imply LR ≈ 1.2–1.5. It can only appear with an easy label, recall near zero, or leakage.
Surface that arithmetic whenever a result appears to meet the ideal, before reporting it
as good news.

### F. Acceptance gates (applied exactly as written; report gate, measured value, threshold)

| Gate | PASS | FLAG | FAIL |
|---|---|---|---|
| Leakage | Truncation test passes; null run at chance | — | Any feature changes under truncation, or null run above chance |
| Target viability | Post-filter median swing ≥1 ATR AND ≥30 events/year pooled (per surviving window; a window under 30/yr is DROPPED to diagnostic per the Stage-1 rules, not a target FAIL) | Post-filter median 0.75–1 ATR, or pre-filter median 0.5–0.75 ATR | Pre-filter median swing <0.5 ATR, or a MAJORITY of windows under 30 events/year, or one class >80% (R7), or majority of windows failing the year test (Decision 15) |
| Discrimination | OOS AUC 0.52–0.58; PR-AUC ≥1.3× base rate | AUC 0.50–0.52, or AUC in (0.58, 0.60] — above band, explain or treat as leakage suspect | AUC ≤0.50, or AUC >0.60 unexplained |
| Operating point | Precision 1.5–3× base rate at recall ≥10% | Recall <10% at that precision | Precision ≤ base rate |
| Stability | AUC within ±0.03 in ≥4 of 5 windows/slices (slices per R6); top-5 Jaccard ≥0.4 | 1–2 slices fail | Works in one window/regime only |
| Costs | Edge positive net at 10 bp | Positive at 5 bp only | Positive gross only |
| Multiple testing | t > 3.0; Deflated Sharpe > 0.95 for strategy claims | t 2.0–3.0, exploratory | Winner reported without trial count |

A FLAG is a finding, not a failure to hide — report it with the narrowing stated
("works at N=144 only, high-vol tercile only"). A narrow true result is usable; a broad
false one is not.

### G. Task sequence (expanded ladder; fully automated per Decision 2)

**Task 0 — WI reconciliation (admin-ordered).** Bounded checklist, committed as a Markdown
note: (a) verify the WI-098 h=8 driver repair is committed; (b) verify board/PM_LOG rows
for WI-016/017/081/084/098 match the frozen reports; (c) list which standing splits are
SPENT; (d) confirm the virgin window ≥2026-08-21 is untouched; (e) one paragraph mapping
the D-016 label spec → this plan's event spec (Decision 4 barrier-scale note), naming what
is reused vs new. Anything beyond these five items is out of scope.
Gate: complete + accurate, else Stage 1 does not start.

**Task A — event census, no model.** Implement the fractal swing event for the expanded
ladder N ∈ {3,5,8,13,21,34,55,89,144,233} with the 0.75×ATR(14) filter, confirmation at
i+N, and the pre-registered triple-barrier label (primary vertical 21; window-matched
secondary per Decision 4b). Output per window and pooled, BOTH markets (R5): everything in
CONTEXT PACK §B. Include the truncation leakage test for the shifted fractal and state its
result. Reuse WI-017 machinery and probe outputs only (R8). No model, no feature
importance, no backtest.
Gate: Stage-1 decision rules applied mechanically; per-window keep/drop verdict + (if
triggered) target-rejection STOP with re-registration memo.

**Task B — single-indicator tear sheets.** For each feature on the FIXED test-first
priority list (CONTEXT PACK §C, 12–18 features — this list precedes and does not depend on
Task C's clustering; the pack's own sequence is B before C): rank IC mean/sd/t-stat/IR **per
forward horizon H = {8, 21, 55, 89, 144, 233}** (the D-016 vertical-barrier ladder plus 89,
covering every pre-registered vertical incl. the N-matched secondaries); mean forward return
by quintile + top−bottom spread; quintile turnover; rank autocorrelation; MI alongside
Pearson and Spearman vs the frozen target. Purged walk-forward — **purge span = max(21,
H) for the horizon H being measured (NOT a flat 21: an H=144/233 forward return needs a
144/233-bar purge or its label window overlaps the test window); embargo per D-016 =
max(20, H, longest feature lookback in that window's feature set)**. Report every feature
tried including failures, with
BH-adjusted significance. Gate: discrimination + multiple-testing rows of the gate table.

**Task C — overlap and redundancy map.** Spearman matrix on the frozen dataset over ALL
candidate features under Stage-2 consideration — the Task-B priority list PLUS the existing
repo pool families PLUS the §C build-worthy candidates — not the priority list alone;
hierarchical clustering at |ρ| 0.80 (single threshold, applies everywhere — the pack's
0.80–0.85 range collapses to 0.80 for reproducibility), verify the known identities (§C Q2
list + D-016 measured
redundancies). Output heatmap, dendrogram, cluster membership, keeper per cluster selected
mechanically with reason. Keeper rule (mechanical, using Task-B results only — Q3 does not
exist yet): keeper = the cluster member with the best Task-B information ratio (IC mean/IC
sd); ties broken by cheapest/most stable to compute; members absent from Task B (pool
columns with no tear sheet) are keepers only if no tested member shares their cluster.
Task D validates the keepers
incrementally; a Task-D drop-column reversal is logged, not hidden. The deviation from the
pack's Q1+Q3 keeper rule is forced by the pack's own B-before-C sequence and is recorded
here as deliberate. Nothing dropped yet;
the map is publish-only (R2 — admin reviews retroactively, nothing blocks). Gate: map
complete; keeper rationale per cluster.

**Task D — standalone and incremental power.** On mechanically selected cluster keepers:
SFI, purged MDA, clustered MDA (all log-loss, purged CV), drop-column for top-5 by MDA,
importance heatmap by fold, Jaccard of top-5 across walk-forward folds (mandatory) and
across CPCV paths WHERE CPCV is run (optional per the validation protocol — the card states
a skip); shuffled-label
null run with score stated. Apply the §C reading table; show the pattern matched per
feature. Gate: stability + leakage rows of the gate table.

**Task E — validation and model card, no XGBoost promotion.** Walk-forward results per
window, vol tercile, sector (if mapped), year, regime; ROC + P–R with base rates stated;
calibration by bucket; gross/net at 5 and 10 bp; total trial count from the R7 trials
ledger; HLZ t-hurdle + Deflated Sharpe where a strategy-level number is quoted; PASS/FLAG/
FAIL model card with failed gates stated plainly. The final 12-month hold-out row is marked
DEFERRED (R4 — scored post-refresh under a new prereg, never inside this plan). No
production model trained or promoted. Gate: full gate table rendered with measured values;
card is the terminal artifact of this plan.

### H. Open gaps this plan must fill (never from blogs or other markets)

- No published census of Fibonacci swing windows on US equities — Task A creates the first
  for this universe (now including ≥90-day windows: 144, 233).
- No published pre-event volume/volatility profile at fractal peaks/bottoms — the
  climax-volume story is a practitioner prior until Task A measures it.
- GKH OOS R² differs between paper and summaries (~0.34–0.70%) — use the conservative end.
- Feature-importance stability is low under every published method — any ranking without
  fold stability is incomplete evidence.

## OUTPUT FORMAT

Return the plan with this skeleton:

```
# <plan title>
## Recommendation (lead with it; reasoning after)
## Task plan (Task 0, A–E; each step: owner / cost-effort / finish condition / gate)
## Stage-1 registration sheet (event spec, window ladder, vertical barriers, drop rules — frozen before results)
## Risks (top 3 + cheapest mitigation each)
## Open questions (only where the pack is silent; never guess)
```
