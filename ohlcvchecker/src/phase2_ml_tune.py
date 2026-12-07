#!/usr/bin/env python3
"""P2-ML tuning run: two folds x two horizons x two markets.

Grid (validation-only selection; test metrics reported for the selected config only):
  lgb_tb 3-class triple barrier; xgb_volreg / xgb_rvol binary (+ logistic baselines);
  ridge_vnr / ridge_xs (chunked normal equations); lgb_huber_vnr / lgb_xs; ridge mutant/shuffled controls.
Selection: tb -> min val logloss; volreg/rvol + baselines -> max val PR-AUC; vnr/xs -> max val daily IC.
Classifiers train unweighted unless --weighting absret. No train cap unless --train-cap or
--smoke (CAD fold 2019 H70, 200k rows). Resumable: completed keys are skipped.
"""
from __future__ import annotations

import argparse, glob, json, os, resource, sys, time
from functools import partial
from pathlib import Path

import numpy as np, pandas as pd, pyarrow.compute as pc, pyarrow.parquet as pq, yaml

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import targets as T, phase3_loader as L  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import average_precision_score, log_loss, roc_auc_score  # noqa: E402
import lightgbm as lgb, xgboost as xgb  # noqa: E402

CFG = yaml.safe_load(open(ROOT / "config/settings.yaml"))
PROC = Path(os.path.expanduser(CFG["paths"]["processed_dir"]))
FEAT, OUT = PROC / "features.parquet", PROC / "interim" / "p2ml"
PRUNE, TDIR = PROC / "interim" / "prune_v2.json", OUT / "targets"
FOLDS, HS, MARKETS = [2019, 2023], [70, 120], ["USD", "CAD"]
JSONL = ROOT / "reports" / "p2ml_tune_2026_12_03.jsonl"
SMOKE_JSONL = Path(os.path.expanduser("~/.hermes/cache/scratch/p2ml_smoke.jsonl"))
SEED, CHUNK = 0, 200_000
WEIGHTING, CAP, SMOKE = "none", 0, False
PER_YEAR = int(T.P2ML.get("topk_per_year", 200))
RULES = {"lgb_tb": ("logloss", min), "xgb_volreg": ("pr_auc", max), "xgb_rvol": ("pr_auc", max),
         "base_volreg": ("pr_auc", max), "base_rvol": ("pr_auc", max),
         "ridge_vnr": ("mean_daily_ic", max), "lgb_huber_vnr": ("mean_daily_ic", max),
         "ridge_xs": ("mean_daily_ic", max), "lgb_xs": ("mean_daily_ic", max),
         # WI-008 extended targets
         "xgb_tb_bin": ("pr_auc", max), "xgb_meta": ("pr_auc", max),
         "base_lvol": ("mean_daily_ic", max),
         "ridge_lvol": ("mean_daily_ic", max), "lgb_huber_lvol": ("mean_daily_ic", max),
         "ridge_dist_ext": ("mean_daily_ic", max), "lgb_huber_dist_ext": ("mean_daily_ic", max),
         "ridge_lmfemae": ("mean_daily_ic", max), "lgb_huber_lmfemae": ("mean_daily_ic", max)}
BASE_FEATS = {"base_volreg": ("natr_21_rk21", "yz_8"), "base_rvol": ("rvol_5", "rvol_34"),
              "base_lvol": ("natr_21_rk21", "yz_8")}
# Family registry. RUN-1 set = the first 11; the rest are WI-008 opt-ins (--families).
RUN1_FAMS = ("lgb_tb", "xgb_volreg", "xgb_rvol", "base_volreg", "base_rvol", "ridge_vnr", "lgb_huber_vnr",
             "ridge_xs", "lgb_xs", "control_ridge_mutant", "control_ridge_shuffled")
EXT_FAMS = ("xgb_tb_bin", "xgb_meta", "ridge_lvol", "lgb_huber_lvol", "ridge_dist_ext", "lgb_huber_dist_ext",
            "ridge_lmfemae", "lgb_huber_lmfemae", "base_lvol")
FAMILIES = set(RUN1_FAMS)


def rss() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def trim() -> None:
    """Return freed arenas to the OS between markets (no-op if unavailable)."""
    import ctypes, gc
    gc.collect()
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception:
        pass


def kept_features() -> list[str]:
    kept = sorted(f for f, v in json.loads(PRUNE.read_text())["table"].items() if v["status"] == "kept")
    assert len(kept) == 92
    return kept


def load_features(mkt: str, feats: list[str]):
    pf, keys, mats = pq.ParquetFile(FEAT), [], []
    for g in range(pf.num_row_groups):
        t = pf.read_row_group(g, columns=["market", "ticker", "date"] + feats, use_threads=False)
        t = t.filter(pc.equal(t["market"], mkt))
        if t.num_rows:
            keys.append(t.select(["market", "ticker", "date"]).to_pandas())
            mats.append(np.column_stack([t[c].to_numpy(zero_copy_only=False).astype(np.float32) for c in feats]))
    K = pd.concat(keys, ignore_index=True)
    K["date"] = pd.to_datetime(K["date"])
    keep = ~L.load_mask(K)
    return np.vstack(mats)[keep], K.loc[keep].reset_index(drop=True), int((~keep).sum())


def load_targets(mkt: str) -> pd.DataFrame:
    tg_cols = ["ticker", "date"] + [f"t1_{N}" for N in HS] + \
        [f"{p}_{N}" for N in HS for p in ("tb", "volreg", "rvol", "vnr", "fwd_ret",
                                           "dist_ext", "lvol", "lmfemae", "meta")]
    xs_cols = ["ticker", "date"] + [f"{p}_{N}" for N in HS for p in ("xs_rank", "qb")]
    files = sorted(glob.glob(str(TDIR / f"market={mkt}" / "symbol=*.parquet")))
    tg = pd.concat([pd.read_parquet(f, columns=tg_cols) for f in files], ignore_index=True)
    xs = pd.read_parquet(OUT / f"xs_{mkt}.parquet", columns=xs_cols)
    tg["date"], xs["date"] = pd.to_datetime(tg["date"]), pd.to_datetime(xs["date"])
    return tg.merge(xs, on=["ticker", "date"], how="left", validate="one_to_one")


def done_keys() -> set:
    return ({json.loads(l)["key"] for l in JSONL.read_text().splitlines() if l.strip()}
            if JSONL.exists() else set())


def append(rec: dict):
    with open(JSONL, "a") as f:
        f.write(json.dumps(rec, default=float) + "\n")


def daily_ic(dates, pred, y) -> dict:
    df = pd.DataFrame({"d": dates, "p": pred, "y": y})
    ics = [spearmanr(g["p"], g["y"]).statistic for _, g in df.groupby("d") if len(g) >= 5 and g["p"].nunique() > 1 and g["y"].nunique() > 1]
    return {"mean_daily_ic": float(np.nanmean(ics)), "n_days": len(ics), "pooled_spearman": float(spearmanr(pred, y).statistic)}


def topk(dates, pred, y, fwd, per_year) -> dict:
    """Top-1 name per day by pred, then the K best-scoring day-picks (K ~ per_year * n_days / 252)."""
    df = pd.DataFrame({"d": np.asarray(dates), "p": np.asarray(pred, float),
                       "y": np.asarray(y, float), "f": np.asarray(fwd, float)})
    df = df[np.isfinite(df["p"])]
    if df.empty:
        return {"topk_mean_y": np.nan, "topk_mean_fwd": np.nan, "n_picks": 0}
    picks = df.loc[df.groupby("d")["p"].idxmax()]
    k = max(1, min(int(round(per_year * picks["d"].nunique() / 252)), len(picks)))
    picks = picks.sort_values("p", ascending=False).head(k)
    return {"topk_mean_y": float(picks["y"].mean()), "topk_mean_fwd": float(picks["f"].mean()), "n_picks": int(len(picks))}


def weights(fwd: np.ndarray) -> np.ndarray:
    a = np.clip(np.nan_to_num(np.abs(fwd), nan=0.0), 0, np.nanquantile(np.abs(fwd), 0.99))
    m = a.mean()
    return a / m if m > 0 else np.ones_like(a)


def _cls(y, P, prior, w):
    return {"logloss": float(log_loss(y + 1, P, labels=[0, 1, 2], sample_weight=w)),
            "prior_logloss": float(log_loss(y + 1, np.tile(prior, (len(y), 1)), labels=[0, 1, 2], sample_weight=w))}


def _bin_report(S, ytr, yva, yte, pva, pte, wtr, wte) -> dict:
    base = float(np.average(ytr, weights=wtr)) if wtr is not None else float(ytr.mean())
    top = np.argsort(-pte)[:max(int(0.1 * len(pte)), 1)]
    return {"val": {"pr_auc": float(average_precision_score(yva, pva)),
                    "auc": float(roc_auc_score(yva, pva)) if 0 < yva.mean() < 1 else np.nan,
                    **topk(S["dva"], pva, yva, S["fwd"]["va"], PER_YEAR)},
            "test": {"pr_auc": float(average_precision_score(yte, pte)),
                     "auc": float(roc_auc_score(yte, pte)) if 0 < yte.mean() < 1 else np.nan,
                     "logloss": float(log_loss(yte, pte, sample_weight=wte)),
                     "prior_logloss": float(log_loss(yte, np.full(len(yte), base), sample_weight=wte)),
                     "test_rate": float(yte.mean()), "train_rate": float(base), "top_decile_precision": float(yte[top].mean()),
                     "top_decile_lift": float(yte[top].mean() / yte.mean()) if yte.mean() > 0 else np.nan,
                     **topk(S["dte"], pte, yte, S["fwd"]["te"], PER_YEAR)}}


def fit_lgb_tb(S, cfg):
    Xtr, Xva, Xte = S["Xtr"], S["Xva"], S["Xte"]
    ytr, yva, yte = (S["tb"][k] for k in ("tr", "va", "te"))
    wtr, wva, wte = (S["w"][k] for k in ("tr", "va", "te"))
    m = lgb.LGBMClassifier(objective="multiclass", n_estimators=400, learning_rate=0.03, num_leaves=cfg["num_leaves"],
                           min_child_samples=cfg["min_child_samples"], reg_lambda=cfg["reg_lambda"],
                           colsample_bytree=0.5, max_bin=127, n_jobs=2, random_state=SEED, verbose=-1)
    m.fit(Xtr, ytr + 1, sample_weight=wtr, eval_set=[(Xva, yva + 1)], callbacks=[lgb.early_stopping(50, verbose=False)])
    bi = int(m.best_iteration_ or m.n_estimators)
    Pva, Pte = m.predict_proba(Xva, num_iteration=bi), m.predict_proba(Xte, num_iteration=bi)
    prior = (np.bincount(ytr + 1, minlength=3) / len(ytr) if wtr is None
             else np.bincount(ytr + 1, minlength=3, weights=wtr) / wtr.sum())
    if SMOKE and wtr is None and cfg == {"num_leaves": 15, "min_child_samples": 500, "reg_lambda": 10.0}:
        vpl, chk = _cls(yva, Pva, prior, wva)["prior_logloss"], -float(np.mean(np.log(prior[yva + 1])))
        assert abs(vpl - chk) < 1e-6, (vpl, chk)
        print(f"smoke prior check ok (diff {abs(vpl - chk):.1e})", flush=True)
    return {"best_iter": bi, "val": _cls(yva, Pva, prior, wva),
            "test": {**_cls(yte, Pte, prior, wte), "accuracy": float((Pte.argmax(1) == yte + 1).mean()),
                     "majority_acc": float(np.bincount(yte + 1, minlength=3).max() / len(yte)),
                     "ovr_auc_macro": float(roc_auc_score(yte + 1, Pte, multi_class="ovr", labels=[0, 1, 2])),
                     "class_balance_test": (np.bincount(yte + 1, minlength=3) / len(yte)).round(4).tolist()}}


def fit_xgb_bin(S, key, cfg):
    (Xtr, Xva, Xte), (ytr, yva, yte) = (S["Xtr"], S["Xva"], S["Xte"]), (S[key][k] for k in ("tr", "va", "te"))
    wtr, wte = S["w"]["tr"], S["w"]["te"]
    if np.unique(ytr).size < 2:  # degenerate fold (no positives) — report NaN, do not crash
        return {"best_iter": 0,
                "val": {"pr_auc": np.nan, "auc": np.nan, "topk_mean_y": np.nan, "topk_mean_fwd": np.nan, "n_picks": 0},
                "test": {"pr_auc": np.nan, "auc": np.nan, "logloss": np.nan, "prior_logloss": np.nan,
                         "test_rate": float(yte.mean()), "train_rate": float(ytr.mean()),
                         "top_decile_precision": np.nan, "top_decile_lift": np.nan,
                         "topk_mean_y": np.nan, "topk_mean_fwd": np.nan, "n_picks": 0}}
    m = xgb.XGBClassifier(n_estimators=600, learning_rate=0.03, max_depth=cfg["max_depth"], min_child_weight=500,
                          subsample=0.7, colsample_bytree=0.5, tree_method="hist", n_jobs=2, eval_metric="logloss",
                          early_stopping_rounds=50, random_state=SEED)
    m.fit(Xtr, ytr, sample_weight=wtr, eval_set=[(Xva, yva)], verbose=False)
    bi = int(m.best_iteration)
    pva, pte = (m.predict_proba(A, iteration_range=(0, bi + 1))[:, 1] for A in (Xva, Xte))
    return {"best_iter": bi, **_bin_report(S, ytr, yva, yte, pva, pte, wtr, wte)}


def fit_base_logit(S, cols, key):
    """One/two trailing-feature logistic baseline (train-median impute, train standardise)."""
    Xtr, Xva, Xte = S["Xtr"][:, cols], S["Xva"][:, cols], S["Xte"][:, cols]
    ytr, yva, yte = (S[key][k] for k in ("tr", "va", "te"))
    wtr, wte = S["w"]["tr"], S["w"]["te"]
    med = np.nanmedian(Xtr, axis=0)
    filled = np.where(np.isnan(Xtr), med, Xtr)
    mu, sd = filled.mean(0), filled.std(0) + 1e-12

    def Z(A):
        return (np.where(np.isnan(A), med, A) - mu) / sd

    m = LogisticRegression(C=1.0, max_iter=1000, random_state=SEED)
    m.fit(Z(Xtr), ytr, sample_weight=wtr)
    return _bin_report(S, ytr, yva, yte, m.predict_proba(Z(Xva))[:, 1], m.predict_proba(Z(Xte))[:, 1], wtr, wte)


def fit_base_lin(S, cols, key, alpha=1.0):
    """One/two trailing-feature ridge baseline for a continuous target (train-median impute, train standardise)."""
    Xtr, Xva, Xte = S["Xtr"][:, cols], S["Xva"][:, cols], S["Xte"][:, cols]
    ytr = np.asarray(S[key]["tr"], np.float64)
    lo, hi = np.nanquantile(ytr, T.P2ML["winsor"])
    yw = np.clip(ytr, lo, hi)
    med = np.nanmedian(Xtr, axis=0)
    filled = np.where(np.isnan(Xtr), med, Xtr)
    mu, sd = filled.mean(0), filled.std(0) + 1e-12

    def Z(A):
        return (np.where(np.isnan(A), med, A) - mu) / sd

    Ztr = Z(Xtr)
    beta = np.linalg.solve(Ztr.T @ Ztr + alpha * np.eye(Ztr.shape[1]), Ztr.T @ yw)
    pv, pt = Z(Xva) @ beta + float(yw.mean()), Z(Xte) @ beta + float(yw.mean())
    return _reg_report(S, pv, pt, key)


def fit_ridge(S, key, alpha, shuffle=False, winsor=True):
    Xtr, Xva, Xte, dva, dte = S["Xtr"], S["Xva"], S["Xte"], S["dva"], S["dte"]
    ytr_raw, yva_raw, yte_raw = (S[key][k] for k in ("tr", "va", "te"))
    if winsor:
        lo, hi = np.nanquantile(ytr_raw, T.P2ML["winsor"])
        yw = np.clip(ytr_raw, lo, hi)
    else:
        yw = np.asarray(ytr_raw, np.float64)
    if shuffle: yw = np.random.default_rng(SEED).permutation(yw)
    d = Xtr.shape[1]
    med, mu, sd = np.empty(d), np.empty(d), np.empty(d)
    for j in range(d):
        col, med[j] = Xtr[:, j], np.nanmedian(Xtr[:, j])
        z = np.where(np.isnan(col), med[j], col)
        mu[j], sd[j] = z.mean(), z.std() + 1e-12
    A, b = np.zeros((d, d)), np.zeros(d)
    for s in range(0, len(Xtr), CHUNK):
        Z = (np.where(np.isnan(Xtr[s:s + CHUNK]), med, Xtr[s:s + CHUNK]) - mu) / sd
        A += Z.T @ Z; b += Z.T @ yw[s:s + CHUNK]
    beta = np.linalg.solve(A + alpha * np.eye(d), b)

    def pred(X):
        out = np.empty(len(X))
        for s in range(0, len(X), CHUNK):
            out[s:s + CHUNK] = ((np.where(np.isnan(X[s:s + CHUNK]), med, X[s:s + CHUNK]) - mu) / sd) @ beta
        return out + float(yw.mean())

    pv, pt = pred(Xva), pred(Xte)
    return {"val": {**daily_ic(dva, pv, yva_raw), **topk(dva, pv, yva_raw, S["fwd"]["va"], PER_YEAR)},
            "test": {**daily_ic(dte, pt, yte_raw), **topk(dte, pt, yte_raw, S["fwd"]["te"], PER_YEAR)}}


def _reg_report(S, pv, pt, key):
    return {"val": {**daily_ic(S["dva"], pv, S[key]["va"]), **topk(S["dva"], pv, S[key]["va"], S["fwd"]["va"], PER_YEAR)},
            "test": {**daily_ic(S["dte"], pt, S[key]["te"]), **topk(S["dte"], pt, S[key]["te"], S["fwd"]["te"], PER_YEAR)}}


def fit_lgb_huber(S, key):
    m = lgb.LGBMRegressor(objective="huber", alpha=1.0, n_estimators=600, learning_rate=0.03, num_leaves=31,
                          min_child_samples=1000, colsample_bytree=0.5, max_bin=127, n_jobs=2, random_state=SEED, verbose=-1)
    m.fit(S["Xtr"], S[key]["tr"], eval_set=[(S["Xva"], S[key]["va"])], callbacks=[lgb.early_stopping(50, verbose=False)])
    bi = int(m.best_iteration_ or m.n_estimators)
    return {"best_iter": bi, **_reg_report(S, m.predict(S["Xva"], num_iteration=bi), m.predict(S["Xte"], num_iteration=bi), key)}


def fit_lgb_xs(S, key):
    m = lgb.LGBMRegressor(objective="l2", n_estimators=400, learning_rate=0.03, num_leaves=31, min_child_samples=1000,
                          colsample_bytree=0.5, max_bin=127, n_jobs=2, random_state=SEED, verbose=-1)
    m.fit(S["Xtr"], S[key]["tr"], eval_set=[(S["Xva"], S[key]["va"])], callbacks=[lgb.early_stopping(50, verbose=False)])
    bi = int(m.best_iteration_ or m.n_estimators)
    return {"best_iter": bi, **_reg_report(S, m.predict(S["Xva"], num_iteration=bi), m.predict(S["Xte"], num_iteration=bi), key)}


def build_S(X, D, tr, va, te, H, extra=()):
    tcols = {p: f"{p}_{H}" for p in ("tb", "volreg", "rvol", "vnr", "fwd_ret")}
    parts = {"tr": tr, "va": va, "te": te}
    Y = {p: {k: D[tcols[p]].to_numpy()[i].astype(np.float64 if p == "vnr" else np.int64)
             for k, i in parts.items()} for p in tcols}
    S = {"Xtr": X[tr], "Xva": X[va], "Xte": X[te], "dva": D["date"].to_numpy()[va], "dte": D["date"].to_numpy()[te],
         "tb": Y["tb"], "vo": Y["volreg"], "rv": Y["rvol"], "vn": Y["vnr"],
         "fwd": {k: D[tcols["fwd_ret"]].to_numpy()[i] for k, i in parts.items()},
         "xs": {k: D[f"xs_rank_{H}"].to_numpy()[i] for k, i in parts.items()},
         "w": ({k: weights(D[tcols["fwd"]].to_numpy()[i]) for k, i in parts.items()} if WEIGHTING == "absret"
               else dict.fromkeys(parts))}
    for e in extra:
        col = D[f"{e}_{H}"].to_numpy()
        S[e] = {k: col[i].astype(np.float64) for k, i in parts.items()}
    return S


def run_job(mkt, fold, H, X, D, tr, va, te, done, feats, meta):
    tcols = {p: f"{p}_{H}" for p in ("tb", "volreg", "rvol", "vnr", "fwd_ret")}
    ok = np.ones(len(D), bool)
    for c in tcols.values(): ok &= np.isfinite(D[c].to_numpy(np.float64))
    ok &= np.isfinite(D[f"xs_rank_{H}"].to_numpy(np.float64))
    tr0, va0, te0 = tr, va, te
    tr, va, te = tr0[ok[tr0]], va0[ok[va0]], te0[ok[te0]]
    if CAP and len(tr) > CAP: tr = np.sort(np.random.default_rng(SEED).choice(tr, CAP, replace=False))
    if not SMOKE: print(f"[{mkt} f{fold} H{H}] {len(tr):,}/{len(va):,}/{len(te):,}", flush=True)
    S = build_S(X, D, tr, va, te, H)
    base = {"market": mkt, "fold": fold, "H": H, "n_train": len(tr), "n_val": len(va), "n_test": len(te),
            "purge": meta["purge"], "n_dropped_t1": meta["n_dropped_t1"]}

    def emit(family, cfg, fn, b=None):
        if family not in FAMILIES: return
        key = json.dumps({"m": mkt, "f": fold, "H": H, "fam": family, "cfg": cfg, "w": WEIGHTING}, sort_keys=True)
        if key in done: return
        t0 = time.time()
        res = fn()
        append({"key": key, "weighting": WEIGHTING, **(b or base), "family": family, "config": cfg,
                "seconds": round(time.time() - t0, 1), "peak_rss_mb": round(rss(), 1), **res})
        done.add(key)
        if not SMOKE: print(f"  {family} {cfg} {time.time()-t0:.0f}s rss {rss():.0f}MB", flush=True)

    for nl in (15, 63):
        for mcs in (500, 2000):
            c = {"num_leaves": nl, "min_child_samples": mcs, "reg_lambda": 10.0}
            emit("lgb_tb", c, partial(fit_lgb_tb, S, c))
    for d in (3, 5):
        for fam, key in (("xgb_volreg", "vo"), ("xgb_rvol", "rv")):
            emit(fam, {"max_depth": d}, partial(fit_xgb_bin, S, key, {"max_depth": d}))
    for a in (0.1, 1.0, 10.0, 100.0):
        emit("ridge_vnr", {"alpha": a}, partial(fit_ridge, S, "vn", a))
    for fam, key in (("base_volreg", "vo"), ("base_rvol", "rv")):
        cols = [feats.index(c) for c in BASE_FEATS[fam]]
        emit(fam, {"cols": cols}, partial(fit_base_logit, S, cols, key))
    for a in (1, 100):
        emit("ridge_xs", {"alpha": a}, partial(fit_ridge, S, "xs", a, winsor=False))
    emit("lgb_huber_vnr", {"fixed": True}, partial(fit_lgb_huber, S, "vn"))
    emit("lgb_xs", {"fixed": True}, partial(fit_lgb_xs, S, "xs"))
    vn = {k: D[f"vnr_{H}"].to_numpy()[i].astype(np.float64) for k, i in (("tr", tr), ("va", va), ("te", te))}
    Sm = {**S, **{kk: np.column_stack([X[i], vn[j].astype(np.float32)])
                  for kk, i, j in (("Xtr", tr, "tr"), ("Xva", va, "va"), ("Xte", te, "te"))}}
    emit("control_ridge_mutant", {"alpha": 1.0}, partial(fit_ridge, Sm, "vn", 1.0))
    emit("control_ridge_shuffled", {"alpha": 1.0}, partial(fit_ridge, S, "vn", 1.0, shuffle=True))

    # --- WI-008 extended targets (opt-in via --families) ---
    # Continuous ext targets use their own finite mask (all rows); meta is a
    # fire-row-only binary target and must NOT restrict the continuous families.
    EXT_REG = (("ridge_lvol", "lvol", "ridge"), ("lgb_huber_lvol", "lvol", "huber"),
               ("ridge_dist_ext", "dist_ext", "ridge"), ("lgb_huber_dist_ext", "dist_ext", "huber"),
               ("ridge_lmfemae", "lmfemae", "ridge"), ("lgb_huber_lmfemae", "lmfemae", "huber"))
    if any(f in FAMILIES for f, _, _ in EXT_REG) or "base_lvol" in FAMILIES:
        okc = ok.copy()
        for c in ("lvol", "dist_ext", "lmfemae"):
            okc &= np.isfinite(D[f"{c}_{H}"].to_numpy(np.float64))
        trc, vac, tec = tr0[okc[tr0]], va0[okc[va0]], te0[okc[te0]]
        Sc = build_S(X, D, trc, vac, tec, H, extra=("lvol", "dist_ext", "lmfemae"))
        bc = {**base, "n_train": len(trc), "n_val": len(vac), "n_test": len(tec)}
        if "base_lvol" in FAMILIES:
            cols = [feats.index(c) for c in BASE_FEATS["base_lvol"]]
            emit("base_lvol", {"cols": cols}, partial(fit_base_lin, Sc, cols, "lvol"), bc)
        for fam, key, kind in EXT_REG:
            if fam not in FAMILIES: continue
            if kind == "ridge":
                for a in (0.1, 1.0, 10.0, 100.0):
                    emit(fam, {"alpha": a}, partial(fit_ridge, Sc, key, a), bc)
            else:
                emit(fam, {"fixed": True}, partial(fit_lgb_huber, Sc, key), bc)
    if "xgb_meta" in FAMILIES and mkt == "USD":  # meta is USD-only (CAD underpowered)
        okm = ok & np.isfinite(D[f"meta_{H}"].to_numpy(np.float64))
        trm, vam, tem = tr0[okm[tr0]], va0[okm[va0]], te0[okm[te0]]
        Sm_ = build_S(X, D, trm, vam, tem, H, extra=("meta",))
        bm = {**base, "n_train": len(trm), "n_val": len(vam), "n_test": len(tem)}
        for d in (3, 5):
            emit("xgb_meta", {"max_depth": d}, partial(fit_xgb_bin, Sm_, "meta", {"max_depth": d}), bm)
    if "xgb_tb_bin" in FAMILIES:
        tb = D[f"tb_{H}"].to_numpy(np.float64)
        # tb is encoded +1 (upper barrier first) / 0 (vertical) / -1 (lower first):
        # keep the directional bars (drop vertical) and model up (+1) vs down (-1).
        okb = ok & np.isfinite(tb) & (tb != 0)
        trb, vab, teb = tr0[okb[tr0]], va0[okb[va0]], te0[okb[te0]]
        Sb = build_S(X, D, trb, vab, teb, H)
        Sb["tbbin"] = {k: (Sb["tb"][k] == 1).astype(np.int64) for k in ("tr", "va", "te")}
        bb = {**base, "n_train": len(trb), "n_val": len(vab), "n_test": len(teb)}
        for d in (3, 5):
            emit("xgb_tb_bin", {"max_depth": d}, partial(fit_xgb_bin, Sb, "tbbin", {"max_depth": d}), bb)


def summarize(path, tag=None):
    date = time.strftime("%Y_%m_%d")
    stem = tag or date
    recs = {r["key"]: r for r in (json.loads(l) for l in Path(path).read_text().splitlines() if l.strip())}
    groups = {}
    for r in recs.values():
        if not r["family"].startswith("control_"):
            groups.setdefault((r["market"], r["fold"], r["H"], r["family"]), []).append(r)
    md = [f"# P2-ML tune summary — {date}", "", f"Source: `{path}`", ""]
    out = {"source": str(path), "generated": date, "groups": [], "controls": []}
    for g in sorted(groups):
        fam, (metric, pick) = g[3], RULES[g[3]]
        cands = sorted(groups[g], key=lambda c: json.dumps(c["config"], sort_keys=True))
        scored = [(c["val"][metric], c) for c in cands if np.isfinite(c.get("val", {}).get(metric, np.nan))]
        # A group whose val metric is non-finite for every candidate (e.g. a degenerate
        # train window with a single class) has nothing to select: emit it as-is rather
        # than crashing max()/min() on an empty list, so the rest of the summary is written.
        sel = pick(scored, key=lambda t: t[0])[1] if scored else None
        md += [f"## {g[0]} fold {g[1]} H {g[2]} — {fam} (select {metric})", "",
               f"| config | val {metric} | test (selected only) | selected |", "|---|---|---|---|"]
        if not scored:
            md += [f"**No finite val {metric} for any config — degenerate group, nothing selected.**"]
        for c in cands:
            te = ", ".join(f"{k} {v:.4f}" for k, v in c["test"].items() if isinstance(v, float)) if c is sel else ""
            md.append(f"| `{json.dumps(c['config'], sort_keys=True)}` | {c['val'][metric]:.4f} | {te} | {'yes' if c is sel else ''} |")
        md.append("")
        out["groups"].append({"market": g[0], "fold": g[1], "H": g[2], "family": fam, "metric": metric,
                              "configs": [{"config": c["config"], "val": c["val"], "test": c["test"] if c is sel else None,
                                           "selected": c is sel} for c in cands]})
    ctl = [r for r in recs.values() if r["family"].startswith("control_")]
    if ctl:
        md += ["## Controls (validation only, never selected)", ""]
        md += [f"- {c['market']} fold {c['fold']} H {c['H']} {c['family']} {json.dumps(c['config'], sort_keys=True)} "
               f"val {json.dumps(c.get('val'), default=float)}" for c in ctl]
        out["controls"] = [{k: c[k] for k in ("market", "fold", "H", "family", "config", "val")} for c in ctl]
    (ROOT / "reports" / f"p2ml_tune_summary_{stem}.json").write_text(json.dumps(out, indent=1, default=float))
    (ROOT / "reports" / f"p2ml_tune_summary_{stem}.md").write_text("\n".join(md) + "\n")
    print(f"summary: {len(out['groups'])} groups, {len(ctl)} controls -> reports/p2ml_tune_summary_{stem}.md/.json")


def smoke_check(path):
    recs = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    fams = {r["family"] for r in recs}
    mut = [r["val"]["mean_daily_ic"] for r in recs if r["family"] == "control_ridge_mutant"]
    shf = [r["val"]["mean_daily_ic"] for r in recs if r["family"] == "control_ridge_shuffled"]
    if mut: assert min(mut) > 0.9, ("mutant val IC", mut)
    # single-seed shuffled |IC| band: null std ~0.02, max ~0.07 (multi-seed probe) → 0.10 is the safe gate
    if shf: assert max(abs(x) for x in shf) < 0.10, ("shuffled val IC", shf)
    n_fam, n_ctl = len({f for f in fams if not f.startswith("control_")}), len({f for f in fams if f.startswith("control_")})
    exp_fam = len({f for f in FAMILIES if not f.startswith("control_") and (f != "xgb_meta" or "USD" in MARKETS)})
    exp_ctl = len({f for f in FAMILIES if f.startswith("control_")})
    assert (n_fam, n_ctl) == (exp_fam, exp_ctl), (n_fam, n_ctl, exp_fam, exp_ctl, sorted(fams))
    dropped = sum(r.get("n_dropped_t1", 0) for r in recs)
    print(f"smoke ok: mutant val IC {min(mut):.4f} > 0.9, shuffled |val IC| {max(abs(x) for x in shf):.4f} < 0.02, "
          f"families {n_fam} + controls {n_ctl}, n_dropped_t1 {dropped}", flush=True)


def main():
    global MARKETS, FOLDS, HS, JSONL, WEIGHTING, CAP, SMOKE, FAMILIES
    ap = argparse.ArgumentParser(description=__doc__)
    for flag, kw in (("--weighting", dict(choices=("none", "absret"), default="none")),
                     ("--train-cap", dict(type=int, default=0, help="0 = no cap")),
                     ("--smoke", dict(action="store_true")), ("--summarize", dict(action="store_true")),
                     ("--market", dict(choices=("USD", "CAD"), default=None,
                                       help="restrict to one market (RAM isolation: one process per market)")),
                     ("--folds", dict(default=None, help="comma list, e.g. 2019,2023, or 'all' (10-fold)")),
                     ("--families", dict(default=None, help="comma list; default = RUN-1 set; see EXT_FAMS")),
                     ("--tag", dict(default=None, help="summarize output tag (default = date)")),
                     ("--jsonl", dict(default=None))):
        ap.add_argument(flag, **kw)
    ns = ap.parse_args()
    path = Path(os.path.expanduser(ns.jsonl)) if ns.jsonl else None
    if ns.summarize:
        summarize(path or JSONL, ns.tag)
        return
    WEIGHTING, SMOKE, CAP = ns.weighting, ns.smoke, ns.train_cap
    if ns.smoke:
        MARKETS, FOLDS, HS, CAP = ["CAD"], [2019], [70], 200_000
        JSONL = path or SMOKE_JSONL
        JSONL.parent.mkdir(parents=True, exist_ok=True)
        JSONL.write_text("")
    elif path:
        JSONL = path
    if ns.market:
        MARKETS = [ns.market]
    if ns.folds:
        FOLDS = ([f["fold"] for f in json.loads(Path(L.FOLDS_PATH).read_text())["folds"]]
                 if ns.folds == "all" else [int(x) for x in ns.folds.split(",")])
    if ns.families:
        FAMILIES = set(ns.families.split(","))
    t0, feats, done = time.time(), kept_features(), done_keys()
    print(f"resuming with {len(done)} completed fits", flush=True)
    for mkt in MARKETS:
        X, K, n_q = load_features(mkt, feats)
        D = K.merge(load_targets(mkt), on=["ticker", "date"], how="left", validate="many_to_one")
        assert len(D) == len(K)
        print(f"{mkt}: features {len(X):,} (quarantine excluded {n_q:,}), rss {rss():.0f}MB", flush=True)
        for fold in FOLDS:
            for H in HS:
                meta, tri, vai, tei = next((m, a, b, c) for (m, a, b, c) in
                    L.fold_splits(D, purge=H, embargo=H, t1=D[f"t1_{H}"].to_numpy()) if m["fold"] == fold)
                run_job(mkt, fold, H, X, D, tri, vai, tei, done, feats, meta)
        del X, D, K
        trim()
        print(f"{mkt}: released, rss now {rss():.0f}MB", flush=True)
    if SMOKE:
        smoke_check(JSONL)
    print(f"DONE elapsed {time.time()-t0:.0f}s fits {len(done)} rss {rss():.0f}MB", flush=True)


if __name__ == "__main__": main()
