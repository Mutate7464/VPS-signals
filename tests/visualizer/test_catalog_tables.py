"""WI-102 — catalog table builder on a fixture panel (no full-universe job in tests).

The association logic is spot-checked against independent pandas / sklearn references;
the FEATURE_CATALOG.md -> doc/table consistency lock is enforced here too.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score

from src.visualizer import schema as S

MODULE_PATH = Path(__file__).resolve().parents[2] / "tools/visualizer/build_catalog_tables.py"
_spec = importlib.util.spec_from_file_location("build_catalog_tables", MODULE_PATH)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)

FEATURES = ["f_up", "f_mid", "f_noise"]
TARGETS = ["y_a", "y_b"]


@pytest.fixture(scope="module")
def panel() -> pd.DataFrame:
    """Small, deterministic fixture panel (not the full universe)."""
    rng = np.random.default_rng(11)
    n = 201
    f_up = rng.normal(size=n)
    y_a = (f_up + rng.normal(scale=0.5, size=n) > 0).astype(np.float32)
    frame = pd.DataFrame({
        "f_up": f_up.astype(np.float32),
        "f_mid": np.linspace(-1.0, 1.0, n).astype(np.float32),
        "f_noise": rng.normal(size=n).astype(np.float32),
        "y_a": y_a,
        "y_b": (rng.normal(size=n) > 0).astype(np.float32),
        "fold": np.repeat([0, 1, 2], n // 3),
    })
    frame.loc[5, "f_up"] = np.nan  # one missing feature value -> exercises the NaN mask
    return frame


def _row(table: pd.DataFrame, feature: str, target: str) -> pd.Series:
    hit = table[(table["feature"] == feature) & (table["target"] == target)]
    assert len(hit) == 1
    return hit.iloc[0]


# ── doc -> table consistency lock ────────────────────────────────────────────
def test_catalog_doc_covers_every_panel_feature():
    meta = mod.parse_catalog_doc()
    names = [r["name"] for r in meta]
    assert len(names) == len(set(names)) == len(S.FEATURE_FLOAT_COLUMNS) == 89
    assert set(names) == set(S.FEATURE_FLOAT_COLUMNS)
    for row in meta:
        assert set(row) == set(mod.FIELDS)
        assert all(v.strip() for v in row.values())
        assert row["intention"] in mod.INTENTIONS
        assert row["source"].endswith(".py")


def test_catalog_payload_is_doc_derived():
    meta = mod.parse_catalog_doc()
    targets = [c for c in S.TARGET_COLUMNS if c not in S.FEATURE_KEYS]
    payload = mod.catalog_payload(meta, targets, S.OOF_TARGETS, generated_utc="2026-01-01T00:00:00+00:00")
    assert payload["generated_utc"] == "2026-01-01T00:00:00+00:00"
    assert payload["source_doc"].endswith("FEATURE_CATALOG.md")
    assert payload["features"] == meta
    assert payload["n_features"] == 89 and payload["n_targets"] == len(targets)
    assert sum(payload["intentions"].values()) == 89
    assert set(payload["targets"]) == set(targets)
    assert set(payload["oof_targets"]) == set(S.OOF_TARGETS)


# ── whole-universe builder vs pandas reference ───────────────────────────────
def test_assoc_table_matches_pandas_reference(panel):
    table = mod.build_assoc_table(panel, FEATURES, TARGETS)
    assert len(table) == len(FEATURES) * len(TARGETS)
    assert table["rank_ic"].dtype == np.float32 and table["auc"].dtype == np.float32
    # spot-check three (feature, target) pairs against independent references
    for feature, target in [("f_up", "y_a"), ("f_mid", "y_a"), ("f_up", "y_b")]:
        pair = panel[[feature, target]].dropna()
        exp_ic = pair[feature].corr(pair[target], method="spearman")
        exp_auc = roc_auc_score(pair[target], pair[feature])
        got = _row(table, feature, target)
        np.testing.assert_allclose(got["rank_ic"], exp_ic, atol=2e-6, rtol=0, err_msg=f"IC {feature}/{target}")
        np.testing.assert_allclose(got["auc"], exp_auc, atol=2e-6, rtol=0, err_msg=f"AUC {feature}/{target}")
        assert got["n_rows"] == len(pair)


def test_assoc_table_nan_and_constant_handling(panel):
    flat = panel.copy()
    flat["f_flat"] = np.float32(0.0)
    table = mod.build_assoc_table(flat, ["f_flat"], TARGETS)
    for target in TARGETS:
        assert np.isnan(_row(table, "f_flat", target)["rank_ic"])
        assert np.isnan(_row(table, "f_flat", target)["auc"])


# ── OOF (fold-averaged) path ─────────────────────────────────────────────────
def test_assoc_table_oof_matches_foldwise_reference(panel):
    table = mod.build_assoc_table(panel, ["f_up"], ["y_a"], fold_col="fold")
    got = _row(table, "f_up", "y_a")
    parts = []
    for _, grp in panel.groupby("fold", sort=True):
        pair = grp[["f_up", "y_a"]].dropna()
        parts.append((
            pair["f_up"].corr(pair["y_a"], method="spearman"),
            roc_auc_score(pair["y_a"], pair["f_up"]),
            len(pair),
        ))
    total = sum(p[2] for p in parts)
    exp_ic = sum(ic * n for ic, _, n in parts) / total
    exp_auc = sum(auc * n for _, auc, n in parts) / total
    np.testing.assert_allclose(got["rank_ic"], exp_ic, atol=2e-6, rtol=0)
    np.testing.assert_allclose(got["auc"], exp_auc, atol=2e-6, rtol=0)
    assert got["n_folds"] == 3 and got["n_rows"] == total


def test_no_folds_is_one_group(panel):
    table = mod.build_assoc_table(panel, ["f_up"], ["y_a"])
    assert _row(table, "f_up", "y_a")["n_folds"] == 1


# ── read-path invariants ─────────────────────────────────────────────────────
def test_read_projected_is_column_projected_and_float32(tmp_path):
    path = tmp_path / "tiny.parquet"
    pd.DataFrame({
        "k": [1, 2, 3],
        "a": np.array([1.0, 2.0, 3.0], dtype=np.float64),
        "b": np.array([4.0, 5.0, 6.0], dtype=np.float64),
    }).to_parquet(path, index=False)
    out = mod.read_projected(path, ["a"])
    assert list(out.columns) == ["a"]
    assert out["a"].dtype == np.float32


def test_smoke_entry_point_runs_without_full_scan(capsys):
    assert mod.run_smoke() == 0
    assert "doc_features=89" in capsys.readouterr().out
