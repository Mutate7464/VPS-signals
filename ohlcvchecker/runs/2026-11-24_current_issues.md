# Current issues — Phase 2 (temp working doc, 2026-11-24)

Purpose: one page listing what is actually open **right now**, so the run only touches
current problems. Everything else is parked with a pointer. Delete this file at the gate.

## In scope for this run

| # | Issue | Why now | Where it lands |
|---|---|---|---|
| A | **Turning-band tuning (5/10/20/30%)** — the 20% band is active by fiat, never compared against alternatives | decides the band before zone labels get frozen into the feature build | `reports/phase2_zone_bands.csv`, band table in `phases/phase_2_targets.md` |
| B | **`excursions_ext` zone relabel at band 0.20** (WI-02) | Phase-1 store still carries 0.05 labels; Target B gating (D9 restored) needs 0.20 | separate column store `zone20` merged into `data/processed/interim/zone_entry_h70120/` (no rewrite of the 7.2 GB store) |
| C | **Tradability — next-open entry (`open(t+1)`)** | every existing label enters at `close(t)`, which is untradable; the optimism must be measured before targets are frozen | `reports/phase2_entry_variant.csv` |
| D | **K scope** — per-year (200/yr averaged) vs pooled (200 × years) | confirmation only; no code change: stays per-year | recorded in `config/tuning_overrides.yaml` + backlog |

## Explicitly out of scope this run (parked)
- **Survivorship / listing + split-dividend checks.** Unverified; risk is inflated MFE in delisted or split names. No work started.
- **Liquidity floor.** Human ruling: the filtered list is already good. No work.
- **`excursions_ext` full rebuild.** Avoided on purpose — 7.2 GB rewrite would invalidate Phase-1 numbers and exceed the unattended compute ceiling.
- **WI-03 `excursions_h70120` store as originally scoped.** Folded into this run's per-symbol parts (same file carries MFE/MAE at 70/90/120 for both entry conventions), so no separate build.
- **Full feature pass, screen, folds, dashboard** (renumbered WI-06..15). Blocked until the labels freeze.
- **Plan defects M1/M3/M4/M6/M7** (index path, credit rule, schema assert, effort table, browser-approval stop). In `backlog.md`.

## Decisions already locked (do not reopen in this run)
- Pivot scale **R = 34/45/55 → windows 69/91/111**, all targets. Store rebuilt 2026-11-24 18:45 UTC (1,906,159 rows, invariants verified).
- Barrier-side **prior = upper (MFE touch)**, confirm/deny in the barrier-side WI.
- Gating targets **A + B + C co-equal** (D9 restored); BH family ≈ 2 × 3 × N_f.
- Purge/embargo **120/120**; Target A additionally needs the event-based `t1` purge.
- Plan §8 defaults adopted (9 entries in `phase2_plan_defaults`).

## Compute ledger (this run)
- WI-01 swing-leg rebuild: 100 s (done).
- Zone + entry-variant per-symbol build: see `logs/` — target < 0.5 core-h.
- Aggregation: single pass, column-projected.

## Results (filled at the end of the run)

Build: 58 s, 1,162 symbol parts, 4,439,658 rows (4,300,167 with a complete H=120 window). Full detail:
`reports/02_zone_entry_notes.md`.

- **Probe reproduced.** Close-entry hit rates match every Phase-2 Target-C cell within **0.06 pp**
  (H=90: 71.69 / 53.86 / 32.18 / 14.96%). The frontier is not a probe artifact.
- **Band (A/B):** the band changes *who is called turning*, not outcomes. Turning share 6.4% → 37.7%
  (5%→30%) while per-class MFE/MAE medians move <0.05 ATR; directional spread actually shrinks
  (0.275 → 0.240 ATR at H=90). 20% kept on **candidate supply** (48.3% of bars), not separation.
  Zone classes at 0.20 are materialised (`z20` column) — the `excursions_ext` relabel is now a join.
- **Tradability (C):** `open(t+1)` costs **−0.008 ATR** median MFE, **−0.09…−0.21 pp** hit rate. The
  feared 0.1–0.3 ATR optimism does not exist at H=70/90/120. Adopt `open(t+1)` as label primary
  (free now), keep close as baseline.
- **K scope (D):** unchanged, per-year, recorded in `phase2_k_scope`. No code touched.

Deliberately not touched: `excursions_ext` (7.2 GB) was **not** rewritten; survivorship/listing and
split-dividend remain unverified; liquidity floor unchanged.

---

## Prep: forward Target A for the next run (2026-11-26)

Status: **spec only, nothing built, nothing written to `config/tuning_overrides.yaml`.** Phase 2 gate
is still open (human viz review pending). The current A label `lbl_ca{R}_dir` is a nowcast of the
causal swing state at t (`reports/02_closeout_2026_11_26.md`), so a forward A target is still undefined.

### Option 1 (recommended): persistence forecast
- Label per R in {34,45,55}, H in {70,90,120}:
  `y_pers = 1{ lbl_ca{R}_dir[t+H] == lbl_ca{R}_dir[t] }` (both non-NaN; state from pivots confirmed ≤ t+H, read as a target only).
- Features use `≤ t` only. Purge: label window `[t, t+H]`; purge/embargo 120 ≥ H.
- Event key: `t1 = date(t+H)`.
- Baseline to beat is **naive persistence** (predict `state_t`), not 50%. The screen must show
  incremental value over `state_t`: partial IC / stratify by sign of `lbl_ca{R}_dir`. Without this,
  the gate passes on the nowcast.
- Dry run (12 symbols, 6 USD + 6 CAD, R=34, `.venv/bin/python`; scratch script
  `~/.hermes/cache/scratch/prep_base_rates.py`, not in repo): **P(state_{t+H} = state_t) = 0.501 / 0.488 / 0.516**
  at H=70/90/120 (≈37k rows/H). Naive persistence is a coin flip at these horizons. Labels are
  balanced, so accuracy is not inflated by base rate.
- Caveat: 12 symbols; AAPL appears in both the USD and CAD file lists (check the CAD listing).

### Option 2: forward price sign check
- Label per H in {70,90,120}: `y_sign = 1{ close[t+H] / open[t+1] − 1 > 0 }`, using the screen v2
  entry convention `open(t+1)`.
- Cross-section: demean or rank within date to strip market beta; per-market IC as context
  (plan default `cross_section`).
- Purge: `t1 = date(t+H)`, purge 120 ≥ H.
- Dry run (same 12 symbols): **P(fwd return > 0) = 0.563 / 0.569 / 0.586** at H=70/90/120. Positive
  drift in the sample. Raw sign is dominated by drift and regime, so the cross-sectional
  demean is required before gating.
- This is the cleanest test of whether the swing-state features forecast price at all, rather
  than the swing state itself.

### Gate rule for either option (proposed, not ratified)
- Existing shortlist rule: ≥7/10 folds AND |mean IC| ≥ 0.01, BH q=0.10, one gate run at a time.
- Option 1 additionally must beat the naive persistence baseline (see above).
- Mutant control: include a bar-(t+1) leak mutant; it must survive the gate, otherwise the gate is broken.

### Compute (estimate, not measured)
- Label build: per-symbol numpy, similar in cost to `phase2_labels_a_causal.py`. Expect minutes.
- Screen: ~15–20 min, ~6 GB peak, ~0.5–1.5 core-h. Single job. Leave ≥30 min idle after any run ≥1 core-h.

### Open for the human
1. Which option(s) to build: 1 (recommended), 2, or both.
2. Build now (label dry run on the full universe, no gate run), or wait for the Phase 2 gate close.
3. `install of` in the request was cut off. Environment note: LightGBM 4.7.0 and scikit-learn 1.9.1
   are already in `.venv` (per `reports/02_closeout_2026_11_26.md`). Say what else to install.

### Forward Target A results (2026-11-26, built and gated)
- Gate closed; decisions in `config/tuning_overrides.yaml` → `phase2_gate_close_2026_11_26`.
- ML stack installed and smoke-tested: xgboost 3.4.1, catboost 1.2.10, torch 2.15.0+cpu. LightGBM 4.7.0 and sklearn 1.9.1 were already present.
- Labels: `src/phase2_labels_fwd.py` → `data/processed/interim/labels_fwd/` (1,174 symbols). Test: `tests/test_phase2_fwd_labels.py` (8/8).
- Gate: `src/phase2_screen_fwd.py pers|sign [plain|volctrl]`. Mutant `mut_y_{target}` survives 10/10 for every target.
- Persistence (option 1): global survivors 88/77/50 (lbl_fp34), 94/94/74 (fp45), 94/94/89 (fp55) of 102. Volctrl 71/64/44, 92/83/53, 93/93/59. Top features are trend slopes and heat. Gate non-selective.
- Sign (option 2): 18/17/23 of 96 (plain). Volctrl 44/39/32. Survivors are volatility-ordering features (natr, yz, rvol), IC about −0.10 plain and −0.03 volctrl. Low-vol effect, not swing-leg edge.
- Not done: precision@200/yr for either option. That is the step that decides whether either beats its baseline.
- Handover: `runs/handover_2026-11-26_forward-A.md`.

### Impact, redundancy and split review (2026-11-26, human-directed)
- Edge definition (stage only): statistical association, not tradability. Recorded in `config/tuning_overrides.yaml` → `phase2_edge_definition_2026_11_26`.
- Impact finding: 91/92 kept and 83/83 pruned features pass the C gate in at least one cell. The gate does not separate real from random at N~4.4M. Size of effect is the discriminator. Pruned features are not weaker (median best |IC| 0.029 pruned vs 0.021 kept).
- Review page: `reports/viz/phase_2_redundancy_review.html` (access via tunnel, see `docs/access.md`). Tables: `data/processed/interim/impact_table.csv`, `redundancy_pairs.csv`.
- Redundant pending: 48 at |rho| 0.90–0.95. **Human will decide per item from the viz table.** Default until then: keep the kept partner, do not drop.
- Split scan: `scripts/split_scan_lowthr.py` at |ret|>=20%, integer ratios only, 1% tolerance, reversal within 10 bars excluded. Output `config/quarantine_scan_2026_11_26.csv`. Fractional matches (e.g. 7/10) rejected: they match ordinary moves.
- Applied (human: "quarantine the 87"): 87 events added to `config/quarantine.yaml` remove_rows. Quarantine file now 97 rows, all 97 verified to match a bar.
- Caveats:
  - No model loader in `src/` reads `quarantine.yaml` yet. The Phase 3 loader must apply it.
  - The quarantined bars stay in `features.parquet`. Feature windows up to 233 bars after each split still see the jump (~0.05% of rows). Not yet addressed.
  - Survivorship: out of scope per human.
- Not started: Phase 3 model runs. Entry waits on the per-item redundancy decisions and the quarantine-aware loader.
