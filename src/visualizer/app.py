"""Dash app for the visualizer / audit workbench (WI-085 scaffold, WI-100 views).

Operating rules (plan 26-W47 / D-028):
- `debug=False`; no `dcc.Interval` (no polling -> the idle process sleeps);
- one gunicorn worker with 2 threads (`tools/visualizer/serve.sh`), bound to 127.0.0.1
  and reached through an SSH tunnel;
- schema contracts run at startup and stop the server on drift;
- the process writes ONLY under `state/viz/`; `data/` is opened read-only.

WI-100 mounts the four built views behind a navigation bar. This module only wires
modules: every aggregate, figure and boundary label comes from a view's own
`build_view()` / `figures()` factory. Panel columns are read lazily - only the
active tab builds a join index, through the single worker-scoped loader.
"""
from __future__ import annotations

import os

import pandas as pd
from dash import Dash, Input, Output, dcc, html, no_update

from src.visualizer import DEFAULT_BUDGET_BYTES, MARKETS, STATE_DIR, controls, state_path
from src.visualizer import join as join_module
from src.visualizer import kpi
from src.visualizer.loader import VisualizerLoader
from src.visualizer.schema import assert_all_artifacts
from src.visualizer.views import v1_family, v1_feature_target, v2_sweep, v3_ohlc

WATERMARK = "evidence only - no verdicts; out-of-fold, but threshold-selection bias risk"

#: (view id, module, reads the shared join index) - also the navigation order.
VIEWS = (
    (v1_feature_target.VIEW_NAME, v1_feature_target, True),
    (v1_family.VIEW_NAME, v1_family, False),
    (v2_sweep.VIEW_NAME, v2_sweep, False),
    (v3_ohlc.VIEW_NAME, v3_ohlc, True),
)
VIEW_IDS = tuple(view_id for view_id, _, _ in VIEWS)
DEFAULT_VIEW, KPI_FEATURE = VIEW_IDS[0], controls.SLIDER_WHITELIST[0]


def build_loader(budget_bytes: int = DEFAULT_BUDGET_BYTES) -> VisualizerLoader:
    """One loader per worker: one in-memory panel copy, costed by the byte ledger."""
    return VisualizerLoader(budget_bytes=budget_bytes)


def create_app(loader: VisualizerLoader | None = None, check_schema: bool = True) -> Dash:
    """Build the Dash app; schema drift raises `SchemaError` before the server starts."""
    schema_report = assert_all_artifacts() if check_schema else {"markets": {}, "l0_ext": {}, "raw_ohlcv": []}
    loader = loader or build_loader()
    joins: dict[str, object] = {}

    def get_index(market: str):
        """Lazily build/reuse the join index for one market (cache lives in this worker)."""
        key = market.upper()
        if key not in joins:
            joins[key] = join_module.load_or_build(loader, key)
        return joins[key]

    def tab_children(view_id: str) -> html.Div:
        content = [
            dcc.Graph(id=f"graph-{view_id}"),
            html.Pre(id=f"evidence-{view_id}", style={"whiteSpace": "pre-wrap", "fontSize": "11px"}),
        ]
        if view_id == v3_ohlc.VIEW_NAME:
            content.insert(
                0,
                html.Div(
                    [
                        html.Label("Drill-down event"),
                        dcc.Dropdown(id="v3-event", options=[], value=None, clearable=False, style={"width": "320px"}),
                    ]
                ),
            )
        return html.Div(content, id=f"view-{view_id}")

    app = Dash(__name__, title="Signals audit workbench")
    app.server.config["JSON_SORT_KEYS"] = False
    status_rows = [
        html.Tr([html.Td(market), html.Td(f"{len(schema_report['markets'].get(market, {}))} artifacts")])
        for market in MARKETS
    ]

    filter_bar = html.Div(
        [
            html.Label("Market"),
            dcc.Dropdown(
                id="market", options=[{"label": m, "value": m} for m in MARKETS],
                value=MARKETS[0], clearable=False, style={"width": "160px"},
            ),
            html.Label("Target"),
            dcc.Dropdown(
                id="target", options=[{"label": t, "value": t} for t in controls.TARGET_OPTIONS],
                value="y_20d_stay", clearable=False, style={"width": "260px"},
            ),
            html.Label("EV sign mode"),
            dcc.Dropdown(
                id="sign-mode", options=[{"label": s, "value": s} for s in kpi.EV_SIGN_MODES],
                value=kpi.SIGN_MODE_DEFAULT, clearable=False, style={"width": "160px"},
            ),
            html.Label("Date from / to (optional)"),
            dcc.Input(id="date-start", placeholder="YYYY-MM-DD", style={"width": "130px"}),
            dcc.Input(id="date-end", placeholder="YYYY-MM-DD", style={"width": "130px"}),
            controls.build_filter_store(controls.default_spec()),
        ],
        id="filter-bar", style={"display": "flex", "gap": "8px", "alignItems": "center", "flexWrap": "wrap"},
    )
    nav = html.Nav(
        dcc.Tabs(
            id="view-tabs",
            value=DEFAULT_VIEW,
            children=[
                dcc.Tab(label=view_id.replace("_", " "), value=view_id, id=f"nav-{view_id}",
                        children=tab_children(view_id))
                for view_id, _, _ in VIEWS
            ],
        ),
        id="view-nav",
    )

    app.layout = html.Div(
        [
            html.H2("Signals audit workbench - scaffold (WI-085)"),
            html.Div(WATERMARK, id="watermark", style={"color": "#8a6d3b", "fontWeight": "bold"}),
            filter_bar,
            html.Div(id="kpi-strip", style={"marginTop": "8px"}),
            nav,
            html.Button("Refresh status", id="refresh", n_clicks=0),
            html.Div(id="status"),
            html.Table(
                [html.Thead(html.Tr([html.Th("Market"), html.Th("Artifacts checked")]))] + status_rows,
                style={"marginTop": "12px"},
            ),
            html.Pre(
                f"loader budget {loader.ledger.budget_bytes / 2**30:.1f} GB | state dir {STATE_DIR}",
                style={"color": "#555"},
            ),
        ]
    )

    @app.callback(Output("status", "children"), Input("refresh", "n_clicks"), Input("market", "value"))
    def _status(_clicks: int, market: str) -> list:
        """Per-control recompute: reads the loader's ledger only, never the panel."""
        snapshot = loader.ledger.snapshot()
        return [
            html.Div(f"market: {market}"),
            html.Div(f"resident columns: {snapshot['used_bytes'] / 2**20:.1f} MB / {snapshot['budget_bytes'] / 2**30:.1f} GB"),
            html.Div(f"cached column sets: {len(loader.columns)} | cached symbols: {len(loader.ohlcv)}"),
            html.Div(f"bench: {state_path('bench.json')}"),
        ]

    @app.callback(
        Output("filter-spec", "data"),
        Input("market", "value"), Input("target", "value"), Input("sign-mode", "value"),
        Input("date-start", "value"), Input("date-end", "value"),
    )
    def _spec(market, target, sign_mode, start, end) -> dict:
        """One validated spec for every view; sliders/date ride in the shared filter store."""
        date_range = [start, end] if start and end else []
        return controls.default_spec(market=market, target=target, sign_mode=sign_mode, date_range=date_range)

    @app.callback(Output("kpi-strip", "children"), Input("filter-spec", "data"), Input("view-tabs", "value"))
    def _kpis(spec, active):
        """Watermarked KPIs over the shared join, for the active view's spec only."""
        if active not in VIEW_IDS:
            return no_update
        try:
            spec = controls.validate_spec(spec)
            index = get_index(spec["market"])
            source, label = v1_feature_target.label_for(spec["target"])
            ev = kpi.ev_column_for(spec["target"])
            frame = pd.DataFrame({
                kpi.DATE_COLUMN: index.frame[kpi.DATE_COLUMN].to_numpy(),
                label: index.values(loader, source, label).to_numpy(),
                ev: index.values(loader, "oof", ev).to_numpy(),
            })
            _, retained = controls.apply_spec(frame, spec)
            payload = kpi.kpi_strip(
                retained, spec["target"], base_frame=frame, market=spec["market"],
                sign_mode=spec["sign_mode"], label_column=label, ev_column=ev,
            )
            return html.Table(
                [html.Tr([html.Th(row["label"]), html.Td(f"{row['value']:.4g} {row['units']}")])
                 for row in kpi.render_strip(payload)]
            )
        except Exception as exc:
            return html.Div(f"KPI unavailable: {exc}")

    @app.callback(
        Output("v3-event", "options"), Output("v3-event", "value"),
        Input("view-tabs", "value"), Input("filter-spec", "data"),
    )
    def _v3_events(active, spec):
        """Populate the drill-down selector only when View 3 is active."""
        if active != v3_ohlc.VIEW_NAME:
            return no_update, no_update
        try:
            index = get_index((spec or {}).get("market", MARKETS[0]))
            options = [
                {"label": f"{symbol} {stamp.date()}", "value": f"{symbol}|{stamp.isoformat()}"}
                for symbol, stamp in v3_ohlc.sample_events(index)
            ]
            return options, (options[0]["value"] if options else None)
        except Exception:
            return [], None

    def register_view(view_id: str, module, needs_join: bool) -> None:
        drill = Input("v3-event", "value") if view_id == v3_ohlc.VIEW_NAME else Input("refresh", "n_clicks")

        @app.callback(
            Output(f"graph-{view_id}", "figure"), Output(f"evidence-{view_id}", "children"),
            Input("filter-spec", "data"), Input("view-tabs", "value"), drill,
        )
        def _render(spec, active, event):
            """Mount the view through its own factory; inactive tabs never read the panel."""
            if active != view_id:
                return no_update, no_update
            try:
                spec = controls.validate_spec(spec)
                if view_id == v3_ohlc.VIEW_NAME:
                    if not event:
                        return no_update, "no drill-down event available"
                    symbol, stamp = str(event).split("|", 1)
                    payload = v3_ohlc.build_view(loader, get_index(spec["market"]), spec, symbol, stamp)
                elif needs_join:
                    payload = module.build_view(loader, get_index(spec["market"]), spec,
                                                KPI_FEATURE, spec["target"])
                else:
                    payload = module.build_view(loader=loader, spec=spec)
                return next(iter(module.figures(payload).values())), module.serialize_payload(payload)
            except Exception as exc:
                return no_update, f"{type(exc).__name__}: {exc}"

    for _view_id, _module, _needs_join in VIEWS:
        register_view(_view_id, _module, _needs_join)

    return app


app = create_app()
server = app.server  # gunicorn target: src.visualizer.app:server


if __name__ == "__main__":  # pragma: no cover - local single-process run
    app.run(
        debug=False,
        host=os.environ.get("VIZ_HOST", "127.0.0.1"),
        port=int(os.environ.get("VIZ_PORT", "8050")),
    )
