"""D-031 trials ledger: one row per evaluated combination, failures included.

Every evaluation (Task A census, Task B tear sheets, Task D nulls, ...) appends a
row to ``reports/fractal_val/ledger.csv``. Appends are atomic (temp file +
``os.replace``). A duplicate ``config_id`` re-append is rejected unless
``overwrite=True`` (which replaces the prior row for that ``config_id``).
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
LEDGER_PATH = REPO_ROOT / "reports" / "fractal_val" / "ledger.csv"
LEDGER_COLUMNS = [
    "ts_utc",
    "stage",
    "config_id",
    "status",
    "metric_name",
    "metric_value",
    "note",
]
REQUIRED_COLUMNS = ("stage", "config_id", "status")


class TrialsLedger:
    """Append-only CSV ledger keyed on ``config_id``."""

    def __init__(self, csv_path=LEDGER_PATH):
        self.csv_path = Path(csv_path)

    def append(self, row_dict=None, *, overwrite=False):
        """Append one evaluated combination and return the ledger path.

        Usable as ``TrialsLedger(csv_path).append(row)`` or, per the WI contract,
        ``TrialsLedger.append(csv_path, row)``.
        """
        csv_path = self.csv_path if isinstance(self, TrialsLedger) else Path(self)
        if not isinstance(row_dict, dict):
            raise TypeError("append expects a row_dict mapping")
        missing = [c for c in REQUIRED_COLUMNS if row_dict.get(c) in (None, "")]
        if missing:
            raise KeyError(f"ledger row missing required fields {missing}")
        cfg = str(row_dict["config_id"])
        existing = TrialsLedger._read(csv_path)
        dup = existing["config_id"].astype(str).eq(cfg)
        if bool(dup.any()) and not overwrite:
            raise ValueError(
                f"duplicate config_id {cfg!r} already in {csv_path} "
                "(overwrite=True to replace)"
            )
        row = {c: row_dict.get(c, "") for c in LEDGER_COLUMNS}
        row["ts_utc"] = row_dict.get("ts_utc") or datetime.now(
            timezone.utc
        ).isoformat(timespec="seconds")
        if overwrite:
            existing = existing[~dup]
        combined = pd.concat(
            [existing, pd.DataFrame([row], columns=LEDGER_COLUMNS)], ignore_index=True
        )
        TrialsLedger._write(csv_path, combined)
        return csv_path

    @staticmethod
    def _read(csv_path):
        if not csv_path.exists():
            return pd.DataFrame(columns=LEDGER_COLUMNS)
        return pd.read_csv(csv_path, dtype={"config_id": str})

    @staticmethod
    def _write(csv_path, frame):
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = csv_path.with_name(csv_path.name + ".tmp")
        frame.to_csv(tmp, index=False)
        os.replace(tmp, csv_path)
