"""Targets (L1) explorer — D-030 §1 / WI-101.

Static primer + interactive lever panel for the three-binary first-touch targets
(b_profit / b_stop / b_hold). The barrier/first-touch math lives here in minimal,
causal form: the committed label code (src/swing_bsh/events.py, D-022) is outside
this module's read manifest, so we reimplement it and pin it with the frozen-case
test in tests/visualizer/test_targets_explorer.py.

Rules: read-only data, no writes, no dcc.Interval, float32, one cached symbol per
interaction (p95 <= 1 s). `register(app)` mounts the section; app.py is untouched.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, dcc, html

from src.visualizer import MARKETS, STATE_DIR, state_path
from src.visualizer.schema import sampled_ohlcv_paths

VIEW_NAME = "targets_explorer"
STATES = ("at_bottom", "at_top")
K_CHOICES = (1.5, 2.0)
H_CHOICES = (21, 55)
VOL_WINDOW = 20
BARRIER_COLUMNS = ("b_profit", "b_stop", "b_hold")
_METRIC_FILES = ("auc_ic.json", "metrics.json", "wi040_manifest.json", "wi048_manifest.json", "manifest.json")

def rolling_sigma(close, window: int = VOL_WINDOW) -> np.ndarray:
    """Causal close-to-close return volatility; no lookahead. float32 out."""
    close = np.asarray(close, dtype="float64")
    ret = np.zeros_like(close)
    ret[1:] = close[1:] / close[:-1] - 1.0
    return pd.Series(ret).rolling(window, min_periods=window).std().fillna(0.0).to_numpy(dtype="float32")

def detect_swings(high, low, window: int = 2):
    """Local-extrema swing events: at_bottom = local low, at_top = local high."""
    high, low = np.asarray(high, dtype="float32"), np.asarray(low, dtype="float32")
    idx, states = [], []
    for i in range(window, len(low) - window):
        lo, hi = low[i - window:i + window + 1], high[i - window:i + window + 1]
        if low[i] <= lo.min() and low[i] < lo.max():
            idx.append(i)
            states.append("at_bottom")
        elif high[i] >= hi.max() and high[i] > hi.min():
            idx.append(i)
            states.append("at_top")
    return np.asarray(idx, dtype="int64"), np.asarray(states, dtype=object)

def first_touch_labels(close, high, low, event_idx, states, k: float, h: int, sigma=None) -> pd.DataFrame:
    """Three binary labels per event. Profit/stop at entry*(1 +/- k*sigma); vertical
    barrier at h bars. Same-bar ties resolve by close then conservatively to stop."""
    close, high, low = (np.asarray(x, dtype="float32") for x in (close, high, low))
    n = len(close)
    sig = rolling_sigma(close) if sigma is None else np.asarray(sigma, dtype="float32")
    out = np.zeros((len(event_idx), 3), dtype="uint8")
    for r, i in enumerate(np.asarray(event_idx, dtype="int64")):
        s = float(sig[i]) if 0 <= i < len(sig) else 0.0
        width = float(k) * s
        entry = float(close[i]) if 0 <= i < n else 0.0
        bottom = (states is not None and states[r] == "at_bottom")
        upper, lower = entry * (1 + width), entry * (1 - width)
        profit, stop = (upper, lower) if bottom else (lower, upper)
        outcome = 2
        last = min(int(i) + int(h), n - 1) if width > 0.0 else int(i)  # 0 sigma -> vertical only
        for j in range(int(i) + 1, last + 1):
            ph, sh = ((high[j] >= profit, low[j] <= stop) if bottom
                      else (low[j] <= profit, high[j] >= stop))
            if ph and sh:
                c = float(close[j])
                ph = c >= profit if bottom else c <= profit
                sh = not ph
            if ph:
                outcome = 0
                break
            if sh:
                outcome = 1
                break
        out[r, outcome] = 1
    return pd.DataFrame(out, columns=list(BARRIER_COLUMNS))

def _parse_kh(key) -> tuple[float, int] | None:
    match = re.fullmatch(r"k?([0-9.]+)[_:/|]h?([0-9]+)", str(key), re.I)
    if match:
        try:
            return float(match.group(1)), int(match.group(2))
        except ValueError:
            return None
    return None

def _collect_cells(node, out: list) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            kh = _parse_kh(key)
            if kh and isinstance(value, dict) and ("auc" in value or "ic" in value):
                out.append((kh, value))
            else:
                _collect_cells(value, out)
    elif isinstance(node, list):
        for value in node:
            _collect_cells(value, out)

def nearest_metrics(market: str, k: float, h: int, state_dir=STATE_DIR) -> dict:
    """Nearest (k,h) AUC/IC from state/viz manifests; graceful n/a if absent."""
    cells = []
    for name in _METRIC_FILES:
        path = state_path(name, state_dir)
        if path.is_file():
            try:
                found: list = []
                _collect_cells(json.loads(path.read_text(encoding="utf-8")).get(market.upper(), {}), found)
                cells.extend((kh, cell, name) for kh, cell in found)
            except (OSError, ValueError):
                continue
    if not cells:
        return {"auc": None, "ic": None, "source": None, "matched_kh": None}
    kh, cell, name = min(cells, key=lambda t: (t[0][0] - k) ** 2 + (t[0][1] - h) ** 2)
    return {"auc": cell.get("auc"), "ic": cell.get("ic"), "source": name, "matched_kh": kh}

def compute_readout(loader, market, symbol, state, k, h, events=None) -> dict:
    """Recompute labels + readout for one cached symbol (the interaction hot path)."""
    frame = loader.sample_ohlcv(market, symbol)
    close = np.asarray(frame["close"], dtype="float32")
    high = np.asarray(frame["high"], dtype="float32") if "high" in frame else close
    low = np.asarray(frame["low"], dtype="float32") if "low" in frame else close
    if events is None:
        idx, st = detect_swings(high, low)
        keep = st == state
        idx, st = idx[keep], st[keep]
    else:
        idx, st = events
    labels = first_touch_labels(close, high, low, idx, st, k, h)
    n = int(len(labels))
    return {
        "market": str(market).upper(), "symbol": str(symbol).upper(), "state": state,
        "k": float(k), "h": int(h), "n_bars": int(len(frame)), "n_events": n,
        "counts": {c: int(labels[c].sum()) for c in BARRIER_COLUMNS},
        "balance": {c: float(labels[c].mean()) for c in BARRIER_COLUMNS} if n
                   else {c: 0.0 for c in BARRIER_COLUMNS},
        "labels": labels, "metrics": nearest_metrics(market, k, h),
    }

def build_view(loader=None, spec=None, *, market=None, symbol=None,
               state="at_bottom", k=1.5, h=21) -> dict:
    """Factory compatible with the WI-100 nav pattern; also callable with keywords."""
    from src.visualizer.loader import VisualizerLoader
    loader = loader or VisualizerLoader()
    if spec and market is None:
        market = spec.get("market")
    market = str(market or MARKETS[0]).upper()
    state = state if state in STATES else STATES[0]
    if symbol is None:
        syms = sorted({s.upper() for m, s, _ in sampled_ohlcv_paths() if m.upper() == market})
        symbol = syms[0] if syms else ""
    return compute_readout(loader, market, symbol, state, float(k), int(h))

def figures(payload: dict) -> dict:
    order = list(BARRIER_COLUMNS)
    fig = go.Figure(data=[go.Bar(x=order, y=[payload["counts"][c] for c in order])])
    fig.update_layout(title=f"{payload['symbol']} first-touch (k={payload['k']}, "
                            f"h={payload['h']}, {payload['state']})",
                      xaxis_title="outcome", yaxis_title="events")
    return {"outcome": fig}

def serialize_payload(payload: dict) -> str:
    m = payload["metrics"]
    return "\n".join([
        f"targets explorer | {payload['market']} {payload['symbol']} | "
        f"state={payload['state']} k={payload['k']} h={payload['h']}",
        f"bars={payload['n_bars']} events={payload['n_events']}",
        "class balance: " + "  ".join(f"{c}={payload['balance'][c]:.3f}" for c in BARRIER_COLUMNS),
        "outcome counts: " + "  ".join(f"{c}={payload['counts'][c]}" for c in BARRIER_COLUMNS),
        f"manifest AUC/IC @ nearest (k,h)={m['matched_kh']}: "
        f"AUC={m['auc']} IC={m['ic']} [{m['source']}]",
    ])

def _primer() -> html.Div:
    return html.Div([
        html.H3("Targets (L1) — three-binary first-touch"),
        html.P("Each swing event yields exactly one mutually exclusive binary: b_profit "
               "(profit barrier touched first), b_stop (stop touched first), b_hold "
               "(vertical barrier reached untouched). Probabilities are not renormalized; "
               "entry is a two-sided threshold filter (D-022)."),
        html.P("Swing geometry: at_bottom (long) / at_top (short) local extrema. Barriers "
               "sit at entry ± k·σ; the vertical barrier is h bars. Grid k ∈ {1.5, 2.0}, "
               "h ∈ {21, 55}. L2-TB sigma profiles {1.0, 1.5, 2.0} are a future lever. "
               "Evidence only (D-030)."),
    ], id="te-primer")

def _append_section(app, section: html.Div) -> None:
    layout = app.layout
    if isinstance(layout, list):
        layout.append(section)
    elif isinstance(layout.children, list):
        layout.children = list(layout.children) + [section]
    else:
        layout.children = [layout.children, section]

def _callbacks(app, loader) -> None:
    @app.callback(Output("te-symbol", "options"), Output("te-symbol", "value"),
                  Input("te-market", "value"))
    def _symbols(market):
        syms = sorted({s.upper() for m, s, _ in sampled_ohlcv_paths()
                       if m.upper() == str(market).upper()})
        options = [{"label": s, "value": s} for s in syms]
        return options, (options[0]["value"] if options else None)

    @app.callback(Output("te-readout", "children"), Output("te-graph", "figure"),
                  Input("te-market", "value"), Input("te-symbol", "value"),
                  Input("te-state", "value"), Input("te-k", "value"), Input("te-h", "value"))
    def _update(market, symbol, state, k, h):
        if not symbol:
            return "no cached symbol for this market", {}
        try:
            payload = build_view(loader, market=market, symbol=symbol, state=state, k=k, h=h)
            return serialize_payload(payload), figures(payload)["outcome"]
        except Exception as exc:
            return f"{type(exc).__name__}: {exc}", {}

def register(app, loader=None):
    """Mount the targets-explorer section + levers into an existing Dash app."""
    if getattr(app, "_targets_explorer_registered", False):
        return app
    levers = html.Div([
        html.Label("Market"),
        dcc.Dropdown(id="te-market", options=[{"label": m, "value": m} for m in MARKETS],
                     value=MARKETS[0], clearable=False, style={"width": "130px"}),
        html.Label("Symbol"), dcc.Dropdown(id="te-symbol", options=[], clearable=False,
                                           style={"width": "180px"}),
        html.Label("Swing state"), dcc.Dropdown(id="te-state",
                     options=[{"label": s, "value": s} for s in STATES],
                     value=STATES[0], clearable=False, style={"width": "150px"}),
        html.Label("k (barrier × σ)"), dcc.Slider(id="te-k", min=1.0, max=2.5, step=0.5,
                     value=1.5, marks={1.0: "1.0", 1.5: "1.5", 2.0: "2.0", 2.5: "2.5"}),
        html.Label("h (bars)"), dcc.Slider(id="te-h", min=5, max=144, step=1, value=21,
                     marks={5: "5", 21: "21", 55: "55", 144: "144"}),
    ], style={"display": "flex", "gap": "8px", "alignItems": "center", "flexWrap": "wrap"})
    section = html.Div([_primer(), levers, dcc.Graph(id="te-graph"),
                        html.Pre(id="te-readout", style={"whiteSpace": "pre-wrap", "fontSize": "11px"})],
                       id=f"view-{VIEW_NAME}")
    _append_section(app, section)
    _callbacks(app, loader)
    app._targets_explorer_registered = True
    return app
