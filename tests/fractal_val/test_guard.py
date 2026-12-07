"""WI-104: D-031 loader date-guard tests."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.fractal_val.guard import CUTOFF, assert_cutoff, read_raw


def _dates_frame(dates):
    return pd.DataFrame({"date": pd.to_datetime(dates)})


def test_assert_cutoff_raises_past_cutoff():
    df = _dates_frame(["2025-08-18", "2025-09-01"])
    with pytest.raises(ValueError):
        assert_cutoff(df)


def test_assert_cutoff_passes_at_cutoff():
    assert CUTOFF == np.datetime64("2025-08-20")
    assert_cutoff(_dates_frame(["2025-08-01", "2025-08-20"]))


def test_read_raw_dtypes_and_date(tmp_path):
    path = tmp_path / "symbol=T.parquet"
    pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-08-18", "2025-08-20", "2025-09-01"]),
            "open": [1.0, 2.0, 3.0],
            "high": [1.0, 2.0, 3.0],
            "low": [1.0, 2.0, 3.0],
            "close": [1.0, 2.0, 3.0],
            "volume": [10.0, 20.0, 30.0],
            "average": [1.0, 2.0, 3.0],
            "barCount": [3, 4, 5],
        }
    ).to_parquet(path, index=False)

    out = read_raw(path)

    assert len(out) == 2  # the 2025-09-01 row is clipped at the cutoff
    assert pd.api.types.is_datetime64_any_dtype(out["date"])
    for col in ("open", "high", "low", "close", "average", "volume"):
        assert out[col].dtype == np.float32
    assert out["date"].max() <= pd.Timestamp(CUTOFF)
