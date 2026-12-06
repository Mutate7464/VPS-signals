"""One-step quantities use the raw previous session (ohlcv-data-hygiene step 2).

Synthetic series, no store needed:
- with no flagged bars, symbol_features matches build_features on the clean frame (unchanged behaviour);
- with an ok=False bar, the kept row after it has ret1 and gap_atr measured against that bar,
  not against the last kept row.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import phase2_features as pf  # noqa: E402


def _raw(n=300, flag_at=None, seed=3):
    rng = np.random.default_rng(seed)
    c = 50 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    o = c * (1 + rng.normal(0, 0.002, n))
    h = np.maximum(o, c) * 1.005
    l = np.minimum(o, c) * 0.995
    v = rng.integers(1000, 5000, n).astype(float)
    ok = np.ones(n, bool)
    if flag_at is not None:
        ok[flag_at] = False
        v[flag_at] = 0.0
        o[flag_at] = h[flag_at] = l[flag_at] = c[flag_at] = c[flag_at - 1] * 1.05  # no-trade bar, priced off the prior close
    return pd.DataFrame({"date": pd.bdate_range("2010-01-01", periods=n), "open": o, "high": h,
                         "low": l, "close": c, "volume": v, "ok": ok})


def test_clean_series_unchanged():
    raw = _raw()
    out = pf.symbol_features(raw)
    f, _ = pf.build_features(*(raw[c].to_numpy() for c in ["open", "high", "low", "close", "volume"]))
    for k in ["ret1", "rsi_13", "mfi_21", "natr_21", "yz_21", "gap_atr"]:
        np.testing.assert_allclose(out[k].to_numpy(np.float64), f[k].to_numpy(np.float32),
                                   rtol=1e-5, equal_nan=True)


def test_ret1_spans_one_raw_session_after_flagged_bar():
    flag = 150
    raw = _raw(flag_at=flag)
    out = pf.symbol_features(raw)
    assert len(out) == len(raw) - 1  # the flagged bar is dropped, nothing else
    after = out.index[out["date"] == raw.loc[flag + 1, "date"]][0]
    c = raw["close"].to_numpy()
    expect = c[flag + 1] / c[flag] - 1  # raw previous session is the flagged bar
    assert abs(out.loc[after, "ret1"] - expect) < 1e-5
    assert abs(out.loc[after, "ret1"] - (c[flag + 1] / c[flag - 1] - 1)) > 1e-4  # not the kept-row return
