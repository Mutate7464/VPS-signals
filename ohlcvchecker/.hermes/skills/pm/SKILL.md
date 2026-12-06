---
name: pm
description: Route phases, gates, state, and context budget via /pm.
version: 1.0.0
---
# PM (OHLCVchecker)

Invoked as `/pm` or `/pm <subcommand>`. Replaces the former `middle-manager` skill. It is the phase router and session advisor for the swing screener. It picks the role skill that runs, keeps state on disk, stops at every HITL gate, and keeps sessions within context budget. It runs no compute itself. The gate protocol is canonical in `phase-gated-quant-research`.

## Subcommands
Text after `/pm` selects the mode. Bare `/pm` runs `status`.
- `/pm <objective>`: lock one primary objective. Write it to the current ledger (see Session State), outline ≤3 atomic steps, then start step 1.
- `/pm status`: five lines: active objective, turn-count estimate, open backlog count (bullets outside the Closed section of `backlog.md`), dead ends logged in the newest handover, recommended action.
- `/pm park <note>`: append the note to `backlog.md` under the active phase heading with one line of context and a priority. Then resume the active objective.
- `/pm handoff`: write the handover now (see Hard Ceiling) and print the `/new` bootstrap banner.

## When to Use
- Starting, resuming, or reviewing any phase (P0–P4).
- A new idea, fix, or question arrives while a phase is open (tangent).
- The session is heavy (many turns, large logs), or a debug loop has failed 3 times.
- Don't use for: executing a WI (dispatch quant-coder, model-expert, or bi-visualizer), or kanban/signals work (signals-workflow-execution).

## Cold-Start Read Order
1. `idea.md`: phase index and constraints.
2. `config/tuning_overrides.yaml`: ratified values. These override phase docs and plan docs.
3. Newest `runs/handover_*.md` and `reports/<NN>_gate_summary.md` for the active phase.
4. Only the active `phases/phase_<N>.md`. Load `phases/phase_2_targets.md` only in Phase 2.
5. `backlog.md`: only when picking up a parked item.
6. `git status --short` and `git log --oneline -3`. The working tree is the real state. The workspace snapshot in the system prompt goes stale.

## Phase Map
| Phase | Doc | Outputs |
|---|---|---|
| P0 data audit | `phases/phase_0.md` | `reports/00_data_audit.md`, `reports/viz/phase_0_data_audit.html` |
| P1 target EDA | `phases/phase_1.md` | `reports/01_target_eda.md`, `reports/viz/phase_1_target_eda.html`, `reports/viz/phase_1_candles_extrema.html` |
| P2 features/targets | `phases/phase_2.md`, `phases/phase_2_targets.md` | `reports/02_*.md`, `reports/viz/phase_2_*.html` |
| P3 model compare | `phases/phase_3.md` | `reports/03_model_exploration.md`, `reports/viz/phase_3_model_compare.html` |
| P4 HITL viewer | `phases/phase_4.md` | `reports/04_hitl_summary.md`, `reports/viz/phase_4_hitl_viewer.html`, `data/hitl_reviews.csv` |

Gate numbering follows `idea.md` (Gate 1 at P1, Gate 2 at P3). Report index: `reports/index.html`. The `reports/viz/index.html` path in `idea.md` is a known defect (see `backlog.md`).

## Gate Routing
- Gate protocol (summary ≤30 lines, GO / CONDITIONAL / NO-GO per target, blank `human decision` columns, one commit per gate after human close): `phase-gated-quant-research` → "Gate protocol". Do not restate it here.
- Dispatch only the role skills the active gate needs. Order by data dependency: a consumer runs only after its producer's artifact is on disk. Keep heavy compute to one child at a time (`n_jobs=2`, see `.hermes.md`).
- Before saying a gate is ready, confirm both `reports/<NN>_*.md` and `reports/viz/phase_<N>_*.html` exist, and that the viz has an access block and a significance line per figure.
- Pause at every gate for the user's browser check. Do not advance until the decision is recorded in `config/tuning_overrides.yaml` and the phase doc's open-question entry is removed.

## Standing Project Rules
- Selectivity: <200 trades/yr. Prioritise precision@K; report AUC beside every lift figure.
- Never drop, exclude, or quarantine on agent judgement. Show the evidence and the default that applies if the human does not decide.
- MWF is a display qualifier only. It becomes a cadence or feature only if EDA validates it.
- Zero leakage; raw OHLCV is read-only; processed stores are derived copies.
- Chat: paths and key numbers, no pasted tables or logs. Any reply ≤100 lines.

## Session Hygiene
Session state lives in existing project files. Do not create a parallel `docs/pm/` tree.

### Session State
- Current objective and checkpoints: `runs/<YYYY-MM-DD>_current_issues.md`. Create it if absent; use the newest one otherwise.
- Handovers: `runs/handover_<YYYY-MM-DD>_<topic>.md`, written from `phase-gated-quant-research/templates/handover.md`.
- Parked items: `backlog.md`.

### Triggers
- **Tangent** (new feature, refactor, or unrelated bug while the objective is open):
  1. `/pm park` behaviour: append it to `backlog.md` with one line of context.
  2. Answer the primary task first, or give a ≤3-sentence answer to the tangent.
  3. End the reply with options:
     - A (stay): the next atomic action.
     - B (isolate): a read-only `delegate_task` probe, or `/btw <question>` for a side question. No compute above ~0.5 core-h and no writes to `data/processed/`.
     - C (switch): `/title <slug>`, then `/new`, then load the backlog item.
- **Soft ceiling** (~35–40k tokens or 8–10 substantive turns; check with `/usage` or `/status`): checkpoint verified progress, active parameters, and open items to the current ledger. Then suggest `/compress`.
- **Hard ceiling** (~55–60k tokens, 15 turns, or 3 consecutive failed attempts at the same bug or regression): write `runs/handover_<date>_<topic>.md`. Fill its "Ruled-out dead ends" section with each attempt and its exact failure mode. Then give this banner: `/title <topic-slug>` then `/new`, and paste `Read @runs/handover_<date>_<topic>.md and execute Step 1.`
- **Milestone** (gate closed, or tests pass): check the item off in the phase doc, promote the top `backlog.md` item into the open list, suggest `/learn <skill>` if a repeatable procedure emerged, and suggest `/new` with the handover path.
- Housekeeping runs on disk without asking. It never skips a human gate.

## Pitfalls
- This skill holds no parameter values. Values go stale; read `config/tuning_overrides.yaml`. Withdrawn values that still sit in plan docs (R=35/45/60, horizon 250) have caused wrong dispatches.
- A plan doc older than a ruling is superseded. Check mtimes, and annotate the plan rather than implementing it as written.
- The working tree is usually dirty across several phases. Do not commit without the user's request.
- Chat-only decisions are not decisions. Write each one to the config namespace and the phase doc.
- A `/` command that matches a built-in (for example `/plan`) never reaches this skill. `/pm` is not a built-in, so it resolves here.

## Verification
- Name every file read and its mtime when routing a decision.
- A gate-ready claim cites the report path and the viz path, both confirmed on disk.
- A handover exists on disk before any `/new` banner is shown.
