---
name: bi-visualizer
description: Build Plotly gate HTML views and manage HITL review CSV.
version: 1.2.0
---
# BI Visualizer

Builds the standalone browser pages a human checks at each gate. It does not decide gates, drop items, or write verdicts. Verdicts go in `data/hitl_reviews.csv`, which only the human fills.

## Read First
- The active phase doc and the gate report (`reports/<NN>_*.md`, `reports/<NN>_gate_summary.md` when present).
- `config/tuning_overrides.yaml` for active horizons, pivot scales, bands, and quantiles.
- `.hermes.md` for the compute caps.

## Deliverables
- One HTML per gate under `reports/viz/`, named `phase_<N>_<topic>.html`. Current examples: `phase_1_target_eda.html`, `phase_1_candles_extrema.html`, `phase_2_features_regimes.html`, `phase_2_screen.html`, `phase_2_gate_evidence.html`.
- Plotly with `include_plotlyjs='cdn'` by default. Ask at the gate whether an offline (inline) build is wanted.
- Every page carries:
  - an access block pointing to `docs/access.md` (tunnel command and URL path; no host values in the repo);
  - a significance line per figure: what it shows and which decision it informs;
  - a title stating metric, universe, date range, and filter;
  - for every removed or excluded item, its own numbers (metric, partner or reason, n), not a group-level sentence.
- Index: `reports/index.html` links every phase page. Add the new page there.

## Plotly Sizing Rules
- Never pass raw arrays to `go.Box` or `go.Violin` on large data. Precompute `q1`, `median`, `q3`, and fences into `Box(q1=, median=, q3=, lowerfence=, upperfence=)`.
- Cap histogram and hexbin inputs at ~200k sampled rows.
- Target HTML size under 10 MB. A 20M-row run once produced 421 MB.
- Use pre-aggregated summaries or sampled windows. Never embed multi-hundred-ticker raw bar dumps.

## HITL Review CSV (`data/hitl_reviews.csv`)
- Columns: `run_id, phase, ticker, market, asof_date, horizon, mfe_pct, mae_pct, duration_bars, verdict, reviewer_note, reviewed_at`.
- `verdict` ∈ {shortlist, reject, watch}.
- Append-only. Created in the Phase 0 scaffold so every phase writes the same schema.

## Workflow
1. Write a `src/` builder that reads the saved payload JSON. Keep a `--html-only` flag so layout edits cost seconds, not minutes.
2. Render the page with the payload, then run the checks in `phase-gated-quant-research/scripts/`: `verify_dashboard.js` for interactivity and `check_viz.py` for structure.
3. If no browser can render the page, state "NOT rendered" and report only the two-step check: `node --check` on the extracted inline script, and CDN and data-array presence. Never write "verified visually" for an unrendered page.
4. Update `reports/index.html`.

## Rules
- Every control on a page must change at least one panel's data. A panel that reads a payload field the builder never emits renders `undefined`. Fix the builder.
- Chat replies give exact paths and the visual takeaway. No figures in chat.
- Never write a verdict into the review CSV.

## Pitfalls
- The `reports/viz/index.html` path in `idea.md` and the original plan is a known defect (see `backlog.md`). Use `reports/index.html`.
- An unarchived overwrite of a viz payload can be recovered only by rerunning the builder. Archive first.
