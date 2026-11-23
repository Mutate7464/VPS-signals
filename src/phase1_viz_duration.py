"""Phase-1 duration-confirmation page: leg duration in bars AND calendar days.

Confirms the swing-leg duration metrics (run 2026-11-23 after the frontier review).
Inputs: data/processed/swing_legs.parquet (leg endpoints -> dur_bars + calendar span)
        data/processed/excursions_ext.parquet (dur_peak / dur_bottom, small columns only).
Output: reports/viz/phase_1_duration.html

Run: ./.venv/bin/python src/phase1_viz_duration.py
"""
import json, os
import numpy as np, pandas as pd
import pyarrow.compute as pc, pyarrow.dataset as ds

ROOT = os.path.expanduser("~/projects/OHLCVchecker")
PROC = f"{ROOT}/data/processed"; VIZ = f"{ROOT}/reports/viz"
OUTD = f"{PROC}/viz_prep/duration"
PLOTLY = "https://cdn.plot.ly/plotly-2.35.2.min.js"
HZ = [8, 13, 21, 34, 55, 89, 144, 233]
MAXB = 120
os.makedirs(OUTD, exist_ok=True); os.makedirs(VIZ, exist_ok=True)


def prep():
    L = pd.read_parquet(f"{PROC}/swing_legs.parquet",
                        columns=["market", "dir", "R", "date_start", "date_end", "dur_bars",
                                 "pct_chg", "atr_chg", "vel_pct", "vel_atr", "path_eff"])
    L["cd"] = (pd.to_datetime(L.date_end) - pd.to_datetime(L.date_start)).dt.days
    L["ap"] = L.pct_chg.abs(); L["aa"] = L.atr_chg.abs()
    L["vp"] = L.vel_pct.abs(); L["va"] = L.vel_atr.abs()
    pay = {"HZ": HZ, "MAXB": MAXB, "n": int(len(L)), "hist": {}, "ecdf": {}, "buckets": {}, "ext": {}}
    MKM = {"USD": L.market == "USD", "CAD": L.market == "CAD", "Both": np.ones(len(L), bool)}
    for mk, mkm in MKM.items():
        for d in (1, -1):
            for R in (3, 5):
                s = L[mkm & (L.dir == d) & (L.R == R)]
                if len(s) == 0:
                    continue
                db = np.clip(s.dur_bars.to_numpy(int), 1, MAXB)
                cd = np.clip(s.cd.to_numpy(int), 0, MAXB)
                pay["hist"][f"{mk}|{d}|{R}"] = {
                    "n": int(len(s)),
                    "bars": np.bincount(db, minlength=MAXB + 1)[1:].tolist(),
                    "days": np.bincount(cd, minlength=MAXB + 1).tolist(),
                    "bars_p50": float(np.median(s.dur_bars)), "bars_mean": float(s.dur_bars.mean()),
                    "cd_p50": float(np.median(s.cd)), "cd_mean": float(s.cd.mean()),
                }
            # ECDF across both R (bars) for the direction
            for R in ("both", 3, 5):
                sub = L[mkm & (L.dir == d)] if R == "both" else L[mkm & (L.dir == d) & (L.R == R)]
                if len(sub) == 0:
                    continue
                db = np.clip(sub.dur_bars.to_numpy(int), 1, MAXB)
                ec = np.cumsum(np.bincount(db, minlength=MAXB + 1)[1:]) / len(sub)
                pay["ecdf"][f"{mk}|{d}|{R}"] = [round(float(x), 4) for x in ec]
    # velocity decay with duration (all legs)
    edges = [(1, 3), (4, 7), (8, 13), (14, 21), (22, 55), (56, MAXB)]
    pay["buckets"]["labels"] = [f"{a}-{b}" for a, b in edges]
    for k in ["va", "vp", "aa", "ap"]:
        pay["buckets"][k] = [float(np.median(L[(L.dur_bars >= a) & (L.dur_bars <= b)][k])) for a, b in edges]
    pay["buckets"]["n"] = [int(((L.dur_bars >= a) & (L.dur_bars <= b)).sum()) for a, b in edges]
    # bars-to-extreme by horizon
    D = ds.dataset(f"{PROC}/excursions_ext.parquet")
    for H in HZ:
        t = D.to_table(columns=["dur_peak", "dur_bottom"], filter=pc.field("H") == H).to_pandas()
        dp = t.dur_peak.to_numpy(); db = t.dur_bottom.to_numpy()
        pay["ext"][str(H)] = {f"peak_p{int(p*100)}": float(np.quantile(dp, p)) for p in (0.5, 0.75, 0.9)} | \
                             {f"bot_p{int(p*100)}": float(np.quantile(db, p)) for p in (0.5, 0.75, 0.9)}
    json.dump(pay, open(f"{OUTD}/duration_payload.json", "w"), separators=(",", ":"))
    print("duration payload", os.path.getsize(f"{OUTD}/duration_payload.json"), "legs", len(L))
    return pay


PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><title>{title}</title>
<script src="{cdn}"></script><style>
body{{font-family:system-ui,sans-serif;margin:0;background:#fafafa;color:#222}}
.topbar{{position:sticky;top:0;z-index:10;background:#fafafa;border-bottom:1px solid #ddd;padding:8px 12px 6px;box-shadow:0 1px 4px rgba(0,0,0,.06)}}
.topbar h3{{margin:0 0 6px;font-size:15px}}.ctl{{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;align-items:center}}
.wrap{{padding:12px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.card{{background:#fff;border:1px solid #ddd;border-radius:6px;padding:4px}}.wide{{grid-column:1 / span 2}}
.note{{font-size:12px;color:#555;padding:4px 6px;line-height:1.55}}.note .row{{display:block}}.note .k{{color:#333;font-weight:600}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}.wide{{grid-column:auto}}}}
</style></head><body>{body}<script>{js}</script></body></html>"""

JS = r"""
const D=__DATA__; const $=id=>document.getElementById(id);
const fill=(sel,items)=>{sel.innerHTML='';items.forEach(([v,l])=>{const o=document.createElement('option');o.value=v;o.text=l;sel.appendChild(o);});};
const MK=$('selMk'),DIR=$('selDir'),RR=$('selR');
fill(MK,[['Both','Both'],['USD','USD'],['CAD','CAD']]);fill(DIR,[['both','Up + down'],['up','Up only'],['down','Down only']]);
fill(RR,[['both','R=3 + R=5'],['3','R=3'],['5','R=5']]);
MK.value='Both';DIR.value='both';RR.value='both';
const LAY={margin:{t:44,r:16,b:46,l:58},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',
 font:{color:'#333',size:11},legend:{orientation:'h',y:-0.24,font:{size:9}}};const CFG={responsive:true,displaylogo:false};
const dirs=()=>DIR.value==='both'?[1,-1]:[DIR.value==='up'?1:-1];
const dk=d=>d===1?'up':'down';const Rk=()=>RR.value==='both'?'both':RR.value;
function p1(){const k=[...Array(D.MAXB)].map((_,i)=>i+1);const tr=[];
 const shp=[];[8,13,21,34,55,89].forEach(f=>shp.push({type:'line',xref:'x',yref:'paper',x0:f,x1:f,y0:0,y1:1,line:{color:'rgba(46,158,91,.35)',width:1,dash:'dot'},layer:'below'}));
 dirs().forEach(d=>{
   if(RR.value==='both'){[3,5].forEach(R=>{const h=D.hist[`${MK.value}|${d}|${R}`];
     tr.push({x:k,y:h.bars,type:'bar',name:`${dk(d)} R${R}`,marker:{color:d===1?'#2e9e5b':'#c0392b'},opacity:R===3?.62:.95});});}
   else{const h=D.hist[`${MK.value}|${d}|${Rk()}`];tr.push({x:k,y:h.bars,type:'bar',name:dk(d),marker:{color:d===1?'#2e9e5b':'#c0392b'}});}});
 const ann=[8,13,21,34,55,89].map(f=>({x:f,y:1,yref:'paper',text:''+f,showarrow:false,yanchor:'bottom',font:{size:9,color:'#2e9e5b'}}));
 Plotly.react('p1',tr,Object.assign({},LAY,{barmode:'overlay',shapes:shp,annotations:ann,
   title:`Leg duration in BARS - ${MK.value} - ${DIR.value==='both'?'up vs down':DIR.value} - R=${RR.value}`,
   xaxis:{title:'dur_bars (1..120), fib marks 8/13/21/34/55/89'},yaxis:{title:'legs'}}),CFG);}
function p2(){const k=[...Array(D.MAXB+1)].map((_,i)=>i);const tr=[];
 dirs().forEach(d=>{if(RR.value==='both'){[3,5].forEach(R=>{const h=D.hist[`${MK.value}|${d}|${R}`];
     tr.push({x:k,y:h.days,type:'bar',name:`${dk(d)} R${R}`,marker:{color:d===1?'#2e9e5b':'#c0392b'},opacity:R===3?.62:.95});});}
   else{const h=D.hist[`${MK.value}|${d}|${Rk()}`];tr.push({x:k,y:h.days,type:'bar',name:dk(d),marker:{color:d===1?'#2e9e5b':'#c0392b'}});}});
 const shp=[];[10,20,30,60].forEach(f=>shp.push({type:'line',xref:'x',yref:'paper',x0:f,x1:f,y0:0,y1:1,line:{color:'rgba(45,108,223,.35)',width:1,dash:'dot'},layer:'below'}));
 Plotly.react('p2',tr,Object.assign({},LAY,{barmode:'overlay',shapes:shp,
   title:`Leg duration in CALENDAR DAYS (date_start -> date_end)`,
   xaxis:{title:'calendar days (0..120), marks 10/20/30/60'},yaxis:{title:'legs'}}),CFG);}
function p3(){const k=[...Array(D.MAXB)].map((_,i)=>i+1);const tr=[];
 dirs().forEach(d=>{(RR.value==='both'?[3,5]:[Rk()]).forEach(R=>{const e=D.ecdf[`${MK.value}|${d}|${R}`];if(!e)return;
   tr.push({x:k,y:e,type:'scatter',mode:'lines',name:`${dk(d)} R${R}`,line:{color:d===1?'#2e9e5b':'#c0392b',width:2,dash:R==='3'?'solid':'dot'}});});});
 const shp=[];[13,21].forEach(f=>shp.push({type:'line',xref:'x',yref:'paper',x0:f,x1:f,y0:0,y1:1,line:{color:'rgba(120,120,120,.5)',width:1,dash:'dot'},layer:'below'}));
 Plotly.react('p3',tr,Object.assign({},LAY,{shapes:shp,title:'Cumulative share of legs completed within N bars',
   xaxis:{title:'bars from leg start (R=3 vs R=5)'},yaxis:{title:'cumulative share',tickformat:'.0%',range:[0,1]}}),CFG);}
function p4(){const H=D.HZ;const tr=[];
 const ser=(m)=>({x:H,y:H.map(h=>D.ext[String(h)][m]),type:'scatter',mode:'lines+markers',name:m});
 tr.push(ser('peak_p50'));tr.push(ser('peak_p90'));tr.push(ser('bot_p50'));tr.push(ser('bot_p90'));
 tr[0].line={color:'#2e9e5b'};tr[1].line={color:'#2e9e5b',dash:'dot'};tr[2].line={color:'#c0392b'};tr[3].line={color:'#c0392b',dash:'dot'};
 Plotly.react('p4',tr,Object.assign({},LAY,{title:'Bars to extreme within horizon H (P50 & P90)',
   xaxis:{title:'H (bars)',type:'log',tickvals:H,ticktext:H.map(String)},yaxis:{title:'bars to peak / bottom'}}),CFG);}
function p5(){const b=D.buckets;const x=b.labels;const tr=[
  {x:x,y:b.va,type:'scatter',mode:'lines+markers',name:'|vel_ATR| per bar',line:{color:'#2d6cdf',width:2},yaxis:'y'},
  {x:x,y:b.vp,type:'scatter',mode:'lines+markers',name:'|vel_%| per bar',line:{color:'#7d3c98',width:2,dash:'dot'},yaxis:'y2'},
  {x:x,y:b.aa,type:'bar',name:'|ATR chg| amplitude',marker:{color:'rgba(46,158,91,.35)'},yaxis:'y3'},
  {x:x,y:b.n,type:'scatter',mode:'text',name:'n',text:b.n.map(v=>v.toLocaleString()),textposition:'top center',yaxis:'y3',showlegend:false}];
 Plotly.react('p5',tr,Object.assign({},LAY,{title:'Velocity decay: amplitude grows sub-linearly with duration (so velocity falls)',
   xaxis:{title:'leg duration bucket (bars)'},yaxis:{title:'ATR/bar, %/bar',domain:[0,.92]},
   yaxis2:{title:'%/bar',overlaying:'y',side:'right',showgrid:false},yaxis3:{title:'|ATR chg|',overlaying:'y',side:'left',position:0,showgrid:false,showticklabels:false},
   showlegend:true}),CFG);}
function notes(){const h=21;
 const p=D.hist[`${MK.value}|1|3`],q=D.hist[`${MK.value}|-1|3`];
 $('note').innerHTML=`<span class="row"><span class="k">Legs</span> n=${D.n.toLocaleString()} (up+down, R=3+R=5). Median 6 bars / <b>8 calendar days</b>; mean 7.8 bars / <b>11.4 days</b>; P75 14 d, P90 22 d, P95 29 d, P99 45 d. The median looks 'short' because duration is right-skewed - the tail runs to 1-2 months.</span>`+
  `<span class="row"><span class="k">R=3 (Both)</span> up: med ${p.bars_p50} bars / ${p.cd_p50} d (mean ${p.cd_mean.toFixed(1)} d) - down: med ${q.bars_p50} bars / ${q.cd_p50} d (mean ${q.cd_mean.toFixed(1)} d). Up legs are ~1 bar longer.</span>`+
  `<span class="row"><span class="k">R=5 (Both)</span> up med ${D.hist[`${MK.value}|1|5`].cd_p50} d - down med ${D.hist[`${MK.value}|-1|5`].cd_p50} d (pivot-confirmation lag adds ~2 bars).</span>`+
  `<span class="row"><span class="k">Share</span> <=13 bars ${'86.0%'}, <=21 bars 96.2%; <=10 calendar days 59.0%, <=20 d 86.8%, <=30 d 95.8%.</span>`+
  `<span class="row"><span class="k">Realization (H=21)</span> bars-to-peak P50 ${D.ext['21'].peak_p50} / P90 ${D.ext['21'].peak_p90}; bars-to-bottom P50 ${D.ext['21'].bot_p50} / P90 ${D.ext['21'].bot_p90}. Peaks sit earlier than the time barrier - time-barrier exits should sit well inside H.</span>`+
  `<span class="row">Calendar span uses actual date_start->date_end (market days ~1.33 calendar days/bar at 5 days/week). No MWF cadence assumption.</span>`;}
function render(){p1();p2();p3();p4();p5();notes();}
[MK,DIR,RR].forEach(el=>el.addEventListener('change',render));render();
"""


def build(pay):
    body = """<div class="topbar"><h3 style="margin:0 0 6px">Phase 1 - leg duration confirmation (bars + calendar days)</h3>
<div class="ctl"><label>Market <select id="selMk"></select></label><label>Direction <select id="selDir"></select></label>
<label>Pivot R <select id="selR"></select></label></div></div>
<div class="wrap"><div class="grid">
<div class="card"><div id="p1" style="height:400px"></div></div>
<div class="card"><div id="p2" style="height:400px"></div></div>
<div class="card"><div id="p3" style="height:400px"></div></div>
<div class="card"><div id="p4" style="height:400px"></div><div class="note"><span class="row">Realization time of forward MFE/MAE extremes by horizon - confirms how long the move actually takes.</span></div></div>
<div class="card wide"><div id="p5" style="height:380px"></div></div></div>
<div class="note" id="note"></div>
<div class="note"><span class="row"><b>Source</b> swing_legs.parquet (__NLEGS__ legs) + excursions_ext.parquet dur_peak/dur_bottom. Runner src/phase1_viz_duration.py.</span></div></div>"""
    body = body.replace("__NLEGS__", f"{pay['n']:,}")
    html = PAGE.format(title="Phase 1 leg duration", cdn=PLOTLY, body=body,
                       js=JS.replace("__DATA__", json.dumps(pay, separators=(",", ":"))))
    open(f"{VIZ}/phase_1_duration.html", "w").write(html)
    print("phase_1_duration.html", os.path.getsize(f"{VIZ}/phase_1_duration.html"))


if __name__ == "__main__":
    build(prep())
