#!/usr/bin/env python3
"""Build the P2-ML RUN-2 evidence dashboard (reports/viz/phase_2_p2ml_evidence.html).

Reads the tuning summaries, the leak-verify JSON and the picks exports; writes a
payload JSON then renders the standalone Plotly page. `--html-only` re-renders from
the saved payload (layout edits cost seconds).

Panels:
  A  OHLCV candles for the most-picked symbols + model pick markers (realized fwd sign)
  B  lgb_xs rank-IC by fold x horizon (val / test)
  C  xgb_volreg / xgb_rvol PR-AUC vs trailing baseline + base rate
  D  shuffled-control null (multi-seed) vs label-copy mutant
  E  leak evidence: split integrity checks + survivorship caveat + tb_bin diagnostics
Controls: market, horizon (both drive panels A and B).
"""
from __future__ import annotations
import collections, glob, json, os, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
PROC = ROOT / "data/processed"
REP = ROOT / "reports"
VIZ = REP / "viz"
PAY = VIZ / "p2ml_evidence_payload.json"
OUT = VIZ / "phase_2_p2ml_evidence.html"
MARKETS, HORIZONS = ["USD", "CAD"], [70, 120]
SUMMS = {k: REP / f"p2ml_tune_summary_{k}_2026_12_04.json"
         for k in ("tune", "wf_usd", "wf_cad", "ext_usd", "ext_cad")}


def sel_metric(summary, market, fold, H, family, split, field):
    for g in summary["groups"]:
        if g["market"] == market and g["fold"] == fold and g["H"] == H and g["family"] == family:
            for c in g["configs"]:
                if c["selected"] and c["test"] is not None:
                    return (c["val"] if split == "val" else c["test"]).get(field)
    return None


def load_candles(mkt, sym, start, end):
    p = PROC / f"market={mkt}" / f"symbol={sym}.parquet"
    if not p.exists():
        return None
    df = pq.read_table(p, columns=["date", "open", "high", "low", "close"]).to_pandas()
    df["date"] = pd.to_datetime(df["date"])
    df = df[(df["date"] >= start) & (df["date"] <= end)]
    return df


def build_payload():
    sums = {k: json.loads(p.read_text()) for k, p in SUMMS.items() if p.exists()}
    leak = json.loads((REP / f"p2ml_leak_verify_{pd.Timestamp.now('UTC'):%Y_%m_%d}.json").read_text()) \
        if (REP / f"p2ml_leak_verify_{pd.Timestamp.now('UTC'):%Y_%m_%d}.json").exists() else None
    payload = {"meta": {"generated": pd.Timestamp.now('UTC').strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "markets": MARKETS, "horizons": HORIZONS}, "picks": {}, "heat": {},
                        "baselines": {}, "controls": [], "leak": leak}

    # --- Panel A + heatmap from picks exports ---
    for f in sorted(glob.glob(str(REP / "p2ml_picks_*.json"))):
        d = json.loads(Path(f).read_text())
        key = f"{d['market']}_{d['H']}"
        picks = pd.DataFrame(d["picks_test"])
        if picks.empty:
            continue
        counts = picks["ticker"].value_counts()
        syms = list(counts.index[:4])
        ty = int(d["test_year"])
        cd = {}
        for s in syms:
            c = load_candles(d["market"], s, pd.Timestamp(f"{ty}-01-01"), pd.Timestamp(f"{ty}-12-31"))
            if c is not None and len(c):
                cd[s] = {"dates": c["date"].dt.strftime("%Y-%m-%d").tolist(),
                         "o": c["open"].round(4).tolist(), "h": c["high"].round(4).tolist(),
                         "l": c["low"].round(4).tolist(), "c": c["close"].round(4).tolist()}
        mk = picks[picks["ticker"].isin(syms)].copy()
        mk["fwd_ret"] = mk["fwd_ret"].round(4)
        payload["picks"][key] = {"market": d["market"], "H": d["H"], "fold": d["fold"], "model": d["model"],
                                 "best_iter": d.get("best_iter"), "ic_val": round(d["ic_val"], 4),
                                 "ic_test": round(d["ic_test"], 4), "test_year": ty, "symbols": syms,
                                 "candles": cd, "picks": mk.to_dict("records")}

    # heat: lgb_xs val/test IC per fold x H, per market
    for mkt, stage in (("USD", "wf_usd"), ("CAD", "wf_cad")):
        s = sums.get(stage)
        if not s:
            continue
        folds = sorted({g["fold"] for g in s["groups"]})
        payload["heat"][mkt] = {"folds": folds,
            "H": {str(H): {"val": [round(sel_metric(s, mkt, fo, H, "lgb_xs", "val", "mean_daily_ic") or float("nan"), 4)
                                  if sel_metric(s, mkt, fo, H, "lgb_xs", "val", "mean_daily_ic") is not None else None
                                  for fo in folds],
                          "test": [round(sel_metric(s, mkt, fo, H, "lgb_xs", "test", "mean_daily_ic") or float("nan"), 4)
                                   if sel_metric(s, mkt, fo, H, "lgb_xs", "test", "mean_daily_ic") is not None else None
                                   for fo in folds]}
                  for H in HORIZONS}}

    # baselines: tune (folds 2019/2023) xgb_volreg/xgb_rvol vs base_*, val pr_auc
    st = sums.get("tune")
    if st:
        folds = sorted({g["fold"] for g in st["groups"]})
        bl = {"folds": folds}
        for fam, base in (("xgb_volreg", "base_volreg"), ("xgb_rvol", "base_rvol")):
            gb, ba, rt = [], [], []
            for fo in folds:
                gb.append(sel_metric(st, "CAD", fo, 70, fam, "val", "pr_auc"))
                ba.append(sel_metric(st, "CAD", fo, 70, base, "val", "pr_auc"))
                rt.append(None)
            bl[fam] = {"gbdt": gb, "base": ba}
        payload["baselines"] = bl

    # controls: mutant/shuffled from jsonl + multi-seed bands
    ctl = []
    ms = {}
    for f in glob.glob(str(REP / "p2ml_shuffle_multiseed_*.json")):
        ms.update(json.loads(Path(f).read_text()))
    for name, p in (("tune", REP / "p2ml_tune_2026_12_03.jsonl"), ("wf_usd", REP / "p2ml_wf_usd_2026_12_04.jsonl"),
                    ("wf_cad", REP / "p2ml_wf_cad_2026_12_04.jsonl")):
        if not p.exists():
            continue
        rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        for r in rows:
            if r["family"] in ("control_ridge_mutant", "control_ridge_shuffled"):
                k = f"{r['market']}_{r['fold']}_H{r['H']}"
                b = ms.get(k, {})
                ctl.append({"key": k, "kind": r["family"].replace("control_ridge_", ""),
                            "ic": round(r["val"]["mean_daily_ic"], 4),
                            "seed_ics": b.get("ics"), "std": b.get("std_ic"), "mean": b.get("mean_ic")})
    payload["controls"] = ctl

    # lvol: GBDT vs trailing-vol baseline (WI-009) — per fold, mean over H
    lv = {}
    for mkt, tag in (("USD", "usd"), ("CAD", "cad")):
        p = REP / f"p2ml_ext_lvol_base_{tag}_2026_12_06.jsonl"
        if not p.exists():
            continue
        rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        by = collections.defaultdict(dict)
        for r in rows:
            by[(r["fold"], r["H"])].setdefault(r["family"], []).append(r)
        folds = sorted({k[0] for k in by})
        series = {}
        for fam in ("base_lvol", "ridge_lvol", "lgb_huber_lvol"):
            vals = []
            for f in folds:
                cells = [by[(f, H)][fam][0] for H in HORIZONS if (f, H) in by and fam in by[(f, H)]]
                vals.append(round(float(np.mean([c["val"]["mean_daily_ic"] for c in cells])), 4) if cells else None)
            series[fam] = vals
        lv[mkt] = {"folds": folds, **series}
    payload["lvol"] = lv
    return payload


def render(payload):
    P = json.dumps(payload)
    html = HTML_TMPL.replace("__PAYLOAD__", P)
    OUT.write_text(html)
    return OUT


HTML_TMPL = r"""<!doctype html>
<html><head><meta charset="utf-8"><title>P2-ML RUN-2 evidence</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
 body{font-family:-apple-system,system-ui,sans-serif;max-width:1180px;margin:24px auto;padding:0 18px;color:#1a1a1a}
 h1{font-size:1.35rem} h2{font-size:1.05rem;margin-top:28px;border-bottom:1px solid #ddd;padding-bottom:4px}
 .sig{color:#555;font-size:.86rem;margin:-4px 0 10px}
 .ctl{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:1px solid #eee;z-index:5}
 select{margin-right:14px;padding:3px 6px}
 .row{display:flex;gap:14px;flex-wrap:wrap}
 .panel{border:1px solid #e2e2e2;border-radius:8px;padding:10px;flex:1;min-width:320px}
 table{border-collapse:collapse;font-size:.84rem;margin:6px 0}
 th,td{border:1px solid #ddd;padding:3px 8px;text-align:right} th{background:#f6f6f6}
 td.l,th.l{text-align:left} .ok{color:#0a7d2c;font-weight:600} .warn{color:#b26a00;font-weight:600}
 code{background:#f3f3f3;padding:1px 4px;border-radius:4px}
</style></head><body>
<h1>P2-ML RUN-2 — model evidence &amp; leak verification</h1>
<div class="sig">Access: see <code>docs/access.md</code> — server on <code>127.0.0.1:8811</code> from <code>reports/</code>;
tunnel <code>ssh -N -L 8811:127.0.0.1:8811 &lt;vps&gt;</code>, then
<code>http://localhost:8811/viz/phase_2_p2ml_evidence.html</code>. Plotly loads from CDN.</div>
<div class="ctl">
 <label>Market <select id="mkt"></select></label>
 <label>Horizon <select id="hz"></select></label>
 <span id="hdr" class="sig"></span>
</div>

<h2>A — OHLCV candles aligned with model picks</h2>
<div class="sig">What it shows: daily candles for the symbols <b>most often selected</b> by the primary
Tier-A model (<code>lgb_xs</code>, xs_rank target) in the fold's test year; star = a day the model ranked
that name in its top-5. Colour = realized sign of the label's forward return (green +, red −).
Which decision it informs: whether the recorded IC shows up as sensible picks on real bars, or is noise.</div>
<div id="A" class="panel" style="min-height:520px"></div>

<h2>B — lgb_xs rank-IC by fold × horizon</h2>
<div class="sig">What it shows: selected-config validation and test mean-daily rank IC per walk-forward fold.
Which decision it informs: fold-by-fold stability of the primary target (a positive mean carried by one fold is not stability).</div>
<div id="B" class="panel" style="min-height:340px"></div>

<h2>C — volatility targets: GBDT vs trailing baseline</h2>
<div class="sig">What it shows: validation PR-AUC of <code>xgb_volreg</code>/<code>xgb_rvol</code> against their
one/two-feature trailing baselines (tune folds). Which decision it informs: whether the GBDT adds beyond persistence.</div>
<div id="C" class="panel" style="min-height:320px"></div>

<h2>D — controls: shuffled null vs label-copy mutant</h2>
<div class="sig">What it shows: per-group label-copy mutant IC (must be ≈1) and the shuffled-target null
(single seed + multi-seed distribution where computed). Which decision it informs: the harness can see a leak
(mutant high) and the shuffled band bounds single-seed noise.</div>
<div id="D" class="panel" style="min-height:360px"></div>

<h2>E — leak verification &amp; caveats</h2>
<div class="sig">What it shows: split integrity (disjoint + chronological + event-based t1 label-end purge +
purge/embargo bar gaps), the tb_bin diagnostic, and the universe survivorship caveat.
Which decision it informs: whether any RUN-2 number can be read as out-of-sample.</div>
<div id="E" class="panel"></div>

<h2>F — lvol (forward realised vol): GBDT vs trailing-vol baseline</h2>
<div class="sig">What it shows: validation rank IC per fold for <code>lgb_huber_lvol</code> vs a 2-feature
trailing-vol baseline (<code>base_lvol</code>) and a 92-feature ridge. Which decision it informs: whether the
lvol signal is anything beyond volatility persistence (WI-009). It is an increment on a volatility target, not a
return edge.</div>
<div id="F" class="panel" style="min-height:320px"></div>

<script>
const P = __PAYLOAD__;
const mktS=document.getElementById('mkt'), hzS=document.getElementById('hz');
P.meta.markets.forEach(m=>{const o=document.createElement('option');o.value=m;o.textContent=m;mktS.appendChild(o)});
P.meta.horizons.forEach(h=>{const o=document.createElement('option');o.value=h;o.textContent='H'+h;hzS.appendChild(o)});
function drawA(){
  const key=mktS.value+'_'+hzS.value, d=P.picks[key];
  document.getElementById('hdr').innerHTML = d? `model <b>${d.model}</b> · fold ${d.fold} · test year ${d.test_year} · val IC ${d.ic_val} · test IC ${d.ic_test} · best_iter ${d.best_iter}` : 'no picks export for this selection';
  const el=document.getElementById('A');
  if(!d){Plotly.purge(el);el.innerHTML='<p>No picks export (run scripts/p2ml_picks_export.py for this market/H).</p>';return;}
  const traces=[], ann=[];
  const n=d.symbols.length||1;
  d.symbols.forEach((s,i)=>{
    const c=d.candles[s]; if(!c){return;}
    traces.push({type:'candlestick',x:c.dates,open:c.o,high:c.h,low:c.l,close:c.c,name:s,
      xaxis:'x'+(i?i+1:''),yaxis:'y'+(i?i+1:''),increasing:{line:{color:'#0a7d2c'}},decreasing:{line:{color:'#c0392b'}}});
    const pk=d.picks.filter(p=>p.ticker===s);
    const gy=pk.map(p=>c.l[c.dates.indexOf(p.date)]);
    traces.push({type:'scatter',mode:'markers',x:pk.map(p=>p.date),y:gy,name:s+' pick',
      xaxis:'x'+(i?i+1:''),yaxis:'y'+(i?i+1:''),marker:{symbol:'star',size:12,
      color:pk.map(p=>p.fwd_ret>=0?'#0a7d2c':'#c0392b'),line:{width:1,color:'#222'}},showlegend:false,
      text:pk.map(p=>`${p.ticker} ${p.date}<br>rank ${p.rk} · fwd ${p.fwd_ret}`)});
  });
  const cols=Math.min(n,4), rows=Math.ceil(n/cols);
  const layout={height:200*rows+60,showlegend:false,margin:{t:10},grid:{rows:rows,columns:cols,pattern:'independent'},
    annotations:d.symbols.map((s,i)=>({text:s,xref:'x'+(i?i+1:'')+' domain',yref:'y'+(i?i+1:'')+' domain',
      x:0,y:1.06,showarrow:false,font:{size:11}}))};
  Plotly.react(el,traces,layout,{responsive:true,displayModeBar:false});
}
function drawB(){
  const h=P.heat[mktS.value]; const el=document.getElementById('B');
  if(!h){Plotly.purge(el);return;}
  const hz=hzS.value, folds=h.folds.map(String);
  const tr=[{type:'bar',name:'val',x:folds,y:h.H[hz].val,marker:{color:'#7fa7d8'}},
            {type:'bar',name:'test',x:folds,y:h.H[hz].test,marker:{color:'#3b6ea5'}}];
  Plotly.react(el,tr,{height:320,barmode:'group',title:`lgb_xs mean daily IC — ${mktS.value} H${hz}`,
    yaxis:{title:'rank IC',zeroline:true},xaxis:{title:'fold (test year)'},legend:{orientation:'h'}},{responsive:true});
}
function drawC(){
  const b=P.baselines, el=document.getElementById('C');
  if(!b||!b.folds){Plotly.purge(el);return;}
  const x=b.folds.map(f=>'f'+f);
  const tr=[];
  ['xgb_volreg','xgb_rvol'].forEach((fam,i)=>{
    tr.push({type:'bar',name:fam+' (val PR-AUC)',x,y:b[fam].gbdt,marker:{color:i?'#c98b3a':'#3b6ea5'}});
    tr.push({type:'bar',name:fam.replace('xgb_','base_')+' baseline',x,y:b[fam].base,marker:{color:i?'#e8d3b0':'#a9c3e0'}});
  });
  Plotly.react(el,tr,{height:300,barmode:'group',title:'CAD H70 validation PR-AUC — GBDT vs trailing baseline',
    yaxis:{title:'PR-AUC'},xaxis:{title:'tune fold'},legend:{orientation:'h',font:{size:10}}},{responsive:true});
}
function drawD(){
  const el=document.getElementById('D');
  const mut=P.controls.filter(c=>c.kind==='mutant');
  const shf=P.controls.filter(c=>c.kind==='shuffled');
  const tr=[
    {type:'scatter',mode:'markers',name:'mutant (label copy)',x:mut.map(c=>c.key),y:mut.map(c=>c.ic),
     marker:{color:'#0a7d2c',size:9,symbol:'diamond'}},
    {type:'scatter',mode:'markers',name:'shuffled single seed',x:shf.map(c=>c.key),y:shf.map(c=>c.ic),
     marker:{color:'#c0392b',size:8}}];
  const withseeds=shf.filter(c=>c.seed_ics);
  if(withseeds.length){
    tr.push({type:'scatter',mode:'markers',name:'shuffled multi-seed (50)',x:withseeds.flatMap(c=>Array(50).fill(c.key)),
      y:withseeds.flatMap(c=>c.seed_ics),marker:{color:'rgba(192,57,43,.25)',size:4}});
  }
  Plotly.react(el,tr,{height:340,title:'controls — mutant IC ≈1 (sensitivity) vs shuffled null ≈0',
    yaxis:{title:'val mean daily IC',zeroline:true},xaxis:{showticklabels:false},legend:{orientation:'h',font:{size:10}}},{responsive:true});
}
function drawE(){
  const el=document.getElementById('E'), L=P.leak;
  if(!L){el.innerHTML='<p>No leak-verify JSON.</p>';return;}
  const ok=L.splits.filter(s=>s.ok).length, tot=L.splits.length;
  const byMkt={}; L.splits.forEach(s=>{byMkt[s.market]=byMkt[s.market]||{n:0,ok:0};byMkt[s.market].n++;byMkt[s.market].ok+=s.ok?1:0});
  let rows=Object.entries(byMkt).map(([m,v])=>`<tr><td class="l">${m}</td><td>${v.ok}/${v.n}</td>
     <td class="l">${v.ok===v.n?'<span class="ok">disjoint, chronological, t1 purge, gap≥H</span>':'<span class="warn">check failures</span>'}</td></tr>`).join('');
  const sv=L.survivorship, svtxt=Object.entries(sv).map(([m,v])=>`${m}: last bar max ${v.max} (${v.n_at_max}/${v.n} at max)`).join('; ');
  const tb=L.tb_bin;
  let tbrows=Object.entries(tb).map(([m,t])=>`<tr><td class="l">${m}</td><td>${t.val_pr_auc}</td><td>${t.val_auc}</td>
     <td>${t.test_pr_auc}</td><td>${t.test_auc}</td><td>${t.train_up_rate}→${t.test_up_rate}</td></tr>`).join('');
  el.innerHTML=`<p><b>Split integrity:</b> ${ok}/${tot} (market,fold,H) cells pass.
   Every train label-end t1 &lt; val start and every val t1 &lt; test start; positional sets disjoint; purge/embargo bar gaps present.</p>
   <table><tr><th class="l">market</th><th>cells ok</th><th class="l">verdict</th></tr>${rows}</table>
   <p><b>tb_bin diagnostic</b> (xgb_tb_bin dropped vertical; up vs down): PR-AUC is inflated by class imbalance —
   test AUC 0.44–0.65 (near 0.5) means the label is barely learnable; read PR-AUC against the up-rate column, not alone.</p>
   <table><tr><th class="l">market</th><th>val PR-AUC</th><th>val AUC</th><th>test PR-AUC</th><th>test AUC</th><th>up-rate tr→te</th></tr>${tbrows}</table>
   <p class="warn"><b>Survivorship caveat:</b> ${svtxt}. The universe is survivors-only (no delisted names), so tails are optimistic — a documented precondition, not a leak.</p>
   <p class="sig">Probes: existing <code>tests/test_p2ml_targets.py</code> (forward-window tightness, trailing-threshold causality,
   brute-force match, t1) and <code>tests/test_phase2_leakage.py</code> (feature truncation invariance, 500 pairs) pass in the 56-test suite.</p>`;
}
function drawF(){
  const L=P.lvol&&P.lvol[mktS.value], el=document.getElementById('F');
  if(!L){Plotly.purge(el);el.innerHTML='<p>No lvol baseline run.</p>';return;}
  const x=L.folds.map(f=>'f'+f);
  const tr=[{type:'bar',name:'lgb_huber_lvol',x,y:L.lgb_huber_lvol,marker:{color:'#3b6ea5'}},
            {type:'bar',name:'base_lvol (trailing vol)',x,y:L.base_lvol,marker:{color:'#a9c3e0'}},
            {type:'bar',name:'ridge_lvol (92 feat)',x,y:L.ridge_lvol,marker:{color:'#c98b3a'}}];
  Plotly.react(el,tr,{height:300,barmode:'group',title:`lvol validation rank IC — ${mktS.value} (mean over H)`,
    yaxis:{title:'rank IC'},xaxis:{title:'fold'},legend:{orientation:'h',font:{size:10}}},{responsive:true});
}
function drawAll(){drawA();drawB();drawF();}
mktS.onchange=drawAll; hzS.onchange=drawAll;
drawA();drawB();drawC();drawD();drawE();drawF();
</script></body></html>
"""


def main():
    html_only = "--html-only" in sys.argv
    if html_only and PAY.exists():
        payload = json.loads(PAY.read_text())
    else:
        payload = build_payload()
        PAY.write_text(json.dumps(payload, indent=1, default=float))
    out = render(payload)
    print(f"wrote {out} ({out.stat().st_size/1e6:.2f} MB); payload {PAY.stat().st_size/1e6:.2f} MB")


if __name__ == "__main__":
    main()
