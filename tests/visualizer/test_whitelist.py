"""WI-090: whitelist export validator - one negative test per banned namespace.

The validator is the only choke point between the workbench and a future gate WI, so
the negatives are the point: every banned column *must* fail, a key used as a value must
fail, a non-float32 value must fail and a non-finite value must fail. The positive route
round-trips real CAD feature data through ``state/viz/exports/`` and re-validates it with
``verify_export``. Output carries no verdict field anywhere.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from src.visualizer import kpi
from src.visualizer import export
from src.visualizer.loader import VisualizerLoader

MARKET = "CAD"
KEYS = ["date", "symbol", "market"]
VALUES = ["rsi_14", "atr_pct_20"]


def synthetic_frame() -> pd.DataFrame:
    """Two key-only rows plus whitelisted float32 features (one NaN in atr_pct_20)."""
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-01-02", "2026-01-05"]),
            "symbol": pd.Categorical(["A", "A"]),
            "market": pd.Categorical(["USD", "USD"]),
            "rsi_14": np.array([0.5, 0.7], dtype="float32"),
            "atr_pct_20": np.array([1.0, np.nan], dtype="float32"),
        }
    )


@pytest.fixture(scope="module")
def cad_frame() -> pd.DataFrame:
    """Real CAD feature rows (the cheap market) through the projected loader."""
    loader = VisualizerLoader()
    frame = loader.load_columns(MARKET, VALUES)
    return frame.iloc[-4000:].reset_index(drop=True)


# ── negatives: one per banned namespace ────────────────────────────────────
@pytest.mark.parametrize(
    "banned",
    [
        "close",            # raw-price column
        "atr",              # ATR column
        "state",            # regime state
        "fwd_atr_ret_15",   # forward return
        "fwd_atr_ret_20",
        "y_y_20d_up",       # touch label
        "y_20d_stay",       # targets-file label
        "y_15d_low",
        "p_y_20d_up",       # model prediction
        "fold_y_20d_up",    # fold id
        "target",           # target-derived
        "label_up",         # label-derived
    ],
)
def test_banned_column_is_refused_by_validate_and_build(tmp_path, banned: str) -> None:
    frame = synthetic_frame()
    frame[banned] = np.array([0.1, 0.2], dtype="float32")
    with pytest.raises(export.BannedColumnError):
        export.validate_columns([banned])
    with pytest.raises(export.BannedColumnError):
        export.build_export(frame, KEYS, ["rsi_14", banned], "bad", state_dir=tmp_path)
    assert not (tmp_path / "exports" / "bad.parquet").exists()


def test_unknown_column_is_refused_by_the_closed_allow_list(tmp_path) -> None:
    frame = synthetic_frame()
    frame["open"] = np.array([1.0, 2.0], dtype="float32")
    frame["not_a_feature"] = np.array([1.0, 2.0], dtype="float32")
    for name in ("open", "volume", "not_a_feature"):
        if name not in frame.columns:
            frame[name] = np.array([1.0, 2.0], dtype="float32")
        with pytest.raises(export.BannedColumnError):
            export.build_export(frame, KEYS, [name], "bad", state_dir=tmp_path)


def test_keys_are_keys_only() -> None:
    frame = synthetic_frame()
    with pytest.raises(export.BannedColumnError):
        export.validate_columns(["date"])  # a key may not be a value column
    with pytest.raises(export.BannedColumnError):
        export.validate_keys(["rsi_14"])  # a feature may not be a key
    with pytest.raises(export.ExportError):
        export.validate_keys([])
    with pytest.raises(export.ExportError):
        export.validate_columns([])


def test_non_float32_value_is_refused() -> None:
    frame = synthetic_frame()
    frame["rsi_14"] = frame["rsi_14"].astype("float64")
    with pytest.raises(export.DtypeError, match="float32"):
        export.validate_frame(frame, KEYS, ["rsi_14"])


def test_non_finite_and_all_nan_values_are_refused() -> None:
    frame = synthetic_frame()
    frame["inf_feature"] = np.array([np.inf, 0.5], dtype="float32")
    with pytest.raises(export.BannedColumnError):
        export.validate_columns(["inf_feature"])  # outside the allow-list -> refused first
    infinite = frame.copy()
    infinite["rsi_14"] = np.array([np.inf, 0.5], dtype="float32")
    with pytest.raises(export.RangeError, match="non-finite"):
        export.validate_frame(infinite, KEYS, ["rsi_14"])
    all_nan = frame.copy()
    all_nan["rsi_14"] = np.array([np.nan, np.nan], dtype="float32")
    with pytest.raises(export.RangeError, match="no finite value"):
        export.validate_frame(all_nan, KEYS, ["rsi_14"])


def test_declared_range_is_enforced_and_nan_is_allowed() -> None:
    frame = synthetic_frame()
    stats = export.validate_frame(frame, KEYS, ["rsi_14", "atr_pct_20"])
    assert stats["atr_pct_20"]["nan_count"] == 1 and stats["atr_pct_20"]["inf_count"] == 0
    ok = export.validate_frame(frame, KEYS, ["rsi_14"], ranges={"rsi_14": (0.4, 0.8)})
    assert ok["rsi_14"]["declared_range"] == [0.4, 0.8]
    with pytest.raises(export.RangeError, match="outside the declared range"):
        export.validate_frame(frame, KEYS, ["rsi_14"], ranges={"rsi_14": (0.6, 0.8)})
    with pytest.raises(export.ExportError, match="non-exported"):
        export.validate_frame(frame, KEYS, ["rsi_14"], ranges={"atr_pct_20": (0.0, 1.0)})


# ── destination is state/viz/exports only ──────────────────────────────────
@pytest.mark.parametrize("name", ["../escape", "sub/bench", "/tmp/bench", "", "..", "."])
def test_export_path_refuses_to_escape_the_state_dir(tmp_path, name: str) -> None:
    with pytest.raises(export.ExportError):
        export.export_path(name, tmp_path)


def test_export_path_resolves_flat_names_under_exports(tmp_path) -> None:
    path = export.export_path("cad_smoke", tmp_path)
    assert path == tmp_path / "exports" / "cad_smoke.parquet"
    assert export.export_path("cad_smoke.parquet", tmp_path) == path


# ── positive route on real data ────────────────────────────────────────────
def test_round_trip_writes_float32_parquet_with_provenance(tmp_path, cad_frame) -> None:
    manifest = export.build_export(
        cad_frame, KEYS, VALUES, "cad_smoke", market=MARKET, source="features", state_dir=tmp_path
    )
    path = tmp_path / "exports" / "cad_smoke.parquet"
    assert path.is_file() and manifest["path"] == str(path)
    assert manifest["n_rows"] == len(cad_frame) == 4000
    assert manifest["keys"] == KEYS and manifest["columns"] == VALUES
    assert manifest["n_jobs"] == export.N_JOBS == 2
    assert manifest["watermark"] == kpi.WATERMARK == export.WATERMARK
    table = pq.read_table(path)
    assert table.schema.names == KEYS + VALUES
    assert table.schema.field("rsi_14").type == pa.float32()
    assert table.schema.field("atr_pct_20").type == pa.float32()
    metadata = {k.decode(): v.decode() for k, v in (table.schema.metadata or {}).items()}
    assert metadata["watermark"] == export.WATERMARK
    assert metadata["no_verdict"] == "true" and metadata["wi"] == "WI-090"
    assert metadata["export_contract"] == "docs/visualizer/EXPORT_CONTRACT.md"


def test_export_writes_nothing_outside_the_state_dir(tmp_path, cad_frame) -> None:
    export.build_export(cad_frame, KEYS, VALUES, "cad_only", market=MARKET, state_dir=tmp_path)
    created = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file())
    assert created == ["exports/cad_only.manifest.json", "exports/cad_only.parquet"]


def test_verify_export_accepts_the_file_and_rejects_a_stripped_one(tmp_path, cad_frame) -> None:
    export.build_export(cad_frame, KEYS, VALUES, "cad_verify", market=MARKET, state_dir=tmp_path)
    path = tmp_path / "exports" / "cad_verify.parquet"
    report = export.verify_export(path)
    assert report["keys"] == KEYS and report["columns"] == VALUES
    assert report["n_rows"] == len(cad_frame) and report["metadata"]["no_verdict"] == "true"
    stripped = tmp_path / "exports" / "stripped.parquet"
    pq.write_table(pq.read_table(path).replace_schema_metadata(None), stripped)
    with pytest.raises(export.ExportError, match="watermark"):
        export.verify_export(stripped)


# ── DoD: output contains no verdict field ──────────────────────────────────
def test_output_carries_no_verdict_field(tmp_path, cad_frame) -> None:
    manifest = export.build_export(cad_frame, KEYS, VALUES, "cad_verdict", market=MARKET, state_dir=tmp_path)
    export.assert_no_verdict_field(manifest, context="manifest")
    sidecar = tmp_path / "exports" / "cad_verdict.manifest.json"
    export.assert_no_verdict_field(json.loads(sidecar.read_text(encoding="utf-8")), context="sidecar")
    # No JSON key anywhere is named like a verdict (plan 26-W47 risk 3 mitigation).
    lowered = sidecar.read_text(encoding="utf-8").lower()
    for banned in export.VERDICT_TOKENS:
        assert f'"{banned}"' not in lowered
    assert "no verdict" in lowered
    table = pq.read_table(tmp_path / "exports" / "cad_verdict.parquet")
    for name in table.schema.names:
        assert not any(token in name.lower() for token in export.VERDICT_TOKENS)
    metadata_keys = {key.decode("utf-8") for key in (table.schema.metadata or {})}
    assert {"watermark", "export_contract", "no_verdict", "wi"} <= metadata_keys


def test_no_verdict_field_detector_finds_a_nested_verdict() -> None:
    export.assert_no_verdict_field({"watermark": "evidence only", "value_ranges": {"rsi_14": [-1.0, 1.0]}})
    with pytest.raises(export.ExportError, match="verdict-like field"):
        export.assert_no_verdict_field({"notes": {"adopt": True}})
    with pytest.raises(export.ExportError, match="verdict-like field"):
        export.assert_no_verdict_field({"nested": [{"verdict": "ADOPT"}]})


def test_export_contract_document_is_present() -> None:
    contract = Path(export.__file__).resolve().parents[2] / "docs" / "visualizer" / "EXPORT_CONTRACT.md"
    text = contract.read_text(encoding="utf-8")
    assert contract.is_file() and "EXPORT_CONTRACT.md" in text and "state/viz/exports/" in text
