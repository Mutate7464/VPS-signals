"""WI-12/13/14 output checks: multiplicity counts, no noise survivors, gating consistency."""
import json
import os

import pandas as pd
import pytest

PROC = os.path.expanduser("~/projects/signals/ohlcvchecker/data/processed")
SCREEN = f"{PROC}/viz_prep/phase2_screen.json"
SIDE = f"{PROC}/viz_prep/phase2_barrier_side.json"
THRESH = f"{PROC}/viz_prep/phase2_thresholds.json"
PRUNE = f"{PROC}/interim/prune_log.json"


def _have(p):
    return os.path.exists(p)


@pytest.mark.skipif(not _have(SCREEN), reason="run src/phase2_screen.py first")
def test_screen_counts_and_no_noise_survivors():
    s = json.load(open(SCREEN))
    kept = set(json.load(open(PRUNE))["kept"])
    assert s["n_tests_per_fold"] == 2 * s["n_f"], "test count must be 2 x N_f"
    assert not [f for f in s["survivors_7of10"] if f.startswith("noise_")], "noise control survived"
    assert set(s["survivors_7of10"]) <= kept, "survivor not in the pruned feature set"


@pytest.mark.skipif(not _have(SIDE), reason="run src/phase2_barrier_side.py first")
def test_barrier_side_names_a_side_per_fold():
    b = json.load(open(SIDE))
    for fold, v in b["per_fold"].items():
        assert v["side"] in ("upper", "floor"), f"fold {fold} has no side"
        assert v["upper_wins"] + v["floor_wins"] == v["n_features"]
    assert b["winner"] in ("upper", "floor", "inconclusive")


@pytest.mark.skipif(not _have(THRESH), reason="run src/phase2_thresholds.py first")
def test_thresholds_grid_and_gate():
    t = json.load(open(THRESH))
    assert t["n_rule_grid_points"] == 16, "§6 defines 16 grid points"
    for r in t["rules"]:
        assert r["folds_survived"] <= r["folds_tested"]
        if r["pass_7of10"]:
            assert r["folds_survived"] >= 7
    # every passing rule must be sign-stable where tested
    for d in t["detail"]:
        if d["status"] == "ok" and d.get("survived_fold"):
            assert d["net_lift"] > 0
