"""Phase 3 probe (approved 2026-11-26): C cell H90 U5, 11-feature shortlist, linear baseline + LightGBM.

Target : lbl_o_hit_90_5 (open(t+1) entry; upper 5 ATR touched before floor within 90 bars)
Features: the 11 'all'-case shortlist from reports/phase2_screen_summary_v2.csv
          (>=7/10 folds AND |mean IC| >= 0.01), pre-ratified 2026-11-25.
Folds  : data/processed/interim/folds.json (10 yearly folds). Per fold:
          train = [train_start, val_start - 121 bars]; val = val year (early stopping only,
          last 120 bars purged before test); test = test year. 120-bar purge throughout.
Models : logistic regression (standardised, train fit) and LightGBM (n_jobs=2).
          Train rows subsampled to 1,000,000 (seed 20261126) for time; test is full.
Metric : precision@K per test year, K = 200 * (bars in year / bars in 2025), top-K by score
          across the full cross-section of that year. Base rate = mean label in test year.
          Random baseline = mean precision over 100 random rankings.
          Per-fold lift = precision - base. Criterion 1: lift > 0 in >=7/10 folds.
          Criterion 2: bootstrap 95% CI (10,000 resamples over folds) of mean lift excludes 0.
Context: vol-only logistic (natr_34 alone) reported as a benchmark.

Outputs: data/processed/viz_prep/phase3_probe_c_h90u5.json, reports/03_probe_c_h90u5.csv
Usage  : .venv/bin/python src/phase3_probe_c_h90u5.py
"""
import glob
import json
import os
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
import lightgbm as lgb

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
FEAT = f"{PROC}/features.parquet"
FOLDS = f"{PROC}/interim/folds.json"
SCREEN = f"{ROOT}/reports/phase2_screen_summary_v2.csv"
TARGET = "lbl_o_hit_90_5"
PURGE = 120
K_PER_YEAR = 200
N_TRAIN = 1_000_000
SEED = 20261126
OUT_JSON = f"{PROC}/viz_prep/phase3_probe_c_h90u5.json"
OUT_CSV = f"{ROOT}/reports/03_probe_c_h90u5.csv"


def shortlist():
    s = pd.read_csv(SCREEN)
    g = s[(s.target == TARGET) & (s.case == "all")]
    sh = g[(g.folds_survived >= 7) & (g.mean_ic_avg.abs() >= 0.01)]
    return sh.feature.tolist()


def load(feats):
    schema = pq.read_schema(FEAT).names
    cols = ["market", "ticker", "date", TARGET] + [f for f in feats if f in schema]
    t = pq.read_table(FEAT, columns=cols).to_pandas()
    missing = [f for f in feats if f not in schema]
    if missing:
        frames = []
        for p in sorted(glob.glob(f"{PROC}/interim/features/market=*/symbol=*.parquet")):
            mkt = p.split("market=")[1].split("/")[0]
            sym = p.split("symbol=")[1].split(".parquet")[0]
            pt = pq.read_table(p, columns=["date"] + missing).to_pandas()
            pt["market"], pt["ticker"] = mkt, sym
            frames.append(pt)
        t = t.merge(pd.concat(frames, ignore_index=True), on=["market", "ticker", "date"],
                    how="left", validate="one_to_one")
    t["date"] = pd.to_datetime(t["date"])
    t = t[np.isfinite(t[TARGET].to_numpy(np.float64))].reset_index(drop=True)
    t = t.dropna(subset=feats).reset_index(drop=True)
    return t


def main():
    t0 = time.time()
    feats = shortlist()
    print(f"shortlist ({len(feats)}): {feats}", flush=True)
    t = load(feats)
    udates = np.sort(t["date"].unique())
    di = np.searchsorted(udates, t["date"].to_numpy())
    n_per_year = pd.Series(udates).dt.year.value_counts()
    full_bars = int(n_per_year.get(2025, n_per_year.max()))
    rng = np.random.default_rng(SEED)
    folds = json.load(open(FOLDS))["folds"]
    print(f"rows={len(t):,} dates={len(udates)} base_rate={t[TARGET].mean():.4f} ({time.time() - t0:.0f}s)", flush=True)

    rows, fold_out = [], []
    X_all = t[feats].to_numpy(np.float32)
    y_all = t[TARGET].to_numpy(np.float32)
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
        m_tr = (di >= tr_lo) & (di <= tr_hi)
        m_va = (di >= vs_i) & (di <= val_hi)
        m_te = (di >= te_i) & (di <= np.searchsorted(udates, np.datetime64(te), side="right") - 1)
        tr_idx = np.flatnonzero(m_tr)
        if len(tr_idx) > N_TRAIN:
            tr_idx = np.sort(rng.choice(tr_idx, N_TRAIN, replace=False))
        va_idx = np.flatnonzero(m_va)
        te_idx = np.flatnonzero(m_te)
        if not (len(tr_idx) and len(va_idx) and len(te_idx)):
            print(f"fold {f['fold']}: empty split, skipped", flush=True)
            continue
        ytr, yva, yte = y_all[tr_idx], y_all[va_idx], y_all[te_idx]
        Xtr, Xva, Xte = X_all[tr_idx], X_all[va_idx], X_all[te_idx]

        sc = StandardScaler().fit(Xtr)
        lr = LogisticRegression(C=1.0, max_iter=300).fit(sc.transform(Xtr), ytr)
        p_lr = lr.predict_proba(sc.transform(Xte))[:, 1]
        vol_i = feats.index("natr_34") if "natr_34" in feats else 0
        sc1 = StandardScaler().fit(Xtr[:, [vol_i]])
        lr1 = LogisticRegression(C=1.0, max_iter=300).fit(sc1.transform(Xtr[:, [vol_i]]), ytr)
        p_v = lr1.predict_proba(sc1.transform(Xte[:, [vol_i]]))[:, 1]

        gbm = lgb.LGBMClassifier(n_estimators=400, learning_rate=0.05, num_leaves=31,
                                 min_child_samples=500, subsample=0.8, subsample_freq=1,
                                 colsample_bytree=0.8, n_jobs=2, random_state=SEED, verbose=-1)
        gbm.fit(Xtr, ytr, eval_set=[(Xva, yva)], eval_metric="binary_logloss",
                callbacks=[lgb.early_stopping(50, verbose=False)])
        p_g = gbm.predict_proba(Xte)[:, 1]

        # K pro-rated by bars in test year
        bars_te = len(np.unique(udates[te_i:np.searchsorted(udates, np.datetime64(te), side='right')]))
        K = max(1, int(round(K_PER_YEAR * bars_te / full_bars)))
        base = float(yte.mean())

        def prec(score):
            top = np.argpartition(-score, min(K, len(score) - 1))[:K]
            return float(yte[top].mean())

        rand = float(np.mean([yte[rng.choice(len(yte), K, replace=False)].mean() for _ in range(100)]))
        res = {"fold": f["fold"], "test_year": f["test"][0][:4], "n_test": int(len(yte)), "K": K,
               "base_rate": base, "random_prec": rand,
               "auc_lgbm": float(roc_auc_score(yte, p_g)), "auc_lr": float(roc_auc_score(yte, p_lr)),
               "prec_lgbm": prec(p_g), "prec_lr": prec(p_lr), "prec_vol_only": prec(p_v),
               "best_iter": int(gbm.best_iteration_ or 0)}
        res["lift_lgbm"] = res["prec_lgbm"] - base
        res["lift_lr"] = res["prec_lr"] - base
        res["lift_vol_only"] = res["prec_vol_only"] - base
        fold_out.append(res)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}, flush=True)

    df = pd.DataFrame(fold_out)
    lift_g = df["lift_lgbm"].to_numpy()
    lift_l = df["lift_lr"].to_numpy()
    boot = rng.choice(lift_g, size=(10_000, len(lift_g)), replace=True).mean(axis=1)
    boot_l = rng.choice(lift_l, size=(10_000, len(lift_l)), replace=True).mean(axis=1)
    summary = {
        "target": TARGET, "features": feats, "n_folds": int(len(df)),
        "lgbm_folds_lift_pos": int((lift_g > 0).sum()), "lr_folds_lift_pos": int((lift_l > 0).sum()),
        "lgbm_mean_lift": float(lift_g.mean()), "lgbm_boot95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
        "lr_mean_lift": float(lift_l.mean()), "lr_boot95": [float(np.percentile(boot_l, 2.5)), float(np.percentile(boot_l, 97.5))],
        "vol_only_folds_lift_pos": int((df["lift_vol_only"] > 0).sum()),
        "criterion1_lgbm_pass": bool((lift_g > 0).sum() >= 7),
        "criterion2_lgbm_pass": bool(np.percentile(boot, 2.5) > 0),
        "run_seconds": round(time.time() - t0, 1),
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump({"summary": summary, "folds": fold_out}, open(OUT_JSON, "w"), indent=1, default=str)
    df.to_csv(OUT_CSV, index=False)
    print(json.dumps(summary, indent=1), flush=True)


if __name__ == "__main__":
    main()
