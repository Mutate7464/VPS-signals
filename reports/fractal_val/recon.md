# Task-0 reconciliation — D-031 fractal-swing validation (WI-105)

- Generated (UTC): 2026-11-21T03:29:24Z · cutoff 2025-08-20 · virgin start 2026-08-21
- Read-only over inputs; sole artifact this file. PREDICTIVE-ONLY scope (N/A audit).

## (a) WI-098 driver HORIZON provenance
| check | value | status |
| --- | --- | --- |
| 5da20a7 object type | commit | PASS |
| commit hash | 5da20a76a28cf4f769692b383ddecfaabcb84f97 | recorded |
| commit timestamp | 2026-11-20 02:51:43 +0000 | recorded |
| commit subject | fix(WI-098): commit driver at h=8 (chain provenance, admin ruling 2026-11-20); REJECT nr_flags survivor integration; close WI-099 draft (folded in) | recorded |
| git show HORIZON diff | -HORIZON = 21 ; +HORIZON = 8  # provenance: the WI-098 chain (2026-11-19) ran at h=8 via an uncommitted | PASS |
| working family_eval_ext.py:68 (PM-verified 2026-11-21) | HORIZON = 8  # provenance: the WI-098 chain (2026-11-19) ran at h=8 via an uncommitted | PASS |

## (b) board / PM_LOG rows vs frozen reports (WI-016/017/081/084/098)
| WI | live BOARD row | live PM_LOG row | claim (board/PM_LOG) | frozen report | status |
| --- | --- | --- | --- | --- | --- |
| WI-016 | no | no | (none in live board/PM_LOG) | reports/wi016_* | NO-LIVE-ROW (archived) |
| WI-017 | no | no | (none in live board/PM_LOG) | reports/wi017/ | NO-LIVE-ROW (archived) |
| WI-081 | yes | yes | eval tail closed via WI-098; delta = 0 by construction | reports/l0ext_eval/swing_levels_summary.md | MATCH (delta +0.0000, +0.0000, +0.0000, +0.0000) |
| WI-084 | yes | yes | 9 tests passed, fixed_h55 reproduction green pre-2022 (AAPL/MSFT/KO) | docs/kanban/done/WI-084-l2-tb-engine.md | SOURCES-AGREE (frozen evidence out of lock) |
| WI-098 | yes | yes | sole FDR survivor nr_flags USD xsec_vol_rank_bin p 0.00864 delta -0.0014; all four deltas negative | reports/l0ext_eval/nr_flags_summary.md | MATCH (p 0.00864, delta -0.0014, all deltas <0) |

## (c) SPENT splits
| split id | window / scope | consumed by | artifacts | commit | status |
| --- | --- | --- | --- | --- | --- |
| l2_rebuild_eval_2026_11_16 | 2022-07-01 -> 2026-08-20 USD / 2026-08-19 CAD (D-027 EVAL window) | WI-071-EVAL (D-027 Ph5) | reports/l2_eval/, data/models/l2_time_exit_eval/ | 846ce5d | SPENT |
| (no other EVAL split recorded) | - | - | - | - | none; any future L2 EVAL needs a NEW prereg + NEW split |

_SPENT recorded in `docs/workflow/BOARD.md`, `docs/workflow/PM_LOG.md`, and `docs/plans/2026-11-21-fractal-swing-target-validation.md` line 52 (`l2_rebuild_eval_2026_11_16`)._

## (d) virgin-window statement
**Virgin window >= 2026-08-21 is untouched by every artifact under `reports/fractal_val/`.** Scanned 1 artifact(s); data-artifact violations = 0. Prose artifacts carry only document dates (freeze/generation metadata), not virgin-window observations. Raw probe (symbol-sequential, date column only, n_jobs=2): USD 55 virgin trading days, CAD 54 (raw max 2026-11-06 both markets).

### fractal_val artifact scan
| artifact | kind | dates >= virgin start | status |
| --- | --- | --- | --- |
| reports/fractal_val/registration.md | prose (document dates) | 2026-11-21 | ok |

### raw virgin-day probe
| market | files | max raw date | virgin trading days |
| --- | --- | --- | --- |
| USD | 674 | 2026-11-06 | 55 |
| CAD | 394 | 2026-11-06 | 54 |

> MISMATCH: plan claims USD 608 / CAD 378 raw files; probe found USD 674 / CAD 394.

## (e) D-016 machinery -> Decision 4 mapping
Decision-4 reuses the D-016 engine where the mechanics already exist and replaces only the label construction. Reused unchanged: the three-class scheme (+1 / -1 / 0 timeout) that D-016's triple-barrier fib-ladder labels established; the purged walk-forward splitter (PurgedWalkForwardSplit); and the embargo fix in which the embargo length is `max(20, horizon)` trading days. New for Decision 4: barriers are **asymmetric** — a +2 sigma profit level and a -1 sigma adverse level (D-016 used a symmetric +/-k*ATR construction) — with sigma defined as the span-20 EWM standard deviation of daily log returns (`ewm(span=20, min_periods=20).std()`), where D-016 scaled barriers by ATR; classes are **side-aligned** to the entry side at the confirmation close (D-016's 3-class outcome was sign-of-drift against an ATR rung); and entry occurs at the **confirmation bar i+N**, whereas D-016 timestamped at the extremum bar i. The extremum remains pre-filter for the 0.75xATR(14) significance test and label measurement per the frozen sheet.

## Mismatches / verification gaps (listed, never silently passed)
- WI-016: no live board/PM_LOG row; frozen evidence retained but outside read lock
- WI-017: no live board/PM_LOG row; frozen evidence retained but outside read lock
- WI-084: frozen evidence (`docs/kanban/done/WI-084-l2-tb-engine.md`) outside the locked read manifest -> sources agree, evidence not re-parsed.
- plan vs probe raw-file counts: plan 608/378 vs actual 674/394.
