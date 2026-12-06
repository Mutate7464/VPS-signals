"""Phase 3 probe retune (2026-11-26): C H90 U5, selection on VALIDATION only, test reported once.

Why: the first probe's LightGBM early-stopped at iteration 1-13 on the validation year in six
folds (logloss on val stopped improving almost immediately). Fix = fixed iteration budget per
config, a stronger-regularised config grid, and per-fold iteration count chosen on val logloss.
Logistic C grid chosen on val logloss too. Test is never used for selection.

Selection rule (fixed before looking at test):
  1. For each config, per fold: best iteration = argmin val logloss over the fixed budget.
  2. Config score = mean over folds of val logloss at its best iteration. Lowest wins.
  3. Logistic C chosen the same way.
Test metrics for every config are written for transparency; only the selected one is headline.

Usage: LD_LIBRARY_PATH=$HOME/.hermes/cache/scratch/libgomp .venv/bin/python src/phase3_probe_retune.py
Outputs: reports/03_probe_retune.csv, data/processed/viz_prep/phase3_probe_retune.json
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.preprocessing import StandardScaler
import lightgbm as lgb

sys.path.insert(0, os.path.dirname(__file__))
import phase3_probe_c_h90u5 as p1  # noqa: E402  (shortlist, load, constants)

ROOT = p1.ROOT
PROC = p1.PROC
SEED = p1.SEED
PURGE = p1.PURGE
OUT_JSON = f"{PROC}/viz_prep/phase3_probe_retune.json"
OUT_CSV = f"{ROOT}/reports/03_probe_retune.csv"

LGB_GRID = {
    "lgb_leaves7_d3": dict(num_leaves=7, max_depth=3, learning_rate=0.03, n_estimators=400,
                           min_child_samples=5000, reg_lambda=10.0, subsample=0.7, colsample_bytree=0.8),
    "lgb_leaves15_d4": dict(num_leaves=15, max_depth=4, learning_rate=0.03, n_estimators=400,
                            min_child_samples=2000, reg_lambda=10.0, subsample=0.7, colsample_bytree=0.8),
    "lgb_leaves31_base": dict(num_leaves=31, learning_rate=0.03, n_estimators=400,
                              min_child_samples=1000, reg_lambda=1.0, subsample=0.8, colsample_bytree=0.8),
    "lgb_leaves7_slow": dict(num_leaves=7, max_depth=3, learning_rate=0.01, n_estimators=800,
                             min_child_samples=5000, reg_lambda=50.0, subsample=0.7, colsample_bytree=0.8),
}
LR_GRID = [0.01, 0.1, 1.0]


def main():
    t0 = time.time()
    feats = p1.shortlist()
    t = p1.load(feats)
    udates = np.sort(t["date"].unique())
    di = np.searchsorted(udates, t["date"].to_numpy())
    yr_counts = pd.Series(udates).dt.year.value_counts()
    full_bars = int(yr_counts.get(2025, yr_counts.max()))
    rng = np.random.default_rng(SEED)
    folds = json.load(open(p1.FOLDS))["folds"]
    X_all = t[feats].to_numpy(np.float32)
    y_all = t[p1.TARGET].to_numpy(np.float32)
    print(f"features={len(feats)} rows={len(t):,} ({time.time() - t0:.0f}s)", flush=True)

    rows = []
    for f in folds:
        ts, te = pd.Timestamp(f["test"][0]), pd.Timestamp(f["test"][1])
        vs, ve = pd.Timestamp(f["val"][0]), pd.Timestamp(f["val"][1])
        te_i = np.searchsorted(udates, np.datetime64(ts))
        vs_i = np.searchsorted(udates, np.datetime64(vs))
        ve_i = np.searchsorted(udates, np.datetime64(ve), side="right") - 1
        tr_lo = np.searchsorted(udates, np.datetime64(pd.Timestamp(f["train_start"])))
        tr_hi = min(np.searchsorted(udates, np.datetime64(pd.Timestamp(f["train_end"])), side="right") - 1,
                    vs_i - 1 - PURGE)
        val_hi = min(ve_i, te_i - 1 - PURGE)
        tr_idx = np.flatnonzero((di >= tr_lo) & (di <= tr_hi))
        if len(tr_idx) > p1.N_TRAIN:
            tr_idx = np.sort(rng.choice(tr_idx, p1.N_TRAIN, replace=False))
        va_idx = np.flatnonzero((di >= vs_i) & (di <= val_hi))
        te_end_i = np.searchsorted(udates, np.datetime64(te), side="right") - 1
        te_idx = np.flatnonzero((di >= te_i) & (di <= te_end_i))
        Xtr, ytr = X_all[tr_idx], y_all[tr_idx]
        Xva, yva = X_all[va_idx], y_all[va_idx]
        Xte, yte = X_all[te_idx], y_all[te_idx]
        bars_te = int(te_end_i - te_i + 1)
        K = max(1, int(round(p1.K_PER_YEAR * bars_te / full_bars)))
        base = float(yte.mean())

        def prec(score):
            top = np.argpartition(-score, min(K, len(score) - 1))[:K]
            return float(yte[top].mean())

        # logistic: C chosen on val logloss
        sc = StandardScaler().fit(Xtr)
        best_c, best_ll = None, np.inf
        lr_models = {}
        for C in LR_GRID:
            m = LogisticRegression(C=C, max_iter=300).fit(sc.transform(Xtr), ytr)
            ll = log_loss(yva, m.predict_proba(sc.transform(Xva))[:, 1], labels=[0, 1])
            lr_models[C] = m
            if ll < best_ll:
                best_c, best_ll = C, ll
        for C, mm in lr_models.items():
            pp = mm.predict_proba(sc.transform(Xte))[:, 1]
            rows.append({"fold": f["fold"], "model": f"logistic_C{C}", "selected_on_val": bool(C == best_c),
                         "val_logloss": log_loss(yva, mm.predict_proba(sc.transform(Xva))[:, 1], labels=[0, 1]),
                         "best_iter": None, "K": K, "base_rate": base,
                         "prec": prec(pp), "lift": prec(pp) - base, "auc": float(roc_auc_score(yte, pp))})

        for name, params in LGB_GRID.items():
            gbm = lgb.LGBMClassifier(random_state=SEED, n_jobs=2, verbose=-1, **params)
            gbm.fit(Xtr, ytr, eval_set=[(Xva, yva)], eval_metric="binary_logloss")
            curve = np.array(gbm.evals_result_["valid_0"]["binary_logloss"])
            k_best = int(np.argmin(curve)) + 1
            p_g = gbm.predict_proba(Xte, num_iteration=k_best)[:, 1]
            rows.append({"fold": f["fold"], "model": name, "selected_on_val": False,
                         "val_logloss": float(curve[k_best - 1]), "best_iter": k_best, "K": K,
                         "base_rate": base, "prec": prec(p_g), "lift": prec(p_g) - base,
                         "auc": float(roc_auc_score(yte, p_g))})
        print(f"fold {f['fold']} done ({time.time() - t0:.0f}s)", flush=True)

    df = pd.DataFrame(rows)
    # config-level selection on validation only
    val_score = df.groupby("model")["val_logloss"].mean().sort_values()
    lgb_names = [m for m in val_score.index if m.startswith("lgb")]
    lr_names = [m for m in val_score.index if m.startswith("logistic")]
    sel_lgb = min(lgb_names, key=lambda m: val_score[m])
    sel_lr = min(lr_names, key=lambda m: val_score[m])
    summ = []
    for m in [sel_lr, sel_lgb]:
        d = df[df.model == m].sort_values("fold")
        lift = d["lift"].to_numpy()
        boot = np.random.default_rng(SEED).choice(lift, size=(10_000, len(lift)), replace=True).mean(axis=1)
        summ.append({"model": m, "mean_val_logloss": float(val_score[m]),
                     "folds_lift_pos": int((lift > 0).sum()), "mean_lift": float(lift.mean()),
                     "boot95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                     "mean_auc": float(d["auc"].mean()), "mean_best_iter": d["best_iter"].dropna().mean()
                     if d["best_iter"].notna().any() else None,
                     "criterion1": bool((lift > 0).sum() >= 7),
                     "criterion2": bool(np.percentile(boot, 2.5) > 0)})
    all_cfg = df.groupby("model").agg(mean_val_logloss=("val_logloss", "mean"),
                                      folds_lift_pos=("lift", lambda s: int((s > 0).sum())),
                                      mean_lift=("lift", "mean"), mean_auc=("auc", "mean")).reset_index()
    out = {"features": feats, "selected": summ, "all_configs": all_cfg.to_dict("records"),
           "run_seconds": round(time.time() - t0, 1)}
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump(out, open(OUT_JSON, "w"), indent=1, default=str)
    df.to_csv(OUT_CSV, index=False)
    print(json.dumps(out, indent=1, default=str), flush=True)


if __name__ == "__main__":
    main()
