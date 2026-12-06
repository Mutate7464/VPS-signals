"""Phase 2 gate evidence dashboard: what each excluded element is, what the new A/B gate says,
and the rvol pair shown before any drop (handover follow-up 2026-11-25, human request).

Inputs:
  data/processed/interim/prune_v2.json                      prune table (partners, rho)
  data/processed/viz_prep/phase2_screen_v2.json              ratified 93 kept features, 12 C cells
  data/processed/viz_prep/phase2_screen_v2_dropped.json      the 82 pruned features, same gate (diagnostic)
  data/processed/viz_prep/phase2_screen_ab.json              A and B cells, same gate (optional; shown if present)
  data/processed/features.parquet                            rvol pair only (sampled rows)
  config/screen_manual_review.yaml                           current decisions
Output: reports/viz/phase_2_gate_evidence.html (plotly.js CDN; read-only)
Usage:  .venv/bin/python scripts/build_gate_evidence_viz.py
"""
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
PRUNE = f"{PROC}/interim/prune_v2.json"
V2 = f"{PROC}/viz_prep/phase2_screen_v2.json"
DROP = f"{PROC}/viz_prep/phase2_screen_v2_dropped.json"
AB = f"{PROC}/viz_prep/phase2_screen_ab.json"
FEAT = f"{PROC}/features.parquet"
REVIEW = f"{ROOT}/config/screen_manual_review.yaml"
OUT = f"{ROOT}/reports/viz/phase_2_gate_evidence.html"
RVOL = ("rvol_34", "rvol_55_rk55")


def cname(t):
    _, _, _, h, u = t.split("_")  # lbl_o_hit_90_5
    return f"H{h} U{u}"


def per_feature(res_json, key_prefix="all|"):
    """feature -> {cells: {cell: (mean_ic, folds, global)}}"""
    out = {}
    for k, v in res_json["results"].items():
        if not k.startswith(key_prefix):
            continue
        tg = k.split("|", 1)[1]
        cell = cname(tg) if tg.startswith("lbl_o_hit_") else tg
        for f in v["features"]:
            out.setdefault(f["feature"], {})[cell] = (f["mean_ic_avg"], f["folds_survived"], f["global_survivor"])
    return out


def summarise(cells):
    """best cell by folds then |IC|; count of global-survivor cells."""
    best = None
    for c, (ic, folds, g) in cells.items():
        key = (folds, abs(ic or 0))
        if best is None or key > best[0]:
            best = (key, c, ic, folds)
    n_glob = sum(1 for v in cells.values() if v[2])
    return {"best_cell": best[1], "best_ic": best[2], "best_folds": best[3], "n_global_cells": n_glob}


def main():
    pr = json.load(open(PRUNE))
    kept = set(pr["kept"])
    table = pr["table"]
    v2 = json.load(open(V2))
    dr = json.load(open(DROP))
    kept_res = per_feature(v2)
    drop_res = per_feature(dr)
    review = (yaml.safe_load(open(REVIEW)) or {}).get("decisions", {}) or {}
    cells = [cname(t) for t in v2["targets"]]

    # ---- 1. every excluded element with its reason and data
    rows = []
    for name, info in table.items():
        if name in kept:
            continue
        p = info["partner"]
        own = summarise(drop_res.get(name, {}))
        pres = summarise(kept_res.get(p, {}))
        rows.append({"feature": name, "reason": "redundant (pruned)", "family": info["family"],
                     "window": info["window"], "partner": p, "rho": info["abs_rho"],
                     "own_best_cell": own["best_cell"], "own_best_ic": own["best_ic"],
                     "own_best_folds": own["best_folds"], "own_global_cells": own["n_global_cells"],
                     "partner_best_cell": pres["best_cell"], "partner_best_ic": pres["best_ic"],
                     "partner_best_folds": pres["best_folds"], "partner_global_cells": pres["n_global_cells"],
                     "decision": (review.get(name) or {}).get("decision", "pending")})
    for name in kept:
        s = summarise(kept_res.get(name, {}))
        if s["n_global_cells"] == 0:
            rows.append({"feature": name, "reason": "kept by prune, no cell passes gate", "family": table[name]["family"],
                         "window": table[name]["window"], "partner": None, "rho": None,
                         "own_best_cell": s["best_cell"], "own_best_ic": s["best_ic"],
                         "own_best_folds": s["best_folds"], "own_global_cells": 0,
                         "partner_best_cell": None, "partner_best_ic": None, "partner_best_folds": None,
                         "partner_global_cells": None,
                         "decision": (review.get(name) or {}).get("decision", "pending")})
    rows.sort(key=lambda r: (r["reason"] != "redundant (pruned)", -(r["rho"] or 0)))

    # ---- 2. survivors per cell: kept vs dropped (does the redundant set carry an edge?)
    surv_kept = [v2["results"][f"all|{t}"]["n_global_survivors"] for t in v2["targets"]]
    surv_drop = [dr["results"][f"all|{t}"]["n_global_survivors"] for t in dr["targets"]]

    # ---- 3. rvol pair: sampled ranks and per-cell IC of each member (before any drop)
    cols = list(RVOL)
    tb = pq.read_table(FEAT, columns=["date"] + cols).to_pandas()
    tb = tb.sample(n=min(20000, len(tb)), random_state=20261125)
    rp = tb[cols].rank(pct=True).corr(method="spearman").iloc[0, 1]
    rank_pts = {"x": tb[cols[0]].rank(pct=True).round(4).tolist(), "y": tb[cols[1]].rank(pct=True).round(4).tolist()}
    pair_ic = {c: [kept_res[c][t][0] if c in kept_res and t in kept_res[c] else None for t in cells] for c in cols}
    pair_folds = {c: [kept_res[c][t][1] if c in kept_res and t in kept_res[c] else None for t in cells] for c in cols}
    rvol_rho = float(rp)

    # ---- 4. A/B (optional)
    ab = None
    if os.path.exists(AB):
        abj = json.load(open(AB))
        ab_res = {}
        for k, v in abj["results"].items():
            tg = k.split("|", 1)[1]
            ab_res[tg] = {"n_global": v["n_global_survivors"], "n_folds": v["n_fold_survivors"],
                          "top": sorted([{"feature": f["feature"], "ic": f["mean_ic_avg"], "folds": f["folds_survived"],
                                          "global": f["global_survivor"]} for f in v["features"]],
                                        key=lambda r: -(abs(r["ic"] or 0)))[:12],
                          "hac_lag": v.get("hac_lag")}
        ab = {"targets": list(ab_res), "res": ab_res, "rules": abj.get("a_purge")}

    payload = {"cells": cells, "rows": rows, "surv_kept": surv_kept, "surv_drop": surv_drop,
               "rvol": {"cols": cols, "rho_sample": rvol_rho, "pts": rank_pts, "ic": pair_ic, "folds": pair_folds,
                        "cells": cells},
               "ab": ab, "counts": {"excluded": len(rows), "redundant": sum(1 for r in rows if r["reason"].startswith("red"))}}
    html = TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, default=str))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(html)
    print(json.dumps({"excluded": len(rows), "surv_kept": surv_kept, "surv_drop": surv_drop,
                      "rvol_rho_sample": rvol_rho, "ab": bool(ab)}))


TEMPLATE = r"""<!doctype html>
<html><head><meta charset="utf-8">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0">
<title>Phase 2 gate evidence</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
body{font-family:system-ui,sans-serif;margin:0 16px 28px;color:#222;max-width:1200px;line-height:1.45}
.bar{position:sticky;top:0;background:#fff;border-bottom:1px solid #ccc;padding:8px 0;z-index:5;font-size:14px}
select{font-size:14px;padding:3px}
h2{font-size:17px;margin:24px 0 4px}
.note{font-size:13px;color:#555;margin:2px 0 8px}
table{border-collapse:collapse;font-size:12.5px;width:100%}
td,th{border-bottom:1px solid #eee;padding:3px 6px;text-align:left;vertical-align:top}
th{background:#f6f6f6;position:sticky;top:44px}
.neg{color:#b00020}.pos{color:#1a6b2a}.mat{font-weight:600}
.chk{font-size:13px;margin:3px 0}
</style></head><body>
<div class="bar"><b>Phase 2 gate evidence</b> &nbsp; Human review page. Nothing here changes config. Decisions go in <code>config/screen_manual_review.yaml</code>.</div>

<h2>1. Why each of the 83 excluded elements is excluded</h2>
<div class="note">Two reasons. <b>Redundant</b>: pruned because |Spearman rho| &ge; 0.90 with a kept partner (82 features). Their own gate result was measured in a diagnostic run that uses the same gate as the ratified screen. <b>No edge</b>: kept by the prune but no cell passes the gate (1 feature). The table shows both sides of each redundant pair. Filter with the selector.</div>
<div class="chk">Show: <select id="fil"><option value="all">all 83</option><option value="red">redundant only</option><option value="noedge">no edge only</option></select></div>
<table id="tbl"></table>

<h2>2. Does the redundant set carry an edge of its own?</h2>
<div class="note">Gate survivors per C cell (global, &ge;7 of 10 folds). Kept = ratified 93-feature set. Dropped = the 82 pruned candidates run through the same gate. A feature can pass the gate and still add nothing beyond its partner: the gate tests each feature alone, not its incremental value over the partner. Incremental value is not yet tested (see section 5).</div>
<div id="surv" style="height:360px"></div>

<h2>3. The rvol pair, shown before any drop</h2>
<div class="note">rvol_34 is a ratio of volume to its 34-bar mean. rvol_55_rk55 is the 55-bar rolling percentile of rvol_55. Both measure the same thing (relative volume), so the rank form is a monotone transform of the other. Sampled Spearman on 20,000 rows: <b id="rvrho"></b>. Dashed line = the prune threshold 0.90.</div>
<div class="chk">Cell: <select id="cell2"></select></div>
<div id="rvscat" style="height:380px"></div>
<div id="rvic" style="height:340px"></div>
<div class="note" id="rvnote"></div>

<h2>4. Target A and B gate (new family, same gate as C)</h2>
<div class="note" id="abnote"></div>
<div class="chk">Target: <select id="abt"></select></div>
<table id="abtbl"></table>
<div id="absurv" style="height:320px"></div>

<h2>5. What is not yet tested</h2>
<div class="chk">- Incremental value of each redundant feature over its partner (partial IC). Not run. Would tell whether the partner alone carries the information.</div>
<div class="chk">- Full-data correlation (prune used a 2015-and-earlier sample for the pairwise check). Not run.</div>
<div class="chk">- Precision@K at the 200/yr budget. Deferred to the ML stage (human ruling, backlog.md).</div>

<script>
const D = __PAYLOAD__;
const f3 = v => (v===null||v===undefined) ? '-' : v.toFixed(4);
const cls = v => (v===null||v===undefined) ? '' : (v<0?'neg':'pos');
const mat = v => (v!==null && v!==undefined && Math.abs(v)>=0.01) ? ' mat' : '';

function renderTable(){
  const f = document.getElementById('fil').value;
  let h = '<tr><th>excluded feature</th><th>reason</th><th>family / window</th><th>kept partner</th><th>rho</th>'
        + '<th>own best cell</th><th>own best IC</th><th>own folds /10</th><th>own global cells /12</th>'
        + '<th>partner best cell</th><th>partner best IC</th><th>partner folds</th><th>decision</th></tr>';
  for (const r of D.rows){
    const isRed = r.reason.startsWith('red');
    if (f==='red' && !isRed) continue;
    if (f==='noedge' && isRed) continue;
    h += '<tr><td>'+r.feature+'</td><td>'+(isRed?'redundant':'no edge')+'</td><td>'+r.family+' / '+r.window+'</td>'
      +'<td>'+(r.partner||'-')+'</td><td>'+(r.rho!==null?r.rho.toFixed(3):'-')+'</td>'
      +'<td>'+r.own_best_cell+'</td><td class="'+cls(r.own_best_ic)+mat(r.own_best_ic)+'">'+f3(r.own_best_ic)+'</td>'
      +'<td>'+r.own_best_folds+'</td><td>'+r.own_global_cells+'</td>'
      +'<td>'+(r.partner_best_cell||'-')+'</td><td class="'+cls(r.partner_best_ic)+mat(r.partner_best_ic)+'">'+f3(r.partner_best_ic)+'</td>'
      +'<td>'+(r.partner_best_folds===null?'-':r.partner_best_folds)+'</td><td>'+r.decision+'</td></tr>';
  }
  document.getElementById('tbl').innerHTML = h;
}

function renderSurv(){
  Plotly.newPlot('surv', [
    {x:D.cells, y:D.surv_kept, type:'bar', name:'kept (ratified 93)'},
    {x:D.cells, y:D.surv_drop, type:'bar', name:'pruned 82 (diagnostic)'}
  ], {barmode:'group', margin:{t:10,l:50,r:10,b:60}, yaxis:{title:'global survivors'}, legend:{orientation:'h'}}, {responsive:true});
}

const c2 = document.getElementById('cell2');
D.rvol.cells.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.text=c;c2.appendChild(o);});
c2.value = D.rvol.cells.indexOf('H90 U5');
function renderRv(){
  const i = +c2.value;
  document.getElementById('rvrho').textContent = D.rvol.rho_sample.toFixed(3);
  Plotly.newPlot('rvscat', [{x:D.rvol.pts.x, y:D.rvol.pts.y, mode:'markers', type:'scattergl',
     marker:{size:3,opacity:.35}, name:'rows'}],
    {margin:{t:10,l:60,r:10,b:50}, xaxis:{title:D.rvol.cols[0]+' (pct rank)'}, yaxis:{title:D.rvol.cols[1]+' (pct rank)'}, showlegend:false},
    {responsive:true});
  const ic = D.rvol.cols.map(c => ({x:D.cells, y:D.rvol.ic[c], type:'bar', name:c}));
  Plotly.newPlot('rvic', ic, {barmode:'group', margin:{t:10,l:60,r:10,b:70}, yaxis:{title:'mean rank IC (all folds)'},
    legend:{orientation:'h'}, shapes:[{type:'line',xref:'paper',x0:0,x1:1,y0:0.01,y1:0.01,line:{dash:'dash',color:'#999'}}]},
    {responsive:true});
  const ic_i = D.rvol.ic[D.rvol.cols[0]][i], ic_j = D.rvol.ic[D.rvol.cols[1]][i];
  document.getElementById('rvnote').innerHTML = '<b>'+D.rvol.cells[i]+'</b>: '+D.rvol.cols[0]+' IC '+f3(ic_i)+', '+D.rvol.cols[1]+' IC '+f3(ic_j)+
     '. Keeping one of the pair loses little if their ICs are close; the decision is which one the ML input carries.';
}
c2.addEventListener('change', renderRv);

const abt = document.getElementById('abt');
function renderAB(){
  if (!D.ab){ document.getElementById('abnote').textContent = 'A/B screen not run yet.'; return; }
  document.getElementById('abnote').innerHTML = 'Binary targets. B = open(t+1) MFE reaches +3 ATR within H (lbl_o_mfe_H_3). A = the leg in progress at t is an UP leg (lbl_a{R}_dir&gt;0), with the per-fold event purge (t1 before the fold cut). HAC lag: H for B, 55 for A. Rule per target: same as C.';
  abt.innerHTML = '';
  D.ab.targets.forEach(t => { const o=document.createElement('option'); o.value=t; o.text=t; abt.appendChild(o); });
  abt.addEventListener('change', renderAB1);
  renderAB1();
}
function renderAB1(){
  const t = abt.value || D.ab.targets[0];
  const r = D.ab.res[t];
  let h = '<tr><th>feature</th><th>mean IC</th><th>folds /10</th><th>global</th></tr>';
  for (const x of r.top) h += '<tr><td>'+x.feature+'</td><td class="'+cls(x.ic)+mat(x.ic)+'">'+f3(x.ic)+'</td><td>'+x.folds+'</td><td>'+(x.global?'yes':'no')+'</td></tr>';
  document.getElementById('abtbl').innerHTML = h;
  Plotly.newPlot('absurv', [{x:D.ab.targets, y:D.ab.targets.map(k=>D.ab.res[k].n_global), type:'bar'}],
    {margin:{t:10,l:50,r:10,b:60}, yaxis:{title:'global survivors'}}, {responsive:true});
}
renderSurv(); renderRv(); renderTable();
document.getElementById('fil').addEventListener('change', renderTable);
renderAB();
</script>
</body></html>
"""


if __name__ == "__main__":
    main()
