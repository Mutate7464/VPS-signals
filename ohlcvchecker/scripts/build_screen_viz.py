"""Phase 2 screen dashboard: prunes, alignment grid over the 12 open(t+1) C cells, verdicts with reasons,
and the special-case comparison. Pre-aggregated JSON only (no ticker-day arrays).

Inputs:  data/processed/interim/prune_v2.json, data/processed/viz_prep/prune_v2_kept_corr.json,
         data/processed/viz_prep/phase2_screen_v2.json
Output:  reports/viz/phase_2_screen.html (standalone; plotly.js from CDN)
Usage:   .venv/bin/python scripts/build_screen_viz.py
"""
import json
import os
from collections import Counter

import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PRUNE = f"{ROOT}/data/processed/interim/prune_v2.json"
CORR = f"{ROOT}/data/processed/viz_prep/prune_v2_kept_corr.json"
SCREEN = f"{ROOT}/data/processed/viz_prep/phase2_screen_v2.json"
OUT = f"{ROOT}/reports/viz/phase_2_screen.html"
REVIEW = f"{ROOT}/config/screen_manual_review.yaml"
DECISIONS = ["pending", "confirm_exclude", "learn_include"]
REASON = {"S": "pass", "c": "fails noise ceiling", "b": "fails BH", "t": "fails sign stability"}


def code_for(pf):
    if pf["survived"]:
        return "S"
    if pf["mean_ic"] is None or pf["ceiling"] is None or abs(pf["mean_ic"]) <= pf["ceiling"]:
        return "c"
    if not (pf["bh_ic"] or pf["bh_mi"]):
        return "b"
    return "t"


def main():
    pr = json.load(open(PRUNE))
    corr = json.load(open(CORR))
    sc = json.load(open(SCREEN))
    feats = sc["features"]
    targets = sc["targets"]
    cells = [t.replace("lbl_o_hit_", "H") for t in targets]
    cells = [c.replace("_", " U") for c in cells]
    kept = set(pr["kept"])
    table = pr["table"]

    prune_rows = [{"name": n, "family": v["family"], "window": v["window"], "status": v["status"],
                   "partner": v["partner"], "rho": v["abs_rho"]} for n, v in table.items()]
    prune_rows.sort(key=lambda r: (r["status"] != "kept", r["window"], r["name"]))

    # per feature, per cell, per case
    cell_data = {}
    for case in sc["cases"]:
        for t in targets:
            res = sc["results"][f"{case}|{t}"]
            fmap = {f["feature"]: f for f in res["features"]}
            rows = {}
            for feat in feats:
                f = fmap[feat]
                codes = "".join(code_for(pf) for pf in f["per_fold"])
                rows[feat] = {"folds": f["folds_survived"], "global": f["global_survivor"],
                              "mean_ic": f["mean_ic_avg"], "codes": codes}
            cell_data[f"{case}|{t}"] = {"n_global": res["n_global_survivors"],
                                        "n_folds": res["n_fold_survivors"], "rows": rows,
                                        "ceiling_by_fold": res["ceiling_by_fold"]}

    verdicts = []
    for feat in sorted(table, key=lambda n: (table[n]["status"] != "kept", table[n]["window"], n)):
        if feat not in feats:
            info = table[feat]
            verdicts.append({"feature": feat, "family": info["family"], "window": info["window"], "pruned": True,
                             "partner": info["partner"], "rho": info["abs_rho"], "best_cell": None, "best_folds": 0,
                             "best_mean_ic": None, "global_cells_all": [], "global_cells_excl": [],
                             "dominant_fail": "not screened (pruned)", "verdict": "ABANDON: redundant",
                             "tier": "not screened", "special_sensitive": False})
            continue
        for _unused in [0]:
            info = table.get(feat, {})
            row = {"feature": feat, "family": info.get("family"), "window": info.get("window"),
                   "pruned": feat not in kept, "partner": info.get("partner"), "rho": info.get("abs_rho")}
            best = None
            fail = Counter()
            glob_all = []
            glob_excl = []
            for t in targets:
                d_all = cell_data[f"all|{t}"]["rows"][feat]
                d_exc = cell_data[f"excl|{t}"]["rows"][feat]
                for c_ in d_all["codes"]:
                    if c_ != "S":
                        fail[c_] += 1
                key = (d_all["folds"], abs(d_all["mean_ic"] or 0))
                if best is None or key > best[0]:
                    best = (key, t, d_all)
                if d_all["global"]:
                    glob_all.append(t)
                if d_exc["global"]:
                    glob_excl.append(t)
            row.update({"best_cell": best[1].replace("lbl_o_hit_", "H").replace("_", " U") if best else None,
                        "best_folds": best[2]["folds"] if best else 0,
                        "best_mean_ic": best[2]["mean_ic"] if best else None,
                        "global_cells_all": [c.replace("lbl_o_hit_", "H").replace("_", " U") for c in glob_all],
                        "global_cells_excl": [c.replace("lbl_o_hit_", "H").replace("_", " U") for c in glob_excl],
                        "dominant_fail": REASON[fail.most_common(1)[0][0]] if fail else "none"})
            if row["pruned"]:
                row["verdict"] = "ABANDON: redundant"
            elif glob_all:
                row["verdict"] = "PASS gate"
            else:
                row["verdict"] = "ABANDON: no stable edge"
            bm = abs(row["best_mean_ic"] or 0)
            row["tier"] = "material (|IC|>=0.01)" if bm >= 0.01 else ("small (|IC| 0.005-0.01)" if bm >= 0.005 else "negligible (|IC|<0.005)")
            row["special_sensitive"] = (bool(glob_all) != bool(glob_excl)) or (set(glob_all) != set(glob_excl))
            verdicts.append(row)

    # manual review: every excluded feature gets a decision; existing decisions are preserved
    prev = (yaml.safe_load(open(REVIEW)) or {}) if os.path.exists(REVIEW) else {}
    prev = prev.get("decisions", {}) or {}
    excluded = [v["feature"] for v in verdicts if v["verdict"].startswith("ABANDON")]
    decisions = {f: {"decision": (prev.get(f) or {}).get("decision", "pending"),
                     "note": (prev.get(f) or {}).get("note", "")} for f in excluded}
    for f, d in prev.items():
        if f not in decisions:
            decisions[f] = d  # keep decisions for features that no longer appear excluded (visible, not dropped)
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    with open(REVIEW, "w") as fh:
        fh.write("# Manual review of EXCLUDED features (phase 2 screen). Edit a decision, then rerun scripts/build_screen_viz.py.\n")
        fh.write("# decision: pending | confirm_exclude (accept exclusion) | learn_include (override: include in ML sensitivity run)\n")
        fh.write("# note: free text, for the reason\n")
        yaml.safe_dump({"allowed": DECISIONS, "decisions": decisions}, fh, sort_keys=False)
    for v in verdicts:
        v["manual"] = decisions.get(v["feature"], {}).get("decision", "n/a") if v["verdict"].startswith("ABANDON") else "n/a"
        v["manual_note"] = decisions.get(v["feature"], {}).get("note", "") if v["verdict"].startswith("ABANDON") else ""
    manual_counts = Counter(v["manual"] for v in verdicts if v["verdict"].startswith("ABANDON"))

    payload = {
        "cells": cells, "targets": targets, "features": feats, "cases": sc["cases"],
        "prune_rows": prune_rows, "corr_names": corr["names"], "corr": corr["corr"],
        "verdicts": verdicts, "cell_data": cell_data, "manual_counts": dict(manual_counts),
        "meta": {"n_candidates": pr["n_candidates"], "n_kept": pr["n_kept"], "rho_max": pr["rho_max"],
                 "sample_rows": pr["sample_rows"], "dropped_vs_v1": pr["dropped_vs_v1"],
                 "kept_vs_v1": pr["kept_vs_v1"], "n_special": sc["n_special_rows"],
                 "n_events": sc["n_event_bars"], "event_abs": sc["event_abs_ret"], "bh_q": sc["bh_q"],
                 "family": sc["family_size_per_cell_per_fold"], "hac_lag": sc["hac_lag"],
                 "purge": sc["purge_bars"], "folds": [f["fold"] for f in sc["folds"]]},
    }
    html = TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, allow_nan=False))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(html)
    n_surv = sum(1 for v in verdicts if v["verdict"] == "PASS gate")
    print(f"wrote {OUT}: {os.path.getsize(OUT)/1e3:.0f} KB; survive={n_surv} "
          f"pruned={sum(1 for v in verdicts if v['pruned'])}")


TEMPLATE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Phase 2 screen</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
body{font-family:system-ui,sans-serif;margin:16px;color:#202124;font-size:14px}
h2{margin:26px 0 6px;font-size:17px} .note{color:#555;font-size:13px;margin:4px 0 8px}
table{border-collapse:collapse;font-size:12px} td,th{border:1px solid #ddd;padding:3px 6px;text-align:left}
th{position:sticky;top:0;background:#fff} .scroll{max-height:420px;overflow:auto}
select{font-size:13px;margin:4px 8px 8px 0} .box{border-left:3px solid #4a9eff;padding:8px 12px;background:rgba(74,158,255,.06)}
.S{color:#1a7f37;font-weight:600} .ab{color:#9a6700} .pr{color:#8c8c8c}
</style></head><body>
<h2>Phase 2 screen — what is evaluated and why</h2>
<div class="box" id="intro"></div>
<h2>A. Prunes: what was removed as redundant, and by what</h2>
<div class="note">Pairwise Spearman on a 300k-row sample of training bars (≤2015). A candidate is dropped when |ρ| ≥ 0.90 with a feature already kept
(greedy order: window, family). The partner and ρ are shown for every drop. Filter:
<select id="pf"><option value="all">all</option><option value="kept">kept</option><option value="dropped">dropped</option></select></div>
<div class="scroll"><table id="ptab"></table></div>
<h2>B. Kept features: correlation among survivors of the prune</h2>
<div class="note">Any pair still above 0.90 would show here. Hover for exact ρ.</div>
<div id="corr" style="height:760px"></div>
<h2>C. Alignment grid: which features line up with which target cell</h2>
<div class="note">Rows = kept features, columns = 12 open(t+1) cells (H = horizon bars, U = upper ATR multiple; floor from the ladder).
Value = folds (of 10) that pass the full gate. Hover shows the per-fold reason string: S pass, c fails noise ceiling, b fails BH, t fails sign stability.
Case:
<select id="case"><option value="all">all rows (primary)</option><option value="excl">exclude special bars (sensitivity)</option></select>
Metric:
<select id="metric"><option value="folds">folds passed</option><option value="ic">mean rank IC (avg over folds)</option></select></div>
<div id="grid" style="height:900px"></div>
<h2>D. Verdicts with reasons</h2>
<div class="note">PASS gate = passes the global rule (≥7 of 10 folds) in at least one cell on primary data. Pass is not selection: see the effect tier. ABANDON reasons:
redundant (pruned, partner shown) or no stable edge (dominant failure across 120 fold-cells). Filter:
<select id="vf"><option value="all">all</option><option value="SURVIVE">pass gate</option><option value="ABANDON">abandon</option><option value="special">special-sensitive</option></select></div>
<div class="scroll"><table id="vtab"></table></div>
<h2>E. Special cases: primary (all rows) vs exclude-special sensitivity</h2>
<div class="note">Special bar = |ret1| &gt; 50%, or any such bar in the label window [t, t+120]. Count of global survivors per cell under each case.</div>
<div id="spec" style="height:360px"></div>
<div class="scroll"><table id="stab"></table></div>
<h2>F. Excluded elements: manual review (confirm or learn)</h2>
<div class="note">Every feature excluded by the screen (pruned as redundant, or no stable edge) with its manual decision.
Decisions live in <code>config/screen_manual_review.yaml</code>: <b>confirm_exclude</b> accepts the exclusion; <b>learn_include</b> overrides it into an ML sensitivity run; <b>pending</b> = not yet reviewed.
Edit the YAML, then rerun <code>scripts/build_screen_viz.py</code>.</div>
<div id="mcount" class="note"></div>
<div class="scroll"><table id="mtab"></table></div>
<script>
const D = __PAYLOAD__;
const M = D.meta;
document.getElementById('intro').innerHTML =
 '<b>Evaluated:</b> ' + D.features.length + ' non-redundant features (of ' + M.n_candidates + ' candidates) against 12 barrier cells at open(t+1) entry: will the bar reach +U ATR before a floor, within H bars? ' +
 '<br><b>Why:</b> a tradable, high-precision entry needs a feature with rank information that is stable out of sample, not a feature that only fits one regime. ' +
 '<br><b>Gate:</b> per fold (' + M.folds.length + ' folds, ' + M.purge + '-bar purge), a feature passes when its mean daily rank IC beats the noise ceiling, passes BH (q=' + M.bh_q + ', family ' + M.family + ' per cell per fold) on IC or MI, and keeps its sign in ≥2 of 3 training thirds. Global pass = ≥7 of 10 folds. ' +
 '<br><b>Special bars:</b> ' + M.n_special.toLocaleString() + ' rows carry an event in their label window (' + M.n_events + ' event bars with |ret1|&gt;' + M.event_abs + '); primary keeps them, the sensitivity case drops them.' +
 '<br><b>Read with care:</b> significance is cheap at this sample size (~4.4M rows). Effect size is the decision variable: see the effect tier in D. The U=12 cells pass most features on magnitude, so they are not selective.' + '<br><i>Assumptions: fold-level p-values use a normal approximation on Newey-West t; MI uses 20 per-date rank bins on every 21st date; A and B targets are not gated in this run.</i>';

// A. prune table
function drawPrune() {
  const f = document.getElementById('pf').value;
  const rows = D.prune_rows.filter(r => f === 'all' || (f === 'kept' ? r.status === 'kept' : r.status === 'dropped'));
  let h = '<tr><th>feature</th><th>family</th><th>window</th><th>status</th><th>partner (kept)</th><th>|ρ|</th></tr>';
  rows.forEach(r => {
    const cls = r.status === 'kept' ? 'S' : 'pr';
    h += '<tr><td>' + r.name + '</td><td>' + r.family + '</td><td>' + r.window + '</td><td class="' + cls + '">' + r.status + '</td><td>' + (r.partner || '') + '</td><td>' + (r.rho == null ? '' : r.rho.toFixed(3)) + '</td></tr>';
  });
  document.getElementById('ptab').innerHTML = h;
}
document.getElementById('pf').onchange = drawPrune; drawPrune();

// B. correlation heatmap
const cz = D.corr.map(r => r.map(Number));
Plotly.newPlot('corr', [{z: cz, x: D.corr_names, y: D.corr_names, type: 'heatmap', zmin: -1, zmax: 1,
  colorscale: 'RdBu', reversescale: true, colorbar: {title: 'ρ'}}],
  {margin: {l: 140, b: 140, t: 20}, xaxis: {tickfont: {size: 9}}, yaxis: {tickfont: {size: 9}, autorange: 'reversed'}}, {responsive: true});

// C. alignment grid
function drawGrid() {
  const cs = document.getElementById('case').value, mt = document.getElementById('metric').value;
  const feats = D.features;
  // sort rows by max folds across cells
  const score = f => Math.max(...D.targets.map(t => D.cell_data[cs + '|' + t].rows[f].folds));
  const order = feats.slice().sort((a, b) => score(b) - score(a));
  const z = [], txt = [];
  order.forEach(f => {
    const zr = [], tr = [];
    D.targets.forEach((t, j) => {
      const c = D.cell_data[cs + '|' + t].rows[f];
      zr.push(mt === 'folds' ? c.folds : (c.mean_ic == null ? 0 : c.mean_ic));
      tr.push(f + '<br>' + D.cells[j] + '<br>folds passed: ' + c.folds + '/10<br>mean IC: ' + (c.mean_ic == null ? 'n/a' : c.mean_ic.toFixed(4)) + '<br>per fold: ' + c.codes.split('').join(' '));
    });
    z.push(zr); txt.push(tr);
  });
  Plotly.newPlot('grid', [{z: z, x: D.cells, y: order, type: 'heatmap', text: txt, hoverinfo: 'text',
    colorscale: mt === 'folds' ? 'Viridis' : 'RdBu', reversescale: mt !== 'folds', zmin: mt === 'folds' ? 0 : -0.02, zmax: mt === 'folds' ? 10 : 0.02,
    colorbar: {title: mt === 'folds' ? 'folds' : 'IC'}}],
    {margin: {l: 140, t: 20}, yaxis: {autorange: 'reversed', tickfont: {size: 10}}, xaxis: {tickfont: {size: 10}}}, {responsive: true});
}
['case', 'metric'].forEach(id => document.getElementById(id).onchange = drawGrid); drawGrid();

// D. verdict table
function drawVerdicts() {
  const f = document.getElementById('vf').value;
  let rows = D.verdicts.slice();
  if (f === 'SURVIVE') rows = rows.filter(r => r.verdict === 'PASS gate');
  if (f === 'ABANDON') rows = rows.filter(r => r.verdict.startsWith('ABANDON'));
  if (f === 'special') rows = rows.filter(r => r.special_sensitive);
  rows.sort((a, b) => (a.verdict === 'SURVIVE' ? 0 : 1) - (b.verdict === 'SURVIVE' ? 0 : 1) || b.best_folds - a.best_folds);
  let h = '<tr><th>feature</th><th>family</th><th>verdict</th><th>reason</th><th>best cell</th><th>folds</th><th>mean IC</th><th>effect tier</th><th>surviving cells (all)</th><th>surviving cells (excl special)</th></tr>';
  rows.forEach(r => {
    const reason = r.pruned ? ('redundant with ' + r.partner + ' (|ρ| ' + r.rho.toFixed(3) + ')') : (r.verdict === 'PASS gate' ? 'passes gate in ' + r.global_cells_all.length + ' cell(s)' : 'dominant failure: ' + r.dominant_fail);
    const cls = r.verdict === 'PASS gate' ? 'S' : (r.pruned ? 'pr' : 'ab');
    h += '<tr><td>' + r.feature + '</td><td>' + r.family + '</td><td class="' + cls + '">' + r.verdict + (r.special_sensitive ? ' *' : '') + '</td><td>' + reason + '</td><td>' + (r.best_cell || '') + '</td><td>' + r.best_folds + '</td><td>' + (r.best_mean_ic == null ? '' : r.best_mean_ic.toFixed(4)) + '</td><td>' + r.tier + '</td><td>' + r.global_cells_all.join(', ') + '</td><td>' + r.global_cells_excl.join(', ') + '</td></tr>';
  });
  document.getElementById('vtab').innerHTML = h;
}
document.getElementById('vf').onchange = drawVerdicts; drawVerdicts();

// E. special cases
const cellsN = D.targets.map(t => D.cell_data['all|' + t].n_global);
const cellsX = D.targets.map(t => D.cell_data['excl|' + t].n_global);
Plotly.newPlot('spec', [{x: D.cells, y: cellsN, type: 'bar', name: 'all rows (primary)'},
  {x: D.cells, y: cellsX, type: 'bar', name: 'exclude special (sensitivity)'}],
  {barmode: 'group', margin: {t: 20}, yaxis: {title: 'global survivors (≥7/10 folds)'}, legend: {orientation: 'h'}}, {responsive: true});
let sh = '<tr><th>cell</th><th>global survivors: all</th><th>excl special</th><th>changed features</th></tr>';
D.targets.forEach((t, j) => {
  const a = new Set(Object.keys(D.cell_data['all|' + t].rows).filter(f => D.cell_data['all|' + t].rows[f].global));
  const b = new Set(Object.keys(D.cell_data['excl|' + t].rows).filter(f => D.cell_data['excl|' + t].rows[f].global));
  const diff = [...a].filter(x => !b.has(x)).map(x => '-' + x).concat([...b].filter(x => !a.has(x)).map(x => '+' + x));
  sh += '<tr><td>' + D.cells[j] + '</td><td>' + a.size + '</td><td>' + b.size + '</td><td>' + (diff.join(', ') || 'none') + '</td></tr>';
});
document.getElementById('stab').innerHTML = sh;

// F. manual review of excluded elements
const mc = D.manual_counts || {};
document.getElementById('mcount').innerHTML = 'pending: ' + (mc.pending || 0) + ' · confirm_exclude: ' + (mc.confirm_exclude || 0) + ' · learn_include: ' + (mc.learn_include || 0);
let mh = '<tr><th>feature</th><th>family</th><th>excluded because</th><th>detail</th><th>manual decision</th><th>note</th></tr>';
D.verdicts.filter(r => r.verdict.startsWith('ABANDON')).forEach(r => {
  const detail = r.pruned ? ('partner ' + r.partner + ', |ρ| ' + (r.rho == null ? '' : r.rho.toFixed(3))) : ('best cell ' + (r.best_cell || '') + ', folds ' + r.best_folds + ', dominant fail: ' + r.dominant_fail);
  mh += '<tr><td>' + r.feature + '</td><td>' + r.family + '</td><td>' + r.verdict + '</td><td>' + detail + '</td><td>' + r.manual + '</td><td>' + (r.manual_note || '') + '</td></tr>';
});
document.getElementById('mtab').innerHTML = mh;
</script></body></html>"""


if __name__ == "__main__":
    main()
