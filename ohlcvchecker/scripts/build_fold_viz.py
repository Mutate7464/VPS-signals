"""Phase 2 fold visualization (decision aid for fold/prune review). Pre-aggregated only; no ticker-day arrays.

Output: reports/viz/phase_2_folds.html (standalone; plotly.js from CDN like the other dashboards).
Shows per-year and per-third base rates of open(t+1) target hit rates, fold timelines, and the fold
recommendation with the evidence behind it. Usage: .venv/bin/python scripts/build_fold_viz.py
"""
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
FEAT = f"{ROOT}/data/processed/features.parquet"
FOLDS = f"{ROOT}/data/processed/interim/folds.json"
OUT = f"{ROOT}/reports/viz/phase_2_folds.html"
HS = [70, 90, 120]
US = [3, 5, 8, 12]
ENTRY = "o"  # open(t+1) is the tradable primary; close shown only as optimism reference
COLS = ["date"] + [f"lbl_{ENTRY}_hit_{h}_{u}" for h in HS for u in US] + ["lbl_c_hit_90_5"]

df = pq.read_table(FEAT, columns=COLS).to_pandas()
df["year"] = df["date"].dt.year
folds = json.load(open(FOLDS))["folds"]

# ---- per-year base rates (open entry), and close reference at H=90 U=5
years = sorted(df["year"].unique())
yr = []
for y in years:
    s = df[df["year"] == y]
    row = {"year": int(y), "n": int(len(s))}
    for h in HS:
        for u in US:
            row[f"o{h}_{u}"] = float(s[f"lbl_o_hit_{h}_{u}"].mean())
    row["c90_5"] = float(s["lbl_c_hit_90_5"].mean())
    yr.append(row)

# ---- per-fold: train / val / test base rates at H=90, U=5 (open), and per-third stability
fold_out = []
for f in folds:
    tr_s, tr_e = pd.Timestamp(f["train_start"]), pd.Timestamp(f["train_end"])
    tr = df[(df["date"] >= tr_s) & (df["date"] <= tr_e)]
    thirds = []
    bounds = [tr_s] + [pd.Timestamp(t[1]) + pd.Timedelta(days=1) for t in f["thirds"][:-1]]
    ends = [pd.Timestamp(t[1]) for t in f["thirds"]]
    for a, b in zip(bounds, ends):
        s = tr[(tr["date"] >= a) & (tr["date"] <= b)]
        thirds.append({"from": str(a.date()), "to": str(b.date()), "n": int(len(s)),
                       "rate": float(s["lbl_o_hit_90_5"].mean()) if len(s) else None})
    val = df[(df["date"] >= pd.Timestamp(f["val"][0])) & (df["date"] <= pd.Timestamp(f["val"][1]))]
    tst = df[(df["date"] >= pd.Timestamp(f["test"][0])) & (df["date"] <= pd.Timestamp(f["test"][1]))]
    fold_out.append({"fold": f["fold"], "train_from": f["train_start"], "train_to": f["train_end"],
                     "purge_t1_before": f["purge_cutoff_t1_before"], "val": f["val"], "test": f["test"],
                     "n_train": int(len(tr)), "rate_train": float(tr["lbl_o_hit_90_5"].mean()),
                     "rate_val": float(val["lbl_o_hit_90_5"].mean()) if len(val) else None,
                     "rate_test": float(tst["lbl_o_hit_90_5"].mean()) if len(tst) else None,
                     "n_test": int(len(tst)), "thirds": thirds})

# ---- recommendation evidence: spread of per-third rates within each fold (instability) and test-vs-train drift
for fo in fold_out:
    rates = [t["rate"] for t in fo["thirds"] if t["rate"] is not None]
    fo["third_spread"] = float(max(rates) - min(rates)) if rates else None
    fo["test_minus_train"] = (fo["rate_test"] - fo["rate_train"]) if fo["rate_test"] is not None else None

payload = {"years": yr, "folds": fold_out, "HS": HS, "US": US,
           "generated_from": "features.parquet lbl_o_* (open t+1 entry)"}
json.dump(payload, open(f"{ROOT}/data/processed/viz_prep/phase2_folds.json", "w"), indent=1)

html = """<!doctype html><html><head><meta charset="utf-8"><title>Phase 2 folds</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
body{font-family:system-ui,sans-serif;margin:16px;color:#202124}
h2{margin:24px 0 6px;font-size:17px} .note{color:#555;font-size:13px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.plot{height:380px} table{border-collapse:collapse;font-size:13px}
td,th{border:1px solid #ddd;padding:4px 8px;text-align:left}
select{font-size:14px;margin:4px 8px 8px 0}
.rec{border-left:3px solid #4a9eff;padding:8px 12px;background:rgba(74,158,255,.06);font-size:14px}
</style></head><body>
<h2>Phase 2 — Fold recommendation</h2>
<div class="rec" id="rec"></div>
<h2>Folds (open t+1 entry) — target hit rate, H and U selectable</h2>
<div class="note">Positive class = upper move of U×ATR reached before the floor, within H bars, entry at open(t+1). Train window
is purged by t1 with a 120-bar embargo (folds.json). Fold 2026 test is partial (data ends 2026-11-20).</div>
<label>H <select id="H"></select></label><label>U <select id="U"></select></label>
<div class="grid"><div id="timeline" class="plot"></div><div id="yearly" class="plot"></div></div>
<h2>Within-train stability (thirds) — why a fold is or is not trusted</h2>
<div id="thirds" class="plot"></div>
<h2>Per-fold counts</h2><div id="tbl"></div>
<script>
const D = __PAYLOAD__;
const rec = __REC__;
document.getElementById('rec').innerHTML = rec;
const Hs = D.HS, Us = D.US;
const selH = document.getElementById('H'), selU = document.getElementById('U');
Hs.forEach(h => selH.add(new Option('H=' + h, h)));
Us.forEach(u => selU.add(new Option('U=' + u + ' ATR', u)));
selH.value = 90; selU.value = 5;
function draw() {
  const h = +selH.value, u = +selU.value, key = 'o' + h + '_' + u;
  const yrs = D.years.map(r => r.year), rates = D.years.map(r => r[key]);
  const cl = D.years.map(r => r['c90_5']);
  Plotly.newPlot('yearly', [
    {x: yrs, y: rates, type: 'bar', name: 'open t+1 (' + key + ')'},
    {x: yrs, y: cl, type: 'scatter', mode: 'lines+markers', name: 'close t ref (H=90,U=5)'}],
    {margin: {t: 24}, yaxis: {title: 'hit rate', rangemode: 'tozero'}, legend: {orientation: 'h'}},
    {responsive: true});
  const shapes = [], ann = [];
  const rows = D.folds;
  const ytop = 1.0;
  rows.forEach((f, i) => {
    const trs = f.train_from, tre = f.train_to;
    shapes.push({type: 'rect', x0: trs, x1: tre, y0: i - 0.35, y1: i + 0.35, fillcolor: 'rgba(120,120,120,.35)', line: {width: 0}});
    shapes.push({type: 'rect', x0: f.val[0], x1: f.val[1], y0: i - 0.35, y1: i + 0.35, fillcolor: 'rgba(255,170,60,.55)', line: {width: 0}});
    shapes.push({type: 'rect', x0: f.test[0], x1: f.test[1], y0: i - 0.35, y1: i + 0.35, fillcolor: 'rgba(74,158,255,.7)', line: {width: 0}});
  });
  Plotly.newPlot('timeline', [
    {x: [null], y: [null], mode: 'markers', marker: {color: 'rgba(120,120,120,.6)'}, name: 'train'},
    {x: [null], y: [null], mode: 'markers', marker: {color: 'rgba(255,170,60,.9)'}, name: 'val'},
    {x: [null], y: [null], mode: 'markers', marker: {color: 'rgba(74,158,255,.9)'}, name: 'test'}],
    {shapes: shapes, yaxis: {tickmode: 'array', tickvals: rows.map((_, i) => i), ticktext: rows.map(f => 'fold ' + f.fold), autorange: 'reversed'},
     xaxis: {type: 'date'}, margin: {t: 24}, legend: {orientation: 'h'}}, {responsive: true});
  // thirds: rate per third per fold
  const tx = [], ty = [], tt = [];
  rows.forEach(f => f.thirds.forEach((t, j) => { tx.push('fold ' + f.fold); ty.push(t.rate); tt.push('third ' + (j + 1) + ' ' + t.from + ' to ' + t.to + ' n=' + t.n); }));
  Plotly.newPlot('thirds', [{x: tx, y: ty, type: 'bar', text: tt, hoverinfo: 'text+y', name: 'third rate (H=90,U=5 open)'}],
    {margin: {t: 24}, yaxis: {title: 'hit rate (H=90,U=5)', rangemode: 'tozero'}}, {responsive: true});
}
selH.onchange = draw; selU.onchange = draw; draw();
const tbl = '<table><tr><th>fold</th><th>train rows</th><th>train rate</th><th>val rate</th><th>test rate</th><th>test rows</th><th>test-train</th><th>third spread</th></tr>' +
  D.folds.map(f => '<tr><td>' + f.fold + '</td><td>' + f.n_train.toLocaleString() + '</td><td>' + f.rate_train.toFixed(3) + '</td><td>' +
  (f.rate_val === null ? '-' : f.rate_val.toFixed(3)) + '</td><td>' + (f.rate_test === null ? '-' : f.rate_test.toFixed(3)) + '</td><td>' + f.n_test.toLocaleString() +
  '</td><td>' + (f.test_minus_train === null ? '-' : f.test_minus_train.toFixed(3)) + '</td><td>' + (f.third_spread === null ? '-' : f.third_spread.toFixed(3)) + '</td></tr>').join('') + '</table>';
document.getElementById('tbl').innerHTML = tbl;
</script></body></html>"""

o_rates = [(r["year"], r["o90_5"]) for r in yr]
lo_y, lo_r = min(o_rates, key=lambda x: x[1])
hi_y, hi_r = max(o_rates, key=lambda x: x[1])
spreads = [(fo["fold"], fo["third_spread"]) for fo in fold_out if fo["third_spread"] is not None]
max_sp = max(spreads, key=lambda x: x[1])
drift = [(fo["fold"], fo["test_minus_train"]) for fo in fold_out if fo["test_minus_train"] is not None]
max_dr = max(drift, key=lambda x: abs(x[1]))
oc_gap = [r["c90_5"] - r["o90_5"] for r in yr]
rec_html = (
    "<b>Recommendation: keep all 10 folds (test years 2017–2026); no fold excluded by default. "
    "Per-fold survivor lists plus the ≥7/10 global rule (plan G6).</b><br>"
    f"<b>Why, from the charts:</b> (1) The base rate is regime-dependent: yearly open-entry hit rate at H=90, U=5 "
    f"runs from {lo_r:.3f} ({lo_y}) to {hi_r:.3f} ({hi_y}), so a single pooled survivor set would be dominated by a few years. "
    f"(2) Within-train stability is acceptable: the largest spread across thirds is {max_sp[1]:.3f} (fold {max_sp[0]}). "
    f"(3) Test-minus-train drift is up to {max_dr[1]:+.3f} (fold {max_dr[0]}). Both are reasons to read per-fold results, not to drop folds. "
    f"(4) Entry convention changes the rate by {min(oc_gap)*100:.1f} to {max(oc_gap)*100:.1f} pp (close minus open) at this cell, "
    "so the open(t+1) choice is small here but stays the primary as decided. "
    "<b>Flag:</b> fold 2026 is a partial test year (data ends 2026-11-20), so treat its result as provisional."
)
html = html.replace("__PAYLOAD__", json.dumps(payload))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(html.replace("__REC__", json.dumps(rec_html)))
print(f"wrote {OUT} ({os.path.getsize(OUT)/1e3:.1f} KB); years={len(yr)} folds={len(fold_out)}")
