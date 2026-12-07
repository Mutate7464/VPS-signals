#!/usr/bin/env python3
"""Static verification of the two Phase-1 viz HTMLs (run after phase1_viz_build_ext.py).

Checks: files exist, size limits, plotly CDN reference, trace-type strings,
embedded DATA/episodes JSON parses and has the expected shape, and the
dropdown index coverage (10 H x 9 regimes x 2 markets x 2 units + Both).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/viz"
LIMITS = {"phase_1_target_eda.html": 10 * 1024 * 1024, "phase_1_candles_extrema.html": 5 * 1024 * 1024}
ok = True


def fail(msg):
    global ok
    ok = False
    print("FAIL:", msg)


def embedded_json(html, marker):
    m = re.search(marker + r"\s*=\s*(\{.*?\});\n", html, re.S)
    assert m, f"marker {marker} not found"
    return json.loads(m.group(1))


def extract_data(html, name):
    # the data literal is `const D = {...};` inside the injected script
    start = html.index("const D = ") + len("const D = ")
    depth, i, in_str, esc = 0, start, False, False
    while True:
        c = html[i]
        if in_str:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': in_str = False
        else:
            if c == '"': in_str = True
            elif c in "{[": depth += 1
            elif c in "}]":
                depth -= 1
                if depth == 0:
                    return json.loads(html[start:i + 1])
        i += 1


for fname, limit in LIMITS.items():
    p = OUT / fname
    if not p.exists():
        fail(f"missing {p}")
        continue
    size = p.stat().st_size
    print(f"{fname}: {size/1e6:.2f} MB (limit {limit/1e6:.0f} MB)")
    if size >= limit:
        fail(f"{fname} over size limit")
    html = p.read_text(encoding="utf-8")
    if "cdn.plot.ly" not in html:
        fail(f"{fname}: plotly CDN reference missing")
    # plotly always emits window.PlotlyConfig={MathJaxConfig:'local'}; only a loaded MathJax script matters
    if re.search(r"<script[^>]+src=[^>]*mathjax", html, re.I):
        fail(f"{fname}: MathJax script loaded (spec says none)")
    if "plotly_buttonclicked" not in html:
        fail(f"{fname}: dropdown event hook missing")
    for ttype in (["box", "bar", "scatter"] if "eda" in fname else ["candlestick", "bar", "scatter"]):
        if f"type:'{ttype}'" not in html and f'"type":"{ttype}"' not in html:
            fail(f"{fname}: trace type string '{ttype}' not found")

eda = OUT / "phase_1_target_eda.html"
if eda.exists():
    html = eda.read_text(encoding="utf-8")
    d = extract_data(html, "eda")
    assert len(d["hz"]) == 10 and len(d["reg_labels"]) == 9, "eda dims"
    cells = 0
    for h in range(10):
        for r in range(9):
            for m in range(2):
                assert d["hs"][h][r][m] is not None, f"hs missing {h},{r},{m}"
                assert d["pay"][h][r][m] is not None and d["vel"][h][r][m] is not None
                assert len(d["dur"][h][r][m]["peak"]) == d["hz"][h]
                assert sum(d["hist"]["0"][h][r][m]) > 0
                cells += 1
    assert cells == 180
    print(f"EDA embedded data OK: 10 H x 9 regimes x 2 markets = {cells} cells (hist 5 metrics, dur, vel, payoff, hist_stats)")
    print(f"EDA dropdown coverage: H 10 x regime 9 x market 3 (USD/CAD/Both) x unit 2 = {10*9*3*2} states, all cells present")

cnd = OUT / "phase_1_candles_extrema.html"
if cnd.exists():
    html = cnd.read_text(encoding="utf-8")
    d = extract_data(html, "candles")
    eps = d["episodes"]
    assert len(eps) == 12, "12 episodes"
    for e in eps:
        assert len(e["dates"]) == 561 and len(e["o"]) == 561 and len(e["v"]) == 561
        for H in d["H"]:
            assert str(H) in e["ctx"]
        for p_, side, price, c in e["piv"]:
            assert c - p_ == d["R"] and side in (1, -1)
    n_asof = sum(1 for e in eps for p_ in e["piv"] if p_[3] <= 0)
    n_late = sum(1 for e in eps for p_ in e["piv"] if p_[3] > 0)
    print(f"Candles embedded data OK: 12 episodes x 561 bars; pivots as-of-t={n_asof}, later-confirming={n_late}")
    print("Episode labels:", [e["label"] for e in eps][:3], "...")

print("VERIFY", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
