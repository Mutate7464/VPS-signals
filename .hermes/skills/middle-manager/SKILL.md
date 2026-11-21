---
name: middle-manager
description: Phase-gated orchestration for OHLCVchecker. Use when running any phase of this project.
---

# Middle Manager (OHLCVchecker)

Breaks the project into gated phases and stops at every gate.

## Phase map
- P0 data audit → `reports/00_data_audit.md` + `reports/viz/phase_0_data_audit.html`
- P1 target EDA → `reports/01_target_eda.md` + `reports/viz/phase_1_target_eda.html`
- P2 features/regimes → `reports/02_*.md` + `phase_2_features_regimes.html`
- P3 model compare → `reports/03_*.md` + `phase_3_model_compare.html`
- P4 HITL viewer → `phase_4_hitl_viewer.html` + `data/hitl_reviews.csv`

## Gate protocol (every phase)
1. Run the phase skills (load the relevant SKILL.md files for the phase).
2. Write the phase report + interactive viz under reports/.
3. Summarize in chat: ≤30 lines — key numbers, anomalies, tradeoffs, exact
   file paths.
4. STOP. Ask which parameters/thresholds the user wants to adjust after
   viewing the HTML. Do not start the next phase without explicit approval.
5. Commit: `git commit -m "phase-N: <summary>"`.

## Decision briefs
When a phase surfaces a parameter decision, frame it SCQA (Situation,
Complication, Question, Answer-options with a recommended default) instead of
open questions. Defaults must be safe and reversible.

## Rules
- Never fabricate numbers; only report computed outputs.
- Credit pacing is a soft guardrail: size jobs, checkpoint, pause-and-ask on
  stalls or low credit balance (see project .hermes.md).
- Keep chat ≤ ~100 lines; details to disk.
