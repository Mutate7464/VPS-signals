"""Whitelist export validator (WI-090, plan 26-W47 WI-VIZ-05).

The workbench may hand a *feature* slice to a future gate WI; it may never hand over a
label, a prediction, a raw-price column or a verdict. This module is the single choke
point: it validates a column selection against the frozen schema contract, enforces
float32 + finite values, and writes the Parquet file under ``state/viz/exports/`` with
the watermark in its file metadata. The consumer-side check is ``verify_export()``.

Contract (see ``docs/visualizer/EXPORT_CONTRACT.md``):

- allowed: ``date`` / ``symbol`` / ``market`` as **keys only**, plus the 89 whitelisted
  float32 feature columns (``schema.FEATURE_FLOAT_COLUMNS``);
- banned: ``fwd_*``, ``y_*``, ``p_*``, ``fold_*``, target/label-derived names, and the
  raw-price/state columns ``close``, ``atr``, ``state``;
- value columns must be float32 (no upcasting) with only finite values — ``±inf`` is
  refused, ``NaN`` is allowed and counted — and an optional declared range per column;
- the output carries a provenance manifest and **no verdict field** at all.

Invariants (AGENTS.md / D-028): writes go ONLY under ``state/viz/``; ``data/`` is opened
read-only; the panel is never re-read here (the caller supplies a projected frame); there
is no parallel work in this module (``n_jobs=2`` is the repo-wide cap, imported and
exposed for the contract rather than used).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pandas.api import types as ptypes

from src.visualizer import N_JOBS, STATE_DIR
from src.visualizer import schema
from src.visualizer.kpi import WATERMARK

WI_ID = "WI-090"
CONTRACT_DOC = "docs/visualizer/EXPORT_CONTRACT.md"
EXPORT_DIRNAME = "exports"

#: Allowed as KEYS ONLY (never as a filter/value column).
KEY_COLUMNS: tuple[str, ...] = ("date", "symbol", "market")
#: The exportable value columns: the frozen float32 feature contract.
VALUE_WHITELIST: tuple[str, ...] = schema.FEATURE_FLOAT_COLUMNS
#: Raw-price / regime-state columns that are never exportable.
BANNED_EXACT: tuple[str, ...] = ("close", "atr", "state")
#: Label / prediction / fold / forward-return namespaces, by prefix.
BANNED_PREFIXES: tuple[str, ...] = ("fwd_", "y_", "p_", "fold_")
#: Substrings that mark a name as target/label-derived.
TARGET_DERIVED_TOKENS: tuple[str, ...] = ("target", "label")
#: Field-name tokens that may never appear as a key in the output (DoD: no verdict field).
VERDICT_TOKENS: tuple[str, ...] = ("verdict", "adopt", "reject", "recommend", "decision")

PARQUET_WATERMARK_KEY = b"watermark"
PARQUET_CONTRACT_KEY = b"export_contract"
PARQUET_NO_VERDICT_KEY = b"no_verdict"
PARQUET_WI_KEY = b"wi"


class ExportError(ValueError):
    """An export selection, frame or destination violates the whitelist contract."""


class BannedColumnError(ExportError):
    """A column (or key role) is outside the whitelist contract."""


class DtypeError(ExportError):
    """A column is not float32 (a key has the wrong key dtype)."""


class RangeError(ExportError):
    """A value column is non-finite or outside its declared range."""


# ── rules ──────────────────────────────────────────────────────────────────
def banned_reason(name: str) -> str | None:
    """Why ``name`` may never be exported, or ``None`` when it is clean."""
    text = str(name)
    lowered = text.lower()
    if lowered in BANNED_EXACT:
        return f"{text!r} is a banned raw-price/state column {BANNED_EXACT}"
    if lowered.startswith(BANNED_PREFIXES):
        return (
            f"{text!r} matches a banned namespace prefix {BANNED_PREFIXES} "
            "(forward return / label / prediction / fold id)"
        )
    if any(token in lowered for token in TARGET_DERIVED_TOKENS):
        return f"{text!r} is target/label-derived"
    return None


def validate_keys(keys) -> tuple[str, ...]:
    """Keys must be a non-empty subset of ``KEY_COLUMNS``; they are keys ONLY."""
    resolved = tuple(dict.fromkeys(str(key) for key in keys))
    if not resolved:
        raise ExportError(f"an export needs at least one key column from {KEY_COLUMNS}")
    unknown = [key for key in resolved if key not in KEY_COLUMNS]
    if unknown:
        raise BannedColumnError(
            f"key columns must be a subset of {KEY_COLUMNS} (keys are keys only), got {unknown}"
        )
    return resolved


def validate_columns(columns) -> tuple[str, ...]:
    """Value columns must be whitelisted float32 features and never a banned namespace."""
    resolved = tuple(dict.fromkeys(str(column) for column in columns))
    if not resolved:
        raise ExportError("an export needs at least one value column")
    for name in resolved:
        reason = banned_reason(name)
        if reason:
            raise BannedColumnError(f"refusing to export {name!r}: {reason}")
    outside = [name for name in resolved if name not in VALUE_WHITELIST]
    if outside:
        raise BannedColumnError(
            f"refusing to export non-whitelisted columns {outside}; allowed values are the "
            f"{len(VALUE_WHITELIST)} float32 features (and {KEY_COLUMNS} as keys only)"
        )
    return resolved


def _check_key_dtype(frame: pd.DataFrame, name: str) -> None:
    dtype = frame[name].dtype
    if name == "date":
        if not ptypes.is_datetime64_any_dtype(dtype):
            raise DtypeError(f"key 'date' is {dtype}, expected a datetime/timestamp column")
        return
    if not (
        isinstance(dtype, pd.CategoricalDtype)
        or ptypes.is_string_dtype(dtype)
        or ptypes.is_object_dtype(dtype)
    ):
        raise DtypeError(f"key {name!r} is {dtype}, expected a string/dictionary column")


def validate_frame(
    frame: pd.DataFrame,
    keys,
    columns,
    ranges: dict | None = None,
) -> dict:
    """Validate keys, dtypes and value ranges; return per-column finite statistics.

    ``ranges`` maps a value column to an optional declared ``(low, high)``; a value
    outside it raises ``RangeError``. ``NaN`` is allowed (rolling features legitimately
    start with it) and counted; ``±inf`` is always refused.
    """
    keys = validate_keys(keys)
    columns = validate_columns(columns)
    missing = [name for name in keys + columns if name not in frame.columns]
    if missing:
        raise ExportError(f"frame is missing requested columns {missing}")
    for name in keys:
        _check_key_dtype(frame, name)

    declared = {str(name): (float(bounds[0]), float(bounds[1])) for name, bounds in dict(ranges or {}).items()}
    unknown_ranges = [name for name in declared if name not in columns]
    if unknown_ranges:
        raise ExportError(f"declared ranges name non-exported columns {unknown_ranges}")

    stats: dict[str, dict] = {}
    for name in columns:
        dtype = frame[name].dtype
        if dtype != np.float32:
            raise DtypeError(f"{name!r} is {dtype}, expected float32 (no upcasting in an export)")
        values = np.asarray(frame[name], dtype="float32")
        nan_mask = np.isnan(values)
        inf_mask = ~np.isfinite(values) & ~nan_mask
        if bool(inf_mask.any()):
            raise RangeError(f"{name!r} carries {int(inf_mask.sum())} non-finite (±inf) values")
        if bool(nan_mask.all()):
            raise RangeError(f"{name!r} has no finite value to export")
        low, high = float(np.nanmin(values)), float(np.nanmax(values))
        if name in declared:
            low_bound, high_bound = declared[name]
            if low < low_bound or high > high_bound:
                raise RangeError(
                    f"{name!r} spans [{low}, {high}] outside the declared range "
                    f"[{low_bound}, {high_bound}]"
                )
        stats[name] = {
            "dtype": str(dtype),
            "min": low,
            "max": high,
            "n_finite": int(np.isfinite(values).sum()),
            "nan_count": int(nan_mask.sum()),
            "inf_count": 0,
            "declared_range": list(declared[name]) if name in declared else None,
        }
    return stats


def assert_no_verdict_field(mapping: dict, context: str = "output") -> None:
    """Raise if any (nested) key is named like a verdict/adopt/reject field."""
    stack = [mapping]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for key, value in node.items():
                lowered = str(key).lower()
                if any(token in lowered for token in VERDICT_TOKENS):
                    raise ExportError(f"{context} carries a verdict-like field {key!r}")
                stack.append(value)
        elif isinstance(node, (list, tuple)):
            stack.extend(node)


# ── destination (state/viz/exports only) ───────────────────────────────────
def export_dir(state_dir: Path | str = STATE_DIR) -> Path:
    return Path(state_dir) / EXPORT_DIRNAME


def export_path(name: str, state_dir: Path | str = STATE_DIR) -> Path:
    """Resolve ``state/viz/exports/<name>.parquet``; reject anything that escapes it."""
    stem = str(name)
    if stem.endswith(".parquet"):
        stem = stem[: -len(".parquet")]
    if not stem or stem != Path(stem).name or stem in {"..", "."} or ".." in stem:
        raise ExportError(f"export name must be a flat file stem, got {name!r}")
    base = Path(state_dir).resolve()
    path = (base / EXPORT_DIRNAME / f"{stem}.parquet").resolve()
    if not path.is_relative_to(base):
        raise ExportError(f"refusing to write outside the state dir {base}: {path}")
    return path


# ── build / read ───────────────────────────────────────────────────────────
def build_export(
    frame: pd.DataFrame,
    keys,
    columns,
    name: str,
    market: str | None = None,
    source: str | None = None,
    ranges: dict | None = None,
    state_dir: Path | str = STATE_DIR,
    write: bool = True,
) -> dict:
    """Validate + write one whitelisted Parquet export and return its manifest.

    The caller supplies an already column-projected frame (this module never touches
    ``data/``). Writes land under ``state/viz/exports/`` as ``<name>.parquet`` plus a
    ``<name>.manifest.json`` provenance sidecar, both free of any verdict field.
    """
    keys = validate_keys(keys)
    columns = validate_columns(columns)
    stats = validate_frame(frame, keys, columns, ranges=ranges)
    path = export_path(name, state_dir)
    selected = list(keys) + list(columns)
    table = pa.Table.from_pandas(frame[selected], preserve_index=False)
    provenance = {
        PARQUET_WATERMARK_KEY: WATERMARK.encode("utf-8"),
        PARQUET_CONTRACT_KEY: CONTRACT_DOC.encode("utf-8"),
        PARQUET_NO_VERDICT_KEY: b"true",
        PARQUET_WI_KEY: WI_ID.encode("utf-8"),
    }
    table = table.replace_schema_metadata({**(table.schema.metadata or {}), **provenance})
    manifest = {
        "wi": WI_ID,
        "contract": CONTRACT_DOC,
        "name": path.stem,
        "path": str(path),
        "market": str(market).upper() if market else None,
        "source": source,
        "keys": list(keys),
        "columns": list(columns),
        "n_rows": int(len(frame)),
        "n_jobs": N_JOBS,
        "value_ranges": {k: list(v["declared_range"]) for k, v in stats.items() if v["declared_range"]},
        "value_stats": stats,
        "watermark": WATERMARK,
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "notes": [
            "Whitelisted feature export for a future gate WI - evidence only, no verdict.",
            f"Values are float32; NaN is allowed and counted, ±inf is refused; keys {list(keys)} are keys only.",
            f"The file metadata repeats the watermark and the contract path {CONTRACT_DOC}.",
        ],
    }
    assert_no_verdict_field(manifest, context="export manifest")
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        pq.write_table(table, path, compression="snappy")
        sidecar = path.with_suffix(".manifest.json")
        sidecar.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
        manifest["manifest_path"] = str(sidecar)
    return manifest


def manifest_path(path: Path | str) -> Path:
    return Path(path).with_suffix(".manifest.json")


def verify_export(path: Path | str) -> dict:
    """Consumer-side check for a future gate WI: re-validate the file, read-only."""
    path = Path(path)
    table = pq.read_table(path)
    names = list(table.schema.names)
    for name in names:
        lowered = name.lower()
        if any(token in lowered for token in VERDICT_TOKENS):
            raise ExportError(f"{path.name} carries a verdict-like field {name!r}")
    keys = [name for name in names if name in KEY_COLUMNS]
    columns = [name for name in names if name not in KEY_COLUMNS]
    validate_keys(keys)
    validate_columns(columns)
    for name in columns:
        if table.schema.field(name).type != pa.float32():
            raise DtypeError(f"{path.name}: {name!r} is {table.schema.field(name).type}, expected float32")
    metadata = {key.decode("utf-8"): value.decode("utf-8") for key, value in (table.schema.metadata or {}).items()}
    if metadata.get("watermark") != WATERMARK:
        raise ExportError(f"{path.name}: missing the WI-090 watermark file metadata")
    if metadata.get("no_verdict") != "true":
        raise ExportError(f"{path.name}: the no-verdict metadata flag is absent")
    return {"path": str(path), "n_rows": int(table.num_rows), "keys": keys, "columns": columns, "metadata": metadata}
