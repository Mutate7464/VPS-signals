"""Phase 2 WI-07: leakage (truncation) and scale-invariance gate on the 20-symbol pilot.

- test_phase2_leakage.py : features computed on series truncated at t equal the full-series
  values at t, for 500 random (symbol, t) pairs.
- test_scale_invariance.py : prices x10 and volume /10 leave every feature unchanged (rel 1e-5),
  and every stored feature column is float32.
Both use the same pilot selection as src/phase2_features.py --pilot 20.
"""
import glob
import os
import sys

import numpy as np
import pyarrow.parquet as pq
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import phase2_features as pf  # noqa: E402

PILOT_DIR = pf.PILOT_DIR


def pilot_frames(n_per_market=10):
    out = []
    for mkt in ("USD", "CAD"):
        got = 0
        for f in sorted(glob.glob(f"{pf.PROC}/market={mkt}/symbol=*.parquet")):
            if got >= n_per_market:
                break
            df = pf.clean_frame(pq.read_table(f).to_pandas())
            if len(df) >= pf.MINB:
                out.append((mkt, os.path.basename(f), df))
                got += 1
    return out


def _arrays(df):
    return (df["open"].to_numpy(float), df["high"].to_numpy(float), df["low"].to_numpy(float),
            df["close"].to_numpy(float), df["volume"].to_numpy(float))


def _feat_matrix(df):
    f, _ = pf.build_features(*_arrays(df))
    names = list(f)
    return names, np.column_stack([f[k].to_numpy(np.float64) for k in names])


@pytest.fixture(scope="module")
def frames():
    return pilot_frames()


def test_truncation_equals_full_series_at_t(frames):
    rng = np.random.default_rng(42)
    checks, failures = 0, []
    per_sym = max(1, 500 // len(frames))
    for mkt, base, df in frames:
        names, full = _feat_matrix(df)
        n = len(df)
        lo = pf.MINB  # beyond the min-history floor, so warm-up is not the only thing tested
        for t in rng.integers(lo, n, size=per_sym):
            _, trunc = _feat_matrix(df.iloc[: t + 1])
            a, b = full[t], trunc[-1]
            checks += 1
            both_nan = np.isnan(a) & np.isnan(b)
            ok = both_nan | (np.isclose(a, b, rtol=1e-5, atol=1e-7, equal_nan=False))
            if not ok.all():
                bad = [names[i] for i in np.where(~ok)[0]][:5]
                failures.append((mkt, base, int(t), bad))
    assert checks >= 500 - len(frames), f"only {checks} checks"
    assert not failures, f"leakage: {failures[:5]}"
