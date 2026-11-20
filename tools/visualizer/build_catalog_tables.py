"""Offline L0 catalog precompute (WI-102 / D-030 §2-3).

Writes state/viz/catalog/{assoc.parquet,catalog.json}; the feature list and all human
metadata are PARSED from docs/visualizer/FEATURE_CATALOG.md so code/doc cannot drift.
Column-projected reads only, float32 stats, n_jobs=2, checkpointed, 2.5 core-h cap.
`--smoke` runs a tiny synthetic check; the PM runs the full-universe job at close-out.
"""
from __future__ import annotations

import argparse, json, sys, time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from joblib import Parallel, delayed

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import src.visualizer as V  # noqa: E402
from src.visualizer import schema as S  # noqa: E402

DOC_PATH = ROOT / "docs/visualizer/FEATURE_CATALOG.md"
CATALOG_DIR = V.STATE_DIR / "catalog"
ASSOC_PATH = CATALOG_DIR / "assoc.parquet"
CATALOG_JSON = CATALOG_DIR / "catalog.json"
RUN_JSON = CATALOG_DIR / "_run.json"
CHECKPOINT = CATALOG_DIR / "_checkpoint.json"
PARTS_DIR = CATALOG_DIR / "_parts"
KEYS = ["date", "symbol"]
FIELDS = ["name", "intention", "formula", "window", "source", "how_to_read"]
INTENTIONS = {"entry-setup", "stop-risk", "exit-timing", "volatility-state", "cross-sectional context"}
CORE_HOUR_CAP, N_JOBS = 2.5, int(getattr(V, "N_JOBS", 2))

def _utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def parse_catalog_doc(path: Path | str = DOC_PATH) -> list[dict]:
    """Parse FEATURE_CATALOG.md's pipe-table into one dict per feature row."""
    lines = [ln for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.lstrip().startswith("|")]
    if len(lines) < 3:
        raise ValueError(f"no feature table in {path}")
    if [c.strip() for c in lines[0].strip().strip("|").split("|")] != FIELDS:
        raise ValueError(f"unexpected catalog header in {path}")
    rows = []
    for ln in lines[1:]:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == len(FIELDS) and all(set(c) <= set(":- ") for c in cells):
            continue  # separator
        if len(cells) != len(FIELDS):
            raise ValueError(f"malformed catalog row: {ln!r}")
        row = dict(zip(FIELDS, cells))
        if not all(row[k] for k in FIELDS):
            raise ValueError(f"empty cell in row {row['name']!r}")
        if row["intention"] not in INTENTIONS:
            raise ValueError(f"bad intention {row['intention']!r} for {row['name']}")
        rows.append(row)
    names = [r["name"] for r in rows]
    if len(names) != len(set(names)):
        raise ValueError("duplicate feature names in catalog doc")
    return rows

def catalog_payload(meta: list[dict], targets: list[str], oof: list[str], generated_utc: str | None = None) -> dict:
    """Doc-derived catalog.json payload (pure given `generated_utc`)."""
    return {
        "generated_utc": generated_utc or _utc(), "source_doc": str(DOC_PATH.relative_to(ROOT)),
        "n_features": len(meta), "n_targets": len(targets),
        "intentions": dict(sorted(Counter(r["intention"] for r in meta).items())),
        "features": meta, "targets": list(targets), "oof_targets": list(oof),
    }

def _rank(a: np.ndarray) -> np.ndarray:
    return pd.Series(a).rank(method="average").to_numpy(dtype=np.float64)

def _wavg(values: np.ndarray, weights: np.ndarray) -> float:
    ok = np.isfinite(values) & (weights > 0)
    return float(np.average(values[ok], weights=weights[ok])) if ok.any() else float("nan")

def build_assoc_table(panel: pd.DataFrame, features: list[str], targets: list[str],
                      fold_col: str | None = None, min_rows: int = 32) -> pd.DataFrame:
    """Rank IC (Spearman) + AUC proxy (Mann-Whitney) per (feature, target); fold-averaged
    and row-weighted when `fold_col` is given, else whole-panel. Pure numpy/pandas."""
    groups = [("all", panel)] if fold_col is None else list(panel.groupby(fold_col, sort=True))
    acc: dict[tuple[str, str], list[tuple[float, float, int]]] = defaultdict(list)
    for _, grp in groups:
        small = len(grp) < min_rows
        for target in targets:
            yv = grp[target].to_numpy(dtype=np.float64, copy=False) if not small else np.array([])
            y_ok, yr, ybin = np.isfinite(yv), (_rank(yv) if not small else yv), (yv > 0.5)
            for feature in features:
                if small:
                    acc[(feature, target)].append((float("nan"), float("nan"), 0))
                    continue
                xv = grp[feature].to_numpy(dtype=np.float64, copy=False)
                ok = np.isfinite(xv) & y_ok
                count = int(ok.sum())
                fx, fy, hits = _rank(xv)[ok], yr[ok], ybin[ok]
                n1 = int(hits.sum())
                n0 = count - n1
                if count < min_rows or n1 == 0 or n0 == 0 or fx.std() == 0 or fy.std() == 0:
                    acc[(feature, target)].append((float("nan"), float("nan"), count))
                    continue
                ic = float(np.corrcoef(fx, fy)[0, 1])
                auc = float((fx[hits].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
                acc[(feature, target)].append((ic, auc, count))
    rows = []
    for feature in features:
        for target in targets:
            vals = acc[(feature, target)]
            w = np.array([v[2] for v in vals], dtype=np.float64)
            rows.append({
                "feature": feature, "target": target,
                "rank_ic": _wavg(np.array([v[0] for v in vals], np.float64), w),
                "auc": _wavg(np.array([v[1] for v in vals], np.float64), w),
                "n_rows": int(w.sum()), "n_folds": len(vals),
            })
    out = pd.DataFrame(rows)
    for col in ("rank_ic", "auc"):
        out[col] = out[col].astype(np.float32)
    return out

def read_projected(path: Path, columns: list[str]) -> pd.DataFrame:
    """Only panel read primitive: explicit column projection + immediate float32 cast."""
    frame = pq.read_table(path, columns=list(columns)).to_pandas()
    for name in frame.columns:
        if frame[name].dtype == np.float64:
            frame[name] = frame[name].astype(np.float32)
    return frame

def _atomic_parquet(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.parquet")
    frame.to_parquet(tmp, index=False)
    tmp.replace(path)

def _atomic_json(payload: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(path)

def _process_market(market: str, features: list[str], targets: list[str], use_folds: bool, deadline: float) -> dict:
    """Worker per market: projected reads, per-(market,target) parts, core-hour guard."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    feat = read_projected(V.feature_path(market), KEYS + features)
    tgt = read_projected(V.targets_path(market), KEYS + targets)
    panel = feat.merge(tgt, on=KEYS, how="inner", sort=False)
    if use_folds:
        cols = [f"fold_{t}" for t in S.OOF_TARGETS]
        folds = read_projected(V.oof_path(market), KEYS + cols).rename(columns={c: f"__{c}" for c in cols})
        panel = panel.merge(folds, on=KEYS, how="left", sort=False)
    done, skipped = [], []
    for target in targets:
        part = PARTS_DIR / f"{market}_{target}.parquet"
        if part.exists():
            done.append(target)
            continue
        if time.monotonic() > deadline:
            skipped.append(target)
            continue
        fold_col = f"__fold_{target}" if use_folds and f"__fold_{target}" in panel else None
        table = build_assoc_table(panel, features, [target], fold_col=fold_col)
        table.insert(0, "market", market)
        _atomic_parquet(table, part)
        done.append(target)
    return {"market": market, "done": done, "skipped": skipped}

def run_job(args: argparse.Namespace) -> int:
    meta = parse_catalog_doc()
    features = [r["name"] for r in meta]
    targets = [c for c in S.TARGET_COLUMNS if c not in S.FEATURE_KEYS]
    panel_cols = set(pq.ParquetFile(V.feature_path(V.MARKETS[0])).schema_arrow.names)
    missing = sorted(set(S.FEATURE_FLOAT_COLUMNS) - set(features))
    extra = sorted(set(features) - panel_cols)
    if missing or extra:
        raise ValueError(f"doc/panel drift: missing={missing} not_in_panel={extra}")
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    _atomic_json(catalog_payload(meta, targets, S.OOF_TARGETS), CATALOG_JSON)

    start, t0 = _utc(), time.monotonic()
    cap_h = float(args.cap_hours)
    deadline = t0 + cap_h * 3600.0 / N_JOBS
    projected = round(len(V.MARKETS) * len(targets) * 0.15, 2)
    cp = json.loads(CHECKPOINT.read_text()) if CHECKPOINT.exists() else {"completed": {}}
    markets = [m for m in V.MARKETS if len(cp["completed"].get(m, [])) < len(targets)]
    results = Parallel(n_jobs=N_JOBS, verbose=0)(
        delayed(_process_market)(m, features, targets, not args.no_folds, deadline) for m in markets
    )
    for res in results:
        cp["completed"][res["market"]] = sorted(set(cp["completed"].get(res["market"], [])) | set(res["done"]))
    cp.update({"start_utc": start, "cap_core_h": cap_h, "n_jobs": N_JOBS, "updated_utc": _utc()})
    _atomic_json(cp, CHECKPOINT)

    parts = sorted(PARTS_DIR.glob("*.parquet"))
    if not parts:
        raise RuntimeError("no association parts produced; check checkpoint / budget")
    assoc = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
    for col in ("rank_ic", "auc"):
        assoc[col] = assoc[col].astype(np.float32)
    _atomic_parquet(assoc, ASSOC_PATH)
    elapsed = round((time.monotonic() - t0) * N_JOBS / 3600.0, 4)
    skipped = sum(len(r["skipped"]) for r in results)
    run_meta = {
        "START_UTC": start, "END_UTC": _utc(), "projected_core_h": projected,
        "actual_core_h": elapsed, "cap_core_h": cap_h, "n_parts": len(parts),
        "n_rows": int(len(assoc)), "skipped_targets": skipped,
        "NEXT_ALLOWED_RUN_UTC": (datetime.now(timezone.utc) + timedelta(minutes=30)).isoformat(timespec="seconds")
        if elapsed >= 1.0 else None,
    }
    _atomic_json(run_meta, RUN_JSON)
    print(f"catalog: {len(features)} features x {len(targets)} targets -> {ASSOC_PATH} ({len(assoc)} rows)")
    print(f"catalog: core_h actual={elapsed} cap={cap_h} skipped={skipped} -> {CATALOG_JSON}")
    return 0

def run_smoke() -> int:
    """Tiny deterministic fixture, end-to-end logic only (no full scan, no state writes)."""
    meta = parse_catalog_doc()
    rng = np.random.default_rng(7)
    n = 300
    y_a = (rng.normal(size=n) > 0).astype(np.float32)
    panel = pd.DataFrame({
        "f_up": (rng.normal(size=n) + 0.8 * y_a).astype(np.float32),
        "f_flat": np.zeros(n, dtype=np.float32),
        "f_noise": rng.normal(size=n).astype(np.float32),
        "y_a": y_a, "y_b": (rng.normal(size=n) > 0).astype(np.float32),
        "fold": np.repeat([0, 1, 2], n // 3),
    })
    table = build_assoc_table(panel, ["f_up", "f_flat", "f_noise"], ["y_a", "y_b"], fold_col="fold")
    assert len(table) == 6 and table["rank_ic"].dtype == np.float32
    print(f"smoke: doc_features={len(meta)} assoc_rows={len(table)} folds={int(table['n_folds'].max())}")
    return 0

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="L0 catalog precompute (WI-102)")
    parser.add_argument("--smoke", action="store_true", help="tiny synthetic end-to-end check only")
    parser.add_argument("--cap-hours", type=float, default=CORE_HOUR_CAP)
    parser.add_argument("--no-folds", action="store_true", help="whole-universe stats instead of OOF")
    args = parser.parse_args(argv)
    return run_smoke() if args.smoke else run_job(args)

if __name__ == "__main__":
    raise SystemExit(main())
