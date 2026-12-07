# PROJECT REGISTER — ~/projects

Consolidated map of findings, decisions and open issues across both repos.
Built 2026-12-06 from repo files and `git` state. Living index: update when a decision or issue changes.
Repo files remain the source of truth for detail. This file only points to them and lists conflicts.

## 1. Projects

| Project | What it is | Entry point (read first) | Git state (2026-12-06) |
|---|---|---|---|
| `signals/` | Daily shortlist / quant screener (product line). Tiered gates L0 features, L1 predictive, L2 economic. IBKR data. VPS. | `signals/AGENTS.md` → `signals/docs/workflow/BOARD.md` → `docs/README.md` | Clean commits to 2026-11-21. Config files modified, uncommitted. Remote: GitHub `VPS-signals`. |
| `OHLCVchecker/` | Swing-trading target research (Phases 0–4), now the P2-ML track. Reads signals raw data read-only. | `OHLCVchecker/.hermes.md` → `docs/workflow/BOARD.md` → `runs/2026-12-04_current_issues.md` | Last commit 2026-12-03 (phase-3 gate 2). About 95 files uncommitted (P2-ML outputs 12-04..12-06). No git remote. |

Relationship: OHLCVchecker depends on `signals/data/raw_ohlcv/` (read-only). Its research outputs are not consumed by signals' board. The two tracks share the same market data but use different WI numbering, horizons, and governance rules (see §4).

## 2. Canonical source per topic

| Topic | Use this | Ignore / stale |
|---|---|---|
| Signals: what is next | `signals/docs/workflow/BOARD.md` (**stale**, last updated 2026-11-21; see O-S1) | `docs/SESSION_HANDOVER.md` (stub, by design) |
| Signals: decision record | `signals/docs/workflow/PM_LOG.md` (newest first) + `docs/workflow/designs/` | Board narratives in archive |
| Signals: constraints | `signals/AGENTS.md` (hard constraints) | `AGENT.md` = router only |
| Signals: negative knowledge | `docs/architecture/DECISIONS_AND_NEGATIVE_KNOWLEDGE.md` | — |
| Signals: paths | `docs/README.md` §1 (`~/projects/signals`) | `/opt/quant-screener/` in Design docs (stale per README) |
| OHLCV: rules | `OHLCVchecker/.hermes.md` (soft pacing; HITL stop per phase) | `AGENTS.md`-style hard rules from signals do not apply here by default (see Q-3) |
| OHLCV: what is current | `runs/2026-12-04_current_issues.md` (through 12-06 ruling) + `config/tuning_overrides.yaml` (decisions, latest key `p2ml_gate_2026_12_05`) | `docs/DESIGN.md` phase table (stale, see O-O7) |
| OHLCV: concept | `docs/DESIGN.md` + `idea.md` (master index) | `IDEA.md` (original integrity-checker concept, superseded) |
| OHLCV: open backlog | `backlog.md` | `reports/02_open_items_scqa_2026_11_27.md` (partly resolved; see O-O6) |
| OHLCV: latest P2-ML evidence | `reports/02_p2ml_verdict_2026_12_04.md` (rev 3 via tuning_overrides) + `reports/02_p2ml_leak_verify_2026_12_05.md` | `handover_p2ml_2026_12_03.md` (pre-run) |

## 3. Decisions register (ratified or in force)

Status key: RATIFIED = admin in chat or recorded in PM_LOG/tuning_overrides. PROVISIONAL = computed label, not yet ratified.

### signals
| Date | ID | Decision | Status | Where |
|---|---|---|---|---|
| 2026-11-09 | D-023 | Two-layer ML gate: L1 predictive (pickle library), L2 overlay (trading) — never cross-justify | In force | AGENTS.md |
| 2026-11-09 | — | Gate verdicts are provisional until admin ratifies | In force | AGENTS.md, WORKFLOW |
| 2026-11-09/10 | D-024 | L2 reruns closed; 20 ADOPTs statistically real, economically nil — no deployment | Closed | BOARD CLOSED |
| 2026-11-13 | — | L1/T1 gate is predictive-only (OOF AUC/IC, BH-FDR, calibration); no economic bar at L1 | In force | AGENTS.md |
| 2026-11-13 | — | Product north-star (~10%/trade, ~200 trades/yr) is an aspiration, not a gate on any step | In force | AGENTS.md |
| 2026-11-14 | D-026 | L0/L1 extension ratified (5 families integrated); vol_expand quarantined, forward use only via vol_expand_fwd | RATIFIED | BOARD |
| 2026-11-16 | D-027 / WI-071-EVAL | fixed_h55 unsized = L2 overlay exit rule, ADOPT (net +452 USD / +445 CAD, both folds positive); EVAL split SPENT; (c) vol-target REJECT; (d) sector pairs descoped (needs new prereg + split) | RATIFIED | BOARD, reports/l2_eval |
| 2026-11-19 | — | L0/L1/L2 unfrozen for new research WIs | In force | BOARD |
| 2026-11-20 | WI-098 | L0/L1-ext 7-family chain: REJECT (sole FDR survivor nr_flags is significant harm) | RATIFIED | BOARD |
| 2026-11-20 | WI-084 | L2-TB EVAL burn deferred to ~end-Dec-2026 ingest refresh; prereg frozen at burn time | In force | BOARD |
| 2026-11-21 | D-031 G1–G6 | Fractal-swing target-validation rulings frozen; WI-104..110 staged | Frozen (WI-104..107 closed per git) | commits 7935dd6, e95ff7c |
| 2026-11-18 | — | Track B (L0/L1/L2 research) before Track A (visualizer) | Admin 2026-11-19 | BOARD |

### OHLCVchecker
| Date | Decision | Status | Where |
|---|---|---|---|
| 2026-11-24 | Pivot scale R = 34/45/55 (windows 69/91/111); bars ≠ 70/90/120 horizon | RATIFIED (human) | backlog.md |
| 2026-11-24 | Barrier side prior = upper (MFE touch); WI-13 can flip | RATIFIED prior | backlog.md |
| 2026-11-24 | Turning band 20% kept | In force | backlog.md |
| 2026-11-25/27 | Universe = 1,174 (market, ticker); no liquidity floor | RATIFIED | open-items SCQA §2, DESIGN |
| 2026-11-27 | cmf_144 remains (no-edge, not redundant) | RATIFIED | open-items SCQA §1 |
| 2026-11-09 → 12-04 | Keep-any-signal rule (human 12-04): nothing dropped in tune | RATIFIED | verdict 12-04 |
| 2026-12-04 | RUN-1 160 fits accepted (176 was a stale estimate) | RESOLVED | runs/2026-12-04 |
| 2026-12-05 | Ruling: Tier A carry = lgb_xs (CAD-first) + lgb_huber_vnr; USD dropped (lgb_xs best_iter=1, IC≈0); ext targets Tier B on file; K = 200/yr per market | RATIFIED (chat) — `p2ml_gate_2026_12_05` | tuning_overrides.yaml |
| 2026-12-05 | lvol = volatility target, Tier B, not a return edge; tb_bin weak (AUC 0.44–0.65), kept on file | RATIFIED | runs/2026-12-04 |

### Shared (both repos)
- Raw OHLCV at `~/projects/signals/data/raw_ohlcv/` is read-only for OHLCVchecker.
- Compute: `n_jobs=2` and float32 everywhere. signals treats the 2.5 core-h cap as hard; OHLCV treats it as soft (see Q-3).
- Human gate on every sprint/phase gate. No automated order execution (matches personal product boundary).

## 4. Conflicts

| # | Conflict | Evidence | Impact |
|---|---|---|---|
| C-1 | Two WI numbering schemes collide: signals WI-001…110 vs OHLCV WI-001…010. "WI-005" and "WI-008" mean different things in each repo. | BOARD (signals) vs runs/ & BOARD (OHLCV) | High — agents and the human cite IDs ambiguously |
| C-2 | Governance: signals AGENTS.md says Hermes never edits source and hard-caps compute; OHLCV `.hermes.md` allows Hermes to run pipelines and treats caps as soft. | AGENTS.md vs .hermes.md | High — which rules bind OHLCV? |
| C-3 | Model evidence: signals R-04 (2026-10-21/24) concluded models carry no predictive signal in its pipeline. OHLCV P2-ML reports OOF IC up to ~0.9 on lvol and IC on Tier A signals. Universe differs (OHLCV: survivors-only; signals: 508-ticker clean run). | RISKS R-04 vs runs/2026-12-04 | High — OHLCV findings are not validated against signals' null results |
| C-4 | Horizons: OHLCV targets 70/90/120 bars (fib windows); signals uses h8/h13/h15/h20/h55. Same words, different objects. | DESIGN.md; BOARD | Medium — cross-project comparison invalid without a mapping |
| C-5 | Phase status: DESIGN.md says Phase 3 "pending" while git says `phase-3: close gate 2` (2026-12-03). | DESIGN.md phase table vs git log | Medium — stale doc |
| C-6 | Two concept docs: `IDEA.md` (integrity checker) vs `idea.md` (master index); DESIGN.md calls IDEA the original concept. | both present | Low — confusing entry |
| C-7 | Stale board: signals BOARD last updated 2026-11-21, with no WI-104..107 rows even though those commits landed 2026-11-21 and D-031 cards are staged. | BOARD vs git log | High — agents act on stale state (R-05) |
| C-8 | Phase-1/2 plan defects still open (wrong index path, stale [35,45,60] references, effort tables disagree). | backlog.md | Low |

## 5. Open issues (consolidated)

Severity: H = blocks a decision or risks wrong conclusions; M = stale or drift; L = housekeeping.

### signals
| ID | Sev | Issue | Next action |
|---|---|---|---|
| O-S1 | H | BOARD stale (since 11-21): WI-104..107 closed in git but absent from board; WI-108..110 status unknown (not in ready/in_progress/blocked) | Refresh BOARD from git and cards; verify WI-108..110 in `draft/` or `docs/archive/wi/` |
| O-S2 | M | Uncommitted: 3 watchlist/sector config files modified; `docs/plans/26-W48-…` and `reports/fib_swings/event_features.parquet` untracked | Decide: commit, gitignore, or discard after review |
| O-S3 | M | WI-084 L2-TB EVAL burn is scheduled at ~end-Dec-2026 ingest refresh; prereg must freeze before burn | Calendar the burn; confirm prereg doc exists |
| O-S4 | L | Design docs cite `/opt/quant-screener/` (stale) | Leave; stale per docs/README |

### OHLCVchecker
| ID | Sev | Issue | Next action |
|---|---|---|---|
| O-O1 | H | ~95 files uncommitted incl. P2-ML runs 12-04..12-06 and ruling config. `.hermes.md` requires commit at each phase gate. No remote, so nothing is backed up off-disk. | Commit after human review of the 12-05 ruling; add a remote |
| O-O2 | H | P2-ML Tier A carries are not validated: survivors-only universe (last bars 2026-11-20), no holdout/forward confirmation, multiple-comparisons rule and AUC threshold still open | Keep as Tier A candidates only; run WI-010 pre-conditions before any use |
| O-O3 | H | Delisted-name coverage and corporate-action adjustment unverified (backlog). This inflates MFE labels and could drive the tail. | Verify before WI-005 Tier A is treated as a finding |
| O-O4 | M | Tradability: all labels enter at close t. The open(t+1) variant is built, but label build still uses close (WI-04/05 remaining) | Swap label build to open variant, re-run |
| O-O5 | M | WI-010 (pre-conditions spec) is the only card in ready/ | Confirm scope with human before dispatch |
| O-O6 | M | 02_open_items_scqa_2026_11_27 §3: 637 vs 658 special-bar counts never reproduced; no later resolution found | Reconcile or mark accepted |
| O-O7 | M | DESIGN.md phase table stale (Phases 1–3 "pending"/"reopened") vs git (gate 2 closed 12-03) | Update table |
| O-O8 | L | Concept docs duplicated (IDEA.md vs idea.md); phases/ vs .hermes/plans (5 plans, Nov 22–24) overlap | Archive superseded files (see §6) |

## 6. Legacy / archive candidates (proposal only, nothing moved)

signals: `docs/archive/`, `docs/workflow/archive/` already hold archives. Verify the board points only to live paths before any further moves.

OHLCVchecker:
- `IDEA.md` — superseded by `docs/DESIGN.md` and `idea.md`
- `runs/handover_2026-11-*` (9 files) — superseded by 12-04 issues file and BOARD; keep the latest per phase only
- `.hermes/plans/2026-11-2*` (5 files) — Phase 1/2 plans, executed or superseded
- `reports/02_*` and `reports/03_*` from 11-26/27 — verify against the 12-04 verdict before archiving
- `reports/archive/`, `src/legacy/` — already archived, keep
- `catboost_info/`, `.pytest_cache/` — generated; gitignore check

## 7. Questions for the human

- **Q-1 (C-1):** Adopt project prefixes in IDs, e.g. `SIG-WI-104` and `OHLCV-WI-005`? Existing IDs stay as-is in history.
- **Q-2 (C-2):** Does OHLCVchecker follow signals' AGENTS.md hard rules, or its own `.hermes.md` soft rules? Recommendation: `.hermes.md` for OHLCV, with the hard compute caps kept.
- **Q-3:** Is OHLCVchecker a separate project or a research track under signals? That decides where its findings are recorded.
- **Q-4:** Approve commit of OHLCV working tree after review of the 12-05 ruling? Add a git remote?
- **Q-5:** Approve archive of §6 candidates? (Nothing moved yet.)
- **Q-6 (C-3):** Should the survivorship/holdout gap (O-O2, O-O3) block any P2-ML claim from reaching the product line?

## 8. Verification notes

- Git state checked with `git log` and `git status` on both repos, 2026-12-06.
- Decisions and issues taken from BOARD, PM_LOG, RISKS, tuning_overrides.yaml, backlog.md and the 12-04 issues file. Not every report was read in full.
- Not verified: WI-108..110 card locations; whether 637/658 special-bar gap was resolved elsewhere; OHLCV remote absence (inferred from empty `git remote -v`).

---

## 9. Status after consolidation (2026-12-06)

Supersedes §1, §2 and §5 above where they conflict.

- **Layout:** one git repo, `~/projects/signals` (origin: GitHub `Mutate7464/VPS-signals`). OHLCVchecker is merged into it as `ohlcvchecker/` with full history (16 commits). `~/projects/signals/ohlcvchecker` is a symlink to `signals/ohlcvchecker` as a fallback for old paths.
- **Commits made locally, not pushed:** signals `c3`–`c5` (config, reports, src/docs), `c1`–`c2` (ignores, holdings untrack, docs), merge `00cc976`. OHLCV `c9daa52` (ignores, catboost removal), `ecf6095` (docs/runs), `1e5bcb6` (reports), `a22f1dd` (code and config).
- **Push blocked:** GitHub rejects the local key (`ssh-keygen -lf` fingerprint `SHA256:63dKMOtW…`). The public key is not registered on the account, or is on the wrong account. Action: add `~/.ssh/id_ed25519_github.pub` under GitHub Settings → SSH keys, then `git push origin main` in `~/projects/signals`.
- **Deleted (regenerable):** the 40 GB cold archive; signals and OHLCV parquet, npz, pkl, gz and jsonl outputs; `features_*.parquet`; run logs (non-md); caches; catboost_info; P2-ML pick JSON and evidence payload. Tracked deletions are recoverable from git history.
- **Kept:** all WI cards, handovers, runs, reports in md and small csv/json, configs, code, viz HTML, canonical OHLCV store (`ohlcvchecker/data/processed/market=*`).
- **Personal data:** `IBKRDownload/OldList/holdings.csv` is untracked (file kept locally). It still exists in git history. Removing it from history needs a history rewrite and force push, which is a separate decision.
- **Raw IBKR bars removed (2026-12-06):** `data/raw_ohlcv` (1,184 files) and `IBKRDownload/data/raw_ohlcv` (897 files). Re-download from IBKR Gateway on the Mac (`PROCESS.md` §1) before the screener or OHLCV phase 0 can run.
- **Not verified:** the screener needs `data/features/features_*.parquet`, which were deleted. It will fail until features are rebuilt. The feature-builder script is not confirmed (see PROCESS.md §2).
- **References updated:** ohlcv-reports service unit (restarted, HTTP 200 on localhost:8899); Hermes cron jobs, config and skills now point to `signals/ohlcvchecker`.
