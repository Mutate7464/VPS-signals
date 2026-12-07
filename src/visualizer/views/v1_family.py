"""View 1 - family namespace over the model manifests (WI-091).

The legacy-target View 1 (``v1_feature_target``) reads OOF labels; the family
namespace answers "which pickle families exist, with which learners and horizons,
and what AUC/IC did the library report for them". Until the family-OOF
materialisation (WI-093) lands, the selector is served from the two pickle-library
manifests (``data/models/wi040/manifest.parquet``, ``data/models/wi048/manifest.parquet``);
WI-094 switches this view to the materialised family OOF.

Read path: every manifest read is one column projection through
``VisualizerLoader.read_projected`` (the only panel read primitive): float32, no
full-file scan, no per-symbol reads. Manifest AUC/IC are library-reported fold
statistics, not OOF predictions, and most wi040 rows carry neither
(``stats_source='none'``) - the payload says so and carries the WI-086 watermark.
Nothing is persisted; the only writable location in the UI process
(``state/viz/``) is the loader's and this view never calls it.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from src.visualizer import N_JOBS, REPO_ROOT, controls, kpi
from src.visualizer.loader import VisualizerLoader

VIEW_NAME = "v1_family"
#: Card WI-091 reads BOTH pickle-library manifests (wi040 L1 library + wi048 batch).
MODELS_DIR = REPO_ROOT / "data" / "models"
MANIFEST_NAMES: tuple[str, ...] = ("wi040", "wi048")
MANIFEST_FILES: dict[str, Path] = {name: MODELS_DIR / name / "manifest.parquet" for name in MANIFEST_NAMES}
#: Manifest column names: the family namespace is the manifest's target-name column.
FAMILY_COLUMN = "binary"
LEARNER_COLUMN = "learner"
HORIZON_COLUMN = "h"
MARKET_COLUMN = "market"
FOLD_COLUMN = "fold"
CELL_COLUMN = "cell_id"
STAT_COLUMNS: tuple[str, ...] = ("auc", "ic")
#: Column projection (never the whole manifest row); intersected per manifest with its schema.
REQUESTED_COLUMNS: tuple[str, ...] = (
    "manifest_id", "market", "learner", "binary", "h", "fold", "cell_id", "auc", "ic", "stats_source",
)
FLOAT_COLUMNS: tuple[str, ...] = ("h", "auc", "ic")
#: The nine wi048 pickle families (also the `*_cells.json` family set, D-028).
WI048_FAMILIES: tuple[str, ...] = (
    "up", "high_low", "vol_expand", "move_occur", "move_dir_up",
    "mfe_mae_bin", "mfe_mae_cont", "xsec_vol_rank_bin", "xsec_vol_rank_cont",
)
SOURCE = "manifest"
COMPUTE_BUDGET_MS = 400.0
SERIALIZE_BUDGET_MS = 100.0
PAYLOAD_LIMIT_BYTES = 200 * 1024
FAMILY_BY_COLUMNS: tuple[str, ...] = ("family",)
FOLD_BY_COLUMNS: tuple[str, ...] = ("manifest", "market", "learner", "horizon", "fold")


def manifest_paths(models_dir: Path | str = MODELS_DIR, names: tuple[str, ...] = MANIFEST_NAMES) -> dict[str, Path]:
    """The manifest file per library name (missing files raise a `FileNotFoundError`)."""
    paths = {name: Path(models_dir) / name / "manifest.parquet" for name in names}
    missing = [str(path) for path in paths.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"model manifest(s) not found: {missing}")
    return paths


def manifest_columns(path: Path | str) -> list[str]:
    """MANIFEST read (parquet footer metadata only): the column names of one manifest."""
    import pyarrow.parquet as pq

    return list(pq.ParquetFile(Path(path)).schema_arrow.names)


def projection_for(path: Path | str, requested: tuple[str, ...] = REQUESTED_COLUMNS) -> list[str]:
    """The projection for one manifest: requested columns minus any it does not carry."""
    available = set(manifest_columns(path))
    return [column for column in requested if column in available]


def load_manifest(path: Path | str, requested: tuple[str, ...] = REQUESTED_COLUMNS) -> pd.DataFrame:
    """One column-projected read of a manifest; numeric stat columns stay float32."""
    frame = VisualizerLoader.read_projected(Path(path), projection_for(path, requested)).to_pandas()
    for column in FLOAT_COLUMNS:
        if column in frame.columns:
            frame[column] = frame[column].astype("float32")
    return frame


def load_manifests(models_dir: Path | str = MODELS_DIR, names: tuple[str, ...] = MANIFEST_NAMES) -> dict[str, pd.DataFrame]:
    """One projected read per manifest name (dictionary order = `names`)."""
    return {name: load_manifest(path) for name, path in manifest_paths(models_dir, names).items()}


def all_rows(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Stack the manifests with their name, renaming `binary`/`h` to `family`/`horizon`."""
    parts: list[pd.DataFrame] = []
    for name, frame in frames.items():
        part = frame.copy()
        part["manifest"] = name
        part = part.rename(columns={FAMILY_COLUMN: "family", HORIZON_COLUMN: "horizon"})
        parts.append(part)
    if not parts:
        raise ValueError("no manifest frames to stack")
    return pd.concat(parts, ignore_index=True)


def selector_options(rows: pd.DataFrame) -> dict:
    """Every family/learner/horizon/market in the stacked manifests, plus provenance."""
    families = sorted(str(value) for value in rows["family"].dropna().unique())
    learners = sorted(str(value) for value in rows["learner"].dropna().unique())
    markets = sorted(str(value) for value in rows[MARKET_COLUMN].dropna().unique())
    horizons = sorted({int(round(float(value))) for value in rows["horizon"].dropna().unique()})
    family_source = {
        family: sorted(str(value) for value in rows.loc[rows["family"] == family, "manifest"].unique())
        for family in families
    }
    return {
        "families": families, "learners": learners, "horizons": horizons, "markets": markets,
        "family_source": family_source, "family_column": FAMILY_COLUMN, "horizon_column": HORIZON_COLUMN,
        "n_families": len(families), "n_learners": len(learners), "n_horizons": len(horizons),
        "n_wi048_families": len([f for f in families if "wi048" in family_source[f]]),
    }


def manifest_summary(rows: pd.DataFrame) -> list[dict]:
    """Per-manifest row counts and coverage (the "from both manifests" evidence)."""
    summary: list[dict] = []
    for name in sorted(str(value) for value in rows["manifest"].unique()):
        sub = rows.loc[rows["manifest"] == name]
        summary.append({
            "manifest": name,
            "path": MANIFEST_FILES.get(name, Path(name)).name,
            "rows": int(len(sub)),
            "families": sorted(str(value) for value in sub["family"].dropna().unique()),
            "learners": sorted(str(value) for value in sub["learner"].dropna().unique()),
            "horizons": sorted({int(round(float(value))) for value in sub["horizon"].dropna().unique()}),
            "markets": sorted(str(value) for value in sub[MARKET_COLUMN].dropna().unique()),
        })
    return summary


def stats_summary(values) -> dict:
    """Count / mean / spread of one stat column; NaN folds are counted, never imputed."""
    array = np.asarray(values, dtype="float64")
    defined = array[np.isfinite(array)]
    return {
        "n": int(array.size), "n_defined": int(defined.size), "n_missing": int(array.size - defined.size),
        "mean": float(np.mean(defined)) if defined.size else None,
        "std": float(np.std(defined, ddof=1)) if defined.size > 1 else None,
        "min": float(defined.min()) if defined.size else None,
        "max": float(defined.max()) if defined.size else None,
    }


def _cell_record(by: tuple[str, ...], keys, group: pd.DataFrame) -> dict:
    if len(by) == 1:
        record = {by[0]: (keys[0] if isinstance(keys, tuple) else keys)}
    else:
        record = dict(zip(by, keys))
    for key in ("manifest", "market", "learner", "family"):
        if key in record:
            record[key] = str(record[key])
    if "horizon" in record:
        record["horizon"] = int(round(float(record["horizon"])))
    if "fold" in record:
        record["fold"] = int(record["fold"])
    record["n_pickles"] = int(len(group))
    record["n_folds"] = int(group[FOLD_COLUMN].nunique())
    record["n_cells"] = int(group[CELL_COLUMN].nunique()) if CELL_COLUMN in group.columns else 0
    for stat in STAT_COLUMNS:
        summary = stats_summary(group[stat]) if stat in group.columns else stats_summary([])
        record[f"{stat}_mean"] = summary["mean"]
        record[f"{stat}_min"] = summary["min"]
        record[f"{stat}_max"] = summary["max"]
        record[f"{stat}_n"] = summary["n_defined"]
        record[f"{stat}_missing"] = summary["n_missing"]
    if "stats_source" in group.columns:
        record["stats_sources"] = sorted(
            {"none" if pd.isna(value) else str(value) for value in group["stats_source"]})
    return record


def group_stats(rows: pd.DataFrame, by: tuple[str, ...] = FAMILY_BY_COLUMNS) -> list[dict]:
    """Per-group AUC/IC stats from the manifest values (plain groupby, no imputation)."""
    if len(rows) == 0:
        return []
    grouped = rows.groupby(list(by), dropna=True, sort=True, observed=True)
    return [_cell_record(by, keys, group) for keys, group in grouped]


def _selection_mask(rows: pd.DataFrame, family, learner, horizon, market) -> np.ndarray:
    mask = np.ones(len(rows), dtype=bool)
    if family is not None:
        mask &= rows["family"].to_numpy() == str(family)
    if learner is not None:
        mask &= rows["learner"].to_numpy() == str(learner)
    if horizon is not None:
        mask &= np.isclose(rows["horizon"].to_numpy(dtype="float64"), float(horizon))
    if market is not None:
        mask &= rows[MARKET_COLUMN].to_numpy() == str(market).upper()
    return mask


def validate_selection(rows: pd.DataFrame, family=None, learner=None, horizon=None, market=None) -> None:
    """Reject any selection outside the selector options (raise `KeyError` with the value)."""
    options = selector_options(rows)
    if family is not None and str(family) not in options["families"]:
        raise KeyError(f"family {family!r} not in {options['families']}")
    if learner is not None and str(learner) not in options["learners"]:
        raise KeyError(f"learner {learner!r} not in {options['learners']}")
    if horizon is not None and int(round(float(horizon))) not in options["horizons"]:
        raise KeyError(f"horizon {horizon!r} not in {options['horizons']}")
    if market is not None and str(market).upper() not in options["markets"]:
        raise KeyError(f"market {market!r} not in {options['markets']}")


def select_cell(rows: pd.DataFrame, family=None, learner=None, horizon=None, market=None) -> pd.DataFrame:
    """The manifest rows matching one selector combination (validated first)."""
    validate_selection(rows, family, learner, horizon, market)
    return rows.loc[_selection_mask(rows, family, learner, horizon, market)].reset_index(drop=True)


def compute_view(rows: pd.DataFrame, family=None, learner=None, horizon=None, market=None) -> dict:
    """Aggregate payload for View 1 family namespace (no verdict field, watermark always)."""
    options = selector_options(rows)
    validate_selection(rows, family, learner, horizon, market)
    any_selection = any(value is not None for value in (family, learner, horizon, market))
    selected = None
    if any_selection:
        sub = select_cell(rows, family, learner, horizon, market)
        if sub.empty:
            raise ValueError(f"selection family={family!r} learner={learner!r} horizon={horizon!r} market={market!r} is empty")
        selected = {
            "family": None if family is None else str(family),
            "learner": None if learner is None else str(learner),
            "horizon": None if horizon is None else int(round(float(horizon))),
            "market": None if market is None else str(market).upper(),
            "source": SOURCE, "n_pickles": int(len(sub)), "n_folds": int(sub[FOLD_COLUMN].nunique()),
            "manifests": sorted(str(value) for value in sub["manifest"].unique()),
            "auc": stats_summary(sub["auc"]), "ic": stats_summary(sub["ic"]),
            "fold_rows": group_stats(sub, FOLD_BY_COLUMNS),
        }
        if "stats_source" in sub.columns:
            selected["stats_sources"] = sorted(
                {"none" if pd.isna(value) else str(value) for value in sub["stats_source"]})
    return {
        "view": VIEW_NAME, "source": SOURCE,
        "market": None if market is None else str(market).upper(),
        "selection": {
            "family": None if family is None else str(family), "learner": None if learner is None else str(learner),
            "horizon": None if horizon is None else int(round(float(horizon))),
            "market": None if market is None else str(market).upper(),
        },
        "selector": options,
        "families": group_stats(rows, FAMILY_BY_COLUMNS),
        "manifests": manifest_summary(rows),
        "selected": selected,
        "columns": {"family": FAMILY_COLUMN, "learner": LEARNER_COLUMN, "horizon": HORIZON_COLUMN,
                    "fold": FOLD_COLUMN, "stats": list(STAT_COLUMNS)},
        "limits": {"compute_limit_ms": COMPUTE_BUDGET_MS, "serialize_limit_ms": SERIALIZE_BUDGET_MS,
                   "payload_limit_bytes": PAYLOAD_LIMIT_BYTES, "n_jobs": N_JOBS},
        "watermark": kpi.WATERMARK,
        "notes": [
            "Evidence only - no verdict, no adopt/reject field.",
            "Selector options and AUC/IC come from the wi040 + wi048 pickle-library manifests "
            f"(family = the manifest '{FAMILY_COLUMN}' column); 9 of the families are the wi048 "
            "pickle families.",
            "Manifest auc/ic are library-reported fold statistics, not OOF predictions; wi040 rows "
            "with stats_source='none' carry neither and are counted as missing, never imputed.",
            "Family-OOF materialisation (WI-093) is not present yet - this view is source='manifest' "
            "until WI-094 switches it to the materialised family OOF.",
        ],
    }


def _clean(value):
    """JSON-safe copy: numpy scalars out, non-finite floats -> None (strict JSON)."""
    if isinstance(value, dict):
        return {key: _clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(item) for item in value]
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, np.generic):
        return _clean(value.item())
    return value


def serialize_payload(payload: dict) -> str:
    """Compact, strict JSON (no NaN literals) - the server-side serialize step."""
    return json.dumps(_clean(payload), separators=(",", ":"), sort_keys=True)


def measure_budget(rows: pd.DataFrame, **kwargs) -> dict:
    """Measure the server budget on the stacked manifest rows; loader/IO time is not counted."""
    start = time.perf_counter()
    payload = compute_view(rows, **kwargs)
    compute_ms = (time.perf_counter() - start) * 1000.0
    start = time.perf_counter()
    serialize_payload(payload)
    serialize_ms = (time.perf_counter() - start) * 1000.0
    compute_within = bool(compute_ms <= COMPUTE_BUDGET_MS)
    serialize_within = bool(serialize_ms <= SERIALIZE_BUDGET_MS)
    payload["budget_ms"] = {
        "compute": round(compute_ms, 2), "serialize": round(serialize_ms, 2),
        "compute_limit": COMPUTE_BUDGET_MS, "serialize_limit": SERIALIZE_BUDGET_MS,
        "compute_within": compute_within, "serialize_within": serialize_within}
    payload["payload_bytes"], payload["within_limits"] = 0, False
    for _ in range(8):  # fixed point: the byte counter and the flag live inside the payload measured
        size = len(serialize_payload(payload).encode("utf-8"))
        within = bool(compute_within and serialize_within and size <= PAYLOAD_LIMIT_BYTES)
        if size == payload["payload_bytes"] and within is payload["within_limits"]:
            break
        payload["payload_bytes"], payload["within_limits"] = size, within
    return payload


def build_view(loader=None, spec=None, family=None, learner=None, horizon=None, market=None,
               model_dir: Path | str = MODELS_DIR) -> dict:
    """Dash-callback entry point: projected manifest reads + measured payload."""
    if spec is not None:
        controls.validate_spec(spec)
        market = spec.get("market", market)
    frames = load_manifests(model_dir)
    rows = all_rows(frames)
    return measure_budget(rows, family=family, learner=learner, horizon=horizon, market=market)


def figures(payload: dict) -> dict:
    """Plotly family bars (mean manifest AUC/IC) plus the selected cell's per-fold stats."""
    import plotly.graph_objects as go

    families = payload["families"]
    axis = [entry["family"] for entry in families]
    family_fig = go.Figure([
        go.Bar(x=axis, y=[entry["auc_mean"] for entry in families], name="manifest AUC (mean)",
               hovertext=[f"n={entry['n_pickles']} auc_n={entry['auc_n']}" for entry in families]),
        go.Bar(x=axis, y=[entry["ic_mean"] for entry in families], name="manifest IC (mean)", yaxis="y2"),
    ])
    family_fig.update_layout(
        title=f"family namespace - manifest AUC/IC ({payload['source']})", barmode="group",
        yaxis={"title": "mean AUC"}, yaxis2={"title": "mean IC", "overlaying": "y", "side": "right", "showgrid": False})
    figures_out = {"families": family_fig}
    selected = payload.get("selected")
    if selected:
        fold_rows = selected["fold_rows"]
        labels = [f"{row['manifest']} {row['market']} {row['learner']} h{row['horizon']} f{row['fold']}"
                  for row in fold_rows]
        selected_fig = go.Figure([
            go.Bar(x=labels, y=[row["auc_mean"] for row in fold_rows], name="AUC"),
            go.Bar(x=labels, y=[row["ic_mean"] for row in fold_rows], name="IC", yaxis="y2"),
        ])
        selected_fig.update_layout(
            title=f"per-fold manifest stats - {selected['family']} ({payload['source']})", barmode="group",
            yaxis={"title": "AUC"}, yaxis2={"title": "IC", "overlaying": "y", "side": "right", "showgrid": False})
        figures_out["selected"] = selected_fig
    return figures_out
