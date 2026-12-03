"""Phase 3 model-compare viz: reports/viz/phase_3_model_compare.html.

Reads the full tabular suite CSVs (12-cell C grid, shortlist arm; H90 U5 92-feature arm),
raw and volatility-controlled, and the Phase-2 screen impact table. Writes a self-contained
Plotly page with:
  Fig 1  Lift heatmap, controlled shortlist, per (cell x model), one panel per market
  Fig 2  AUC heatmap, controlled shortlist, same layout (ranking skill beside lift)
  Fig 3  Forest plot: raw vs controlled lift with 95% fold-bootstrap CI (top 25 controlled)
  Fig 4  Year-by-year lift, lbl_o_hit_70_12 (controlled), per market
  Fig 5  Shortlist feature screen |IC| for the H90 U5 cell (driver proxy; SHAP not installed)
Each figure carries an access block and a significance line.

Lift and CI are computed here: mean over fold means, 2000-draw bootstrap over the 10 folds.
Duplicate (cell, market, fold, model, year) keys raise an error before aggregation.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/viz/phase_3_model_compare.html"
SUITE = [("shortlist", "raw", ROOT / "reports/03_suite_shortlist.csv"),
         ("shortlist", "volctrl", ROOT / "reports/03_suite_shortlist_volctrl.csv"),
         ("all92", "raw", ROOT / "reports/03_suite_all92_H90U5.csv"),
         ("all92", "volctrl", ROOT / "reports/03_suite_all92_H90U5_volctrl.csv")]
DRIVER_CELL = "lbl_o_hit_90_5"
SHORTLIST = ["yz_8", "natr_3", "natr_34", "yz_144", "don_width_233", "natr_55_rk55",
             "don_width_13", "don_width_8", "don_width_21", "don_width_5", "don_width_34"]


def boot_ci(x, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    means = [rng.choice(x, len(x), replace=True).mean() for _ in range(n)]
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def build_data():
    summ, year = [], []
    for arm, ctl, p in SUITE:
        if not p.exists():
            continue
        df = pd.read_csv(p)
        dup = int(df.duplicated(["cell", "market", "fold", "model", "year"]).sum())
        if dup:
            raise SystemExit(f"{p.name}: {dup} duplicate keys; refusing to aggregate")
        ft = (df.groupby(["cell", "market", "model", "fold"])
                .agg(lift=("lift", "mean"), auc=("auc", "mean"),
                     prec=("prec_at_k", "mean"), base=("base_rate", "mean")).reset_index())
        for (cell, mkt, model), d in ft.groupby(["cell", "market", "model"]):
            lo, hi = boot_ci(d.lift.values)
            summ.append(dict(arm=arm, control=ctl, cell=cell, market=mkt, model=model,
                             lift=float(d.lift.mean()), ci_lo=lo, ci_hi=hi,
                             auc=float(d.auc.mean()), prec=float(d.prec.mean()),
                             base=float(d.base.mean()), folds_gt1=int((d.lift > 1).sum()),
                             n_folds=int(len(d))))
        yl = df.groupby(["cell", "market", "model", "year"]).lift.mean().reset_index()
        for r in yl.itertuples():
            year.append(dict(arm=arm, control=ctl, cell=r.cell, market=r.market,
                             model=r.model, year=int(r.year), lift=float(r.lift)))
    drv = []
    vs = ROOT / "reports/phase2_screen_summary_v2.csv"
    if vs.exists():
        s = pd.read_csv(vs)
        s = s[(s.target == DRIVER_CELL) & (s.case == "all") & (s.feature.isin(SHORTLIST))]
        for r in s.itertuples():
            drv.append(dict(feature=r.feature, ic=float(r.mean_ic_avg), folds=int(r.folds_survived)))
    cells = sorted({r["cell"] for r in summ}, key=lambda c: (int(c.split("_")[3]), int(c.split("_")[4])))
    models = ["baseline", "linear_l2", "linear_l1", "linear_en", "lightgbm", "xgboost", "catboost"]
    return dict(summ=summ, year=year, drivers=drv, cells=cells, models=models,
                driver_cell=DRIVER_CELL)


TEMPLATE = """<!doctype html><html><head><meta charset="utf-8">
<title>Phase 3 — model compare (tabular suite)</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
 body{font-family:var(--app-font,system-ui,sans-serif);color:var(--foreground,#e8e8e8);
   background:transparent;margin:0;padding:16px}
 h1{font-size:20px;margin:0 0 4px} h2{font-size:15px;margin:22px 0 2px}
 .acc{border:1px solid var(--border,#444);border-radius:8px;padding:10px 12px;margin:10px 0;
   background:var(--card,#1c1c1c22);font-size:12px}
 .acc code{background:var(--accent,#33333344);padding:1px 4px;border-radius:4px}
 .sig{color:var(--muted-foreground,#9aa);font-size:12px;margin:4px 0 8px}
 .fig{width:100%;height:420px} .fig.tall{height:560px} .fig.short{height:340px}
 .row{display:flex;gap:8px} .row>div{flex:1}
</style></head><body>
<h1>Phase 3 — tabular suite, gated C grid (lbl_o_hit_{70,90,120}_{3,5,8,12})</h1>
<div class="acc"><b>How to read / access.</b> Open this file directly, or <code>python -m http.server 8000</code>
 from the repo root and browse <code>reports/viz/phase_3_model_compare.html</code>. Per-market models (USD, CAD),
 K = 300/yr total (200 CAD + 100 USD, pro-rated), purged/embargoed 10 folds, quarantine mask applied.
 Source CSVs: <code>reports/03_suite_shortlist{,_volctrl}.csv</code>, <code>reports/03_suite_all92_H90U5{,_volctrl}.csv</code>.
 Lift = prec@K / base rate, averaged over folds. CI = 2000-draw bootstrap over the 10 fold means.
 Sequence models (1D-CNN/TCN/GRU) not run.</div>

<h2>Fig 1 — Lift heatmap, volatility-controlled shortlist (cell × model)</h2>
<div class="sig">Significance: colour centred at 1.0 (= base rate). Values are fold-mean lift; a cell is evidence
 only if its 95% CI excludes 1.0 (see Fig 3). The baseline row is random scoring: ~1.0 expected; 0.89–1.16 observed.</div>
<div class="row"><div id="f1c" class="fig tall"></div><div id="f1u" class="fig tall"></div></div>

<h2>Fig 2 — AUC heatmap, volatility-controlled shortlist (cell × model)</h2>
<div class="sig">Significance: pooled AUC, centred at 0.50 (no ranking skill). Lift with AUC ≈ 0.50 is tail-only,
 not ranking skill (model-expert rule). The highest controlled AUC is 0.62 (CAD, lbl_o_hit_70_12).</div>
<div class="row"><div id="f2c" class="fig tall"></div><div id="f2u" class="fig tall"></div></div>

<h2>Fig 3 — Raw vs controlled lift, forest plot (top 25 by controlled lift, shortlist)</h2>
<div class="sig">Significance: bars = 95% bootstrap CI over 10 folds. Hollow = raw, filled = volatility-controlled.
 Dashed line = 1.0. A row passes only if the controlled CI excludes 1.0 AND controlled AUC &gt; 0.5 AND the result survives the mutant check (not yet run).</div>
<div id="f3" class="fig tall"></div>

<h2>Fig 4 — Year-by-year lift, lbl_o_hit_70_12 (controlled shortlist)</h2>
<div class="sig">Significance: fold-year lift for the strongest cell. A durable edge holds &gt; 1 across most years;
 this figure shows stability, not significance (see Fig 3 CI).</div>
<div class="row"><div id="f4c" class="fig short"></div><div id="f4u" class="fig short"></div></div>

<h2>Fig 5 — Shortlist feature screen |IC| (driver proxy, cell lbl_o_hit_90_5)</h2>
<div class="sig">Significance: mean per-date rank IC from the rebuilt-store screen. Volatility measures (natr, yz)
 carry the largest |IC|. Driver proxy only; SHAP not installed.</div>
<div id="f5" class="fig short"></div>

<div class="acc">Generated __DATE__ — tabular suite. Targets A and B are NO-GO. The C grid is Gate 2 pending.
 See reports/03_model_exploration.md.</div>

<script>
const D = __DATA__;
const F = id => document.getElementById(id);
const CELLS = D.cells, MODELS = D.models;
const summ = (arm, ctl, mkt) => D.summ.filter(r => r.arm===arm && r.control===ctl && r.market===mkt);

function heat(id, mkt, key, zmid, title, fmt){
  const rows = summ('shortlist','volctrl',mkt);
  const z = CELLS.map(c => MODELS.map(m => {
    const r = rows.find(x => x.cell===c && x.model===m); return r ? r[key] : null; }));
  const txt = z.map(row => row.map(v => v===null ? '' : fmt(v)));
  Plotly.newPlot(F(id), [{z, x: MODELS, y: CELLS, type:'heatmap', colorscale:'RdBu',
    zmid, text: txt, texttemplate:'%{text}', textfont:{size:9}, hovertemplate:'%{y} | %{x}: %{z:.3f}<extra></extra>',
    colorbar:{len:0.5}}],
    {title:{text:title, font:{size:13}}, margin:{t:40,r:8,b:90,l:150},
     xaxis:{tickangle:-35}}, {responsive:true});
}
heat('f1c','CAD','lift',1,'CAD — lift (controlled)', v => v.toFixed(2));
heat('f1u','USD','lift',1,'USD — lift (controlled)', v => v.toFixed(2));
heat('f2c','CAD','auc',0.5,'CAD — AUC (controlled)', v => v.toFixed(3));
heat('f2u','USD','auc',0.5,'USD — AUC (controlled)', v => v.toFixed(3));

// Fig 3: forest plot, top 25 controlled rows by lift
(function(){
  const ctl = summ('shortlist','volctrl','CAD').concat(summ('shortlist','volctrl','USD'))
                 .filter(r => r.model!=='baseline');
  ctl.sort((a,b)=> b.lift - a.lift);
  const top = ctl.slice(0,25).reverse();
  const label = r => r.cell.replace('lbl_o_hit_','H') + ' ' + r.market + ' ' + r.model;
  const raw = top.map(r => D.summ.find(x => x.arm==='shortlist' && x.control==='raw' &&
                 x.cell===r.cell && x.market===r.market && x.model===r.model));
  Plotly.newPlot(F('f3'), [
    {x: raw.map(r=>r.lift), y: top.map(label), mode:'markers', name:'raw',
     error_x:{type:'data', symmetric:false, array: raw.map(r=>r.ci_hi-r.lift), arrayminus: raw.map(r=>r.lift-r.ci_lo)},
     marker:{symbol:'circle-open', size:9, color:'#9aa'}},
    {x: top.map(r=>r.lift), y: top.map(label), mode:'markers', name:'controlled',
     error_x:{type:'data', symmetric:false, array: top.map(r=>r.ci_hi-r.lift), arrayminus: top.map(r=>r.lift-r.ci_lo)},
     marker:{size:9, color:'#7fb3ff'}}
  ], {margin:{t:8,r:16,b:40,l:200}, xaxis:{title:'lift (prec@K / base), 95% CI', zeroline:false},
      shapes:[{type:'line', x0:1, x1:1, y0:-1, y1:25, line:{dash:'dash', color:'#888'}}],
      legend:{orientation:'h'}}, {responsive:true});
})();

// Fig 4: year-by-year lift, lbl_o_hit_70_12, controlled
(function(){
  const cell = 'lbl_o_hit_70_12';
  ['CAD','USD'].forEach((mkt, i) => {
    const id = i===0 ? 'f4c' : 'f4u';
    const models = ['linear_l2','catboost','xgboost','lightgbm'];
    const traces = models.map(m => {
      const rs = D.year.filter(r => r.arm==='shortlist' && r.control==='volctrl' && r.cell===cell &&
                                    r.market===mkt && r.model===m).sort((a,b)=>a.year-b.year);
      return {x: rs.map(r=>r.year), y: rs.map(r=>r.lift), mode:'lines+markers', name: m};
    });
    Plotly.newPlot(F(id), traces, {title:{text: mkt+' — '+cell+' (controlled)', font:{size:13}},
      margin:{t:36,r:8,b:36,l:50}, yaxis:{title:'lift'},
      shapes:[{type:'line', x0:2016, x1:2027, y0:1, y1:1, line:{dash:'dash', color:'#888', width:1}}],
      legend:{orientation:'h', font:{size:10}}}, {responsive:true});
  });
})();

// Fig 5: driver proxy
(function(){
  const rs = D.drivers.slice().sort((a,b)=> Math.abs(a.ic)-Math.abs(b.ic));
  Plotly.newPlot(F('f5'), [{x: rs.map(r=>Math.abs(r.ic)), y: rs.map(r=>r.feature), type:'bar',
    orientation:'h', marker:{color: rs.map(r=> r.ic<0?'#e79fd8':'#8fe3a0')},
    text: rs.map(r=> r.ic.toFixed(3)), textposition:'auto'}],
    {margin:{t:8,r:8,b:40,l:150}, xaxis:{title:'|mean rank IC| on '+D.driver_cell}}, {responsive:true});
})();
</script></body></html>
"""


def main():
    data = build_data()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = (TEMPLATE.replace("__DATA__", json.dumps(data))
                    .replace("__DATE__", pd.Timestamp.now("UTC").strftime("%Y-%m-%d")))
    OUT.write_text(html)
    print(f"wrote {OUT}  summ={len(data['summ'])} year_rows={len(data['year'])} "
          f"drivers={len(data['drivers'])} cells={len(data['cells'])}")


if __name__ == "__main__":
    main()
