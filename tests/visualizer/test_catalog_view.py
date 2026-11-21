"""WI-103 — grouping, alignment strip, live recompute budget, nav mount (B1–B3)."""
from __future__ import annotations
import json
import time
import numpy as np
import pandas as pd
import pytest
from dash import Dash, html
from src.visualizer.views import catalog as cat

FEATURES = [
    {"name": "rsi_5", "intention": "entry-setup", "formula": "RSI(5)", "window": "5",
     "source": "src/feature_engine.py", "how_to_read": "read rsi"},
    {"name": "bb_width_5", "intention": "volatility-state", "formula": "width", "window": "5",
     "source": "src/feature_engine.py", "how_to_read": "read bb"},
    {"name": "atr_pct_10", "intention": "stop-risk", "formula": "ATR", "window": "10",
     "source": "src/feature_engine.py", "how_to_read": "read atr"},
    {"name": "obv_zscore_5", "intention": "exit-timing", "formula": "OBV z", "window": "5",
     "source": "src/feature_engine.py", "how_to_read": "read obv"},
]
TARGETS = ["y_a", "y_b"]

def _catalog():
    return {"features": FEATURES, "targets": TARGETS, "n_features": len(FEATURES),
            "n_targets": len(TARGETS),
            "intentions": {"entry-setup": 1, "volatility-state": 1, "stop-risk": 1, "exit-timing": 1}}

def _assoc(survivor=False):
    rows = []
    for f in FEATURES:
        for t in TARGETS:
            r = {"market": "USD", "feature": f["name"], "target": t,
                 "rank_ic": np.float32(0.12), "auc": np.float32(0.58),
                 "n_rows": 1000, "n_folds": 3}
            if survivor:
                r["fdr_survivor"] = t == "y_a"
            rows.append(r)
    return pd.DataFrame(rows)

class FakeLoader:
    def __init__(self, frame):
        self.frame = frame

    def symbol_panel(self, market, symbol, columns):
        return self.frame

def test_group_catalog_by_intention_and_family():
    g = cat.group_catalog(_catalog())
    assert list(g) == ["entry-setup", "stop-risk", "exit-timing", "volatility-state"]
    assert g["entry-setup"]["rsi"][0]["name"] == "rsi_5"
    assert "atr" in g["stop-risk"] and "obv" in g["exit-timing"]

def test_alignment_strip_precomputed_and_survivor_marker():
    rows = cat.alignment(FEATURES[0], _assoc(survivor=True), "USD", TARGETS)
    assert [r["target"] for r in rows] == TARGETS
    assert rows[0]["fdr_survivor"] is True and rows[1]["fdr_survivor"] is False
    assert rows[0]["rank_ic"] == pytest.approx(0.12, abs=1e-6)
    assert rows[0]["auc"] == pytest.approx(0.58, abs=1e-6)
    rows2 = cat.alignment(FEATURES[0], _assoc(), "USD", TARGETS)  # heuristic fallback
    assert rows2[0]["fdr_survivor"] is True
    rows3 = cat.alignment(FEATURES[0], _assoc(), "XYZ", TARGETS)  # no matching market
    assert all(not r["fdr_survivor"] and np.isnan(r["rank_ic"]) for r in rows3)

def test_rank_ic_auc_reference_and_degenerate():
    x = np.arange(100, dtype="float32")
    y = (x > 50).astype("float32")
    ic, auc = cat.rank_ic_auc(x, y)
    # step target: perfect rank order broken by ties -> Spearman IC ~0.8659, AUC still 1.0
    assert ic == pytest.approx(0.8659, abs=1e-3)
    assert auc == pytest.approx(1.0, abs=1e-6)
    ic_mono, auc_mono = cat.rank_ic_auc(x, np.arange(100, dtype="float32"))
    assert ic_mono == pytest.approx(1.0, abs=1e-6)
    assert auc_mono == pytest.approx(1.0, abs=1e-6)
    ic0, auc0 = cat.rank_ic_auc(np.ones(50, "float32"), y[:50])
    assert np.isnan(ic0) and np.isnan(auc0)

def test_live_single_symbol_assoc_latency_and_dtypes():
    n = 4000
    rng = np.random.default_rng(3)
    close = (100 + np.cumsum(rng.normal(0, 0.4, n))).astype("float32")
    frame = pd.DataFrame({"close": close,
                          "rsi_5": rng.normal(size=n).astype("float32"),
                          "atr_pct_10": rng.normal(size=n).astype("float32"),
                          "obv_zscore_5": rng.normal(size=n).astype("float32"),
                          "bb_width_5": rng.normal(size=n).astype("float32")})
    names = [c for c in frame.columns if c != "close"]
    times = []
    for _ in range(10):
        t0 = time.perf_counter()
        out = cat.compute_single_symbol_assoc(frame, names, enabled=names)
        times.append(time.perf_counter() - t0)
    assert set(out) == set(names)
    assert all(v["rank_ic"].dtype == np.float32 for v in out.values())
    assert all(v["n_rows"] == n for v in out.values())
    assert float(np.percentile(times, 95)) < 1.0

def test_build_view_figures_serialize_and_register(tmp_path):
    rng = np.random.default_rng(0)
    n = 200
    frame = pd.DataFrame({"rsi_5": rng.normal(size=n).astype("float32"),
                          "close": (100 + rng.normal(size=n)).astype("float32"),
                          "y_a": (rng.normal(size=n) > 0).astype("float32"),
                          "y_b": (rng.normal(size=n) > 0).astype("float32")})
    state = tmp_path / "viz"
    (state / "catalog").mkdir(parents=True)
    (state / "catalog" / "catalog.json").write_text(json.dumps(_catalog()))
    p = cat.build_view(FakeLoader(frame), market="USD", symbol="TEST", feature="rsi_5",
                       enabled=["rsi_5"], state_dir=state)
    assert p["symbol"] == "TEST" and p["feature"] == "rsi_5"
    text = cat.serialize_payload(p)
    assert "catalog |" in text and "live single-symbol" in text and "how to read" in text
    figs = cat.figures(p)
    assert set(figs) == {"histogram", "alignment"}
    assert "rsi_5" in figs["histogram"].layout.title.text
    app = Dash(__name__)
    app.layout = html.Div()
    assert cat.register(app, FakeLoader(frame), state_dir=state) is app
    assert app._catalog_registered
    cat.register(app, FakeLoader(frame), state_dir=state)  # idempotent
    assert cat.VIEW_NAME == "catalog"

def test_missing_catalog_and_assoc_are_graceful(tmp_path):
    c = cat.load_catalog(tmp_path)
    assert c["features"] == []
    a = cat.load_assoc(tmp_path, c)
    assert list(a.columns) == list(cat.ASSOC_COLUMNS) and a.empty
