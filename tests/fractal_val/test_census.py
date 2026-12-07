"""WI-107: D-031 Task A census, drop rules and STOP check (synthetic universe).

Verify: `uv run pytest tests/fractal_val/test_census.py -q --tb=short --maxfail=1`
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from src.fractal_val.census import (
    EVENT_ROW_COLUMNS,
    LADDER,
    PROFILE_OFFSETS,
    _rows as post_rows,
    drop_verdicts,
    run_census,
    stop_check,
    swing_stats,
    window_summary,
)
from src.fractal_val.ledger import LEDGER_COLUMNS

MARKET = "USD"


def _rows(counts_by_n, *, size_atr=1.0, label=-1.0, sector="Tech", year=2018):
    """Event-row frame with ``counts_by_n[N]`` post-filter events per window."""
    recs = []
    for N, n in counts_by_n.items():
        for k in range(n):
            rec = {col: np.nan for col in EVENT_ROW_COLUMNS}
            rec.update({
                "symbol": "SYN", "N": int(N),
                "event_date": pd.Timestamp(f"{year}-01-01") + pd.Timedelta(days=k),
                "side": 1 if k % 2 == 0 else -1, "swing_i": 10 * k + 5,
                "swing_size_pct": 0.02 + 0.01 * ((k % 7) - 3) / 3.0,
                "swing_size_atr": size_atr, "pre_filter": True, "atr_pct": 0.02,
                "sector": sector, "year": year, "label": label,
                "mfe": 0.01, "mae": -0.01, "bars_to_touch": 5.0, "censored": False,
            })
            for off in PROFILE_OFFSETS:
                rec[f"pre_ret_{off}"] = 0.001 * off
            recs.append(rec)
    return pd.DataFrame(recs, columns=EVENT_ROW_COLUMNS)


def _census(rows, span_years=1.0):
    summary = window_summary(rows, market=MARKET, span_years=span_years)
    verdicts = drop_verdicts(summary)
    return summary, verdicts, stop_check(summary, verdicts, rows, market=MARKET)


def test_trigger_1_and_3_fire_as_designed():
    counts = {N: (10 if i < 7 else 100) for i, N in enumerate(LADDER)}
    rows = _rows(counts, label=-1.0)  # every class share 100% -> trigger 1
    _, verdicts, stop = _census(rows)

    assert stop["n_windows"] == 10 and stop["majority_threshold"] == 6
    assert stop["triggers"]["1_class_share_above_80pct"] is True
    assert stop["triggers"]["3_majority_windows_below_30_events_per_year"] is True
    assert stop["triggers"]["2_majority_survivors_fail_year_test"] is False
    assert stop["triggers"]["4_majority_windows_pre_filter_median_below_0.5atr"] is False
    assert stop["triggers"]["5_zero_windows_survive"] is False
    assert stop["verdict"] == "STOP" and stop["fired"]
    # seven windows are below 30 events/yr -> diagnostic, the three big ones keep
    diag = verdicts[verdicts["status"] == "diagnostic"]
    assert len(diag) == 7
    assert diag["reasons"].str.contains("events_per_year<30").all()
    assert int(verdicts["survives"].sum()) == 3


def test_pre_filter_median_drop_and_trigger_4():
    counts = {N: (100 if i < 3 else 10) for i, N in enumerate(LADDER)}
    rows = _rows(counts, size_atr=0.3)
    _, verdicts, stop = _census(rows)

    assert int((verdicts["status"] == "diagnostic").sum()) == 10
    assert verdicts["reasons"].str.contains("pre_filter_median<0.5ATR").any()
    assert stop["triggers"]["4_majority_windows_pre_filter_median_below_0.5atr"] is True
    assert stop["triggers"]["5_zero_windows_survive"] is True
    assert stop["verdict"] == "STOP"


def test_stop_check_reports_none_fired_explicitly():
    rows = _rows({N: 100 for N in LADDER})
    rows["label"] = np.tile([1.0, -1.0, 0.0], len(rows) // 3 + 1)[: len(rows)]
    summary, verdicts, stop = _census(rows)

    assert (verdicts["status"] == "keep").all()
    assert stop["fired"] == [] and stop["stop_summary"] == "none fired"
    assert stop["verdict"] == "CONTINUE"
    assert stop["counts"]["surviving"] == 10 and stop["counts"]["class_n"] > 0
    pooled = summary[summary["split_type"] == "pooled"]
    assert pooled["events_per_year"].eq(100.0).all()
    assert pooled["overlap_rate"].notna().all()  # 10-bar spacing < 21-bar vertical
    assert pooled["duration_median"].eq(10.0).all()
    assert set(summary["split_type"]) >= {"pooled", "vol_tercile", "sector", "year", "half"}


def test_overlap_and_duration_helpers():
    rows = _rows({3: 2})
    post = post_rows(rows)
    overlap, duration = swing_stats(post)
    assert overlap == pytest.approx(1.0)
    assert duration == pytest.approx(10.0)
    empty_overlap, empty_duration = swing_stats(post_rows(rows.iloc[0:0]))
    assert np.isnan(empty_overlap) and np.isnan(empty_duration)


def _synthetic(n=400, symbol="SYN"):
    base = np.tile(np.array([0, 1, 2, 3, 2, 1, 0, -1], dtype="float64"), n // 8 + 1)[:n] + 10.0
    return pd.DataFrame({
        "date": pd.date_range("2016-01-01", periods=n),
        "open": base, "high": base + 0.5, "low": base - 0.5, "close": base,
        "symbol": symbol,
    })


def test_run_census_synthetic_universe_writes_tables_and_ledger(tmp_path):
    ladder = (3, 5, 8, 999)  # 999 has no eligible symbols -> failure row
    out = tmp_path / "out"
    ledger = tmp_path / "ledger.csv"
    res = run_census(MARKET, ["SYN"], out, ladder=ladder, ledger_path=ledger,
                     sector_map={"SYN": "Tech"},
                     reader=lambda sym: _synthetic(), smoke=True)

    assert (out / "window_summary.csv").exists()
    assert (out / "drop_verdicts.csv").exists()
    stop = json.loads((out / "stop_check.json").read_text())
    assert stop["stop_summary"] and stop["verdict"] in {"STOP", "CONTINUE"}
    assert stop["n_windows"] == len(ladder)

    verdicts = pd.read_csv(out / "drop_verdicts.csv")
    assert list(verdicts["N"]) == list(ladder)
    assert verdicts.loc[verdicts["N"] == 999, "status"].iloc[0] == "diagnostic"

    led = pd.read_csv(ledger, dtype={"config_id": str})
    assert list(led.columns) == LEDGER_COLUMNS
    assert len(led) >= len(ladder)  # one row per evaluated window
    assert "FAIL" in set(led["status"])  # failure row included
    assert set(led["config_id"]) == {f"A-census:{MARKET}:N{N}:v21" for N in ladder}
    assert res["rows"]["pre_filter"].any()
