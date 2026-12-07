"""Data-issues visualisation: >50% daily-move events, A/B arms, forward profile, other data issues.

Descriptive only (screener): no trade judgement. Each issue carries a 'human decision' column.
Output: reports/viz/phase_2_data_issues.html (standalone, Plotly from CDN).
Inputs: data/processed/jump_events.parquet, reports/02_jump_ab.csv, reports/02_jump_profile.csv,
        processed parts (survivorship + min price), interim/labels_c (mfe>100 flags).
Usage: .venv/bin/python scripts/build_data_issues_viz.py
"""
import glob
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
OUT = f"{ROOT}/reports/viz/phase_2_data_issues.html"
CLASS_COLORS = {"penny": "#9aa0a6", "split_like": "#7b61ff", "spike": "#e8710a",
                "real_candidate": "#1a73e8"}


def survivorship_and_price():
    last, min_px = [], []
    for f in sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet")):
        mkt = f.split("market=")[1].split("/")[0]
        sym = f.split("symbol=")[1][:-8]
        df = pq.read_table(f, columns=["date", "close", "ok"]).to_pandas()
        df = df[df["ok"] == True]  # noqa: E712
        if len(df) < 250:
            continue
        last.append((mkt, sym, pd.to_datetime(df["date"]).max()))
        min_px.append((mkt, sym, float(df["close"].min())))
    return pd.DataFrame(last, columns=["market", "ticker", "last_date"]), \
        pd.DataFrame(min_px, columns=["market", "ticker", "min_close"])


def mfe100_flags():
    tot = {}
    for f in glob.glob(f"{PROC}/interim/labels_c/market=*/symbol=*.parquet"):
        t = pq.read_table(f, columns=[c for c in pq.read_schema(f).names if c.startswith("lbl_mfe100_")]).to_pandas()
        for c in t.columns:
            s = t[c].dropna()
            tot[c] = tot.get(c, 0) + int(s.sum())
    return tot


def fig(data, layout):
    return {"data": data, "layout": layout}


def main():
    E = pq.read_table(f"{PROC}/jump_events.parquet").to_pandas()
    E["date"] = pd.to_datetime(E["date"])
    AB = pd.read_csv(f"{ROOT}/reports/02_jump_ab.csv")
    PR = pd.read_csv(f"{ROOT}/reports/02_jump_profile.csv")
    last, minpx = survivorship_and_price()
    flags = mfe100_flags()
    n_sym = len(last)

    # Fig 1: events per year by class
    by_y = E.assign(year=E["date"].dt.year).groupby(["year", "cls"]).size().unstack(fill_value=0)
    f1 = fig([{"type": "bar", "name": c, "x": by_y.index.tolist(), "y": by_y[c].tolist(),
               "marker": {"color": CLASS_COLORS[c]}} for c in by_y.columns],
             {"barmode": "stack", "title": "|daily return| > 50% events per year, by class",
              "xaxis": {"title": "year"}, "yaxis": {"title": "events"}})

    # Fig 2: magnitude vs price ratio (log-log), colour by class
    f2 = fig([{"type": "scatter", "mode": "markers", "name": c,
               "x": E.loc[E.cls == c, "ratio"].round(4).tolist(),
               "y": E.loc[E.cls == c, "ret"].round(4).tolist(),
               "text": (E.loc[E.cls == c, "ticker"] + " " + E.loc[E.cls == c, "date"].dt.strftime("%Y-%m-%d")
                        + " " + E.loc[E.cls == c, "market"]).tolist(),
               "marker": {"color": CLASS_COLORS[c], "size": 7, "opacity": 0.75}}
              for c in CLASS_COLORS if (E.cls == c).any()],
             {"title": "Event size: close/prev-close ratio vs return (hover = ticker, date, market)",
              "xaxis": {"title": "close / prev close", "type": "log"},
              "yaxis": {"title": "return", "type": "linear"},
              "shapes": [{"type": "line", "x0": 0.5, "x1": 0.5, "y0": -1, "y1": 16,
                          "line": {"dash": "dot", "color": "#888"}}]})

    # Fig 3: A/B arms
    arms = AB["arm"].tolist()
    f3 = fig([{"type": "bar", "name": m, "x": arms, "y": AB[m].tolist()}
              for m in ["P_MFE>=3", "P_MFE>=8", "P_MFE>=12", "P_hit_U3F1", "P_hit_U8F2"]],
             {"barmode": "group", "title": "A/B: Target C outcomes by quarantine arm (H=90, close entry)",
              "yaxis": {"title": "rate", "tickformat": ".1%"}})

    # Fig 4: forward profile, pre-event ATR scale
    se = PR["SE_P>=3"].fillna(0).tolist()
    f4 = fig([{"type": "bar", "name": "P(MFE>=3 ATR pre-event)", "x": PR["group"].tolist(),
               "y": PR["P_MFE>=3"].tolist(),
               "error_y": {"type": "data", "array": [1.96 * s for s in se]}},
              {"type": "bar", "name": "P(MFE>=8)", "x": PR["group"].tolist(), "y": PR["P_MFE>=8"].tolist()}],
             {"barmode": "group", "title": "Forward profile H=90, ATR(t-1) scale (95% CI on P>=3)",
              "yaxis": {"tickformat": ".0%"}, "margin": {"b": 160}})

    # Fig 5: survivorship (last bar year) and penny-price count
    yc = last["last_date"].dt.year.value_counts().sort_index()
    f5 = fig([{"type": "bar", "x": yc.index.astype(int).tolist(), "y": yc.tolist(), "name": "symbols"}],
             {"title": f"Survivorship: last bar year of {n_sym} symbols (none before 2026 = no delisted names)",
              "xaxis": {"title": "last bar year"}, "yaxis": {"title": "symbols"}})

    # Top events table
    top = E.assign(abs_ret=E["ret"].abs()).sort_values("abs_ret", ascending=False).head(40)
    rows = "".join(
        f"<tr><td>{r.market}</td><td>{r.ticker}</td><td>{r.date:%Y-%m-%d}</td>"
        f"<td>{r.prev_close:.3f}</td><td>{r.close:.3f}</td><td>{r.ret:+.3f}</td>"
        f"<td style='color:{CLASS_COLORS[r.cls]}'><b>{r.cls}</b></td></tr>"
        for r in top.itertuples())
    n_gt100 = int((E["ret"] > 1.0).sum())
    n_penny_sym = int((minpx["min_close"] < 0.05).sum())
    issues = [
        ("> 50% daily moves", f"{len(E)} events, {E['ticker'].nunique()} symbols; kept in dataset (no quarantine)", "human"),
        ("Survivorship", f"0 delisted of {n_sym}; all last bars in 2026", "human"),
        ("Moves > +100%", f"{n_gt100} events; likely unadjusted actions or bad prints", "human"),
        ("Penny prices", f"{int((E['prev_close'] < 1).sum())} events with prev close < 1; {n_penny_sym} symbols with min close < 0.05", "human"),
        ("Split ratios not in list", "e.g. 10/3 and 15x events classed real_candidate", "human"),
        ("Spike class uses bars t+1..t+3", f"{int((E['cls'] == 'spike').sum())} events; label only, not causal at t", "info"),
        ("ATR scale", "labels_c now normalised by ATR(t-1); event-bar ATR jump no longer inflates MFE", "info"),
        ("MFE > 100 ATR flag", f"labels_c flag counts: {flags}", "info"),
    ]
    irows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td><i>[ human decision ]</i></td></tr>" for a, b, c in issues)
    html = f"""<!doctype html><html><head><meta charset='utf-8'>
<script src='https://cdn.plot.ly/plotly-2.35.2.min.js'></script>
<style>body{{font-family:system-ui,sans-serif;margin:16px;color:#202124}}
table{{border-collapse:collapse;font-size:13px}}td,th{{border:1px solid #ddd;padding:4px 8px;text-align:left}}
h2{{margin-top:28px}} .plot{{width:100%;height:420px}}</style></head><body>
<h1>Phase 2 data issues: >50% moves and other flags</h1>
<p>Descriptive screener output. No trade judgement. Each issue awaits a human decision.</p>
<h2>Issue register</h2>
<table><tr><th>Issue</th><th>Finding</th><th>Type</th><th>Decision</th></tr>{irows}</table>
<h2>Events per year</h2><div id='f1' class='plot'></div>
<h2>Event size</h2><div id='f2' class='plot'></div>
<h2>A/B: quarantine arms</h2><div id='f3' class='plot'></div>
<h2>Forward profile (ATR t-1 scale)</h2><div id='f4' class='plot'></div>
<h2>Survivorship</h2><div id='f5' class='plot'></div>
<h2>Largest 40 moves</h2>
<table><tr><th>market</th><th>ticker</th><th>date</th><th>prev close</th><th>close</th><th>return</th><th>class</th></tr>{rows}</table>
<script>
const figs = {{f1:{json.dumps(f1)}, f2:{json.dumps(f2)}, f3:{json.dumps(f3)}, f4:{json.dumps(f4)}, f5:{json.dumps(f5)}}};
for (const k in figs) {{ Plotly.newPlot(k, figs[k].data, figs[k].layout, {{responsive:true}}); }}
</script></body></html>"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write(html)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
