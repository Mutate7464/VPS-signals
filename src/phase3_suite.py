"""Phase 3 full suite (tabular families): multi-family benchmark on the C grid.

Extends the probe (`src/phase3_probe.py`) to the model families in the gate spec:
linear/regularised (L2, L1, ElasticNet) and the GBDTs (LightGBM, XGBoost, CatBoost).
Same leak-free path and scoring as the probe (per-market models, per-market K, purged
folds, Precision@K with AUC). Sequence models (1D-CNN/TCN/GRU) are a separate stage
(they need per-symbol windowing) and are NOT run here.

Resumable: rows are appended to `--out`; a (arm, cell, market, fold, family) already
present is skipped. Memory-guarded: `--max-train-rows` caps the training slice.

Usage:
  .venv/bin/python src/phase3_suite.py --cells lbl_o_hit_90_5 --families lightgbm,xgboost,catboost,linear_l2
  .venv/bin/python src/phase3_suite.py --cells all --arm all92 --max-train-rows 1200000
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase3_loader as L  # noqa: E402
from phase3_probe import (fold_year_rows, apply_volctrl, SHORTLIST_H90_5,  # noqa: E402
                          ratified_92, K_BY_MARKET, K_PER_YEAR)

ROOT = Path(__file__).resolve().parents[1]
CELLS_ALL = [f"lbl_o_hit_{h}_{k}" for h in (70, 90, 120) for k in (3, 5, 8, 12)]
FAMILIES = ["linear_l2", "linear_l1", "linear_en", "lightgbm", "xgboost", "catboost"]


def feats_for(arm: str, cell: str) -> list[str]:
    if arm == "all92":
        return ratified_92()
    # per-cell shortlist from the rebuilt-store screen: |IC|>=0.01 and >=7/10 folds
    p = ROOT / "reports/phase2_screen_summary_v2.csv"
    if p.exists():
        s = pd.read_csv(p)
        s = s[(s.target == cell) & (s.case == "all")]
        sl = s[(s.folds_survived >= 7) & (s.mean_ic_avg.abs() >= 0.01)].feature.tolist()
        if sl:
            return sorted(set(sl))
    return SHORTLIST_H90_5


def fit_predict(family: str, Xtr, ytr, Xva, yva, Xte) -> np.ndarray:
    if family.startswith("linear"):
        from sklearn.impute import SimpleImputer
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import LogisticRegression
        imp = SimpleImputer(strategy="median").fit(Xtr)
        sc = StandardScaler().fit(imp.transform(Xtr))
        pen = {"linear_l2": ("l2", "lbfgs", None), "linear_l1": ("l1", "liblinear", None),
               "linear_en": ("elasticnet", "saga", 0.5)}[family]
        lr = LogisticRegression(penalty=pen[0], solver=pen[1], C=1.0,
                                l1_ratio=pen[2], max_iter=3000)
        lr.fit(sc.transform(imp.transform(Xtr)), ytr)
        return lr.predict_proba(sc.transform(imp.transform(Xte)))[:, 1]
    if family == "lightgbm":
        import lightgbm as lgb
        m = lgb.LGBMClassifier(n_estimators=600, learning_rate=0.05, num_leaves=31,
                               min_child_samples=200, subsample=0.8, colsample_bytree=0.8,
                               max_bin=127, force_row_wise=True, n_jobs=2, random_state=0,
                               verbosity=-1)
        m.fit(Xtr, ytr, eval_set=[(Xva, yva)], eval_metric="auc",
              callbacks=[lgb.early_stopping(50, verbose=False)])
        return m.predict_proba(Xte)[:, 1]
    if family == "xgboost":
        import xgboost as xgb
        m = xgb.XGBClassifier(n_estimators=600, learning_rate=0.05, max_depth=6,
                              subsample=0.8, colsample_bytree=0.8, tree_method="hist",
                              n_jobs=2, random_state=0, eval_metric="auc",
                              early_stopping_rounds=50)
        m.fit(Xtr, ytr, eval_set=[(Xva, yva)], verbose=False)
        return m.predict_proba(Xte)[:, 1]
    if family == "catboost":
        from catboost import CatBoostClassifier
        m = CatBoostClassifier(iterations=600, learning_rate=0.05, depth=6,
                               thread_count=2, random_seed=0, verbose=0,
                               early_stopping_rounds=50, allow_writing_files=False)
        m.fit(Xtr, ytr, eval_set=(Xva, yva))
        return m.predict_proba(Xte)[:, 1]
    raise SystemExit(f"unknown family {family}")


def done_keys(path: Path) -> set:
    if not path.exists():
        return set()
    d = pd.read_csv(path)
    return set(zip(d.arm, d.cell, d.market, d.fold, d.family))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", default="lbl_o_hit_90_5", help="'all' or comma list")
    ap.add_argument("--arm", default="all92", choices=["shortlist", "all92"])
    ap.add_argument("--families", default=",".join(FAMILIES))
    ap.add_argument("--markets", default="USD,CAD")
    ap.add_argument("--max-train-rows", type=int, default=1_200_000)
    ap.add_argument("--limit-folds", type=int, default=0, help="run every Nth fold (smoke); 0=all")
    ap.add_argument("--volctrl", action="store_true",
                    help="volatility-bucket control: rank features within (date, natr_34 quintile)")
    ap.add_argument("--out", default=str(ROOT / "reports/03_suite_tabular.csv"))
    args = ap.parse_args()

    cells = CELLS_ALL if args.cells == "all" else [c.strip() for c in args.cells.split(",") if c.strip()]
    fams = [f.strip() for f in args.families.split(",") if f.strip()]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    seen = done_keys(out)

    load_feats = ratified_92()  # superset: every per-cell shortlist is a subset of the 92
    print(f"[suite] arm={args.arm} load_feats={len(load_feats)} cells={cells} fams={fams} "
          f"cap={args.max_train_rows} resume_seen={len(seen)}", flush=True)
    df = L.load_store(load_feats, targets=cells)
    df = L.training_rows(df, L.load_mask(df))
    rng = np.random.default_rng(0)
    t0 = time.time()
    for cell in cells:
        fcell = feats_for(args.arm, cell)
        print(f"[suite] cell={cell} feats={len(fcell)}", flush=True)
        for mkt in [m.strip() for m in args.markets.split(",") if m.strip()]:
            sub = df[df["market"] == mkt].reset_index(drop=True)
            if not len(sub):
                continue
            if args.volctrl:
                sub = apply_volctrl(sub, fcell)
            folds = L.fold_splits(sub)
            X_all = sub[fcell].to_numpy(np.float32)
            y_all = sub[cell].to_numpy(np.float64)
            jump = args.limit_folds or 1
            for fi, (meta, tr, va, te) in enumerate(folds):
                if fi % jump != 0:
                    continue
                todo = [f for f in fams if (args.arm, cell, mkt, meta["fold"], f) not in seen]
                if not todo:
                    continue
                tr_l = tr[np.isfinite(y_all[tr])]
                va_l = va[np.isfinite(y_all[va])]
                if len(tr_l) < 500 or len(va_l) < 100:
                    continue
                if args.max_train_rows and len(tr_l) > args.max_train_rows:
                    tr_l = np.sort(np.random.default_rng(fi).choice(tr_l, args.max_train_rows, replace=False))
                Xtr, ytr = X_all[tr_l], y_all[tr_l].astype(int)
                Xva, yva = X_all[va_l], y_all[va_l].astype(int)
                Xte = X_all[te]
                if ytr.sum() == 0 or ytr.sum() == len(ytr):
                    continue
                preds = {"baseline": rng.random(len(te))}
                for fam in todo:
                    try:
                        preds[fam] = fit_predict(fam, Xtr, ytr, Xva, yva, Xte)
                    except Exception as e:  # keep the suite alive; record nothing for this family
                        print(f"  ! {cell} {mkt} f{meta['fold']} {fam}: {type(e).__name__}: {e}", flush=True)
                meta = dict(meta, market=mkt)
                rows = fold_year_rows(meta, te, sub, fcell, cell, preds,
                                      k_map={"CAD": 200, "USD": 100})
                for r in rows:
                    r.update(arm=args.arm, cell=cell)
                add = pd.DataFrame(rows)
                add = add[["arm", "cell", "market", "fold", "model", "year", "n", "n_pos",
                           "base_rate", "k", "prec_at_k", "lift", "auc"]]
                add.to_csv(out, mode="a", header=not out.exists(), index=False)
                seen |= set(zip(add.arm, add.cell, add.market, add.fold, add.model))
                print(f"  {cell} {mkt} f{meta['fold']} +{len(add)} rows ({time.time()-t0:.0f}s)", flush=True)
    print(f"[suite] done {time.time()-t0:.0f}s -> {out}", flush=True)


if __name__ == "__main__":
    main()
