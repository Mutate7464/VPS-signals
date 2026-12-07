"""HTML writers for the Phase 1 spec dashboards (reads the dict built by phase1_dashboard_build.py)."""
import json
import os

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
VIZ = f"{ROOT}/reports/viz"
PLOTLY = "https://cdn.plot.ly/plotly-2.35.2.min.js"

DASH_JS = r"""
const D = __DATA__;
const $ = id => document.getElementById(id);
const fill = (sel, items) => { sel.innerHTML = ''; items.forEach(([v, l]) => { const o = document.createElement('option'); o.value = v; o.text = l; sel.appendChild(o); }); };
const H = $('selH'), SC = $('selSc'), MK = $('selMk'), RG = $('selRg'), LQ = $('selLq');
fill(H, D.H.map(h => [h, h + ' bars'])); fill(SC, [['pct', '% change'], ['atr', 'ATR multiples'], ['yz', 'YZ-20 multiples']]);
fill(MK, [['Both', 'USD + CAD'], ['USD', 'USD'], ['CAD', 'CAD']]); fill(RG, D.regs.map(r => [r, D.reg_label[r]]));
fill(LQ, D.liqs.map(l => [l, D.liq_label[l]])); H.value = 21; SC.value = 'atr'; MK.value = 'Both'; RG.value = 'all'; LQ.value = 'all';
const sel = () => ({ h: +H.value, sc: SC.value, mk: MK.value, rg: RG.value, lq: LQ.value });
const kq = (h, sc, mk, rg, lq) => `${h}|${sc}|${mk}|${rg}|${lq}`;
const fmt = v => (v === null || v === undefined) ? 'n/a' : (Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(2));
const LAY = { margin: { t: 40, r: 20, b: 50, l: 60 }, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
              font: { color: getComputedStyle(document.body).color || '#ccc' }, legend: { orientation: 'h', y: -0.2 } };
const CFG = { responsive: true, displaylogo: false };

function p1() {
  const s = sel(); const k = kq(s.h, s.sc, s.mk, s.rg, s.lq); const h = D.hist[k];
  const e = D.edges[`${s.h}|${s.sc}`]; const cx = e.slice(0, -1).map((v, i) => (v + e[i + 1]) / 2);
  const q = D.q[k];
  const shapes = [];
  const band = (arr, fillc, a, b) => { if (arr && arr[a] !== null && arr[b] !== null) shapes.push({ type: 'rect', xref: 'x', yref: 'paper', x0: arr[a], x1: arr[b], y0: 0, y1: 1, fillcolor: fillc, line: { width: 0 }, layer: 'below' }); };
  band(q.mfe, 'rgba(46,158,91,0.22)', 1, 3); band(q.mfe, 'rgba(46,158,91,0.09)', 0, 4);
  band(q.mae, 'rgba(192,57,43,0.22)', 1, 3); band(q.mae, 'rgba(192,57,43,0.09)', 0, 4);
  const ann = [];
  const lab = (arr, i, txt, col) => { if (arr && arr[i] !== null) ann.push({ x: arr[i], y: 1, yref: 'paper', text: txt + ' ' + fmt(arr[i]), showarrow: false, yanchor: 'bottom', font: { size: 10, color: col } }); };
  lab(q.mfe, 2, 'MFE P50', '#2e9e5b'); lab(q.mae, 2, 'MAE P50', '#c0392b');
  const tr = [
    { x: cx, y: h.mfe, type: 'bar', name: 'MFE (upside)', marker: { color: '#2e9e5b' } },
    { x: cx, y: h.mae, type: 'bar', name: 'MAE (downside, shown +)', marker: { color: '#c0392b' }, opacity: 0.55 }];
  Plotly.react('p1', tr, Object.assign({}, LAY, { title: `Excursion histogram — H=${s.h}, ${s.sc}, ${s.mk}, ${D.reg_label[s.rg]}, ${D.liq_label[s.lq]}`,
    barmode: 'overlay', shapes, annotations: ann, xaxis: { title: s.sc === 'pct' ? '%' : (s.sc === 'atr' ? 'ATR multiples' : 'YZ-20 multiples') },
    yaxis: { title: `count (n_mfe=${h.n_mfe.toLocaleString()}, n_mae=${h.n_mae.toLocaleString()})` } }), CFG);
  $('p1note').textContent = `Shading: green = MFE P25–P75 (dark) and P12.5–P87.5 (light); red = MAE P25–P75 and P12.5–P87.5. ` +
    `Quantiles: MFE ${(q.mfe || []).map(fmt).join(' / ')} · MAE ${(q.mae || []).map(fmt).join(' / ')} (P12.5/25/50/75/87.5).`;
}

function p2() {
  const s = sel(); const traces = []; const names = ['P12.5', 'P25', 'P50', 'P75', 'P87.5'];
  const series = (metric, kk) => D.H.map(hh => { const v = D.q[kq(hh, kk, s.mk, s.rg, s.lq)]; return v && v[metric] ? v[metric] : null; });
  const cols = { mfe: '#2e9e5b', mae: '#c0392b', mbp: '#7d3c98' };
  ['mfe', 'mae'].forEach(m => names.forEach((nm, i) => {
    traces.push({ x: D.H, y: series(m, s.sc).map(a => a ? a[i] : null), type: 'scatter', mode: 'lines+markers',
      name: `${m === 'mfe' ? 'MFE' : 'MAE(+)'} ${nm}`, line: { color: cols[m], dash: i === 2 ? 'solid' : 'dot', width: i === 2 ? 3 : 1.2 }, marker: { size: 4 } });
  }));
  // MAE before peak: ATR units for all scales (entry-based)
  names.forEach((nm, i) => traces.push({ x: D.H, y: series('mbp', 'atr').map(a => a ? a[i] : null), type: 'scatter', mode: 'lines',
    name: `MAE-before-peak ${nm} (ATR)`, line: { color: cols.mbp, dash: i === 2 ? 'solid' : 'dash', width: i === 2 ? 2.5 : 1 } }));
  Plotly.react('p2', traces, Object.assign({}, LAY, { title: `Horizon scaling — ${s.sc} units, ${s.mk}, ${D.reg_label[s.rg]}, ${D.liq_label[s.lq]}`,
    xaxis: { title: 'horizon H (bars)', type: 'log', tickvals: D.H, ticktext: D.H.map(String) },
    yaxis: { title: s.sc === 'pct' ? '%' : 'multiples', zeroline: true }, legend: { font: { size: 9 } } }), CFG);
}

function p3() {
  const s = sel(); const d = D.dur[`${s.h}|${s.mk}|${s.rg}|${s.lq}`];
  const k = d.peak.map((_, i) => i + 1); const tot = d.peak.reduce((a, b) => a + b, 0) || 1; const totb = d.bottom.reduce((a, b) => a + b, 0) || 1;
  const bp = d.peak[d.peak.length - 1] / tot; const bb = d.bottom[d.bottom.length - 1] / totb;
  Plotly.react('p3', [
    { x: k, y: d.peak.map(v => v / tot), type: 'bar', name: 'Bars_to_Peak share', marker: { color: '#2e9e5b' } },
    { x: k, y: d.bottom.map(v => v / totb), type: 'bar', name: 'Bars_to_Bottom share', marker: { color: '#c0392b' }, opacity: 0.6 }],
    Object.assign({}, LAY, { barmode: 'group', title: `Duration pile-up — H=${s.h}: boundary (bar H) share peak ${(bp * 100).toFixed(1)}% · bottom ${(bb * 100).toFixed(1)}%`,
      xaxis: { title: 'bar index k (1..H)' }, yaxis: { title: 'share of entries', tickformat: '.1%' } }), CFG);
}

function p4() {
  const s = sel(); const hm = D.heat[`${s.h}|${s.rg}`];
  const xs = hm.x.length ? hm.x.slice(0, -1).map((v, i) => (v + hm.x[i + 1]) / 2) : [];
  const ys = hm.y.length ? hm.y.slice(0, -1).map((v, i) => (v + hm.y[i + 1]) / 2) : [];
  Plotly.react('p4a', [{ x: xs, y: ys, z: hm.z, type: 'heatmap', colorscale: 'Viridis', colorbar: { title: 'count' } }],
    Object.assign({}, LAY, { title: `Vel_ATR vs Path_Efficiency density — H=${s.h}, ${D.reg_label[s.rg]} (Both mkt, all liq)`,
      xaxis: { title: 'Vel_ATR = MFE_ATR / Bars_to_Peak' }, yaxis: { title: 'Path efficiency (Kaufman ER)', range: [0, 1] } }), CFG);
  const traces = D.regs.map(r => { const v = D.viol[`${s.h}|${r}`]; return { y: v.vel, type: 'violin', name: r, box: { visible: true }, meanline: { visible: true }, points: false }; });
  Plotly.react('p4b', traces, Object.assign({}, LAY, { title: `Vel_ATR by regime — H=${s.h} (≤300 sampled per regime)`,
    yaxis: { title: 'Vel_ATR' }, showlegend: false }), CFG);
}

function render() { p1(); p2(); p3(); p4(); }
[H, SC, MK, RG, LQ].forEach(el => el.addEventListener('change', render));
render();
"""

CANDLE_JS = r"""
const E = __DATA__;
const $ = id => document.getElementById(id);
const epSel = $('selEp'), hSel = $('selH'), r3 = $('chkR3'), r5 = $('chkR5');
E.forEach((e, i) => { const o = document.createElement('option'); o.value = i; o.text = e.label; epSel.appendChild(o); });
[5, 13, 34, 89, 250].forEach(h => { const o = document.createElement('option'); o.value = h; o.text = `overlay H=${h}`; hSel.appendChild(o); });
hSel.value = 34; r3.checked = true; r5.checked = false;
const PRE = 120;
const LAY = { margin: { t: 40, r: 20, b: 40, l: 70 }, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)', showlegend: true, legend: { orientation: 'h', y: -0.08, font: { size: 10 } },
  xaxis: { rangeslider: { visible: false }, type: 'category', nticks: 12 }, xaxis2: { type: 'category', matches: 'x', showticklabels: false },
  xaxis3: { type: 'category', matches: 'x', showticklabels: false },
  yaxis: { domain: [0.36, 1], title: 'price' }, yaxis2: { domain: [0.2, 0.33], title: 'volume' }, yaxis3: { domain: [0, 0.17], title: 'RVOL20' } };
function render() {
  const e = E[+epSel.value]; const b = e.bars; const dates = b.date; const hh = +hSel.value;
  const m = e.marks.find(x => x.H === hh);
  const tr = [
    { x: dates, open: b.o, high: b.h, low: b.l, close: b.c, type: 'candlestick', name: `${e.ticker} OHLC`, xaxis: 'x', yaxis: 'y', increasing: { line: { color: '#2e9e5b' } }, decreasing: { line: { color: '#c0392b' } } },
    { x: dates, y: b.v, type: 'bar', name: 'volume', xaxis: 'x2', yaxis: 'y2', marker: { color: 'rgba(120,120,120,0.5)' } },
    { x: dates, y: b.rvol, type: 'scatter', mode: 'lines', name: 'RVOL20', xaxis: 'x3', yaxis: 'y3', line: { color: '#2d6cdf' } }];
  const a = dates[PRE];
  if (m) {
    const pk = dates[PRE + m.peak_rel], bt = dates[PRE + m.bottom_rel];
    tr.push({ x: [a, pk], y: [m.close_t, m.peak_price], mode: 'lines+markers', name: `H=${hh} t→Peak (${m.peak_rel} bars)`, line: { color: '#2e9e5b', dash: 'dash' } });
    tr.push({ x: [a, bt], y: [m.close_t, m.bottom_price], mode: 'lines+markers', name: `H=${hh} t→Bottom (${m.bottom_rel} bars)`, line: { color: '#c0392b', dash: 'dash' } });
  }
  if (e.floor21 !== null) tr.push({ x: [dates[0], dates[dates.length - 1]], y: [e.floor21, e.floor21], mode: 'lines', name: 'MAE-before-Peak floor (H=21)', line: { color: '#7d3c98', dash: 'dot' } });
  const pv = (R, col, sym) => {
    if (!(R === 3 ? r3.checked : r5.checked)) return;
    const p = e.pivots[`R${R}`];
    const hiX = p.hi_loc.map(r => dates[PRE + r]).filter(Boolean), hiY = p.hi_loc.filter(r => PRE + r >= 0 && PRE + r < dates.length).map(r => b.h[PRE + r]);
    const loX = p.lo_loc.map(r => dates[PRE + r]).filter(Boolean), loY = p.lo_loc.filter(r => PRE + r >= 0 && PRE + r < dates.length).map(r => b.l[PRE + r]);
    tr.push({ x: hiX, y: hiY, mode: 'markers', name: `R=${R} pivot high (location)`, marker: { color: col, symbol: 'triangle-down', size: 9 }, xaxis: 'x', yaxis: 'y' });
    tr.push({ x: loX, y: loY, mode: 'markers', name: `R=${R} pivot low (location)`, marker: { color: col, symbol: 'triangle-up', size: 9 }, xaxis: 'x', yaxis: 'y' });
    const cx = p.hi_conf.map(r => dates[PRE + r - R]).filter(Boolean);
    tr.push({ x: p.hi_conf.filter(r => PRE + r < dates.length).map(r => dates[PRE + r]), y: p.hi_conf.filter(r => PRE + r < dates.length).map(r => b.h[PRE + r - R]), mode: 'markers', name: `R=${R} confirmed high (bar t+R)`, marker: { color: col, symbol: 'circle-open', size: 8 } });
    tr.push({ x: p.lo_conf.filter(r => PRE + r < dates.length).map(r => dates[PRE + r]), y: p.lo_conf.filter(r => PRE + r < dates.length).map(r => b.l[PRE + r - R]), mode: 'markers', name: `R=${R} confirmed low (bar t+R)`, marker: { color: col, symbol: 'circle-open', size: 8 } });
  }
  pv(3, '#e67e22', 'x'); pv(5, '#16a085', 'x');
  const ttl = `${e.ticker} (${e.market}) — ${e.label} — anchor ${e.anchor_date} · mfe_atr21=${e.mfe_atr_21.toFixed(2)} · mae_before_peak21=${e.mae_before_peak_atr_21.toFixed(2)} · giveback21=${(e.close_giveback_21 ?? NaN).toFixed(2)} · gap_share21=${e.gap_share_21.toFixed(3)} · path_eff21=${e.path_eff_21.toFixed(3)}`;
  Plotly.react('pc', tr, Object.assign({}, LAY, { title: { text: ttl, font: { size: 12 } } }), { responsive: true, displaylogo: false });
}
[epSel, hSel].forEach(el => el.addEventListener('change', render));
[r3, r5].forEach(el => el.addEventListener('change', render));
render();
"""

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<script src="{cdn}"></script>
<style>
 body {{ font-family: system-ui, sans-serif; margin: 12px; background: #fafafa; color: #222; }}
 .ctl {{ display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 8px; align-items: center; font-size: 13px; }}
 select {{ padding: 3px; }}
 .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
 .card {{ background: #fff; border: 1px solid #ddd; border-radius: 6px; padding: 4px; }}
 .note {{ font-size: 12px; color: #555; padding: 4px 6px; }}
 @media (max-width: 900px) {{ .grid {{ grid-template-columns: 1fr; }} }}
</style></head><body>
{body}
<script>{js}</script></body></html>"""


def write_html(D):
    os.makedirs(VIZ, exist_ok=True)
    dash_body = """
<h3 style="margin:4px 0">Phase 1 — target EDA (spec dashboard)</h3>
<div class="ctl">
 <label>Horizon H <select id="selH"></select></label>
 <label>Scale <select id="selSc"></select></label>
 <label>Market <select id="selMk"></select></label>
 <label>Regime <select id="selRg"></select></label>
 <label>Liquidity <select id="selLq"></select></label>
</div>
<div class="grid">
 <div class="card"><div id="p1" style="height:420px"></div><div class="note" id="p1note"></div></div>
 <div class="card"><div id="p2" style="height:420px"></div></div>
 <div class="card"><div id="p3" style="height:380px"></div></div>
 <div class="card"><div id="p4a" style="height:380px"></div></div>
 <div class="card" style="grid-column: 1 / -1"><div id="p4b" style="height:380px"></div></div>
</div>
<div class="note">Source: data/processed/excursions_ext.parquet (43,608,182 rows). Liquidity = causal cross-sectional rank of trailing 63-bar dollar volume within market/date. Regime cut points (vol terciles) are full-sample quantiles: EDA labels, not causal thresholds. Quantiles from a 200k sample per cell; histograms are exact.</div>
"""
    dash = PAGE.format(title="Phase 1 — target EDA dashboard", cdn=PLOTLY, body=dash_body,
                       js=DASH_JS.replace("__DATA__", json.dumps({k: v for k, v in D.items() if k != "episodes"},
                                                                   separators=(",", ":"))))
    with open(f"{VIZ}/phase_1_dashboard.html", "w") as f:
        f.write(dash)

    cbody = """
<h3 style="margin:4px 0">Phase 1 — candlestick extrema inspector (5 episode types)</h3>
<div class="ctl">
 <label>Episode <select id="selEp"></select></label>
 <label>Overlay <select id="selH"></select></label>
 <label><input type="checkbox" id="chkR3"> R=3 pivots</label>
 <label><input type="checkbox" id="chkR5"> R=5 pivots</label>
</div>
<div class="card"><div id="pc" style="height:720px"></div></div>
<div class="note">Window: 120 bars before anchor t, 260 after. Pivots: location markers (triangles) at the pivot bar; open circles at the confirmation bar t+R (causal). Episodes are chosen by the rules in src/phase1_dashboard_build.py (H=21). RVOL20 = Volume / SMA20(Volume).</div>
"""
    cand = PAGE.format(title="Phase 1 — candlestick extrema", cdn=PLOTLY, body=cbody,
                       js=CANDLE_JS.replace("__DATA__", json.dumps(D["episodes"], separators=(",", ":"))))
    with open(f"{VIZ}/phase_1_candles_extrema.html", "w") as f:
        f.write(cand)
    print("wrote", f"{VIZ}/phase_1_dashboard.html", os.path.getsize(f"{VIZ}/phase_1_dashboard.html"))
    print("wrote", f"{VIZ}/phase_1_candles_extrema.html", os.path.getsize(f"{VIZ}/phase_1_candles_extrema.html"))
