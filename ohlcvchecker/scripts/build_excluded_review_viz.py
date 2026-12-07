"""Excluded-element review dashboard (handover open item 2).

Shows what the 83 "excluded" elements in config/screen_manual_review.yaml actually are:
  - 82 are PRUNED as redundant (|Spearman rho| >= 0.90 with a kept partner). They were never
    screened, so they have no IC of their own. The panel shows each one's kept partner and the
    partner's IC in a chosen cell.
  - 1 (cmf_144) survived the prune but has no global survivor in any of the 12 cells.
Also shows the v1 -> v2 prune sample sensitivity.

Inputs:  data/processed/interim/prune_v2.json, data/processed/viz_prep/phase2_screen_v2.json,
         config/screen_manual_review.yaml
Output:  reports/viz/phase_2_excluded_review.html (plotly.js from CDN; read-only; decisions are
         edited in config/screen_manual_review.yaml, then rerun scripts/build_screen_viz.py)
Usage:   .venv/bin/python scripts/build_excluded_review_viz.py
"""
import json
import os
from collections import Counter

import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PRUNE = f"{ROOT}/data/processed/interim/prune_v2.json"
SCREEN = f"{ROOT}/data/processed/viz_prep/phase2_screen_v2.json"
REVIEW = f"{ROOT}/config/screen_manual_review.yaml"
OUT = f"{ROOT}/reports/viz/phase_2_excluded_review.html"


def cell_name(t):
    # lbl_o_hit_90_5 -> H90 U5
    _, _, _, h, u = t.split("_")
    return f"H{h} U{u}"


def main():
    pr = json.load(open(PRUNE))
    sc = json.load(open(SCREEN))
    kept = set(pr["kept"])
    table = pr["table"]
    targets = sc["targets"]
    cells = [cell_name(t) for t in targets]
    review = (yaml.safe_load(open(REVIEW)) or {}).get("decisions", {}) or {}

    # IC per cell for every screened feature (case "all" = primary)
    ic_by_feat = {}
    surv_by_feat = {}
    for t in targets:
        res = sc["results"][f"all|{t}"]
        for f in res["features"]:
            ic_by_feat.setdefault(f["feature"], [None] * len(targets))[targets.index(t)] = f["mean_ic_avg"]
            surv_by_feat.setdefault(f["feature"], [0] * len(targets))[targets.index(t)] = f["folds_survived"]

    rows = []
    for name, info in table.items():
        if name in kept:
            continue
        p = info["partner"]
        rows.append({
            "feature": name, "family": info["family"], "window": info["window"],
            "partner": p, "rho": info["abs_rho"],
            "partner_ic": ic_by_feat.get(p, [None] * len(targets)),
            "partner_folds": surv_by_feat.get(p, [0] * len(targets)),
            "decision": (review.get(name) or {}).get("decision", "pending"),
        })
    rows.sort(key=lambda r: -(r["rho"] or 0))

    edge_none = []
    for name in kept:
        ics = ic_by_feat.get(name)
        if ics is None:
            continue
        if sum(1 for t in targets if sc["results"][f"all|{t}"] and any(
                f["feature"] == name and f["global_survivor"] for f in sc["results"][f"all|{t}"]["features"])) == 0:
            edge_none.append({"feature": name, "ic": ics, "folds": surv_by_feat[name],
                              "decision": (review.get(name) or {}).get("decision", "pending")})

    payload = {
        "cells": cells,
        "reasons": {"redundant (pruned, rho>=0.90)": len(rows), "no stable edge (kept, 0 cells pass)": len(edge_none)},
        "redundant": rows,
        "no_edge": edge_none,
        "v1_to_v2": {"dropped_vs_v1": pr["dropped_vs_v1"], "kept_vs_v1": pr["kept_vs_v1"],
                     "n_kept_v2": pr["n_kept"], "rho_max": pr["rho_max"], "sample_rows": pr["sample_rows"]},
        "decisions_count": dict(Counter(r["decision"] for r in rows + edge_none)),
    }

    html = TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, default=str))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(html)
    print(json.dumps({"redundant": len(rows), "no_edge": len(edge_none), "out": OUT}))


TEMPLATE = r"""<!doctype html>
<html><head><meta charset="utf-8">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0">
<title>Phase 2 screen: excluded elements</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
body{font-family:system-ui,sans-serif;margin:0 16px 24px;color:#222;max-width:1200px}
.bar{position:sticky;top:0;background:#fff;border-bottom:1px solid #ccc;box-shadow:0 2px 4px rgba(0,0,0,.06);padding:8px 0;z-index:5}
select{font-size:14px;padding:3px}
h2{font-size:17px;margin:22px 0 4px}
.note{font-size:13px;color:#555;margin:2px 0 8px;line-height:1.5}
table{border-collapse:collapse;font-size:12.5px;width:100%}
td,th{border-bottom:1px solid #eee;padding:3px 6px;text-align:left}
th{background:#f6f6f6;position:sticky;top:44px}
.neg{color:#b00020}.pos{color:#1a6b2a}.mat{font-weight:600}
</style></head><body>
<div class="bar">
<b>Phase 2 screen: excluded elements (83)</b> &nbsp; cell:
<select id="cell"></select>
<span class="note">Changing the cell re-renders panels 2 and 3. Decisions are edited in config/screen_manual_review.yaml.</span>
</div>

<h2>1. What the 83 excluded elements are</h2>
<div class="note" id="reasons"></div>
<div class="note">Redundant = pruned because |Spearman rho| &ge; 0.90 with a kept partner. A pruned feature was never screened, so it has no IC of its own; the partner's IC is the only evidence available. <b>learn_include</b> on a redundant feature re-adds a collinear input; the human decision is whether the partner alone carries the information.</div>

<h2>2. Redundant features vs their kept partner (IC of the partner in the selected cell)</h2>
<div class="note">Dot = one pruned feature. x = rho with partner; y = partner mean rank IC in the selected cell (signed). Dashed line = material floor |IC| = 0.01.</div>
<div id="scatter" style="height:460px"></div>

<h2>3. Table: pruned features, partner, partner IC and folds in the selected cell</h2>
<div class="note">Sorted by rho (highest first). Partner folds are out of 10. Decision column shows the current YAML value.</div>
<table id="tbl"></table>

<h2>4. Kept but no stable edge (1)</h2>
<div class="note" id="noedge"></div>

<h2>5. Sample sensitivity: prune v1 to v2</h2>
<div class="note" id="sens"></div>

<script>
const D = __PAYLOAD__;
const sel = document.getElementById('cell');
D.cells.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.text=c;sel.appendChild(o);});
sel.value = D.cells.indexOf('H90 U5') >= 0 ? D.cells.indexOf('H90 U5') : 0;

function fmt(x){return x===null||x===undefined?'-':x.toFixed(4);}
function cls(x){return x===null?'':(x<0?'neg':'pos');}

function renderReasons(){
  let s='';
  for (const [k,v] of Object.entries(D.reasons)) s += '<div><b>'+v+'</b> &nbsp; '+k+'</div>';
  s += '<div>Decisions so far: '+JSON.stringify(D.decisions_count)+'</div>';
  document.getElementById('reasons').innerHTML = s;
}

function renderScatter(i){
  const pts = D.redundant.filter(r=>r.partner_ic[i]!==null);
  const fams = [...new Set(pts.map(r=>r.family))];
  const traces = fams.map(f=>{
    const p = pts.filter(r=>r.family===f);
    return {x:p.map(r=>r.rho), y:p.map(r=>r.partner_ic[i]), mode:'markers', type:'scatter', name:f,
            text:p.map(r=>r.feature+' vs '+r.partner+' (folds '+r.partner_folds[i]+'/10)'),
            hovertemplate:'%{text}<br>rho=%{x:.3f}<br>IC=%{y:.4f}<extra></extra>', marker:{size:9,opacity:.8}};
  });
  const shapes = [0.01,-0.01].map(y=>({type:'line',xref:'paper',x0:0,x1:1,yref:'y',y0:y,y1:y,line:{dash:'dash',color:'#999'}}));
  Plotly.newPlot('scatter', traces, {margin:{t:10,l:60,r:10,b:50}, xaxis:{title:'|Spearman rho| with kept partner', range:[0.88,1.0]},
    yaxis:{title:'partner mean rank IC, '+D.cells[i]}, shapes:shapes, legend:{orientation:'h'}}, {responsive:true});
}

function renderTable(i){
  let h = '<tr><th>pruned feature</th><th>family</th><th>window</th><th>kept partner</th><th>rho</th><th>partner IC</th><th>partner folds</th><th>decision</th></tr>';
  for (const r of D.redundant){
    const ic = r.partner_ic[i];
    const mat = ic!==null && Math.abs(ic)>=0.01 ? ' mat' : '';
    h += '<tr><td>'+r.feature+'</td><td>'+r.family+'</td><td>'+r.window+'</td><td>'+r.partner+'</td><td>'+r.rho.toFixed(3)+'</td>'
       +'<td class="'+cls(ic)+mat+'">'+fmt(ic)+'</td><td>'+r.partner_folds[i]+'</td><td>'+r.decision+'</td></tr>';
  }
  document.getElementById('tbl').innerHTML = h;
}

function renderNoEdge(){
  let s='';
  for (const r of D.no_edge) s += '<div><b>'+r.feature+'</b>: folds per cell = '+r.folds.join(', ')+'; decision = '+r.decision+'</div>';
  s += '<div class="note">Cell order: '+D.cells.join(', ')+'</div>';
  document.getElementById('noedge').innerHTML = s || '<div>none</div>';
}

function renderSens(){
  const v = D.v1_to_v2;
  let s = '<div>v2 kept '+v.n_kept_v2+' of 175 candidates; rho_max '+v.rho_max+'; sample rows '+v.sample_rows.toLocaleString()+'.</div>';
  s += '<div><b>Dropped vs v1 ('+v.dropped_vs_v1.length+')</b>: '+v.dropped_vs_v1.join(', ')+'</div>';
  s += '<div><b>Added vs v1 ('+v.kept_vs_v1.length+')</b>: '+v.kept_vs_v1.join(', ')+'</div>';
  s += '<div>Kept count depends on sample (v1 100, v2 93, earlier recheck 90). Expect ±3.</div>';
  document.getElementById('sens').innerHTML = s;
}

function renderAll(){const i=+sel.value; renderScatter(i); renderTable(i);}
sel.addEventListener('change', renderAll);
renderReasons(); renderNoEdge(); renderSens(); renderAll();
</script>
</body></html>
"""


if __name__ == "__main__":
    main()
