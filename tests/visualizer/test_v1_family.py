"""WI-091: View 1 family namespace - selector + AUC/IC over the wi040/wi048 manifests.

Evidence is the real artifacts: `data/models/wi040/manifest.parquet` (9,745 fold rows) and
`data/models/wi048/manifest.parquet` (the nine pickle families). The card's "9 families" is
the wi048 set, which the `*_cells.json` sidecars confirm; the wi040 library contributes the
`b_hold`/`b_profit`/`b_stop` families. Most wi040 rows carry no AUC/IC (`stats_source='none'`),
so the views and the tests are explicit about missing values.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.visualizer import controls, kpi
from src.visualizer.loader import VisualizerLoader
from src.visualizer.overlay import barriers
from src.visualizer.views import v1_family as v1

MANIFESTS = v1.MANIFEST_FILES
WINNER = {"family": "b_hold", "learner": "xgboost", "horizon": 13}


@pytest.fixture(scope="module")
def frames() -> dict[str, pd.DataFrame]:
    return v1.load_manifests()


@pytest.fixture(scope="module")
def rows(frames) -> pd.DataFrame:
    return v1.all_rows(frames)


@pytest.fixture(scope="module")
def payload_all(rows) -> dict:
    return v1.measure_budget(rows)


def _finite(values) -> np.ndarray:
    array = np.asarray(values, dtype="float64")
    return array[np.isfinite(array)]


def test_manifest_paths_cover_both_manifests() -> None:
    paths = v1.manifest_paths()
    assert set(paths) == {"wi040", "wi048"} == set(v1.MANIFEST_NAMES)
    assert all(path.is_file() for path in paths.values())
    assert paths["wi040"] == MANIFESTS["wi040"] and paths["wi048"] == MANIFESTS["wi048"]
    with pytest.raises(FileNotFoundError):
        v1.manifest_paths(names=("wi040", "nope"))


def test_projection_is_column_limited_and_intersected_per_manifest() -> None:
    proj_040 = v1.projection_for(MANIFESTS["wi040"])
    proj_048 = v1.projection_for(MANIFESTS["wi048"])
    assert set(proj_040) <= set(v1.REQUESTED_COLUMNS)
    assert proj_040 == list(v1.REQUESTED_COLUMNS)  # wi040 carries every requested column
    assert "stats_source" not in proj_048  # wi048 has no stats_source column
    assert len(proj_040) < len(v1.manifest_columns(MANIFESTS["wi040"]))  # never the whole row
    assert set(proj_048) <= set(v1.manifest_columns(MANIFESTS["wi048"]))


def test_load_reads_exactly_one_projected_call_per_manifest(monkeypatch) -> None:
    captured: list[tuple[str, list[str]]] = []
    original = VisualizerLoader.read_projected

    def spy(path, columns):
        captured.append((Path(path).parent.name, list(columns)))
        return original(path, columns)

    monkeypatch.setattr(VisualizerLoader, "read_projected", staticmethod(spy))
    frames = v1.load_manifests()
    assert [name for name, _ in captured] == ["wi040", "wi048"]
    assert captured[0][1] == v1.projection_for(MANIFESTS["wi040"])
    assert captured[1][1] == v1.projection_for(MANIFESTS["wi048"])
    assert set(frames) == {"wi040", "wi048"}


def test_manifest_frames_are_float32_and_carry_the_measured_row_counts(frames) -> None:
    for frame in frames.values():
        assert set(frame.columns) <= set(v1.REQUESTED_COLUMNS)
        for column in ("h", "auc", "ic"):
            assert frame[column].dtype == np.float32
    assert len(frames["wi040"]) == 9_745  # the card's wi040 count
    assert len(frames["wi048"]) == VisualizerLoader.parquet_rows(MANIFESTS["wi048"])


def test_selector_lists_every_family_learner_horizon_from_both_manifests(frames, rows) -> None:
    options = v1.selector_options(rows)
    for frame in frames.values():
        assert set(frame["binary"].dropna()) <= set(options["families"])
        assert set(frame["learner"].dropna()) <= set(options["learners"])
        assert {int(round(h)) for h in frame["h"].dropna()} <= set(options["horizons"])
        assert set(frame["market"].dropna()) <= set(options["markets"])
    expected_families = sorted(set(frames["wi040"]["binary"]) | set(frames["wi048"]["binary"]))
    expected_learners = sorted(set(frames["wi040"]["learner"]) | set(frames["wi048"]["learner"]))
    expected_horizons = sorted(
        {int(round(h)) for h in set(frames["wi040"]["h"].dropna()) | set(frames["wi048"]["h"].dropna())})
    assert options["families"] == expected_families
    assert options["learners"] == expected_learners
    assert options["horizons"] == expected_horizons
    assert options["n_families"] == len(expected_families) and options["n_horizons"] == len(expected_horizons)
    assert options["families"] == sorted(options["families"]) and all(isinstance(h, int) for h in options["horizons"])


def test_the_nine_wi048_families_are_the_pickle_and_cell_family_set(frames, rows) -> None:
    options = v1.selector_options(rows)
    assert len(v1.WI048_FAMILIES) == 9
    assert set(v1.WI048_FAMILIES) == set(frames["wi048"]["binary"].dropna().unique())
    assert set(v1.WI048_FAMILIES) == set(barriers.available_families())  # the wi048 sidecar families
    assert options["n_wi048_families"] == 9
    assert all("wi048" in options["family_source"][family] for family in v1.WI048_FAMILIES)
    assert options["family_source"]["b_hold"] == ["wi040"]


def test_manifest_summary_counts_both_manifests(rows) -> None:
    summary = {entry["manifest"]: entry for entry in v1.manifest_summary(rows)}
    assert set(summary) == {"wi040", "wi048"}
    assert summary["wi040"]["rows"] == 9_745
    assert summary["wi048"]["rows"] == VisualizerLoader.parquet_rows(MANIFESTS["wi048"])
    assert set(summary["wi048"]["families"]) == set(v1.WI048_FAMILIES)
    assert summary["wi040"]["learners"] == ["hist_gbm", "logistic_l2", "mlp_torch", "xgboost"]
    assert summary["wi048"]["learners"] == ["lightgbm", "xgboost"]
    assert summary["wi040"]["horizons"] == sorted({5, 8, 13, 21, 34, 55, 89, 144, 233})


def test_stats_summary_counts_missing_values_without_imputing() -> None:
    summary = v1.stats_summary([0.6, np.nan, 0.8, np.nan])
    assert summary == {"n": 4, "n_defined": 2, "n_missing": 2, "mean": pytest.approx(0.7),
                       "std": pytest.approx(np.std([0.6, 0.8], ddof=1)), "min": 0.6, "max": 0.8}
    empty = v1.stats_summary([np.nan, np.nan])
    assert empty["n_defined"] == 0 and empty["mean"] is None and empty["min"] is None


def test_family_stats_match_manifest_values_and_the_pandas_reference(rows, payload_all) -> None:
    by_family = {entry["family"]: entry for entry in payload_all["families"]}
    for family, options in v1.selector_options(rows)["family_source"].items():
        values = _finite(rows.loc[rows["family"] == family, "auc"])
        entry = by_family[family]
        assert entry["n_pickles"] == int((rows["family"] == family).sum())
        assert entry["auc_n"] == int(values.size)
        assert entry["auc_missing"] == entry["n_pickles"] - int(values.size)
        if values.size:
            np.testing.assert_allclose(entry["auc_mean"], float(values.mean()), rtol=1e-5)
            np.testing.assert_allclose(entry["auc_min"], float(values.min()), rtol=1e-5)
            np.testing.assert_allclose(entry["auc_max"], float(values.max()), rtol=1e-5)
    # wi048 continuous families ship AUC/IC as NaN (240 rows): evidence, never imputed.
    assert by_family["mfe_mae_cont"]["n_pickles"] == 120 and by_family["mfe_mae_cont"]["auc_n"] == 0
    assert by_family["mfe_mae_cont"]["auc_mean"] is None
    # the wi048 binary families do carry AUC.
    assert by_family["high_low"]["auc_n"] == by_family["high_low"]["n_pickles"] == 120
    assert 0.5 < by_family["high_low"]["auc_mean"] < 1.0


def test_selected_winner_cell_renders_manifest_auc_ic_per_fold(rows) -> None:
    payload = v1.measure_budget(rows, **WINNER)
    selected = payload["selected"]
    sub = v1.select_cell(rows, **WINNER)
    assert selected["family"] == "b_hold" and selected["learner"] == "xgboost" and selected["horizon"] == 13
    assert selected["n_pickles"] == len(sub) == 77
    assert selected["n_folds"] == 5 and selected["source"] == v1.SOURCE
    assert selected["auc"]["n_defined"] == 10 and selected["ic"]["n_defined"] == 10
    np.testing.assert_allclose(selected["auc"]["mean"], 0.7521975, rtol=1e-5)
    np.testing.assert_allclose(selected["ic"]["mean"], 0.05741, rtol=1e-4)
    fold = pd.DataFrame(selected["fold_rows"])
    assert len(fold) == 10  # two markets x five folds
    usd = fold[fold["market"] == "USD"]
    assert sorted(usd["fold"]) == [0, 1, 2, 3, 4]
    np.testing.assert_allclose(usd["auc_mean"], 0.783648, rtol=1e-5)  # WI-040 winner, USD
    np.testing.assert_allclose(usd["ic_mean"], 0.061957, rtol=1e-4)
    cad = fold[fold["market"] == "CAD"]
    np.testing.assert_allclose(cad["auc_mean"], 0.720747, rtol=1e-5)


def test_selection_dimensions_narrow_the_manifest_rows(rows) -> None:
    usd = v1.select_cell(rows, family="high_low", market="USD")
    assert len(usd) == 60  # 2 learners x 6 horizons x 5 folds
    assert set(usd["learner"].unique()) == {"lightgbm", "xgboost"}
    assert set(usd["market"].unique()) == {"USD"}
    payload = v1.measure_budget(rows, family="high_low", market="USD", learner="xgboost", horizon=5)
    selected = payload["selected"]
    assert selected["n_pickles"] == 5 and selected["n_folds"] == 5
    assert selected["manifests"] == ["wi048"]
    fold = pd.DataFrame(selected["fold_rows"])
    assert len(fold) == 5 and fold["auc_mean"].notna().all()
    assert selected["auc"]["n_defined"] == 5


def test_selection_is_validated_against_the_selector_options(rows) -> None:
    for bad in ({"family": "nope"}, {"learner": "nope"}, {"horizon": 999}, {"market": "EUR"}):
        with pytest.raises(KeyError):
            v1.validate_selection(rows, **bad)
        with pytest.raises(KeyError):
            v1.select_cell(rows, **bad)
    v1.validate_selection(rows, family="b_hold", learner="xgboost", horizon=13, market="CAD")


def test_payload_is_watermarked_strict_json_and_carries_no_verdict(payload_all) -> None:
    text = v1.serialize_payload(payload_all)
    parsed = json.loads(text)
    assert len(text.encode("utf-8")) == parsed["payload_bytes"] == payload_all["payload_bytes"]
    assert "NaN" not in text and "Infinity" not in text
    assert parsed["watermark"] == kpi.WATERMARK and "no verdicts" in parsed["watermark"]
    lowered = text.lower()
    for banned in ("verdict", "adopt", "reject", "recommend"):
        assert f'"{banned}"' not in lowered  # no field is named like a verdict
    assert parsed["notes"][0].endswith("no adopt/reject field.")
    assert parsed["source"] == "manifest" and parsed["columns"]["family"] == v1.FAMILY_COLUMN
    assert parsed["limits"]["n_jobs"] == 2


def test_compute_and_serialize_stay_inside_the_server_budgets(payload_all) -> None:
    assert payload_all["within_limits"] is True
    assert payload_all["budget_ms"]["compute_within"] is True
    assert payload_all["budget_ms"]["compute"] <= v1.COMPUTE_BUDGET_MS
    assert payload_all["budget_ms"]["serialize_within"] is True
    assert payload_all["budget_ms"]["serialize"] <= v1.SERIALIZE_BUDGET_MS
    assert 0 < payload_all["payload_bytes"] <= v1.PAYLOAD_LIMIT_BYTES


def test_view_opens_the_manifests_read_only_and_writes_nothing(rows) -> None:
    source = Path(v1.__file__).read_text(encoding="utf-8")
    assert "to_parquet" not in source and "write_text" not in source and "dcc.Interval" not in source
    before = {name: (path.stat().st_size, path.stat().st_mtime_ns) for name, path in MANIFESTS.items()}
    payload = v1.measure_budget(rows, family="high_low")
    after = {name: (path.stat().st_size, path.stat().st_mtime_ns) for name, path in MANIFESTS.items()}
    assert after == before
    assert payload["view"] == v1.VIEW_NAME


def test_build_view_honours_the_spec_market_and_selector(rows) -> None:
    spec = controls.default_spec("CAD", "y_20d_stay")
    payload = v1.build_view(spec=spec, family="high_low")
    assert payload["market"] == "CAD" and payload["selection"]["market"] == "CAD"
    assert payload["selected"]["family"] == "high_low"
    assert payload["selected"]["manifests"] == ["wi048"]
    assert set(payload["selector"]["families"]) == {entry["family"] for entry in payload["families"]}
    assert payload["selector"]["families"] == v1.selector_options(rows)["families"]


def test_figures_draw_family_bars_and_the_selected_fold_bars(rows) -> None:
    payload = v1.measure_budget(rows, **WINNER)
    figures = v1.figures(payload)
    family_fig = figures["families"]
    assert len(family_fig.data) == 2
    assert "manifest AUC" in family_fig.data[0].name and "manifest IC" in family_fig.data[1].name
    assert list(family_fig.data[0].x) == [entry["family"] for entry in payload["families"]]
    selected_fig = figures["selected"]
    assert len(selected_fig.data) == 2 and "b_hold" in selected_fig.layout.title.text
    assert "manifest" in payload["source"] and payload["source"] in selected_fig.layout.title.text
    assert "selected" not in v1.figures(v1.measure_budget(rows))
