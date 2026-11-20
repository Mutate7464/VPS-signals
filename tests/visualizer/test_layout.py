"""WI-100: the composed Dash layout mounts every built view behind a nav bar.

Structural guards only - no view is executed here, so no panel columns are read.
"""
from __future__ import annotations

from pathlib import Path

from src.visualizer import app as app_module
from src.visualizer.views import v1_family, v1_feature_target, v2_sweep, v3_ohlc

REPO = Path(__file__).resolve().parents[2]
VIEW_IDS = tuple(
    module.VIEW_NAME for module in (v1_feature_target, v1_family, v2_sweep, v3_ohlc)
)


def _walk(node):
    """Yield every Dash component in a layout tree (children included)."""
    if isinstance(node, (list, tuple)):
        for child in node:
            yield from _walk(child)
        return
    if hasattr(node, "to_plotly_json"):
        yield node
        children = getattr(node, "children", None)
        if children is not None:
            yield from _walk(children)


def _component_ids(layout) -> set[str]:
    return {component.id for component in _walk(layout) if isinstance(getattr(component, "id", None), str)}


def _output_ids(app) -> set[str]:
    """Resolve callback Output ids from Dash 4's callback map (single + multi-output)."""
    ids: set[str] = set()
    for entry in app.callback_map.values():
        declared = entry["output"]
        for item in declared if isinstance(declared, (list, tuple)) else [declared]:
            cid = item.split(".", 1)[0] if isinstance(item, str) else getattr(item, "component_id", None)
            if isinstance(cid, str):
                ids.add(cid)
    return ids


def test_layout_mounts_one_nav_and_view_element_per_view() -> None:
    ids = _component_ids(app_module.app.layout)
    assert "view-nav" in ids
    for view_id in VIEW_IDS:
        assert f"nav-{view_id}" in ids, f"no nav element for {view_id}"
        assert f"view-{view_id}" in ids, f"no view mount for {view_id}"
        assert f"graph-{view_id}" in ids, f"no figure for {view_id}"


def test_every_callback_output_id_exists_in_the_layout() -> None:
    ids = _component_ids(app_module.app.layout)
    outputs = _output_ids(app_module.app)
    assert outputs, "no callbacks registered"
    missing = sorted(outputs - ids)
    assert missing == [], f"callback Output ids absent from layout: {missing}"


def test_scaffold_operating_rules_survive_integration() -> None:
    source = (REPO / "src" / "visualizer" / "app.py").read_text(encoding="utf-8")
    assert "debug=False" in source
    assert "dcc.Interval(" not in source
