# Open items, SCQA (2026-11-27)

Evidence files: `reports/02_jump_universe_reconcile.csv`, `reports/02_dual_listing_check.csv`,
`scripts/reconcile_jump_universe.py`. Config: `config/tuning_overrides.yaml` → `phase2_reconcile_2026_11_27`.

## 1. cmf_144 pending: resolved (remain)
- **S:** Phase 2 screen decisions were all resolved except `cmf_144`.
- **C:** Rule (human, 2026-11-27): remove a feature only if redundant or superseded; otherwise remain.
- **Q:** Is cmf_144 redundant, or superseded by a better feature?
- **A:** No. prune_v2 kept it (`data/processed/interim/impact_table.csv`: status kept; absent from `redundancy_pairs.csv`). No other feature
  beats it. It fails the C gate: 0/12 cells, best |IC| 0.0097, below the 0.01 floor. It is a no-edge
  feature, not a redundant one.
- **Decision:** remain. Set to `learn_include` in `config/screen_manual_review.yaml`, so it stays in the ML
  sensitivity run. Reversible: `confirm_exclude` drops it from the ML run.
- *Basis: impact_table.csv row for cmf_144; prune_v2.json kept list; the rule as stated.*

## 2. Ticker count: reconciled
- **S:** The universe was quoted as 1,184, 1,174, 163 and 159 at different points, and the 637/658 special-bar counts did not agree.
- **C:** Each count answers a different question. None was an error, but they were not labelled.
- **Q:** Should every raw ticker be in the features store?
- **A:** Yes, except symbols below the history floor.
  - Raw store = processed store = 1,184 (market, ticker) files. 1,091 unique tickers (93 tickers appear in both CAD and USD).
  - features.parquet = 1,174 (market, ticker). The 10 missing have 95–224 raw bars, under `min_history_bars: 250`
    (`config/settings.yaml:13`). Correctly excluded: APTX, RAY, SPCX(CAD), TRI, AZN, HONA, MDLN, MMED, SKHY, SPCX(USD).
  - 163 vs 159: 163 (market, ticker) pairs carry a >50% jump, spanning 159 unique tickers (the four dual listings).
    This explains the 159 in `reports/02_jump_events_ab.md`.
- **Decision:** the universe is 1,174 (market, ticker). No change.

## 3. 637 vs 658 special bars: 637 is not reproducible
- **S:** `reports/02_survivorship_check.md` says 637 bars with |ret| > 50%. The 2026-11-25 reconcile says 658.
- **C:** Neither count is wrong by itself. Each depends on which rule is applied to which store.
- **Q:** Which rule reproduces 637?
- **A:** None tested. On the processed store, current-row ok and ≥250 bars gives 633. No ok filter gives 713.
  On features.parquet `ret1`, the count is 658. The 658 is what the screen used.
- **Decision:** adopt 658 (features-store, what the screen gated on). Mark 637 as retired and unreproduced.

## 4. ret1 spans removed bars: open defect (parked)
- **S:** The features store is missing 7,349 `ok=False` bars across 7 sampled symbols; none appear in features.parquet.
- **C:** When an ok=False bar is removed, the next row's `ret1` is computed against an earlier session.
- **Q:** How many feature rows have a multi-session `ret1`?
- **A:** Of the 658 jumps in the features store, 100 sit on a bar whose prior raw bar is ok=False. Their
  "1-bar" return spans the removed bar. The count of affected rows across all `ret1`-based features is not yet measured.
- **Decision:** not fixed in this pass (touches every ret-based feature). Parked in `backlog.md`, Phase 2, high priority.
  Fix candidates: recompute `ret1` on raw bars before filtering, or mask rows whose prior raw bar is ok=False.

## 5. Dual listings (93 tickers in CAD and USD): decision needed
- **S:** The same ticker appears in CAD and USD files. The per-date cross-section treats each as a separate instrument.
- **C:** If the two files are the same security, every such name counts twice on a date.
- **Q:** Same security, or different?
- **A:** Mixed.
  - 78 pairs: same-date return correlation > 0.9 (median 0.98). Same security, and the cross-section double-counts them.
  - 14 pairs: correlation < 0.5 (e.g. RIO 0.035, WELL 0.003, IAG 0.063, ELF 0.082). Different securities that share a ticker.
  - Median CAD/USD price ratio ranges 0.01–19 across pairs (e.g. MU 0.045, IAG 18.8). This is not explained by FX (~1.35). Not verified: scale or adjustment mismatch in one of the two files.
- **Decision needed (human):** (a) keep both and key by (market, ticker) with a dedupe for the 78 near-duplicates, or (b) keep only USD for the 78 and rename the 14 collisions. Default until decided: keep both (current behaviour). Not dropped on agent judgement.

## 6. Split contamination: mask built, loader not wired (open)
- **S:** Splits are quarantined and isolated. Phase 3 has not started.
- **C:** The mask is only useful if every fit applies it.
- **Q:** Is it applied yet?
- **A:** No. `src/quarantine.py` exists and is tested, but there is no Phase 3 loader to call it.
- **Next:** Phase 3 entry step: `training_rows(df, mask)`.

## 7. Carried, out of scope
- Survivorship: no delisted names in the universe (all 1,174 end in 2026). Out of scope per human 2026-11-26.
- Unverified: AAPL adjustment is confirmed on one sample only.

*Basis: reconciliation script output; prune_v2.json; settings.yaml; survivorship_check.md; dual-listing correlation check on 93 pairs (`reports/02_dual_listing_check.csv`).*
