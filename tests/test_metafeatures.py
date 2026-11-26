"""WI-09 metafeatures: truncation test (values at t must not change when data after t is removed)."""
import os
import sys

import numpy as np
import pyarrow.parquet as pq
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import phase2_features as pf  # noqa: E402
import phase2_meta as pm  # noqa: E402
from test_phase2_leakage import pilot_frames  # noqa: E402

COLS = ["vol_reg", "trd_reg", "rvol_hi", "gap_day", "atr_gap"]


@pytest.fixture(scope="module")
def frames():
    return pilot_frames(n_per_market=3)


def _meta(df):
    f, _ = pf.build_features(df["open"], df["high"], df["low"], df["close"], df["volume"])
    feat = {"rvol_21": f["rvol_21"].to_numpy(float), "gap_atr": f["gap_atr"].to_numpy(float)}
    import pandas as pd
    return pm.meta_for(df, pd.DataFrame(feat))


def test_metafeatures_truncation_invariant(frames):
    rng = np.random.default_rng(3)
    checks, bad = 0, []
    for mkt, base, df in frames:
        full = _meta(df)
        n = len(df)
        for t in rng.integers(pf.MINB, n, size=20):
            tr = _meta(df.iloc[: t + 1])
            for c in COLS:
                a, b = full[c].iloc[t], tr[c].iloc[-1]
                checks += 1
                if not np.isclose(float(a), float(b), equal_nan=True):
                    bad.append((base, int(t), c, a, b))
    assert checks > 0
    assert not bad, f"non-causal metafeature: {bad[:5]}"


def test_calendar_is_display_only():
    import yaml
    # mwf must not appear in any screening feature list (it is a display column)
    names = [m["name"] for m in yaml.safe_load(open(pf.MANIFEST))]
    assert "mwf" not in names and "wd" not in names
