"""Feature catalog (L0) browsing view — D-030 §2 B1–B3 / WI-103.
B1 grouped table, B2 card (prose/histogram/alignment strip), B3 toggles with live
single-symbol recompute at (k,h) levers. Universe stats come only from precomputed
tables; the request path reads those plus one cached symbol. Read-only, float32.
`register(app)` mounts the section; app.py is untouched.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, dcc, html
from src.visualizer import MARKETS, STATE_DIR, state_path
from src.visualizer.schema import sampled_ohlcv_paths

VIEW_NAME = "catalog"
INTENTIONS = ("entry-setup", "stop-risk", "exit-timing", "volatility-state", "cross-sectional context")
CATALOG_JSON, ASSOC_PARQUET = "catalog.json", "assoc.parquet"
ASSOC_COLUMNS = ("market", "feature", "target", "rank_ic", "auc", "n_rows", "n_folds")
FDR_COLUMN = "fdr_survivor"     # optional precomputed flag; never computed in UI
DISPLAY_IC_MIN = 0.05           # visual marker heuristic when no flag exists
def _catalog_dir(state_dir=STATE_DIR) -> Path:
    return Path(state_dir) / "catalog"
def load_catalog(state_dir=STATE_DIR) -> dict:
    try:
        return json.loads((_catalog_dir(state_dir) / CATALOG_JSON).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"features": [], "targets": [], "intentions": {}, "n_features": 0, "n_targets": 0}
def load_assoc(state_dir=STATE_DIR, catalog=None) -> pd.DataFrame:
    """Precomputed universe table (projected float32 read); fall back to parts."""
    import pyarrow.parquet as pq
    d, frames = _catalog_dir(state_dir), []
    try:
        path = d / ASSOC_PARQUET
        if path.is_file():
            frames.append(pq.read_table(path, columns=list(ASSOC_COLUMNS)).to_pandas())
        else:
            for part in sorted((d / "_parts").glob("*.parquet")):
                names = pq.ParquetFile(part).schema_arrow.names
                frames.append(pq.read_table(part, columns=[c for c in ASSOC_COLUMNS if c in names]).to_pandas())
    except (OSError, ValueError):
        frames = []
    out = (pd.concat(frames, ignore_index=True) if frames else
           pd.DataFrame({c: pd.Series(dtype="float32" if c in ("rank_ic", "auc") else "object")
                         for c in ASSOC_COLUMNS}))
    for c in ("rank_ic", "auc"):
        out[c] = pd.to_numeric(out[c], errors="coerce").astype("float32")
    return out
def _family(name: str) -> str:
    return name.split("_", 1)[0] if "_" in name else name
def group_catalog(catalog: dict) -> dict:
    """B1: ordered intention -> family -> [feature meta]."""
    grouped: dict[str, dict[str, list]] = {}
    for feat in catalog.get("features", []):
        grouped.setdefault(feat.get("intention", "other"), {}).setdefault(_family(feat["name"]), []).append(feat)
    return {i: grouped[i] for i in list(INTENTIONS) + [k for k in grouped if k not in INTENTIONS] if i in grouped}
def alignment(meta: dict, assoc: pd.DataFrame, market: str, targets: list) -> list[dict]:
    """B2 strip: per-target precomputed IC/AUC + survivor marker."""
    sub = assoc[(assoc["feature"] == meta.get("name")) &
                (assoc["market"].astype(str).str.upper() == str(market).upper())] if len(assoc) else assoc
    rows = []
    for target in targets:
        hit = sub[sub["target"] == target] if len(sub) else sub
        ic, auc, survivor = float("nan"), float("nan"), False
        if len(hit):
            r = hit.iloc[0]
            ic, auc = float(r.get("rank_ic", float("nan"))), float(r.get("auc", float("nan")))
            survivor = (bool(r[FDR_COLUMN]) if FDR_COLUMN in hit.columns and pd.notna(r.get(FDR_COLUMN))
                        else bool(np.isfinite(ic) and abs(ic) >= DISPLAY_IC_MIN))
        rows.append({"target": target, "rank_ic": ic, "auc": auc, "fdr_survivor": survivor})
    return rows
def rank_ic_auc(x, y) -> tuple[float, float]:
    """Spearman rank IC + Mann-Whitney AUC proxy; NaN if degenerate. float32 in."""
    ok = np.isfinite(np.asarray(x, "float64")) & np.isfinite(np.asarray(y, "float64"))
    xv, yv = np.asarray(x, "float64")[ok], np.asarray(y, "float64")[ok]
    if len(xv) < 8:
        return float("nan"), float("nan")
    xr, yr = pd.Series(xv).rank().to_numpy(), pd.Series(yv).rank().to_numpy()
    if np.nanstd(xr) == 0 or np.nanstd(yr) == 0:
        return float("nan"), float("nan")
    hits, n1 = yv > 0.5, int((yv > 0.5).sum())
    n0 = len(yv) - n1
    auc = float((xr[hits].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else float("nan")
    return float(np.corrcoef(xr, yr)[0, 1]), auc
def live_target(close, k: float = 2.0, h: int = 21, window: int = 20) -> np.ndarray:
    """Causal single-symbol profit-barrier label at the (k,h) levers."""
    close = np.asarray(close, dtype="float32")
    ret = np.zeros(len(close), dtype="float64")
    ret[1:] = close[1:] / close[:-1] - 1.0
    sig = pd.Series(ret).rolling(window, min_periods=window).std().fillna(0.0).to_numpy()
    lab = np.zeros(len(close), dtype="uint8")
    for i in range(len(close)):
        seg = close[i + 1:i + 1 + h]
        if seg.size and float(seg.max()) >= float(close[i]) * (1.0 + float(k) * float(sig[i])):
            lab[i] = 1
    return lab
def compute_single_symbol_assoc(frame, features, target=None, enabled=None, k=2.0, h=21) -> dict:
    """B3 live path: single-symbol rank IC/AUC per enabled feature (p95 <= 1 s)."""
    feats = [f for f in features if enabled is None or f in enabled]
    if target is None or target not in frame.columns:
        frame = frame.copy()
        base = frame["close"] if "close" in frame else frame[feats[0]]
        frame["__live_y"], target = live_target(base, k, h), "__live_y"
    yv = np.asarray(frame[target], dtype="float32")
    out = {}
    for f in feats:
        if f in frame.columns:
            ic, auc = rank_ic_auc(np.asarray(frame[f], "float32"), yv)
            out[f] = {"rank_ic": np.float32(ic), "auc": np.float32(auc), "n_rows": int(len(frame))}
    return out
def _symbol_frame(loader, market, symbol, columns):
    if hasattr(loader, "symbol_panel"):
        return loader.symbol_panel(market, symbol, columns)
    if hasattr(loader, "load_columns"):
        frame = loader.load_columns(market, columns)
        return frame[frame["symbol"].astype(str).str.upper() == str(symbol).upper()] if "symbol" in frame else frame
    return pd.DataFrame()
def build_view(loader=None, spec=None, *, market=None, symbol=None, feature=None,
               targets=None, enabled=None, k=2.0, h=21, state_dir=STATE_DIR) -> dict:
    """Factory compatible with the WI-100 nav pattern; also callable with keywords."""
    from src.visualizer.loader import VisualizerLoader
    loader = loader or VisualizerLoader()
    if spec and market is None:
        market = spec.get("market")
    market = str(market or MARKETS[0]).upper()
    if symbol is None:
        syms = sorted({s.upper() for m, s, _ in sampled_ohlcv_paths() if m.upper() == market})
        symbol = syms[0] if syms else ""
    catalog = load_catalog(state_dir)
    catalog["features"] = catalog.get("features", [])
    catalog["targets"] = catalog.get("targets", [])
    targets = list(targets or catalog["targets"])
    feature = feature or (catalog["features"][0]["name"] if catalog["features"] else "")
    meta = next((f for f in catalog["features"] if f["name"] == feature), {})
    assoc = load_assoc(state_dir, catalog)
    frame = _symbol_frame(loader, market, symbol, [feature] + targets)
    names = [f["name"] for f in catalog["features"]]
    live = compute_single_symbol_assoc(frame, names, enabled=enabled, k=k, h=h) if len(frame) else {}
    return {"view": VIEW_NAME, "market": market, "symbol": str(symbol).upper(),
            "catalog": catalog, "grouped": group_catalog(catalog),
            "feature": feature, "card": meta, "alignment": alignment(meta, assoc, market, targets),
            "live": live, "k": float(k), "h": int(h), "frame": frame, "assoc": assoc}
def figures(payload: dict) -> dict:
    feat, frame = payload.get("feature", ""), payload.get("frame")
    hist = go.Figure()
    if frame is not None and feat in getattr(frame, "columns", []):
        vals = np.asarray(frame[feat], dtype="float32")
        hist.add_trace(go.Histogram(x=vals[np.isfinite(vals)], nbinsx=40))
        hist.update_layout(title=f"{feat} distribution — {payload['symbol']}")
    strip = payload.get("alignment", [])
    fig = go.Figure()
    fig.add_bar(x=[r["target"] for r in strip], y=[r["rank_ic"] for r in strip], name="rank IC")
    fig.add_bar(x=[r["target"] for r in strip], y=[r["auc"] - 0.5 for r in strip], name="AUC-0.5")
    marks = [r["target"] for r in strip if r["fdr_survivor"]]
    if marks:
        fig.add_scatter(x=marks, y=[0] * len(marks), mode="markers",
                        marker=dict(symbol="diamond", size=12, color="red"), name="survivor")
    fig.update_layout(title=f"{feat} alignment (precomputed)", barmode="group")
    return {"histogram": hist, "alignment": fig}
def serialize_payload(payload: dict) -> str:
    count = lambda g: sum(len(v) for v in g.values())
    lines = [f"catalog | {payload['market']} {payload['symbol']} | feature={payload['feature']} "
             f"k={payload['k']} h={payload['h']}",
             "grouping: " + ", ".join(f"{i}:{count(f)}" for i, f in payload["grouped"].items()),
             "alignment (precomputed): " + "  ".join(
                 f"{r['target']} IC={r['rank_ic']:.3f} AUC={r['auc']:.3f}" + ("*" if r["fdr_survivor"] else "")
                 for r in payload["alignment"]),
             "live single-symbol: " + ("  ".join(
                 f"{f} IC={v['rank_ic']:.3f} AUC={v['auc']:.3f}" for f, v in payload["live"].items())
                 if payload["live"] else "n/a")]
    if payload["card"].get("how_to_read"):
        lines.append("how to read: " + payload["card"]["how_to_read"])
    return "\n".join(lines)
def _append_section(app, section) -> None:
    layout = app.layout
    if isinstance(layout, list):
        layout.append(section)
    elif isinstance(layout.children, list):
        layout.children = list(layout.children) + [section]
    else:
        layout.children = [layout.children, section]
def _catalog_table(grouped: dict):
    rows = [html.Tr([html.Td(intention), html.Td(family), html.Td(f["name"]),
                     html.Td(f.get("window", "")), html.Td(f.get("formula", ""))])
            for intention, families in grouped.items()
            for family, feats in families.items() for f in feats]
    head = html.Thead(html.Tr([html.Th(c) for c in ("intention", "family", "name", "window", "formula")]))
    return html.Table([head] + rows)
def _card(card: dict):
    return html.Div([html.H4(card.get("name", "")),
                     html.P(f"window: {card.get('window', '')} | source: {card.get('source', '')}"),
                     html.P(card.get("formula", "")), html.P(card.get("how_to_read", ""))])
def _callbacks(app, loader, state_dir) -> None:
    @app.callback(Output("cat-symbol", "options"), Output("cat-symbol", "value"), Input("cat-market", "value"))
    def _symbols(market):
        syms = sorted({s.upper() for m, s, _ in sampled_ohlcv_paths() if m.upper() == str(market).upper()})
        opts = [{"label": s, "value": s} for s in syms]
        return opts, (opts[0]["value"] if opts else None)

    @app.callback(Output("cat-table", "children"), Output("cat-card", "children"),
                  Output("cat-hist", "figure"), Output("cat-align", "figure"),
                  Output("cat-readout", "children"), Input("cat-feature", "value"),
                  Input("cat-market", "value"), Input("cat-symbol", "value"),
                  Input("cat-enabled", "value"), Input("cat-k", "value"), Input("cat-h", "value"))
    def _update(feature, market, symbol, enabled, k, h):
        if not feature:
            return "no features", "", {}, {}, ""
        try:
            p = build_view(loader, market=market, symbol=symbol, feature=feature,
                           enabled=enabled, k=k, h=h, state_dir=state_dir)
            figs = figures(p)
            return (_catalog_table(p["grouped"]), _card(p["card"]),
                    figs["histogram"], figs["alignment"], serialize_payload(p))
        except Exception as exc:
            return f"{type(exc).__name__}: {exc}", "", {}, {}, ""
def register(app, loader=None, state_dir=STATE_DIR):
    """Mount the catalog section idempotently (app.py untouched)."""
    if getattr(app, "_catalog_registered", False):
        return app
    names = [f["name"] for f in load_catalog(state_dir).get("features", [])]
    toggles = html.Div([html.Label("Live features"), dcc.Checklist(id="cat-enabled",
        options=[{"label": n, "value": n} for n in names], value=names[:5])], style={"marginTop": "6px"})
    levers = html.Div([
        html.Label("Market"), dcc.Dropdown(id="cat-market",
            options=[{"label": m, "value": m} for m in MARKETS], value=MARKETS[0],
            clearable=False, style={"width": "130px"}),
        html.Label("Symbol"), dcc.Dropdown(id="cat-symbol", options=[], clearable=False, style={"width": "180px"}),
        html.Label("Feature"), dcc.Dropdown(id="cat-feature", options=[{"label": n, "value": n} for n in names],
            value=(names[0] if names else None), clearable=False, style={"width": "180px"}),
        html.Label("k (barrier × σ)"), dcc.Slider(id="cat-k", min=1.0, max=2.5, step=0.5, value=2.0),
        html.Label("h (bars)"), dcc.Slider(id="cat-h", min=5, max=144, step=1, value=21),
    ], style={"display": "flex", "gap": "8px", "alignItems": "center", "flexWrap": "wrap"})
    section = html.Div([html.H3("Feature catalog (L0) — browse by intention"), toggles, levers,
        html.Div(id="cat-table"), html.Div(id="cat-card"), dcc.Graph(id="cat-hist"),
        dcc.Graph(id="cat-align"), html.Pre(id="cat-readout", style={"whiteSpace": "pre-wrap", "fontSize": "11px"})],
        id=f"view-{VIEW_NAME}")
    _append_section(app, section)
    _callbacks(app, loader, state_dir)
    app._catalog_registered = True
    return app
