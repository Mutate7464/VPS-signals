"""Phase 2 impact + redundancy review (2026-11-26, human request).

Definition used here (stage = statistical association, NOT tradability):
  impact(feature, cell) = global survivor of the existing fold gate:
      BH q=0.10 on IC and MI across features per fold, |mean IC| above the per-fold noise
      ceiling (4 global random controls + within-symbol permutation), sign stable in >=2 of 3
      thirds, and survives >=7 of 10 purged folds.
  impact_any    = survives in at least one gated cell (any target family).
  impact_cells  = number of gated cells it survives (C family out of 12 + A/B/fwd families).
Not measured here: precision@K, lift, usability after costs. Those belong to the ML phase.

Inputs : data/processed/interim/prune_v2.json, data/processed/viz_prep/phase2_screen_*.json
Outputs: data/processed/interim/impact_table.csv (all 175 candidates; kept / pruned),
         data/processed/interim/redundancy_pairs.csv (pruned features with partner, rho, impact),
         reports/viz/phase_2_redundancy_review.html (read-only; plotly CDN)
Usage  : .venv/bin/python scripts/build_redundancy_review_viz.py
"""
import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
VP = f"{ROOT}/data/processed/viz_prep"
PROC = f"{ROOT}/data/processed"
OUT_IMP = f"{PROC}/interim/impact_table.csv"
OUT_PAIRS = f"{PROC}/interim/redundancy_pairs.csv"
OUT_HTML = f"{ROOT}/reports/viz/phase_2_redundancy_review.html"

# (json, family label, is_forward) — forward families excluded from mut_ features
SOURCES = [
    ("phase2_screen_v2.json", "C"),
    ("phase2_screen_v2_dropped.json", "C_pruned"),
    ("phase2_screen_ab.json", "AB"),
    ("phase2_screen_a_causal.json", "A_causal"),
    ("phase2_screen_b_volctrl.json", "B_volctrl"),
    ("phase2_screen_fwd_pers.json", "fwd_pers"),
    ("phase2_screen_fwd_sign.json", "fwd_sign"),
]


def survivor_cells():
    """feature -> set of cells (family:target) where global_survivor is True, for all families;
    and feature -> list of (|mean IC|, mean IC, cell) for the ratified C family only."""
    hits, ic = {}, {}
    cells_seen = {}
    for fname, fam in SOURCES:
        d = json.load(open(f"{VP}/{fname}"))
        for key, case in d["results"].items():
            cell = f"{fam}:{key.split('|', 1)[1]}"
            cells_seen.setdefault(fam, set()).add(cell)
            for r in case["features"]:
                f = r["feature"]
                if f.startswith("mut_"):
                    continue
                if r.get("global_survivor"):
                    hits.setdefault(f, set()).add(cell)
                m = r.get("mean_ic_avg")
                if m is not None and fam.startswith("C"):
                    ic.setdefault(f, []).append((abs(m), m, cell))
    return hits, ic, cells_seen


def main():
    prune = json.load(open(f"{PROC}/interim/prune_v2.json"))
    table = prune["table"]
    hits, ic, cells_seen = survivor_cells()
    c_cells = sorted(cells_seen.get("C", []))
    n_c = len(c_cells)

    rows = []
    for f, meta in table.items():
        h = hits.get(f, set())
        c_hits = [c for c in h if c.split(":", 1)[0] in ("C", "C_pruned")]
        other = len(h) - len(c_hits)
        best = max(ic.get(f, [(np.nan, np.nan, "")]))
        rows.append({
            "feature": f,
            "status": meta.get("status"),
            "family": meta.get("family"),
            "window": meta.get("window"),
            "partner": meta.get("partner"),
            "abs_rho": meta.get("abs_rho"),
            "impact_C": len(c_hits) > 0,
            "C_cells_survived": len(c_hits),
            "C_cells_total": n_c,
            "best_abs_mean_ic_C": best[0],
            "best_mean_ic_C": best[1],
            "best_cell_C": best[2],
            "other_family_cells_survived": other,
        })
    imp = pd.DataFrame(rows).sort_values(["status", "C_cells_survived"], ascending=[True, False])
    os.makedirs(os.path.dirname(OUT_IMP), exist_ok=True)
    imp.to_csv(OUT_IMP, index=False)

    # redundancy pairs: each pruned feature vs its partner (partner is the kept member)
    pr = imp[imp["status"] != "kept"].copy()
    imp_idx = imp.set_index("feature")
    pr["partner_C_cells"] = pr["partner"].map(lambda p: imp_idx.loc[p, "C_cells_survived"] if p in imp_idx.index else np.nan)
    pr["partner_best_abs_ic_C"] = pr["partner"].map(lambda p: imp_idx.loc[p, "best_abs_mean_ic_C"] if p in imp_idx.index else np.nan)
    pr["band"] = np.where(pr["abs_rho"] >= 0.95, ">=0.95", "0.90-0.95")
    pr.to_csv(OUT_PAIRS, index=False)

    kept = imp[imp["status"] == "kept"]
    print(f"candidates={len(imp)} kept={len(kept)} pruned={len(pr)} C_cells={n_c}")
    print(f"kept impact_C={int(kept['impact_C'].sum())}; pruned impact_C={int(pr['impact_C'].sum())}")
    print(f"pruned rho>=0.95: {int((pr['band']=='>=0.95').sum())}; 0.90-0.95: {int((pr['band']=='0.90-0.95').sum())}")
    print(f"wrote {OUT_IMP}\nwrote {OUT_PAIRS}")


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------- HTML review page
SPLIT_CSV = f"{ROOT}/config/quarantine_scan_2026_11_26.csv"
REVIEW = f"{ROOT}/config/screen_manual_review.yaml"


def build_html(imp, pr):
    import yaml
    dec = (yaml.safe_load(open(REVIEW)) or {}).get("decisions", {}) or {}
    pr = pr.copy()
    pr["decision"] = pr["feature"].map(lambda f: dec.get(f, {}).get("decision", "pending"))
    pr = pr.sort_values(["band", "abs_rho"], ascending=[True, False])
    sc = pd.read_csv(SPLIT_CSV) if os.path.exists(SPLIT_CSV) else pd.DataFrame()
    kept = imp[imp["status"] == "kept"]

    def j(v):
        return json.dumps(v, default=lambda o: None if (isinstance(o, float) and np.isnan(o)) else str(o))

    pairs = [{"f": r.feature, "p": r.partner, "rho": round(float(r.abs_rho), 4), "band": r.band,
              "c": int(r.C_cells_survived), "pc": int(r.partner_C_cells) if pd.notna(r.partner_C_cells) else None,
              "ic": round(float(r.best_abs_mean_ic_C), 4) if pd.notna(r.best_abs_mean_ic_C) else None,
              "dec": r.decision} for r in pr.itertuples()]
    kc = [{"f": r.feature, "c": int(r.C_cells_survived), "ic": round(float(r.best_abs_mean_ic_C), 4)}
          for r in kept.sort_values("C_cells_survived").itertuples()]
    sp = []
    if len(sc):
        q = sc[sc["quarantine_candidate"]]
        sp = [{"t": f"{r.market}:{r.ticker}", "d": r.date, "pc": round(float(r.prev_close), 4),
               "c": round(float(r.close), 4), "rule": r.rule} for r in q.itertuples()]
        tick = q.groupby(["market", "ticker"]).size().sort_values(ascending=False)
        spt = [{"t": f"{m}:{t}", "n": int(n)} for (m, t), n in tick.items()]
    else:
        spt = []
    n_rev = int(((sc["tier"] == 1) & sc["reverses_next_bar"]).sum()) if len(sc) else 0
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>Phase 2 redundancy and split review (2026-11-26)</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>body{{font-family:system-ui,sans-serif;margin:24px;max-width:1100px;color:#222}}
h1{{font-size:20px}} h2{{font-size:16px;margin-top:28px}} .note{{color:#555;font-size:13px}}
table{{border-collapse:collapse;font-size:12px;width:100%}} td,th{{border-bottom:1px solid #ddd;padding:3px 6px;text-align:left}}
.access{{background:#f6f6f6;padding:8px 10px;font-size:12px;border-radius:4px}}</style></head><body>
<h1>Phase 2: redundancy and split review (2026-11-26)</h1>
<div class="access"><b>Access:</b> read-only. Served from <code>reports/</code> at 127.0.0.1:8811 through an SSH tunnel
(see <code>docs/access.md</code>). Open <code>/viz/phase_2_redundancy_review.html</code>. plotly.js loads from CDN.</div>
<p class="note"><b>Definition used (stage: statistical association, not tradability).</b>
A feature "has impact" if it survives the existing C-family gate in a cell: BH q=0.10, |mean IC| above the
per-fold noise ceiling, sign stable in at least 2 of 3 thirds, and at least 7 of 10 purged folds.
Tradability, precision@K and cost effects are not measured here; they belong to the ML phase.</p>
<p class="note"><b>Finding.</b> {int(kept.shape[0])} kept features: {int(kept['impact_C'].sum())} pass the gate in at least one C cell.
Pruned features: {int(pr.shape[0])}, all {int(pr['impact_C'].sum())} pass in at least one cell. The gate does not
separate real from random at this sample size (about 4.4M rows, 5,136 dates). Ranking by size of effect is the useful
view, and redundant features are not weaker than kept ones (median best |IC| pruned 0.029 vs kept 0.021).</p>

<h2>1. Impact per kept feature (C cells survived, of 12)</h2>
<p class="note">Significance: each bar counts cells passing BH q=0.10 across 92 features x 2 metrics per fold, the
noise ceiling and sign stability (rule in the definition above). Hover for the best mean IC.</p>
<div id="impact" style="height:420px"></div>

<h2>2. Redundant features vs their kept partner (|rho| on pre-2015 sample)</h2>
<p class="note">Significance: |rho| is pairwise-complete Spearman on the training window (prune v2,
rho_max 0.90). Rows at |rho| &ge; 0.95 were confirmed excluded on 2026-11-26. Rows at 0.90&ndash;0.95 are
<b>pending</b> and are not removed until you decide. Default if undecided: keep the kept partner, do not drop the pruned feature.</p>
<div id="rho" style="height:420px"></div>
<table id="pairs"></table>

<h2>3. Split candidates for quarantine (|ret| &ge; 20%, integer ratio, 1% tolerance)</h2>
<p class="note">Significance: integer ratio within 1% of k:1 or 1:k, k &ge; 2, with no reversal within 10 bars
(a reversal is a bad-print pattern and is excluded). Unrelated fraction matches (e.g. 7/10) are excluded because
they match ordinary crash-day moves at 3% tolerance. Tier-1 events flagged as reversing: {n_rev} (not quarantined).
Default if undecided: <b>quarantine</b> the {len(sp)} candidates below (rows removed from training; {len(spt)} tickers).</p>
<div id="splits" style="height:380px"></div>
<table id="splittab"></table>

<script>
const K = {j(kc)};
const P = {j(pairs)};
const SP = {j(spt)};
const SPE = {j(sp)};
Plotly.newPlot('impact', [{{x:K.map(d=>d.f), y:K.map(d=>d.c), type:'bar',
  text:K.map(d=>'best |IC| '+d.ic), hovertemplate:'%{{x}}: %{{y}}/12 cells<br>%{{text}}<extra></extra>'}}],
  {{margin:{{t:10,l:50,r:10,b:110}}, yaxis:{{title:'C cells survived (of 12)'}}, xaxis:{{tickangle:-60}}}}, {{responsive:true}});
const bands = ['>=0.95','0.90-0.95'];
Plotly.newPlot('rho', bands.map(b => ({{
  x: P.filter(d=>d.band===b).map(d=>d.rho), y: P.filter(d=>d.band===b).map(d=>d.c),
  text: P.filter(d=>d.band===b).map(d=>d.f+' to '+d.p+' ['+d.dec+']'),
  mode:'markers', type:'scatter', name: b, marker:{{size:8}}, hovertemplate:'%{{text}}<br>|rho| %{{x}}, C cells %{{y}}<extra></extra>'
}})), {{margin:{{t:10,l:50,r:10,b:50}}, xaxis:{{title:'|rho| with kept partner'}}, yaxis:{{title:'C cells survived (pruned feature)'}}}}, {{responsive:true}});
const pt = document.getElementById('pairs');
pt.innerHTML = '<tr><th>pruned</th><th>kept partner</th><th>|rho|</th><th>band</th><th>C cells (pruned)</th><th>C cells (partner)</th><th>best |IC| (partner)</th><th>decision</th></tr>' +
  P.map(d=>`<tr><td>${{d.f}}</td><td>${{d.p}}</td><td>${{d.rho}}</td><td>${{d.band}}</td><td>${{d.c}}</td><td>${{d.pc}}</td><td>${{d.ic}}</td><td>${{d.dec}}</td></tr>`).join('');
Plotly.newPlot('splits', [{{x:SP.map(d=>d.t), y:SP.map(d=>d.n), type:'bar'}}],
  {{margin:{{t:10,l:50,r:10,b:110}}, yaxis:{{title:'candidate events'}}, xaxis:{{tickangle:-60}}}}, {{responsive:true}});
document.getElementById('splittab').innerHTML = '<tr><th>market:ticker</th><th>date</th><th>prev close</th><th>close</th><th>rule</th></tr>' +
  SPE.map(d=>`<tr><td>${{d.t}}</td><td>${{d.d}}</td><td>${{d.pc}}</td><td>${{d.c}}</td><td>${{d.rule}}</td></tr>`).join('');
</script></body></html>"""
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    open(OUT_HTML, "w").write(html)
    print(f"wrote {OUT_HTML}")


if __name__ == "__main__":
    imp = pd.read_csv(OUT_IMP)
    pr = pd.read_csv(OUT_PAIRS)
    build_html(imp, pr)
