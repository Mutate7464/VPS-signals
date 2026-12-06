"""HTML builders for Phase-1 rev-C dashboards (imported by phase1_viz_revC.py).

build_htmls(pay, eps, PAGE_PLOTLY=..., VIZ=...)
"""
import json, os

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0">
<title>{title}</title><script src="{cdn}"></script>
<style>
body{{font-family:system-ui,sans-serif;margin:0;background:#fafafa;color:#222}}
.topbar{{position:sticky;top:0;z-index:10;background:#fafafa;border-bottom:1px solid #ddd;
  padding:8px 12px 6px;box-shadow:0 1px 4px rgba(0,0,0,.06)}}
.topbar h3{{margin:0 0 6px;font-size:15px}}
.ctl{{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;align-items:center}}
.ctl select{{font-size:13px;padding:2px 4px}}
.ctl input{{width:66px;font-size:12px;padding:2px 4px}}
.wrap{{padding:12px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.card{{background:#fff;border:1px solid #ddd;border-radius:6px;padding:4px}}
.note{{font-size:12px;color:#555;padding:4px 6px;line-height:1.55}}
.note .row{{display:block}}.note .k{{color:#333;font-weight:600}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body>{body}<script>{js}</script></body></html>"""

TARGET_JS = r"""
const D=__DATA__; const $=id=>document.getElementById(id);
const QLEV=[0.10,0.25,0.50,0.75,0.90];
const fill=(sel,items)=>{sel.innerHTML='';items.forEach(([v,l])=>{const o=document.createElement('option');
  o.value=v;o.text=l;sel.appendChild(o);});};
const H=$('selH'),SC=$('selSc'),RG=$('selRg'),HT=$('selHt'),MK=$('selMk');
fill(H,D.HZ.map(h=>[h,h+' bars']));
fill(SC,[['pct','% change'],['atr','ATR / vol multiple']]);
fill(RG,D.reg.map(r=>[r,D.reg_label[r]]));
fill(HT,D.heat.map(h=>[h,D.heat_label[h]]));
fill(MK,[['Both','Both'],['USD','USD'],['CAD','CAD']]);
H.value=21;SC.value='atr';RG.value='all';HT.value='all';MK.value='Both';
const LAY={margin:{t:44,r:16,b:48,l:58},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',
  font:{color:'#333',size:11},legend:{orientation:'h',y:-0.22,font:{size:9}}};
const CFG={responsive:true,displaylogo:false};
const fmt=v=>(v===null||v===undefined||!isFinite(v))?'n/a':(Math.abs(v)>=100?v.toFixed(0):v.toFixed(2));
const pct=v=>(100*v).toFixed(2)+'%';
const sel=()=>({h:+H.value,sc:SC.value,rg:RG.value,ht:HT.value,mk:MK.value});
// legs only carry vol/trend regime labels -> other regimes fall back to 'all'
const LG=r=>['vol0','vol1','vol2','trd-1','trd0','trd1'].includes(r)?r:'all';
const lc=(mk,rg,d,R)=>D.legs[`${mk}|${LG(rg)}|${d}|${R}`]||D.legs[`Both|${LG(rg)}|${d}|${R}`]||D.legs[`Both|all|${d}|${R}`];
const sum2=(a,b)=>a.map((v,i)=>v+(b?b[i]:0));
const CAP=s=>`${s.mk} . ${D.reg_label[s.rg]}`;

/* ---- Panel A: leg duration & velocity ---------------------------------- */
function pA(){const s=sel();const k=[...Array(120)].map((_,i)=>i+1);
 const RL=D.legsR||[3,5];
 const up=lc(s.mk,s.rg,1,RL[0]),dn=lc(s.mk,s.rg,-1,RL[0]);
 const sumR=d=>RL.map(R=>lc(s.mk,s.rg,d,R).dur_hist).reduce((a,b)=>a.map((v,i)=>v+b[i]));
 const uh=sumR(1), dh=sumR(-1);
 const shapes=[],vshapes=[];
 [8,13,21,34,55,89,144].forEach(f=>{const c=f<=s.h?'rgba(46,158,91,.35)':'rgba(150,150,150,.25)';
   shapes.push({type:'line',xref:'x',yref:'paper',x0:f,x1:f,y0:0,y1:1,line:{color:c,width:1,dash:'dot'},layer:'below'});});
 shapes.push({type:'rect',xref:'x',yref:'paper',x0:s.h+0.5,x1:120.5,y0:0,y1:1,
   fillcolor:'rgba(120,120,120,.13)',line:{width:0},layer:'below'});
 const ann=[{x:8,y:1,yref:'paper',text:'8',showarrow:false,yanchor:'bottom',font:{size:9,color:'#2e9e5b'}},
   {x:13,y:1,yref:'paper',text:'13',showarrow:false,yanchor:'bottom',font:{size:9,color:'#2e9e5b'}},
   {x:21,y:1,yref:'paper',text:'21',showarrow:false,yanchor:'bottom',font:{size:9,color:'#2e9e5b'}},
   {x:Math.min((s.h+121)/2,116),y:1,yref:'paper',text:`beyond H=${s.h}`,showarrow:false,yanchor:'bottom',font:{size:9,color:'#777'}}];
 const cxh=a=>a.edges.slice(0,-1).map((v,i)=>(v+a.edges[i+1])/2);
 const uv=up.vel_hist,dv=dn.vel_hist;
 const tr=[{x:k,y:uh,type:'bar',name:'up bottom->top (all R)',marker:{color:'#2e9e5b'}},
   {x:k,y:dh,type:'bar',name:'down top->bottom (all R)',marker:{color:'#c0392b'},opacity:.6},
   {x:cxh(uv),y:uv.counts,type:'scatter',mode:'lines',name:'up |vel_ATR| density',yaxis:'y2',line:{color:'#1b5e20',width:1.6}},
   {x:cxh(dv),y:dv.counts,type:'scatter',mode:'lines',name:'down |vel_ATR| density',yaxis:'y2',line:{color:'#7f1d1d',width:1.6,dash:'dot'}}];
 Plotly.react('pA',tr,Object.assign({},LAY,{barmode:'overlay',shapes,
   title:`A . Leg duration (bars) & velocity - ${CAP(s)} - H=${s.h} cap`,
   xaxis:{title:'dur_bars (1..120)  .  velocity density x = |vel_ATR| per bar'},
   yaxis:{title:'legs'},yaxis2:{title:'velocity density',overlaying:'y',side:'right',showgrid:false},
   annotations:ann}),CFG);
 const cut=(h,tot)=>(h.slice(0,s.h).reduce((a,b)=>a+b,0)/tot*100).toFixed(1);
 const tu=uh.reduce((a,b)=>a+b,0),td=dh.reduce((a,b)=>a+b,0);
 $('pAnote').innerHTML=`<span class="row"><span class="k">Horizon cut H=${s.h}</span> `+
  `up ${cut(uh,tu)}% of legs complete within H . down ${cut(dh,td)}% (grey band = beyond H). `+
  `Bar-13 vs bar-21: ${(100*uh.slice(0,13).reduce((a,b)=>a+b,0)/tu).toFixed(1)}% vs ${(100*uh.slice(0,21).reduce((a,b)=>a+b,0)/tu).toFixed(1)}% (up).</span>`+
  `<span class="row">Per-R pivot scale (confirm at index+R; window 2R+1): up dur med `+RL.map(R=>`R${R}=${lc(s.mk,s.rg,1,R).dur_med}`).join(' . ')+` bars . down `+RL.map(R=>`R${R}=${lc(s.mk,s.rg,-1,R).dur_med}`).join(' . ')+` bars (coarser R = fewer, larger, slower legs).</span>`+
  `<span class="row">Leg medians (${CAP(s)}, R=${RL[0]}): up |%| ${lc(s.mk,s.rg,1,RL[0]).pct_med.toFixed(1)}% . |vel_ATR| ${lc(s.mk,s.rg,1,RL[0]).vel_atr_med.toFixed(2)} . `+
  `down |%| ${lc(s.mk,s.rg,-1,RL[0]).pct_med.toFixed(1)}% . |vel_ATR| ${lc(s.mk,s.rg,-1,RL[0]).vel_atr_med.toFixed(2)}. Leg panels carry vol/trend regime only.</span>`;}

/* ---- Panel B: zone distribution (turning vs middle) -------------------- */
function pB(){const s=sel();const z=D.zone[`${s.h}|${s.mk}`];const y=D.years,pf=z.prox_finite;
 const t5=z['prox_le_0.05'],t10=z['prox_le_0.1'],t20=z['prox_le_0.2'];
 const cats=['Turn <=5%','Turn 5-10%','Turn 10-20%','Middle (prox>20%)'];
 const cnts=[t5,t10-t5,t20-t10,pf-t20];
 const cols=['#c0392b','#e67e22','#f1c40f','#2d6cdf'];
 const tr=[{x:cats,y:cnts.map(c=>c/pf),type:'bar',name:'share',marker:{color:cols},
   customdata:cnts.map(c=>[c,(c/y)]),hovertemplate:'%{x}<br>share %{y:.2%}<br>n=%{customdata[0]:,}<br>%{customdata[1]:.1f} ev/yr<extra></extra>'}];
 const top=z['zone_2'],bot=z['zone_-2'];
 Plotly.react('pB',tr,Object.assign({},LAY,{barmode:'stack',
   title:`B . Turning vs middle zone shares - H=${s.h} . ${s.mk}`,
   xaxis:{title:'proximity band to nearest confirmed pivot (frac of trailing range)'},
   yaxis:{title:'bar share',tickformat:'.0%',range:[0,1]}}),CFG);
 const m80=(t10)/pf, m60=(t20)/pf;
 $('pBnote').innerHTML=`<span class="row"><span class="k">Partition</span> n=${pf.toLocaleString()} bars (H=${s.h}, ${s.mk}; zone is a property of bar t, ~invariant across H).</span>`+
  `<span class="row">Turning <=5%: ${pct(t5/pf)} (${(t5/y).toFixed(0)} ev/yr) . 5-10%: ${pct((t10-t5)/pf)} . 10-20%: ${pct((t20-t10)/pf)} . Middle>20%: ${pct((pf-t20)/pf)}.</span>`+
  `<span class="row">Top turning (zone=2): ${top.toLocaleString()} . Bottom turning (zone=-2): ${bot.toLocaleString()} bars. Middle 80% (prox>10%) = ${pct(m80)} . Middle 60% (prox>20%) = ${pct(m60)}.</span>`+
  `<span class="row">Turning zone x rvol_hi: ${z.turn_x_rvolhi.toLocaleString()} . x gap_day: ${z.turn_x_gap.toLocaleString()} (of ${z.turn.toLocaleString()} turning bars).</span>`;}

/* ---- Panel C: intensity vs low-heat quality ---------------------------- */
function pC(){const s=sel();const c=D.cells[`${s.h}|${s.mk}|${s.rg}|${s.ht}`];
 if(!c){$('pCnote').textContent='no cell (n<40) for this filter';Plotly.react('pC',[],Object.assign({},LAY,{title:'C . no data'}),CFG);return;}
 const xc=D.xed.slice(0,-1).map((v,i)=>(v+D.xed[i+1])/2);
 const yc=D.yed.slice(0,-1).map((v,i)=>(v+D.yed[i+1])/2);
 const zt=c.heat2d[0].map((_,j)=>c.heat2d.map(r=>r[j]));  // (ny,nx) for plotly
 const q=c.q; const zflat=zt.flat().slice().sort((a,b)=>a-b);
 const zcap=zflat[Math.floor(zflat.length*0.985)]||1;
 const shapes=[{type:'rect',xref:'x',yref:'y',x0:3,x1:D.xed[D.xed.length-1],y0:-0.75,y1:0,
   fillcolor:'rgba(46,158,91,.12)',line:{color:'rgba(46,158,91,.6)',width:1},layer:'below'}];
 [['x',q.mfe_atr[2],'MFE P50'],['y',q.mae_bpeak_down[2],'MAEpre P50']].forEach(([ax,v,t])=>{
   if(v==null)return;shapes.push({type:'line',xref:ax==='x'?'x':'paper',yref:ax==='x'?'paper':'y',
     x0:ax==='x'?v:0,x1:ax==='x'?v:1,y0:ax==='y'?v:0,y1:ax==='y'?v:1,line:{color:'#333',width:1,dash:'dash'}});});
 Plotly.react('pC',[{x:xc,y:yc,z:zt,type:'heatmap',colorscale:'YlGnBu',zmin:0,zmax:zcap,showscale:false,
   hovertemplate:'MFE %{x:.2f} ATR<br>MAE<sub>pre</sub> %{y:.2f} ATR<br>n=%{z}<extra></extra>'}],
   Object.assign({},LAY,{title:`C . Intensity vs low-heat quality - H=${s.h} . ${CAP(s)} . ${D.heat_label[s.ht]}`,
   xaxis:{title:'MFE (ATR) -> excursion intensity'},yaxis:{title:'MAE_before_Peak (ATR) -> pre-peak heat'},
   shapes,annotations:[{x:9,y:-0.4,text:'SAFE-BET region<br>MFE>=3 & drawdown<0.75 ATR',showarrow:false,font:{size:9,color:'#1b5e20'}}]}),CFG);
 // safe-bet share from the same cell
 let tot=0,apx=0; for(let i=0;i<xc.length;i++)for(let j=0;j<yc.length;j++){const v=zt[j][i];tot+=v;if(xc[i]>=3&&yc[j]>=-0.75)apx+=v;}
 $('pCnote').innerHTML=`<span class="row">Sample n=${c.n.toLocaleString()} (400k/H). Safe-bet region (MFE>=3 ATR & MAE<sub>pre</sub>>-0.75 ATR) = ${pct(apx/tot)} of this cell.</span>`+
  `<span class="row">q (P10/25/50/75/90): MFE ATR ${q.mfe_atr.map(fmt).join(' / ')} . MAE<sub>pre</sub> ATR ${q.mae_bpeak_down.map(fmt).join(' / ')} . ratio(MAE<sub>pre</sub>/MFE) ${q.ratio_bpeak_mfe.map(fmt).join(' / ')}.</span>`+
  `<span class="row">Close giveback ${q.giveback.map(fmt).join(' / ')} . path_eff ${q.path_eff.map(fmt).join(' / ')} . ret% ${q.ret_pct_p.map(fmt).join(' / ')}.</span>`+
  `<span class="row">Low-heat filter = drawdown before peak < 0.75 ATR; High-precision = MFE >= ${D.prec[String(s.h)].thr_mfe_atr} ATR (top ~${(D.prec[String(s.h)].frac*100).toFixed(2)}%, ~${(D.prec[String(s.h)].frac*D.counts[String(s.h)]/D.years).toFixed(0)} ev/yr; excludes degenerate >100 ATR).</span>`;}

/* ---- Panel D: path efficiency & regime comparison ---------------------- */
function pD(){const s=sel();const P=D.path[`${s.h}|${s.mk}`];const N=D.regn[`${s.h}|${s.mk}`];
 const order=['all','vol0','vol1','vol2','trd-1','trd0','trd1','rvol_lo','rvol_hi','nogap','gap','nonmwf','mwf'];
 const tr=[];const xs=[];
 order.forEach(rg=>{const a=P[rg];if(!a)return;xs.push(D.reg_label[rg]);
   tr.push({y:a,x:[D.reg_label[rg]],type:'violin',name:D.reg_label[rg],box:{visible:true},
     meanline:{visible:true},points:false,line:{color:'#2d6cdf'},scalemode:'width',width:0.85,
     hoverinfo:'y'});});
 const meds=order.filter(rg=>P[rg]).map(rg=>{const a=P[rg];const b=a.slice().sort((x,y)=>x-y);
   return b[Math.floor(b.length/2)];});
 const evs=order.filter(rg=>P[rg]).map(rg=>N?(N[rg]/D.years):null);
 tr.push({x:order.filter(rg=>P[rg]).map(rg=>D.reg_label[rg]),y:meds,type:'scatter',mode:'markers',
   name:'path_eff median',marker:{color:'#111',size:6,symbol:'diamond'},yaxis:'y'});
 tr.push({x:order.filter(rg=>P[rg]).map(rg=>D.reg_label[rg]),y:evs,type:'bar',name:'events / year (right)',
   marker:{color:'rgba(192,57,43,.35)'},yaxis:'y2',opacity:.8});
 Plotly.react('pD',tr,Object.assign({},LAY,{title:`D . Path efficiency by regime & annualized frequency - H=${s.h} . ${s.mk}`,
   xaxis:{title:'regime',tickangle:-30},yaxis:{title:'excursion path_eff',range:[0,1]},
   yaxis2:{title:'events / year',overlaying:'y',side:'right',showgrid:false},
   violinmode:'group',showlegend:false}),CFG);
 $('pDnote').innerHTML=`<span class="row">path_eff = |net move| / sum|step moves| over the forward window (harness sample, 400k/H). Violin = full distribution, black diamond = median.</span>`+
  `<span class="row">Legs are far straighter than excursion paths: leg path_eff median ~0.74 vs excursion ~0.20 (H=21) and ~0.06 (H=233) - straight-line trend legs vs cyclical excursions.</span>`+
  `<span class="row">Events/yr = regime bar count / ${D.years} yrs (universe-wide). Regime split barely moves excursion medians (see report) - conditional value is a Phase-2 test.</span>`;}

function render(){pA();pB();pC();pD();}
[H,SC,RG,HT,MK].forEach(el=>el.addEventListener('change',render));
render();
"""

CANDLE_JS = r"""
const E=__DATA__; const $=id=>document.getElementById(id);
const fmt=v=>(v===null||v===undefined||!isFinite(v))?'n/a':(Math.abs(v)>=100?v.toFixed(0):v.toFixed(2));
const ep=$('selEp'),zn=$('selZn'),an=$('selAn'),hs=$('selH');
E.forEach((e,i)=>{const o=document.createElement('option');o.value=i;o.text=e.label+'  ('+e.ticker+')';ep.appendChild(o);});
[['5','5% turning zone'],['10','10% turning zone'],['20','20% turning zone'],['60','Middle 60%'],['80','Middle 80%']]
  .forEach(([v,l])=>{const o=document.createElement('option');o.value=v;o.text=l;zn.appendChild(o);});
[['all','All overlays'],['leg','Leg duration & velocity'],['floor','MAE_before_Peak floor'],['piv','Lagged pivot confirm (index+R)'],['none','None']]
  .forEach(([v,l])=>{const o=document.createElement('option');o.value=v;o.text=l;an.appendChild(o);});
[5,13,21,34,89,233].forEach(h=>{const o=document.createElement('option');o.value=h;o.text='H='+h;hs.appendChild(o);});hs.value=21;
zn.value='all';an.value='all';
const LAY={margin:{t:56,r:20,b:36,l:66},paper_bgcolor:'rgba(0,0,0,0)',showlegend:true,
 legend:{orientation:'h',y:-0.06,font:{size:9}},hovermode:'x unified',
 xaxis:{type:'category',nticks:12,showgrid:false,rangeslider:{visible:false}},
 yaxis:{domain:[0.40,1],title:'price'},yaxis2:{domain:[0.22,0.36],title:'volume'},
 yaxis3:{domain:[0,0.18],title:'ATR'}};
const ZC={'2':'rgba(192,57,43,.16)','-2':'rgba(125,60,152,.16)','1':'rgba(46,158,91,.07)','-1':'rgba(230,126,34,.07)','0':null};
function render(){const e=E[+ep.value],b=e.bars,dates=b.map(x=>x.date),hh=+hs.value,m=e.marks[String(hh)];
 const shapes=[]; const zoneSel=zn.value;
 // zone shading: 5/10/20% bands via |prox|; 60/80% middle via prox>0.20 / >0.10
 let inBand=null;
 if(zoneSel==='all'||['5','10','20'].includes(zoneSel)) inBand=x=>{const thr=zoneSel==='all'?0.05:parseInt(zoneSel)/100;
     return Number.isFinite(x.prox)&&x.prox<=thr;};
 else if(zoneSel==='60') inBand=x=>Number.isFinite(x.prox)&&x.prox>0.20;
 else inBand=x=>Number.isFinite(x.prox)&&x.prox>0.10;
 if(zoneSel!=='all'){ b.forEach((x,i)=>{if(inBand(x)){const c=(zoneSel==='5'||zoneSel==='10'||zoneSel==='20')?ZC[String(x.zone)]||'rgba(192,57,43,.10)':'rgba(45,108,223,.10)';
   shapes.push({type:'rect',xref:'x',yref:'paper',x0:dates[i],x1:dates[i],y0:0,y1:1,fillcolor:c,line:{width:0},layer:'below'});}});}
 else { b.forEach((x,i)=>{const c=ZC[String(x.zone)]; if(c)shapes.push({type:'rect',xref:'x',yref:'paper',x0:dates[i],x1:dates[i],y0:0,y1:1,fillcolor:c,line:{width:0},layer:'below'});}); }
 const tr=[{x:dates,open:b.map(x=>x.o),high:b.map(x=>x.h),low:b.map(x=>x.l),close:b.map(x=>x.c),
   type:'candlestick',name:e.ticker+' OHLC',increasing:{line:{color:'#2e9e5b'}},decreasing:{line:{color:'#c0392b'}}},
  {x:dates,y:b.map(x=>x.v),type:'bar',name:'volume',xaxis:'x',yaxis:'y2',
   marker:{color:b.map(x=>x.c>=x.o?'rgba(46,158,91,.45)':'rgba(192,57,43,.45)')}},
  {x:dates,y:b.map(x=>x.atr),type:'scatter',mode:'lines',name:'ATR14',yaxis:'y3',line:{color:'#2d6cdf'}}];
 const a=dates[120];
 if(an.value==='all'||an.value==='leg'){
   if(m){tr.push({x:[a,dates[120+m.peak_rel]],y:[e.close_t,m.peak],mode:'lines+markers',name:`t->Peak_H${hh} (${m.peak_rel} bars)`,line:{color:'#2e9e5b',dash:'dash'}});
     tr.push({x:[a,dates[120+m.bottom_rel]],y:[e.close_t,m.bottom],mode:'lines+markers',name:`t->Bottom_H${hh} (${m.bottom_rel} bars)`,line:{color:'#c0392b',dash:'dash'}});}}
 if(an.value==='all'||an.value==='floor'){const mbp=e.ctx['mae_before_peak_atr_h21'];
   if(mbp!==undefined){const floor=e.close_t+mbp*e.atr_t;
     tr.push({x:[dates[0],dates[dates.length-1]],y:[floor,floor],mode:'lines',name:'MAE_before_Peak floor H21',line:{color:'#7d3c98',dash:'dot'}});}}
 const hv=b.filter(x=>x.rvol_hi),gp=b.filter(x=>x.gap_day);
 tr.push({x:hv.map(x=>x.date),y:hv.map(x=>x.h),mode:'markers',name:'rvol_hi bar',marker:{color:'#2d6cdf',symbol:'diamond',size:7}});
 tr.push({x:gp.map(x=>x.date),y:gp.map(x=>x.h),mode:'markers',name:'gap_day bar',marker:{color:'#e67e22',symbol:'x',size:9}});
 if(an.value==='all'||an.value==='piv'){const pv=(key,R,col)=>{const hi=b.filter(x=>x[key]===1),lo=b.filter(x=>x[key]===-1);
   tr.push({x:hi.map(x=>x.date),y:hi.map(x=>x.h),mode:'markers',name:`R${R} pivot hi`,marker:{color:col,symbol:'triangle-down',size:9}});
   tr.push({x:lo.map(x=>x.date),y:lo.map(x=>x.l),mode:'markers',name:`R${R} pivot lo`,marker:{color:col,symbol:'triangle-up',size:9}});
   const hc=b.filter((x,i)=>x[key]===1&&i+R<b.length),lc2=b.filter((x,i)=>x[key]===-1&&i+R<b.length);
   tr.push({x:hc.map(x=>dates[b.indexOf(x)+R]),y:hc.map(x=>x.h),mode:'markers',name:`R${R} hi conf (+${R})`,marker:{color:col,symbol:'circle-open',size:8}});
   tr.push({x:lc2.map(x=>dates[b.indexOf(x)+R]),y:lc2.map(x=>x.l),mode:'markers',name:`R${R} lo conf (+${R})`,marker:{color:col,symbol:'circle-open',size:8}});};
   pv('p3',3,'#e67e22');pv('p5',5,'#16a085');}
 const ctx=e.ctx;
 const ttl=`${e.label} - ${e.ticker} (${e.market}) - anchor ${e.anchor}<br><sup style="font-size:9px">zone=${e.zone} prox=${e.prox.toFixed(3)} gap=${e.gap_day} rvol_hi=${e.rvol_hi} | H21 mfe_atr=${fmt(ctx['mfe_atr_h21'])} mae_atr=${fmt(ctx['mae_atr_h21'])} mae_pre_atr=${fmt(ctx['mae_before_peak_atr_h21'])} giveback=${fmt(ctx['close_giveback_h21'])} durP=${ctx['dur_peak_h21']} durB=${ctx['dur_bottom_h21']} | close_t=${e.close_t.toFixed(2)} ATRt=${e.atr_t.toFixed(2)}</sup>`;
 Plotly.react('pc',tr,Object.assign({},LAY,{title:{text:ttl,font:{size:13}},shapes}),{responsive:true,displaylogo:false});}
[ep,zn,an,hs].forEach(el=>el.addEventListener('change',render));render();
"""


def build_htmls(pay, eps, PAGE_PLOTLY, VIZ):
    body = """<div class="topbar"><h3 style="margin:0 0 6px">Phase 1 - target EDA (rev-C) - 2x2 linked dashboard (H 3..233, units, regime, heat)</h3>
<div class="ctl"><label>Horizon <select id="selH"></select></label><label>Units <select id="selSc"></select></label>
<label>Regime <select id="selRg"></select></label><label>Heat / selectivity <select id="selHt"></select></label>
<label>Market <select id="selMk"></select></label></div></div>
<div class="wrap"><div class="grid">
<div class="card"><div id="pA" style="height:430px"></div><div class="note" id="pAnote"></div></div>
<div class="card"><div id="pB" style="height:430px"></div><div class="note" id="pBnote"></div></div>
<div class="card"><div id="pC" style="height:430px"></div><div class="note" id="pCnote"></div></div>
<div class="card"><div id="pD" style="height:430px"></div><div class="note" id="pDnote"></div></div></div>
<div class="note"><span class="row"><b>Source</b> excursions_ext.parquet (__NROWS__ rows) + swing_legs.parquet (__NLEGS__ legs).</span>
<span class="row">A/C/D distributions: 400k random sample per H (seed 20261123). B zone shares: exact full-slice counts. Leg panels: exact full-data.</span>
<span class="row">A . duration & velocity (up/down legs, R3+R5) . B . turning-vs-middle zone shares + events/yr . C . intensity vs low-heat quality 2D density . D . path_eff by regime violins + events/yr.</span></div></div>"""
    body = body.replace("__NROWS__", f"{sum(pay['counts'].values()):,}").replace("__NLEGS__", f"{pay.get('legs_n',0):,}")
    html = PAGE.format(title="Phase 1 target EDA rev-C", cdn=PAGE_PLOTLY, body=body,
                       js=TARGET_JS.replace("__DATA__", json.dumps(pay, separators=(",", ":"))))
    open(f"{VIZ}/phase_1_target_eda.html", "w").write(html)

    cbody = """<div class="topbar"><h3 style="margin:0 0 6px">Phase 1 - candlestick extrema (rev-C) - archetypes, extrema, zones, heat, pivots</h3>
<div class="ctl"><label>Episode / archetype <select id="selEp"></select></label>
<label>Zone overlay <select id="selZn"></select></label>
<label>Annotations <select id="selAn"></select></label>
<label>Horizon <select id="selH"></select></label></div></div>
<div class="wrap"><div class="grid"><div class="card" style="grid-column:1 / span 2"><div id="pc" style="height:820px"></div></div></div>
<div class="note"><span class="row">Window 120 bars before / 260 after anchor. Row 1 candlestick + extrema/zones/heat + ATR sub-panel; Row 2 volume colored by bar direction.</span>
<span class="row">Zone overlay: 5/10/20% turning bands (tinted by zone type) or Middle 60%/80% (prox>20% / >10%).</span>
<span class="row">Annotations: leg duration/velocity connectors, MAE_before_Peak floor (H=21 x ATR14_t), lagged pivot confirmation (open circle at index+R vs triangle at the pivot).</span>
<span class="row">Markers: diamond = rvol_hi bar . x = gap_day bar. Drag-zoom on any panel.</span></div></div>"""
    html2 = PAGE.format(title="Phase 1 candles extrema rev-C", cdn=PAGE_PLOTLY, body=cbody,
                        js=CANDLE_JS.replace("__DATA__", json.dumps(eps, separators=(",", ":"))))
    open(f"{VIZ}/phase_1_candles_extrema.html", "w").write(html2)
    for f in ["phase_1_target_eda.html", "phase_1_candles_extrema.html"]:
        print(f, os.path.getsize(f"{VIZ}/{f}"), flush=True)
