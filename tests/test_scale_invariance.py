"""WI-07 scale-invariance and dtype gate (pilot symbols)."""
import os
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import phase2_features as pf  # noqa: E402
from test_phase2_leakage import _arrays, pilot_frames  # noqa: E402


@pytest.fixture(scope="module")
def frames():
    return pilot_frames(n_per_market=5)


def test_prices_x10_volume_div10_leaves_features_unchanged(frames):
    failures = []
    for mkt, base, df in frames:
        o, h, l, c, v = _arrays(df)
        f1, _ = pf.build_features(o, h, l, c, v)
        f2, _ = pf.build_features(o * 10, h * 10, l * 10, c * 10, v / 10)
        for k in f1:
            a, b = f1[k].to_numpy(float), f2[k].to_numpy(float)
            if not np.array_equal(np.isnan(a), np.isnan(b)):
                failures.append((base, k, "nan-pattern"))
                continue
            m = ~np.isnan(a)
            if not np.allclose(a[m], b[m], rtol=1e-5, atol=1e-9):
                failures.append((base, k, float(np.nanmax(np.abs(a[m] - b[m])))))
    assert not failures, f"scale-variant features: {failures[:8]}"


def test_pilot_parts_are_float32_and_feature_columns_match_manifest():
    files = pf.glob.glob(f"{pf.PILOT_DIR}/market=*/symbol=*.parquet")
    assert files, "run src/phase2_features.py --pilot 20 first"
    import pyarrow.parquet as pq
    import yaml
    manifest = [m["name"] for m in yaml.safe_load(open(pf.MANIFEST))]
    for f in files:
        t = pq.read_table(f)
        feat_cols = [c for c in t.column_names if c not in ("market", "ticker", "date")]
        assert set(feat_cols) == set(manifest), f"{f}: columns differ from manifest"
        for c in feat_cols:
            assert t.schema.field(c).type == pa.float32(), f"{f}: {c} is {t.schema.field(c).type}"
        assert len(manifest) <= 320
