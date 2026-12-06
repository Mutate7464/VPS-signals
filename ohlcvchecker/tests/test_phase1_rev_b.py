import os

import numpy as np
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import pytest
import yaml

from phase1_metrics import (
    atr14,
    atr_gap_series,
    gap_day_series,
    pivot_flags,
    rvol_hi_series,
    swing_legs_for_symbol,
    zone_series,
)

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
STORE = f"{PROC}/excursions_ext.parquet"
LEGS = f"{PROC}/swing_legs.parquet"
_CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
R_SET = set(int(r) for r in _CFG["target_eda"]["pivot_R"])


def test_atr_gap_series_hand_checked():
    o = np.array([10.0, 11.0, 12.0])
    c = np.array([10.0, 10.0, 10.0])
    atr = np.array([2.0, 2.0, 2.0])
    g = atr_gap_series(o, c, atr)
    assert np.isnan(g[0])
    assert g[1] == pytest.approx(0.5)
    assert g[2] == pytest.approx(1.0)
    gd = gap_day_series(o, c, atr, threshold=0.5)
    assert list(gd) == [0, 0, 1]  # strictly exceeds
    # zero ATR -> NaN gap, gap_day 0
    assert np.isnan(atr_gap_series(o, c, np.zeros(3))[1])
    assert gap_day_series(o, c, np.zeros(3))[1] == 0


def test_rvol_hi_series():
    r = np.array([np.nan, 1.0, 1.5, 2.0])
    assert list(rvol_hi_series(r)) == [0, 0, 1, 1]


def _zigzag(n=60):
    # deterministic up/down waves so pivots exist
    t = np.arange(n)
    c = 100 + 10 * np.sin(t / 4.0)
    o = np.concatenate([[c[0]], c[:-1]])
    h = np.maximum(o, c) + 0.5
    l = np.minimum(o, c) - 0.5
    return o, h, l, c


def test_zone_series_causal_and_bounded():
    o, h, l, c = _zigzag()
    zone, prox = zone_series(h, l, c, R=3)
    assert zone.dtype == np.int8
    assert set(np.unique(zone)).issubset({-2, -1, 0, 1, 2})
    # first R bars: no pivot can be confirmed yet
    assert (zone[:3] == 0).all()
    assert np.isnan(prox[:3]).all()
    finite = prox[np.isfinite(prox)]
    assert len(finite) > 0 and (finite >= 0).all()
    # zone +/-2 only when prox in 5% band
    top = zone == 2
    bot = zone == -2
    assert (prox[top] <= 0.05).all()
    assert (prox[bot] <= 0.05).all()
    # causality: truncating future bars does not change zone/prox up to t
    z2, p2 = zone_series(h[:40], l[:40], c[:40], R=3)
    assert np.array_equal(zone[:40], z2)
    assert np.allclose(prox[:40], p2, equal_nan=True)


def test_swing_legs_hand_checked():
    o, h, l, c = _zigzag(120)
    atr = atr14(h, l, c)
    legs = swing_legs_for_symbol(h, l, c, atr, R_list=(3,))
    assert len(legs) > 0
    assert {leg["dir"] for leg in legs} == {1, -1}
    for leg in legs:
        i0, i1 = leg["i_start"], leg["i_end"]
        assert leg["conf_bar"] == i1 + 3
        assert leg["dur_bars"] == i1 - i0 > 0
        assert leg["R"] == 3
        p0 = l[i0] if leg["dir"] == 1 else h[i0]
        p1 = h[i1] if leg["dir"] == 1 else l[i1]
        assert leg["pct_chg"] == pytest.approx((p1 - p0) / p0 * 100)
        assert leg["atr_chg"] == pytest.approx((p1 - p0) / atr[i1])
        assert leg["vel_pct"] == pytest.approx(leg["pct_chg"] / leg["dur_bars"])
        mid = np.abs(np.diff(c[i0:i1 + 1])).sum()
        path = abs(c[i0] - p0) + mid + abs(p1 - c[i1])
        assert leg["path_eff"] == pytest.approx(abs(p1 - p0) / path)
        assert 0 <= leg["path_eff"] <= 1  # Kaufman-ER-style, bounded
        # endpoints are genuine pivots
        assert pivot_flags(h, True, 3)[i1] if leg["dir"] == 1 else True
        assert pivot_flags(l, False, 3)[i0] if leg["dir"] == 1 else True


@pytest.mark.skipif(not os.path.exists(STORE), reason="store not built")
def test_store_new_columns_bruteforce():
    b = pq.read_table(f"{PROC}/market=USD/symbol=AAPL.parquet").to_pandas()
    b = b[b["ok"] == True]  # noqa: E712
    b = b[(b[["open", "high", "low", "close"]] > 0).all(axis=1)]
    b = b.sort_values("date").reset_index(drop=True)
    o, h, l, c, v = (b[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    atr = atr14(h, l, c)
    zone, prox = zone_series(h, l, c, R=3)
    t, H = 1000, 233
    d = b["date"].iloc[t]
    tbl = ds.dataset(STORE).to_table(filter=(
        (ds.field("market") == "USD") & (ds.field("ticker") == "AAPL")
        & (ds.field("H") == H) & (ds.field("date") == d)))
    assert tbl.num_rows == 1
    row = tbl.to_pylist()[0]
    assert row["zone"] == int(zone[t])
    assert row["atr_gap"] == pytest.approx(abs(o[t] - c[t - 1]) / atr[t], rel=1e-5)
    assert row["gap_day"] == (1 if abs(o[t] - c[t - 1]) / atr[t] > 0.5 else 0)
    if np.isfinite(prox[t]):
        assert row["zone_prox_pct"] == pytest.approx(float(prox[t]), rel=1e-5)
    assert row["rvol_hi"] in (0, 1)


@pytest.mark.skipif(not os.path.exists(LEGS), reason="swing legs not built")
def test_swing_legs_parquet_bruteforce():
    tbl = pq.read_table(LEGS).to_pandas()
    assert len(tbl) > 0
    assert set(tbl["dir"].unique()) == {1, -1}
    assert set(tbl["R"].unique()).issubset(R_SET)  # configured pivot series (horizon_bars)
    assert tbl["R"].max() > 127  # large R (144/233) must not overflow the column dtype
    assert (tbl["conf_bar"] == tbl["i_end"] + tbl["R"]).all()
    assert (tbl["dur_bars"] == tbl["i_end"] - tbl["i_start"]).all()
    assert (tbl["dur_bars"] > 0).all()
    diff = (tbl["vel_pct"] - tbl["pct_chg"] / tbl["dur_bars"]).abs()
    assert (diff < 1e-3 + 1e-4 * tbl["vel_pct"].abs()).all()
    # path efficiency is a bounded Kaufman-ER-style ratio in [0, 1]
    assert tbl["path_eff"].between(0.0, 1.0).all()
    # spot-check one leg against raw bars
    r = tbl.iloc[0]
    b = pq.read_table(f"{PROC}/market={r['market']}/symbol={r['ticker']}.parquet").to_pandas()
    b = b[b["ok"] == True]  # noqa: E712
    b = b[(b[["open", "high", "low", "close"]] > 0).all(axis=1)]
    b = b.sort_values("date").reset_index(drop=True)
    assert b["date"].iloc[int(r["i_start"])] == r["date_start"]
    assert b["date"].iloc[int(r["i_end"])] == r["date_end"]
    p0 = b["low"].iloc[int(r["i_start"])] if r["dir"] == 1 else b["high"].iloc[int(r["i_start"])]
    p1 = b["high"].iloc[int(r["i_end"])] if r["dir"] == 1 else b["low"].iloc[int(r["i_end"])]
    assert r["pct_chg"] == pytest.approx((p1 - p0) / p0 * 100, rel=1e-4)
