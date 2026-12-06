"""Phase 2 dashboard (WI-15, PARTIAL): pre-aggregated JSON only, no ticker-day arrays.

Live panels (computed from completed stages):
  P1 Target C frontier: P(MFE>=U), P(barrier hit), P(floor first) by entry (close / open(t+1)),
     dropdowns H = 70 / 90 / 120 and entry. Positive class stated on every panel.
  P2 Target A regime slices: leg count, share up, median signed ATR change by vol_reg and trd_reg,
     dropdown R = 34 / 45 / 55.
  P3 Feature inventory: manifest count by family; median and max NaN rate by family.
Pending panels (shown as 'PENDING', not filled): IC by fold, survivors by family, barrier side,
  threshold view (WI-11 to WI-14).

Output: reports/viz/phase_2_features_regimes.html (name fixed by the index card and plan DoD).
Usage: .venv/bin/python scripts/build_phase2_viz.py
"""
import glob
import json
import os

import numpy as np
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
OUT = f"{ROOT}/reports/viz/phase_2_features_regimes.html"
H_OPTS = [70, 90, 120]
U_OPTS = [3, 5, 8, 12]
R_OPTS = [34, 45, 55]


def label_aggregates():
    acc = {}
    for f in glob.glob(f"{PROC}/interim/labels_c/market=*/symbol=*.parquet"):
        cols = [c for c in pq.read_schema(f).names if c.startswith("lbl_")]
        t = pq.read_table(f, columns=cols).to_pandas()
        for e in ("c", "o"):
            for H in H_OPTS:
                for U in U_OPTS:
                    key = f"{e}|{H}|{U}"
                    a = acc.setdefault(key, {"n": 0, "mfe": 0.0, "hit": 0.0, "ff": 0.0})
                    m = t[f"lbl_{e}_mfe_{H}_{U}"].dropna()
                    a["n"] += len(m)
                    a["mfe"] += float(m.sum())
                    a["hit"] += float(t.loc[m.index, f"lbl_{e}_hit_{H}_{U}"].sum())
                    a["ff"] += float(t.loc[m.index, f"lbl_{e}_floorfirst_{H}_{U}"].sum())
        for H in H_OPTS:
            acc.setdefault(f"flag|{H}", {"n": 0, "mfe": 0.0, "hit": 0.0, "ff": 0.0})
            s = t[f"lbl_mfe100_{H}"].dropna()
            acc[f"flag|{H}"]["n"] += len(s)
            acc[f"flag|{H}"]["mfe"] += float(s.sum())
    out = {"entry": {}, "flag100": {}}
    for k, a in acc.items():
        if k.startswith("flag|"):
            out["flag100"][k.split("|")[1]] = {"n": a["n"], "count": int(a["mfe"])}
            continue
        e, H, U = k.split("|")
        n = max(a["n"], 1)
        out["entry"].setdefault(e, {}).setdefault(H, {})[U] = {
            "n": a["n"], "P_mfe": a["mfe"] / n, "P_hit": a["hit"] / n, "P_floor_first": a["ff"] / n}
    return out


def regime_aggregates():
    t = pq.read_table(f"{PROC}/swing_legs.parquet",
                      columns=["R", "dir", "atr_chg", "vol_reg", "trd_reg", "dur_bars"]).to_pandas()
    out = {}
    for R in R_OPTS:
        g = t[t["R"] == R]
        res = {"vol": {}, "trd": {}}
        for key, lab in (("vol_reg", "vol"), ("trd_reg", "trd")):
            for v, s in g.groupby(key):
                res[lab][str(int(v))] = {
                    "legs": int(len(s)),
                    "share_up": float((s["dir"] == 1).mean()),
                    "median_atr_chg": float(np.nanmedian(s["atr_chg"])),
                    "median_dur": float(np.nanmedian(s["dur_bars"])),
                }
        out[str(R)] = res
    return out


def feature_inventory():
    man = yaml.safe_load(open(f"{PROC}/interim/feature_manifest.yaml"))
    fam = {}
    for m in man:
        fam.setdefault(m["family"], {"count": 0, "names": []})
        fam[m["family"]]["count"] += 1
        fam[m["family"]]["names"].append(m["name"])
    names = [m["name"] for m in man]
    nan_sum = np.zeros(len(names))
    rows = 0
    for f in glob.glob(f"{PROC}/interim/features/market=*/symbol=*.parquet"):
        t = pq.read_table(f, columns=names).to_pandas()
        nan_sum += t[names].isna().sum().to_numpy()
        rows += len(t)
    rate = dict(zip(names, nan_sum / max(rows, 1)))
    out = {}
    for f_name, v in fam.items():
        r = np.array([rate[n] for n in v["names"]])
        out[f_name] = {"count": v["count"], "median_nan": float(np.median(r)), "max_nan": float(r.max())}
    return {"total": len(names), "rows": rows, "families": out}


def gate_data():
    """WI-12/13/14 outputs, if present. Panels stay PENDING when a stage has not run."""
    import json
    def j(p):
        return json.load(open(p)) if os.path.exists(p) else None
    scr = j(f"{PROC}/viz_prep/phase2_screen.json")
    side = j(f"{PROC}/viz_prep/phase2_barrier_side.json")
    th = j(f"{PROC}/viz_prep/phase2_thresholds.json")
    out = {"screen": None, "side": None, "thresh": None}
    if scr:
        out["screen"] = {
            "n_f": scr["n_f"], "n_tests_per_fold": scr["n_tests_per_fold"],
            "n_folds": scr["n_folds"], "gating_target": scr["targets"]["C_primary"],
            "survivors": scr["survivors_7of10"],
            "fold_wins": scr["fold_wins"],
        }
    if side:
        out["side"] = {"winner": side["winner"], "upper": side["upper_fold_wins"], "floor": side["floor_fold_wins"],
                       "per_fold": [{"fold": k, **v} for k, v in side["per_fold"].items()],
                       "rungs": side["rungs"]}
    if th:
        out["thresh"] = {"rules": th["rules"], "n_tests": th["n_tests"],
                         "unavailable": th["unavailable_inputs"], "grid_points": th["n_rule_grid_points"]}
    return out


HTML = """<!doctype html><html><head><meta charset='utf-8'>
<title>Phase 2 — Features &amp; Regimes (partial)</title>
<script src='https://cdn.plot.ly/plotly-2.35.2.min.js'></script>
<style>body{font-family:system-ui,sans-serif;margin:16px;color:#202124}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.plot{height:380px}.pending{border:1px dashed #999;padding:24px;color:#666;height:380px;display:flex;
align-items:center;justify-content:center;text-align:center}
select{font-size:14px;margin:4px 8px 8px 0}.note{color:#555;font-size:13px}</style></head><body>
<h1>Phase 2 — Features &amp; Regimes <span style='color:#b06000'>(PARTIAL)</span></h1>
<p class='note'>Positive class: <b>1 = barrier touched / MFE reached within H bars</b> (lbl=1). Entry: close(t) or open(t+1).
ATR scale: ATR(t-1). Descriptive; screen and thresholds pending (WI-11 to WI-14).</p>
<div class='grid'>
 <div><h3>P1 Target C frontier</h3>
  <label>H <select id='h'></select></label><label>entry <select id='e'></select></label>
  <div id='p1' class='plot'></div></div>
 <div><h3>P2 Target A regime slices</h3>
  <label>R <select id='r'></select></label><label>slice <select id='s'><option value='vol'>volatility</option><option value='trd'>trend</option></select></label>
  <div id='p2' class='plot'></div></div>
 <div><h3>P3 Feature inventory</h3><div id='p3' class='plot'></div></div>
 <div><h3>P4 IC survival by fold (WI-12)</h3><div id='p4' class='plot'></div></div>
 <div><h3>P5 Survivors by family (WI-12)</h3><div id='p5' class='plot'></div></div>
 <div><h3>P6 Barrier side by fold (WI-13)</h3><div id='p6' class='plot'></div></div>
 <div><h3>P7 Threshold rules (WI-14)</h3><div id='p7' class='plot'></div></div>
</div>
<h3>Threshold rule detail</h3>
<table id='thr' style='font-size:13px;border-collapse:collapse'></table>
<script>
const D = __DATA__;
const hSel=document.getElementById('h'), eSel=document.getElementById('e'), rSel=document.getElementById('r');
D.H.forEach(h=>hSel.add(new Option(h+' bars', h)));
[['c','close(t) entry'],['o','open(t+1) entry']].forEach(([v,t])=>eSel.add(new Option(t,v)));
D.R.forEach(r=>rSel.add(new Option('R='+r, r)));
function p1(){const H=hSel.value,e=eSel.value,row=D.entry[e][H];const U=Object.keys(row);
 const mk=(k,name)=>({type:'bar',name:name,x:U.map(u=>'U='+u+' ATR'),y:U.map(u=>row[u][k])});
 Plotly.newPlot('p1',[mk('P_mfe','P(MFE>=U) [positive class]'),mk('P_hit','P(upper before floor)'),mk('P_floor_first','P(floor first)')],
  {barmode:'group',yaxis:{tickformat:'.0%',title:'rate'},margin:{t:20}},{responsive:true});}
function p2(){const R=rSel.value,s=document.getElementById('s').value,g=D.regime[R][s];const k=Object.keys(g).sort();
 Plotly.newPlot('p2',[{type:'bar',name:'share up legs',x:k,y:k.map(x=>g[x].share_up)},
  {type:'bar',name:'median signed ATR change',x:k,y:k.map(x=>g[x].median_atr_chg),yaxis:'y2'}],
  {yaxis:{title:'share up',tickformat:'.0%'},yaxis2:{overlaying:'y',side:'right',title:'ATR units'},
   xaxis:{title:s==='vol'?'vol_reg (-1 warm-up, 0 low, 1 mid, 2 high)':'trd_reg (-1 down, 0 flat, 1 up)'},margin:{t:20}},{responsive:true});}
function p3(){const fam=Object.keys(D.inv.families);
 Plotly.newPlot('p3',[{type:'bar',name:'features',x:fam,y:fam.map(f=>D.inv.families[f].count)},
  {type:'bar',name:'median NaN rate',x:fam,y:fam.map(f=>D.inv.families[f].median_nan),yaxis:'y2'}],
  {yaxis:{title:'features'},yaxis2:{overlaying:'y',side:'right',tickformat:'.1%',title:'NaN rate'},
   title:{text:'Feature manifest: '+D.inv.total+' features, '+D.inv.rows.toLocaleString()+' rows',font:{size:13}},margin:{t:40}},{responsive:true});}
hSel.onchange=p1; eSel.onchange=p1; rSel.onchange=p2; document.getElementById('s').onchange=p2;
function pend(id,msg){document.getElementById(id).innerHTML="<div class='pending'>"+msg+"</div>";}
function p4(){ if(!D.gate.screen) return pend('p4','PENDING — WI-12 screen not run');
 const fw=D.gate.screen.fold_wins;
 Plotly.newPlot('p4',[{type:'histogram',x:fw.map(r=>r.folds_survived),name:'features',
   marker:{color:'#1a73e8'}}],
  {xaxis:{title:'folds survived (of '+D.gate.screen.n_folds+')',dtick:1},yaxis:{title:'features'},
   title:{text:'N_f='+D.gate.screen.n_f+', tests/fold='+D.gate.screen.n_tests_per_fold+
     ', gating label='+D.gate.screen.gating_target,font:{size:12}},margin:{t:40}},{responsive:true});}
function p5(){ if(!D.gate.screen) return pend('p5','PENDING — WI-12 screen not run');
 const surv=new Set(D.gate.screen.survivors); const fam=D.inv.families;
 const map={}; for(const f in fam) map[f]={kept:0,total:fam[f].count};
 const man=D.manifestFamilies;
 for(const s of surv){const f=man[s]||'other'; if(!map[f]) map[f]={kept:0,total:0}; map[f].kept++;}
 const k=Object.keys(map);
 Plotly.newPlot('p5',[{type:'bar',name:'survivors >=7/10',x:k,y:k.map(x=>map[x].kept),marker:{color:'#188038'}},
   {type:'bar',name:'candidates (post-prune)',x:k,y:k.map(x=>map[x].total),marker:{color:'#9aa0a6'}}],
  {barmode:'group',yaxis:{title:'features'},title:{text:D.gate.screen.survivors.length+' survivors of '+D.gate.screen.n_f+' post-prune',font:{size:12}},margin:{t:40}},{responsive:true});}
function p6(){ if(!D.gate.side) return pend('p6','PENDING — WI-13 not run');
 const pf=D.gate.side.per_fold;
 Plotly.newPlot('p6',[{type:'bar',name:'upper wins',x:pf.map(r=>r.fold),y:pf.map(r=>r.upper_wins)},
   {type:'bar',name:'floor wins',x:pf.map(r=>r.fold),y:pf.map(r=>r.floor_wins)}],
  {barmode:'stack',xaxis:{title:'fold (test year)'},yaxis:{title:'features'},
   title:{text:'winner: '+D.gate.side.winner+' ('+D.gate.side.upper+' upper / '+D.gate.side.floor+' floor folds)',font:{size:12}},margin:{t:40}},{responsive:true});}
function p7(){ if(!D.gate.thresh) return pend('p7','PENDING — WI-14 not run');
 const R=D.gate.thresh.rules;
 Plotly.newPlot('p7',[{type:'bar',name:'folds survived',x:R.map(r=>r.rule+' @'+r.grid),y:R.map(r=>r.folds_survived)},
   {type:'bar',name:'median net lift',x:R.map(r=>r.rule+' @'+r.grid),y:R.map(r=>r.median_net_lift),yaxis:'y2'}],
  {yaxis:{title:'folds (of 10)'},yaxis2:{overlaying:'y',side:'right',title:'net lift'},
   margin:{t:20,b:160}},{responsive:true});
 const t=document.getElementById('thr');
 t.innerHTML='<tr><th>rule</th><th>grid</th><th>folds tested</th><th>folds survived</th><th>median net lift</th><th>pass</th></tr>'+
  R.map(r=>`<tr><td>${r.rule}</td><td>${r.grid}</td><td>${r.folds_tested}</td><td>${r.folds_survived}</td>`+
    `<td>${Number(r.median_net_lift).toFixed(4)}</td><td>${r.pass_7of10?'<b>PASS</b>':'no'}</td></tr>`).join('')+
  `<tr><td colspan='6'>unavailable inputs: ${(D.gate.thresh.unavailable||[]).join(', ')||'none'}; `+
  `tests run ${D.gate.thresh.n_tests} of ${D.gate.thresh.grid_points} grid points</td></tr>`;
 t.querySelectorAll('td,th').forEach(e=>{e.style.border='1px solid #ddd';e.style.padding='3px 8px';e.style.textAlign='left';});}
p1(); p2(); p3(); p4(); p5(); p6(); p7();
</script></body></html>"""


def main():
    data = {"H": H_OPTS, "R": R_OPTS, "entry": None}
    lab = label_aggregates()
    data["entry"] = lab["entry"]
    data["flag100"] = lab["flag100"]
    data["regime"] = regime_aggregates()
    data["inv"] = feature_inventory()
    data["gate"] = gate_data()
    man = yaml.safe_load(open(f"{PROC}/interim/feature_manifest.yaml"))
    data["manifestFamilies"] = {m["name"]: m["family"] for m in man}
    complete = bool(data["gate"]["screen"] and data["gate"]["side"] and data["gate"]["thresh"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    html = HTML.replace("__DATA__", json.dumps(data))
    if complete:
        html = html.replace(" <span style='color:#b06000'>(PARTIAL)</span>", "")
        html = html.replace("Descriptive; screen and thresholds pending (WI-11 to WI-14).",
                            "Screen (WI-12), barrier side (WI-13) and threshold rules (WI-14) included.")
        html = html.replace("<title>Phase 2 — Features &amp; Regimes (partial)</title>",
                            "<title>Phase 2 — Features &amp; Regimes</title>")
    with open(OUT, "w") as fh:
        fh.write(html)
    print("wrote", OUT, os.path.getsize(OUT), "bytes", "complete" if complete else "PARTIAL")


if __name__ == "__main__":
    main()
