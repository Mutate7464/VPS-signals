import os

import numpy as np
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import pytest

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
STORE = f"{PROC}/excursions_ext.parquet"

pytestmark = pytest.mark.skipif(not os.path.exists(STORE), reason="store not built")


def _bars(mkt, sym):
    b = pq.read_table(f"{PROC}/market={mkt}/symbol={sym}.parquet").to_pandas()
    b = b[b["ok"] == True]  # noqa: E712
    b = b[(b[["open", "high", "low", "close"]] > 0).all(axis=1)]
    return b.sort_values("date").reset_index(drop=True)


@pytest.mark.parametrize("t,H", [(500, 3), (1000, 21), (3000, 144)])
def test_store_matches_bruteforce(t, H):
    b = _bars("USD", "AAPL")
    hi = b["high"].to_numpy(float)
    c = b["close"].to_numpy(float)
    d = b["date"].iloc[t]
    mfe_pct = hi[t + 1:t + H + 1].max() / c[t] - 1
    dur_peak = int(np.argmax(hi[t + 1:t + H + 1])) + 1
    path = np.abs(np.diff(c[t:t + H + 1])).sum()
    path_eff = abs(c[t + H] - c[t]) / path
    tbl = ds.dataset(STORE).to_table(filter=(
        (ds.field("market") == "USD") & (ds.field("ticker") == "AAPL")
        & (ds.field("H") == H) & (ds.field("date") == d)))
    assert tbl.num_rows == 1
    row = tbl.to_pylist()[0]
    assert row["mfe_pct"] == pytest.approx(mfe_pct, rel=1e-5, abs=1e-6)
    assert row["dur_peak"] == dur_peak
    assert row["path_eff"] == pytest.approx(path_eff, rel=1e-4, abs=1e-6)


def test_path_eff_is_dimensionless_and_decays_with_horizon():
    t = ds.dataset(STORE).to_table(columns=["H", "path_eff"], filter=ds.field("H").isin([3, 233]))
    med3 = np.median(t.filter(pc.equal(t["H"], 3))["path_eff"].to_numpy())
    med233 = np.median(t.filter(pc.equal(t["H"], 233))["path_eff"].to_numpy())
    assert 0.2 < med3 < 0.8, med3
    assert med233 < 0.2, med233
