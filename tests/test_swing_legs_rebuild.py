"""Phase 2 WI-01: swing-leg rebuild invariants (strict alternation) exercised at small and large R.

R values here are test parameters for the function, not the Phase-2 pivot scales
(R=35/45/60 were withdrawn from config on 2026-11-24 — pivot_R is Fibonacci-only).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from phase1_metrics import atr14, strict_alternation, swing_legs_for_symbol  # noqa: E402


def test_strict_alternation_merges_same_type_and_drops_same_bar():
    piv = [(5, True, 10.0), (9, True, 12.0), (12, False, 3.0), (12, True, 11.0), (20, False, 2.0)]
    out = strict_alternation(piv)
    types = [t for _, t, _ in out]
    assert all(a != b for a, b in zip(types, types[1:]))
    # the two highs merge to the more extreme one; the same-bar high at 12 is dropped
    assert out[0] == (9, True, 12.0)
    assert out[-1] == (20, False, 2.0)


def test_legs_alternate_and_confirm_on_random_walk():
    rng = np.random.default_rng(7)
    n = 1500
    c = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    h = c * (1 + np.abs(rng.normal(0, 0.005, n)))
    l = c * (1 - np.abs(rng.normal(0, 0.005, n)))
    atr = atr14(h, l, c)
    for R in (3, 35, 60):
        legs = [g for g in swing_legs_for_symbol(h, l, c, atr, R_list=(R,))]
        assert legs, f"no legs at R={R}"
        dirs = [g["dir"] for g in legs]
        # strict alternation: consecutive legs never share a direction
        assert all(a == -b for a, b in zip(dirs, dirs[1:])), f"same-direction neighbours at R={R}"
        for g in legs:
            assert g["conf_bar"] == g["i_end"] + R
            assert g["dur_bars"] >= 1
            assert 0.0 <= g["path_eff"] <= 1.0
