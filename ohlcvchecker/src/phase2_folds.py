"""Phase 2 WI-11: fold builder (alignment layer). Writes data/processed/interim/folds.json.

Folds: Y = 2017 .. 2026 (10 folds). For each Y:
  train = dates <= Dec 31 of (Y-2)        (screen uses only these bars)
  val   = calendar year Y-1               (reported, not used for gating)
  test  = calendar year Y                 (WI-13 / WI-14 context only)
Purge: a training row is kept only if its label horizon t1_date is before the embargo cutoff.
Embargo: 120 trading bars before the val start, using the union trading calendar of all symbols.
Thirds: the training span is split into three equal-length date spans (+/-1 day).
Usage: .venv/bin/python src/phase2_folds.py
"""
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

PROC = os.path.expanduser("~/projects/signals/ohlcvchecker/data/processed")
FEAT = f"{PROC}/features.parquet"
OUT = f"{PROC}/interim/folds.json"
YEARS = list(range(2017, 2027))
EMBARGO = 120


def calendar():
    d = pq.read_table(FEAT, columns=["date"]).column("date").to_numpy()
    return np.sort(np.unique(d))


def build():
    cal = pd.DatetimeIndex(calendar())
    first = cal[0]
    folds = []
    for Y in YEARS:
        val_start = pd.Timestamp(f"{Y - 1}-01-01")
        train_end = pd.Timestamp(f"{Y - 2}-12-31")
        i0 = cal.searchsorted(val_start)
        cutoff = cal[max(i0 - EMBARGO, 0)]  # 120 trading bars before val start
        span = pd.Timestamp(train_end) - first
        t1 = first + span / 3
        t2 = first + 2 * span / 3
        folds.append({
            "fold": int(Y),
            "train_start": str(first.date()),
            "train_end": str(train_end.date()),
            "purge_cutoff_t1_before": str(cutoff.date()),
            "embargo_bars": EMBARGO,
            "val": [f"{Y - 1}-01-01", f"{Y - 1}-12-31"],
            "test": [f"{Y}-01-01", f"{Y}-12-31"],
            "thirds": [[str(first.date()), str(t1.date())], [str((t1 + pd.Timedelta(days=1)).date()), str(t2.date())],
                       [str((t2 + pd.Timedelta(days=1)).date()), str(train_end.date())]],
        })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"folds": folds, "calendar_days": int(len(cal))}, open(OUT, "w"), indent=1)
    return folds


if __name__ == "__main__":
    f = build()
    for x in f:
        print(x["fold"], "train<=", x["train_end"], "purge_t1<", x["purge_cutoff_t1_before"])
