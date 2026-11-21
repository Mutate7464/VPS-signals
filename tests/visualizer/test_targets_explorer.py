"""WI-101 — frozen first-touch reproduction + lever recompute budget + nav mount."""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
import pytest
from dash import Dash, html

from src.visualizer.views import targets_explorer as te


class FakeLoader:
    """Minimal cached-OHLCV loader: one symbol frame, no disk I/O."""

    def __init__(self, frame):
        self.frame = frame

    def sample_ohlcv(self, market, symbol):
        return self.frame


def _flat_frame(n=10):
    """Constant close=100 so barriers are exact: k=2, sigma=0.01 -> 98 / 102."""
    return np.full(n, 100.0, dtype="float32"), np.full(n, 0.01, dtype="float32")


def test_first_touch_frozen_case():
    """Reproduces the D-022 committed-label first-touch geometry on a frozen case."""
    close, sigma = _flat_frame()
    n = len(close)

    def labels(high, low, state, h=5):
        return te.first_touch_labels(close, np.asarray(high, "float32"), np.asarray(low, "float32"),
                                     [0], [state], 2.0, h, sigma=sigma)

    hi_up = [100, 101, 103, 100, 100, 100, 100, 100, 100, 100]
    lo_up = [100, 99, 99, 100, 100, 100, 100, 100, 100, 100]
    hi_dn = [100, 101, 101, 100, 100, 100, 100, 100, 100, 100]
    lo_dn = [100, 99, 97, 100, 100, 100, 100, 100, 100, 100]
    hi_flat = [100, 101, 101, 100, 100, 100, 100, 100, 100, 100]
    lo_flat = [100, 99, 99, 100, 100, 100, 100, 100, 100, 100]

    profit = labels(hi_up, lo_up, "at_bottom")  # high 103 crosses upper 102
    assert int(profit.loc[0, "b_profit"]) == 1
    stop = labels(hi_dn, lo_dn, "at_bottom")  # low 97 crosses lower 98
    assert int(stop.loc[0, "b_stop"]) == 1
    hold = labels(hi_flat, lo_flat, "at_bottom")  # no barrier within h
    assert int(hold.loc[0, "b_hold"]) == 1
    short = labels(hi_dn, lo_dn, "at_top")  # short profit barrier is the lower one
    assert int(short.loc[0, "b_profit"]) == 1
    assert int(profit.loc[0, list(te.BARRIER_COLUMNS)].sum()) == 1
    assert n == 10  # frozen frame size guard

    # Frozen 3-event frame: profit, hold, stop -> exact distribution + balance (DoD 2).
    hi = np.full(12, 100.0, dtype="float32")
    lo = np.full(12, 100.0, dtype="float32")
    hi[2] = 103.0  # profit (upper) for event@0
    lo[10] = 97.0  # stop (lower) for event@8
    frozen = te.first_touch_labels(np.full(12, 100.0, "float32"), hi, lo,
                                   [0, 4, 8], ["at_bottom"] * 3, 2.0, 3, sigma=np.full(12, 0.01, "float32"))
    counts = {c: int(frozen[c].sum()) for c in te.BARRIER_COLUMNS}
    assert counts == {"b_profit": 1, "b_stop": 1, "b_hold": 1}
    assert all(abs(float(frozen[c].mean()) - 1.0 / 3.0) < 1e-9 for c in te.BARRIER_COLUMNS)


def test_readout_balance_and_latency():
    """Class balance/outcome counts are exact; p95 recompute stays under 1 s."""
    n = 4000
    rng = np.random.default_rng(0)
    close = (100 + np.cumsum(rng.normal(0, 0.5, n))).astype("float32")
    frame = pd.DataFrame({"close": close, "high": close + 0.5, "low": close - 0.5})
    loader = FakeLoader(frame)
    idx = np.array([10, 50, 100, 200, 400, 800], dtype="int64")
    states = np.array(["at_bottom"] * 3 + ["at_top"] * 3, dtype=object)

    payload = te.compute_readout(loader, "USD", "TEST", "at_bottom", 2.0, 21, events=(idx, states))
    assert payload["n_events"] == 6
    assert sum(payload["counts"].values()) == 6
    assert abs(sum(payload["balance"].values()) - 1.0) < 1e-6

    times = []
    for _ in range(10):
        t0 = time.perf_counter()
        te.compute_readout(loader, "USD", "TEST", "at_bottom", 2.0, 21)  # full path: swings + labels
        times.append(time.perf_counter() - t0)
    assert float(np.percentile(times, 95)) < 1.0


def test_factories_and_register(monkeypatch):
    """View factories produce a figure/readout; register mounts idempotently."""
    close, sigma = _flat_frame()
    frame = pd.DataFrame({"close": close, "high": close + 1, "low": close - 1})
    loader = FakeLoader(frame)

    payload = te.build_view(loader, market="USD", symbol="TEST", state="at_bottom", k=1.5, h=21)
    assert payload["symbol"] == "TEST" and payload["n_bars"] == len(frame)
    assert te.figures(payload)["outcome"] is not None
    assert "events=" in te.serialize_payload(payload)

    # WI-100 nav convention: app.py calls module.build_view(loader=..., spec=spec).
    monkeypatch.setattr(te, "sampled_ohlcv_paths", lambda *a, **kw: [("USD", "TEST", None)])
    nav_payload = te.build_view(loader=loader, spec={"market": "USD"})
    assert nav_payload["symbol"] == "TEST" and nav_payload["n_events"] >= 0
    assert te.figures(nav_payload)["outcome"] is not None

    app = Dash(__name__)
    app.layout = html.Div()
    assert te.register(app, loader) is app
    assert app._targets_explorer_registered
    te.register(app, loader)  # idempotent — no duplicate mount
    assert te.VIEW_NAME == "targets_explorer"


def test_barrier_grid_and_choices():
    assert te.K_CHOICES == (1.5, 2.0)
    assert te.H_CHOICES == (21, 55)
    close, sigma = _flat_frame()
    for k in te.K_CHOICES:
        lab = te.first_touch_labels(close, close + 2, close - 2, [0], ["at_bottom"], k, 21, sigma=sigma)
        assert int(lab.loc[0, list(te.BARRIER_COLUMNS)].sum()) == 1
    flat = te.first_touch_labels(close, close + 2, close - 2, [0], ["at_bottom"], 1.5, 21,
                                 sigma=np.zeros_like(close))
    assert int(flat.loc[0, "b_hold"]) == 1  # no sigma -> no barrier, vertical only
