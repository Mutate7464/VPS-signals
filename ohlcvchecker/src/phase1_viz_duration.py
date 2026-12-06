"""Phase-1 leg-duration + horizon-scale page.

Shows leg duration (bars + calendar days) and, across the pivot-R horizon series
(R = horizon_bars), how amplitude / velocity / path_eff / annualised frequency
change, plus per-year event supply (does every year supply the 200-trades/yr budget?).

Inputs: data/processed/swing_legs.parquet
        data/processed/excursions_ext.parquet (dur_peak/dur_bottom only).
Output: reports/viz/phase_1_duration.html
Run: ./.venv/bin/python src/phase1_viz_duration.py
"""
import json, os
import numpy as np, pandas as pd
import pyarrow.compute as pc, pyarrow.dataset as ds

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"; VIZ = f"{ROOT}/reports/viz"
OUTD = f"{PROC}/viz_prep/duration"; PLOTLY = "https://cdn.plot.ly/plotly-2.35.2.min.js"
HZ = [8, 13, 21, 34, 55, 89, 144, 233]
MAXB = 120; MAXD = 120
YEARS = [str(y) for y in range(2006, 2027)]
TRADE_TARGET = 200
os.makedirs(OUTD, exist_ok=True); os.makedirs(VIZ, exist_ok=True)


def prep():
    L = pd.read_parquet(f"{PROC}/swing_legs.parquet",
                        columns=["market", "ticker", "dir", "R", "date_start", "date_end",
                                 "dur_bars", "pct_chg", "atr_chg", "vel_pct", "vel_atr", "path_eff"])
    L["cd"] = (pd.to_datetime(L.date_end) - pd.to_datetime(L.date_start)).dt.days
    L["year"] = pd.to_datetime(L.date_end).dt.year.astype(str)
    L["ap"] = L.pct_chg.abs(); L["aa"] = L.atr_chg.abs()
    L["vp"] = L.vel_pct.abs(); L["va"] = L.vel_atr.abs()
    Rlist = [int(r) for r in sorted(L.R.unique())]
    span_yrs = 20.0
    n_tick = int(L[["market", "ticker"]].drop_duplicates().shape[0])
    pay = {"HZ": HZ, "MAXB": MAXB, "MAXD": MAXD, "Rlist": Rlist, "years": YEARS,
           "tick": n_tick, "span_yrs": span_yrs, "target": TRADE_TARGET,
           "n": int(len(L)), "hist": {}, "ecdf": {}, "buckets": {}, "ext": {},
           "scale": {}, "byyear": {}}
    MKM = {"USD": L.market == "USD", "CAD": L.market == "CAD", "Both": np.ones(len(L), bool)}
    for mk, mkm in MKM.items():
        for d in (1, -1):
            for R in Rlist:
                s = L[mkm & (L.dir == d) & (L.R == R)]
                if len(s) == 0:
                    continue
                db = np.clip(s.dur_bars.to_numpy(int), 1, MAXB)
                cd = np.clip(s.cd.to_numpy(int), 0, MAXD)
                pay["hist"][f"{mk}|{d}|{R}"] = {
                    "n": int(len(s)),
                    "bars": np.bincount(db, minlength=MAXB + 1)[1:].tolist(),
                    "days": np.bincount(cd, minlength=MAXD + 1).tolist(),
                    "bars_p50": float(np.median(s.dur_bars)), "bars_mean": float(s.dur_bars.mean()),
                    "cd_p50": float(np.median(s.cd)), "cd_mean": float(s.cd.mean()),
                    "pct_med": float(s.ap.median()), "atr_med": float(s.aa.median()),
                    "vel_atr_med": float(s.va.median()), "eff_med": float(s.path_eff.median()),
                }
            for R in ["both"] + Rlist:
                sub = L[mkm & (L.dir == d)] if R == "both" else L[mkm & (L.dir == d) & (L.R == R)]
                if len(sub) == 0:
                    continue
                db = np.clip(sub.dur_bars.to_numpy(int), 1, MAXB)
                ec = np.cumsum(np.bincount(db, minlength=MAXB + 1)[1:]) / len(sub)
                pay["ecdf"][f"{mk}|{d}|{R}"] = [round(float(x), 4) for x in ec]
    # velocity decay with duration (pooled across R)
    edges = [(1, 3), (4, 7), (8, 13), (14, 21), (22, 55), (56, MAXB)]
    pay["buckets"]["labels"] = [f"{a}-{b}" for a, b in edges]
    for k in ["va", "vp", "aa", "ap"]:
        pay["buckets"][k] = [float(np.median(L[(L.dur_bars >= a) & (L.dur_bars <= b)][k])) for a, b in edges]
    pay["buckets"]["n"] = [int(((L.dur_bars >= a) & (L.dur_bars <= b)).sum()) for a, b in edges]
    # per-scale summary + annualised frequency + per-year supply
    for R in Rlist:
        s = L[L.R == R]
        per_yr = len(s) / span_yrs
        pay["scale"][str(R)] = {
            "n": int(len(s)), "legs_per_yr": float(per_yr),
            "per_ticker_yr": float(per_yr / n_tick),
            "dur_med": float(s.dur_bars.median()), "dur_mean": float(s.dur_bars.mean()),
            "cd_med": float(s.cd.median()),
            "pct_med": float(s.ap.median()), "atr_med": float(s.aa.median()),
            "vel_atr_med": float(s.va.median()), "eff_med": float(s.path_eff.median()),
        }
        g = s.groupby("year").size()
        pay["byyear"][str(R)] = {y: int(g.get(y, 0)) for y in YEARS}
    # bars-to-extreme by horizon
    D = ds.dataset(f"{PROC}/excursions_ext.parquet")
    for H in HZ:
        t = D.to_table(columns=["dur_peak", "dur_bottom"], filter=pc.field("H") == H).to_pandas()
        dp = t.dur_peak.to_numpy(); db = t.dur_bottom.to_numpy()
        pay["ext"][str(H)] = {f"peak_p{int(p*100)}": float(np.quantile(dp, p)) for p in (0.5, 0.75, 0.9)} | \
                             {f"bot_p{int(p*100)}": float(np.quantile(db, p)) for p in (0.5, 0.75, 0.9)}
    json.dump(pay, open(f"{OUTD}/duration_payload.json", "w"), separators=(",", ":"))
    print("duration payload", os.path.getsize(f"{OUTD}/duration_payload.json"), "legs", len(L), "R", Rlist)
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
table.t{{border-collapse:collapse;font-size:12px;margin:4px 0}}table.t td,table.t th{{border:1px solid #ddd;padding:2px 6px;text-align:right}}
table.t th{{background:#f3f3f3}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}.wide{{grid-column:auto}}}}
</style></head><body>{body}<script>{js}</script></body></html>"""

JS = r"""
const D=__DATA__; const $=id=>document.getElementById(id);
const fill=(sel,items)=>{sel.innerHTML='';items.forEach(([v,l])=>{const o=document.createElement('option');o.value=v;o.text=l;sel.appendChild(o);});};
const MK=$('selMk'),DIR=$('selDir'),RR=$('selR');
fill(MK,[['Both','Both'],['USD','USD'],['CAD','CAD']]);fill(DIR,[['both','Up + down'],['up','Up only'],['down','Down only']]);
fill(RR,[['both','All R (pooled)']].concat(D.Rlist.map(r=>[String(r),`R=${r} (${2*r+1}-bar window)`])));
MK.value='Both';DIR.value='both';RR.value='both';
const LAY={margin:{t:44,r:16,b:46,l:58},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',
 font:{color:'#333',size:11},legend:{orientation:'h',y:-0.24,font:{size:9}}};const CFG={responsive:true,displaylogo:false};
const dirs=()=>DIR.value==='both'?[1,-1]:[DIR.value==='up'?1:-1];
const dk=d=>d===1?'up':'down';
const rlist=()=>RR.value==='both'?D.Rlist:[Number(RR.value)];
const DASH=R=>R===3?'solid':(R===5?'dot':(R===8?'dashdot':'dash'));
function p1(){const k=[...Array(D.MAXB)].map((_,i)=>i+1);const tr=[];
 const shp=[];[8,13,21,34,55,89,144].forEach(f=>shp.push({type:'line',xref:'x',yref:'paper',x0:f,x1:f,y0:0,y1:1,line:{color:'rgba(46,158,91,.28)',width:1,dash:'dot'},layer:'below'}));
 const rl=rlist();dirs().forEach(d=>{rl.forEach(R=>{const h=D.hist[`${MK.value}|${d}|${R}`];if(!h)return;
   tr.push({x:k,y:h.bars,type:'bar',name:`${dk(d)} R${R}`,marker:{color:d===1?'#2e9e5b':'#c0392b'},opacity:R===Math.min(...rl)?.5:.95});});});
 const ann=[8,13,21,34,55,89,144].map(f=>({x:f,y:1,yref:'paper',text:''+f,showarrow:false,yanchor:'bottom',font:{size:9,color:'#2e9e5b'}}));
 Plotly.react('p1',tr,Object.assign({},LAY,{barmode:'overlay',shapes:shp,annotations:ann,
   title:`Leg duration in BARS - ${MK.value} - ${DIR.value} - ${RR.value==='both'?'all R':('R='+RR.value)}`,
   xaxis:{title:'dur_bars (1..120), fib marks 8/13/21..'},yaxis:{title:'legs'}}),CFG);}
function p2(){const k=[...Array(D.MAXD+1)].map((_,i)=>i);const tr=[];
 const rl=rlist();dirs().forEach(d=>{rl.forEach(R=>{const h=D.hist[`${MK.value}|${d}|${R}`];if(!h)return;
   tr.push({x:k,y:h.days,type:'bar',name:`${dk(d)} R${R}`,marker:{color:d===1?'#2e9e5b':'#c0392b'},opacity:R===Math.min(...rl)?.5:.95});});});
 const shp=[];[10,20,30,60].forEach(f=>shp.push({type:'line',xref:'x',yref:'paper',x0:f,x1:f,y0:0,y1:1,line:{color:'rgba(45,108,223,.35)',width:1,dash:'dot'},layer:'below'}));
 Plotly.react('p2',tr,Object.assign({},LAY,{barmode:'overlay',shapes:shp,
   title:`Leg duration in CALENDAR DAYS (date_start -> date_end)`,
   xaxis:{title:'calendar days (0..120), marks 10/20/30/60'},yaxis:{title:'legs'}}),CFG);}
function p3(){const k=[...Array(D.MAXB)].map((_,i)=>i+1);const tr=[];
 const rl=rlist();dirs().forEach(d=>{rl.forEach(R=>{const e=D.ecdf[`${MK.value}|${d}|${R}`];if(!e)return;
   tr.push({x:k,y:e,type:'scatter',mode:'lines',name:`${dk(d)} R${R}`,line:{color:d===1?'#2e9e5b':'#c0392b',width:2,dash:DASH(R)}});});});
 const shp=[];[13,21,34].forEach(f=>shp.push({type:'line',xref:'x',yref:'paper',x0:f,x1:f,y0:0,y1:1,line:{color:'rgba(120,120,120,.5)',width:1,dash:'dot'},layer:'below'}));
 Plotly.react('p3',tr,Object.assign({},LAY,{shapes:shp,title:'Cumulative share of legs completed within N bars',
   xaxis:{title:'bars from leg start'},yaxis:{title:'cumulative share',tickformat:'.0%',range:[0,1]}}),CFG);}
function p4(){const H=D.HZ;const tr=[];const ser=m=>({x:H,y:H.map(h=>D.ext[String(h)][m]),type:'scatter',mode:'lines+markers',name:m});
 tr.push(ser('peak_p50'),ser('peak_p90'),ser('bot_p50'),ser('bot_p90'));
 tr[0].line={color:'#2e9e5b'};tr[1].line={color:'#2e9e5b',dash:'dot'};tr[2].line={color:'#c0392b'};tr[3].line={color:'#c0392b',dash:'dot'};
 Plotly.react('p4',tr,Object.assign({},LAY,{title:'Bars to extreme within horizon H (P50 & P90)',
   xaxis:{title:'H (bars)',type:'log',tickvals:H,ticktext:H.map(String)},yaxis:{title:'bars to peak / bottom'}}),CFG);}
function p5(){const b=D.buckets;const x=b.labels;const tr=[
  {x:x,y:b.va,type:'scatter',mode:'lines+markers',name:'|vel_ATR| per bar',line:{color:'#2d6cdf',width:2}},
  {x:x,y:b.vp,type:'scatter',mode:'lines+markers',name:'|vel_%| per bar',line:{color:'#7d3c98',width:2,dash:'dot'},yaxis:'y2'},
  {x:x,y:b.aa,type:'bar',name:'|ATR chg| amplitude',marker:{color:'rgba(46,158,91,.35)'},yaxis:'y3'},
  {x:x,y:b.n,type:'scatter',mode:'text',name:'n',text:b.n.map(v=>v.toLocaleString()),textposition:'top center',yaxis:'y3',showlegend:false}];
 Plotly.react('p5',tr,Object.assign({},LAY,{title:'Velocity decay: amplitude grows sub-linearly with duration (pooled across R)',
   xaxis:{title:'leg duration bucket (bars)'},yaxis:{title:'ATR/bar, %/bar',domain:[0,.92]},
   yaxis2:{title:'%/bar',overlaying:'y',side:'right',showgrid:false},yaxis3:{title:'|ATR chg|',overlaying:'y',side:'left',position:0,showgrid:false,showticklabels:false}}),CFG);}
function p6(){const R=D.Rlist;const lbl=R.map(r=>'R='+r);
 const tr=[{x:lbl,y:R.map(r=>D.scale[String(r)].legs_per_yr),type:'bar',name:'legs / year (universe-wide)',marker:{color:'#2d6cdf'}},
   {x:lbl,y:R.map(r=>D.scale[String(r)].per_ticker_yr),type:'scatter',mode:'lines+markers',name:'legs / ticker / year',marker:{color:'#c0392b',size:7},line:{color:'#c0392b'},yaxis:'y2'},
   {x:lbl,y:R.map(()=>D.target),type:'scatter',mode:'lines',name:`${D.target}-trade/yr budget`,line:{color:'#e67e22',dash:'dash',width:2},yaxis:'y2'}];
 Plotly.react('p6',tr,Object.assign({},LAY,{title:'Event supply vs the 200-trades/yr budget (per scale)',
   xaxis:{title:'pivot scale R ( = horizon scale )'},yaxis:{title:'legs / year, universe (log)',type:'log'},
   yaxis2:{title:'legs / ticker / year',overlaying:'y',side:'right',showgrid:false,type:'log'}}),CFG);}
function p7(){const tr=D.Rlist.map(r=>({x:D.years,y:D.years.map(y=>D.byyear[String(r)][y]),type:'scatter',mode:'lines+markers',name:'R='+r}));
 Plotly.react('p7',tr,Object.assign({},LAY,{title:'Legs per YEAR by scale (spot thin/uncovered years)',
   xaxis:{title:'year (by date_end)'},yaxis:{title:'legs (universe)'}}),CFG);}
function notes(){const R=D.Rlist;
 let t='<table class="t"><tr><th>R</th><th>window</th><th>legs</th><th>legs/yr</th><th>/ticker/yr</th><th>dur med bars</th><th>dur med days</th><th>|%| med</th><th>|ATR| med</th><th>|vel_ATR| med</th><th>path_eff med</th></tr>';
 R.forEach(r=>{const s=D.scale[String(r)];t+=`<tr><td>${r}</td><td>${2*r+1}</td><td>${s.n.toLocaleString()}</td><td>${s.legs_per_yr.toFixed(0)}</td><td>${s.per_ticker_yr.toFixed(2)}</td><td>${s.dur_med}</td><td>${s.cd_med}</td><td>${s.pct_med.toFixed(2)}</td><td>${s.atr_med.toFixed(2)}</td><td>${s.vel_atr_med.toFixed(2)}</td><td>${s.eff_med.toFixed(2)}</td></tr>`;});
 t+='</table>';
 const FY=D.years.filter(y=>y!=='2006'&&y!=='2026');
 const thin=R.map(r=>{const by=D.byyear[String(r)];const arg=FY.reduce((a,y)=>by[y]<by[a]?y:a,FY[0]);const m=by[arg];const bad=FY.filter(y=>by[y]<D.target).length;return `R=${r}: min ${m.toLocaleString()} in ${arg}, ${bad} yr(s) <${D.target}`;});
 const nz=Rlist=>Rlist;
 $('note').innerHTML=`<span class="row"><span class="k">Scale series</span> R = horizon scale; window = 2R+1 bars. R=3 -> 7 bars, R=7 -> 15, R=21 -> 43 (+/- 1 month), R=55 -> 111, R=144 -> 289, R=233 -> 467 bars (multi-year swings). R also = the pivot confirmation lag (i+R).</span>`+t+
  `<span class="row"><span class="k">200-trade/yr budget</span> legs/yr is the RAW universe supply (all legs, both directions). The 200/yr budget is the FINAL selected portfolio after the model, so raw supply must exceed it with margin. Per-ticker/yr shows how many a single name offers - that is the real selectivity constraint.</span>`+
  `<span class="row"><span class="k">Thinnest year per scale</span> `+thin.join(' . ')+`</span>`+
  `<span class="row">Calendar days use actual date_start -> date_end (market bars ~1.33 cal-days/bar). Pooled "All R" mixes scales.</span>`;}
function render(){p1();p2();p3();p4();p5();p6();p7();notes();}
[MK,DIR,RR].forEach(el=>el.addEventListener('change',render));render();
"""


def build(pay):
    body = """<div class="topbar"><h3 style="margin:0 0 6px">Phase 1 - leg duration by horizon scale (bars + calendar days + frequency)</h3>
<div class="ctl"><label>Market <select id="selMk"></select></label><label>Direction <select id="selDir"></select></label>
<label>Pivot R (horizon scale) <select id="selR"></select></label></div></div>
<div class="wrap"><div class="grid">
<div class="card"><div id="p1" style="height:400px"></div></div>
<div class="card"><div id="p2" style="height:400px"></div></div>
<div class="card"><div id="p3" style="height:400px"></div></div>
<div class="card"><div id="p4" style="height:400px"></div></div>
<div class="card wide"><div id="p5" style="height:380px"></div></div>
<div class="card"><div id="p6" style="height:400px"></div></div>
<div class="card"><div id="p7" style="height:400px"></div></div></div>
<div class="note" id="note"></div>
<div class="note"><span class="row"><b>Source</b> swing_legs.parquet (__NLEGS__ legs, R = horizon_bars series) + excursions_ext dur_peak/dur_bottom. Runner src/phase1_viz_duration.py.</span></div></div>"""
    body = body.replace("__NLEGS__", f"{pay['n']:,}")
    html = PAGE.format(title="Phase 1 leg duration by horizon scale", cdn=PLOTLY, body=body,
                       js=JS.replace("__DATA__", json.dumps(pay, separators=(",", ":"))))
    open(f"{VIZ}/phase_1_duration.html", "w").write(html)
    print("phase_1_duration.html", os.path.getsize(f"{VIZ}/phase_1_duration.html"))


if __name__ == "__main__":
    build(prep())
