"""WI-104: D-031 trials-ledger tests."""

from __future__ import annotations

import pandas as pd
import pytest

from src.fractal_val.ledger import LEDGER_COLUMNS, TrialsLedger


def test_two_appends_failure_row_accepted(tmp_path):
    path = tmp_path / "ledger.csv"
    TrialsLedger.append(
        path,
        {"stage": "A", "config_id": "c1", "status": "OK", "metric_name": "auc",
         "metric_value": 0.51},
    )
    TrialsLedger.append(
        path, {"stage": "A", "config_id": "c2", "status": "FAIL", "note": "no events"}
    )

    out = pd.read_csv(path, dtype={"config_id": str})
    assert len(out) == 2
    assert set(out["config_id"]) == {"c1", "c2"}
    assert "FAIL" in set(out["status"])
    assert list(out.columns) == LEDGER_COLUMNS
    assert out["ts_utc"].notna().all()


def test_duplicate_config_id_rejected(tmp_path):
    path = tmp_path / "ledger.csv"
    row = {"stage": "A", "config_id": "dup", "status": "OK"}
    TrialsLedger(path).append(row)
    with pytest.raises(ValueError):
        TrialsLedger.append(path, row)
    assert len(pd.read_csv(path)) == 1


def test_overwrite_replaces_duplicate(tmp_path):
    path = tmp_path / "ledger.csv"
    TrialsLedger(path).append({"stage": "A", "config_id": "c1", "status": "OK"})
    TrialsLedger(path).append(
        {"stage": "A", "config_id": "c1", "status": "FAIL"}, overwrite=True
    )
    out = pd.read_csv(path, dtype={"config_id": str})
    assert len(out) == 1
    assert out["status"].iloc[0] == "FAIL"
