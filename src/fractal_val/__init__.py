"""D-031 Phase-0 infra: Decision-4 fractal-swing target validation.

Predictive-only (gate layer 1). Enforces the frozen data cutoff 2025-08-20 on
every raw read and records one trials-ledger row per evaluated combination
(failures included). Invariants: n_jobs=2, float32 immediately, symbol-sequential
reads, no secrets, no live trading.
"""

from __future__ import annotations

from .guard import CUTOFF, RAW_ROOT, assert_cutoff, read_raw
from .ledger import LEDGER_COLUMNS, LEDGER_PATH, TrialsLedger

__all__ = [
    "CUTOFF",
    "RAW_ROOT",
    "assert_cutoff",
    "read_raw",
    "LEDGER_COLUMNS",
    "LEDGER_PATH",
    "TrialsLedger",
]
