"""Phase 3 probe: out-of-sample Precision@K on the gated C target, leak-free.

First Phase-3 deliverable (gate summary 2026-11-25). Runs the ratified setup:
  - entry contract via src/phase3_loader.py: load_store -> load_mask ->
    training_rows (split-contamination mask) -> market_view (USD/CAD) -> fold_splits;
  - feature set = the H90 U5 shortlist by default (or the ratified 92 with --features all);
  - target = C grid label, default lbl_o_hit_90_5 (open(t+1) hit, H=90, k=5 ATR);
  - models: constant base-rate baseline, standardised logistic, LightGBM;
  - metric: Precision@K with K = 200 per year (pro-rated for partial years), beside
    the per-year base rate (lift = prec/base) and pooled AUC.

One row per (market, fold, model, year); uniqueness asserted before writing.
Select nothing on test; report only.

Usage:
  .venv/bin/python src/phase3_probe.py                       # H90 U5, default shortlist
  .venv/bin/python src/phase3_probe.py --target lbl_o_hit_70_3 --features all
  .venv/bin/python src/phase3_probe.py --limit-folds 1 --markets USD   # smoke
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase3_loader as L  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
K_BY_MARKET = {"CAD": 200, "USD": 100}  # 300/yr total (human 2026-11-28, supersedes phase2_k_scope)
K_PER_YEAR = 200  # fallback base for a market absent from K_BY_MARKET
BUCKET_FEAT = "natr_34"
N_BUCKETS = 5
SHORTLIST_H90_5 = ["yz_8", "natr_3", "natr_34", "yz_144", "don_width_233",
                   "natr_55_rk55", "don_width_13", "don_width_8", "don_width_21",
                   "don_width_5", "don_width_34"]


def ratified_92() -> list[str]:
    pr = json.load(open(ROOT / "data/processed/interim/prune_v2.json"))
    kept = {c for c, v in pr["table"].items() if v["status"] == "kept"}
    kept.discard("rvol_55_rk55")  # 2026-11-26 ruling
    return sorted(kept)


def k_for_year(n_dates_year: int, full_year_dates: int, base_k: int) -> int:
    if full_year_dates <= 0:
        return base_k
    return max(1, int(round(base_k * n_dates_year / full_year_dates)))


def prec_at_k(y: np.ndarray, score: np.ndarray, k: int) -> float:
    if k <= 0 or len(y) == 0:
        return float("nan")
    k = min(k, len(y))
    top = np.argpartition(-score, k - 1)[:k]
    return float(y[top].mean())


def fold_year_rows(meta, te_idx, df_mkt, feats, target, preds_by_model, k_map=None) -> list[dict]:
    te = df_mkt.iloc[te_idx]
    d = pd.to_datetime(te["date"])
    years = d.dt.year.to_numpy()
    y_all = te[target].to_numpy(np.float64)
    valid = np.isfinite(y_all)
    # full-year date count for this market: median unique dates across complete years
    per_year_dates = pd.Series(d.values).groupby(years).nunique()
    complete = per_year_dates[per_year_dates >= int(0.8 * per_year_dates.max())]
    full_year = int(complete.median()) if len(complete) else int(per_year_dates.max())
    rows = []
    for yr in np.unique(years):
        m = (years == yr) & valid
        n = int(m.sum())
        if n == 0:
            continue
        nd = int(pd.Series(d.values[m]).nunique())
        base_k = (k_map or {}).get(meta["market"], K_PER_YEAR)
        k = k_for_year(nd, full_year, base_k)
        y = y_all[m]
        base = float(y.mean())
        for model, sc in preds_by_model.items():
            s = sc[m] if sc is not None else np.zeros(n)
            prec = prec_at_k(y, s, k)
            try:
                from sklearn.metrics import roc_auc_score
                auc = float(roc_auc_score(y, s)) if (0 < y.sum() < n and sc is not None) else float("nan")
            except Exception:
                auc = float("nan")
            rows.append(dict(market=meta["market"], fold=meta["fold"], model=model, year=int(yr),
                             n=n, n_pos=int(y.sum()), base_rate=base, k=k,
                             prec_at_k=prec, lift=(prec / base if base > 0 else float("nan")), auc=auc))
    return rows


def run_market(mkt: str, df: pd.DataFrame, feats: list[str], target: str,
               folds: list, jump: int, best_iter: dict, max_rows: int = 0,
               k_map: dict | None = None) -> list[dict]:
    from sklearn.linear_model import LogisticRegression
    from sklearn.impute import SimpleImputer
    from sklearn.preprocessing import StandardScaler
    import lightgbm as lgb

    out = []
    X_all = df[feats].to_numpy(np.float32)
    y_all = df[target].to_numpy(np.float64)
    dates = pd.to_datetime(df["date"])
    for fi, (meta, tr, va, te) in enumerate(folds):
        if fi % jump != 0:
            continue
        meta = dict(meta, market=mkt)
        # label must be present; train on rows with a finite label
        tr_l = tr[np.isfinite(y_all[tr])]
        va_l = va[np.isfinite(y_all[va])]
        if len(tr_l) < 500 or len(va_l) < 100:
            continue
        if max_rows and len(tr_l) > max_rows:  # memory guard (8 GB host, no swap)
            tr_l = np.sort(np.random.default_rng(fi).choice(tr_l, max_rows, replace=False))
        Xtr, ytr = X_all[tr_l], y_all[tr_l].astype(int)
        Xva, yva = X_all[va_l], y_all[va_l].astype(int)
        Xte = X_all[te]
        if ytr.sum() == 0 or ytr.sum() == len(ytr):
            continue
        # logistic: median-impute + standardise (fit on train only)
        imp = SimpleImputer(strategy="median").fit(Xtr)
        sc = StandardScaler().fit(imp.transform(Xtr))
        logit = LogisticRegression(max_iter=1000, C=1.0)
        logit.fit(sc.transform(imp.transform(Xtr)), ytr)
        p_logit = logit.predict_proba(sc.transform(imp.transform(Xte)))[:, 1]
        # lightgbm: fixed budget, early stop on val, report chosen iters
        gbm = lgb.LGBMClassifier(n_estimators=600, learning_rate=0.05, num_leaves=31,
                                 min_child_samples=200, subsample=0.8, colsample_bytree=0.8,
                                 max_bin=127, force_row_wise=True,
                                 n_jobs=2, random_state=0, verbosity=-1)
        gbm.fit(Xtr, ytr, eval_set=[(Xva, yva)], eval_metric="auc",
                callbacks=[lgb.early_stopping(50, verbose=False)])
        best_iter[(mkt, fi)] = int(gbm.best_iteration_ or gbm.n_estimators)
        p_gbm = gbm.predict_proba(Xte)[:, 1]
        # random-ranking baseline (a constant score would tie, making argpartition
        # pick an arbitrary block; random ranks give prec@K ~= base rate by design)
        base = np.random.default_rng(0).random(len(te))
        preds = {"baseline": base, "logistic": p_logit, "lightgbm": p_gbm}
        out.extend(fold_year_rows(meta, te, df, feats, target, preds, k_map=k_map))
        print(f"  {mkt} fold {meta['fold']}  n_tr={len(tr_l)} n_va={len(va_l)} "
              f"n_te={len(te)} best_iter={gbm.best_iteration_}", flush=True)
    return out


def apply_volctrl(sub: pd.DataFrame, feats: list[str], bucket_feat: str = BUCKET_FEAT) -> pd.DataFrame:
    """Replace each feature by its rank WITHIN (date, bucket_feat quintile).

    Mirrors src/phase2_screen_b_volctrl.py: cross-bucket (volatility-level) variation is
    removed, leaving only within-bucket ordering. If a model's prec@K lift collapses under
    this control, the lift was a volatility-level proxy, not predictive structure.
    """
    if bucket_feat not in sub.columns:
        raise SystemExit(f"{bucket_feat} missing (required for --volctrl)")
    di = pd.factorize(pd.to_datetime(sub["date"]))[0]
    vol_pct = pd.Series(sub[bucket_feat].to_numpy(np.float64)).groupby(di).rank(pct=True).to_numpy()
    bucket = np.floor(vol_pct * N_BUCKETS).clip(0, N_BUCKETS - 1)
    key = np.where(np.isfinite(vol_pct), di * N_BUCKETS + bucket, -1).astype(np.float64)
    key_s = pd.Series(key)
    sub = sub.copy()
    for f in feats:
        sub[f] = (pd.Series(sub[f].to_numpy(np.float64)).groupby(key_s)
                  .rank(pct=True).to_numpy().astype(np.float32))
    return sub


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default="lbl_o_hit_90_5")
    ap.add_argument("--features", default="shortlist", help="shortlist | all | comma list")
    ap.add_argument("--markets", default="USD,CAD")
    ap.add_argument("--limit-folds", type=int, default=0, help="run every Nth fold; 0=all")
    ap.add_argument("--max-train-rows", type=int, default=0,
                    help="cap training rows per fold (memory guard); 0=no cap")
    ap.add_argument("--volctrl", action="store_true",
                    help="volatility-bucket control: rank features within (date, natr_34 quintile)")
    ap.add_argument("--k-cad", type=int, default=200)
    ap.add_argument("--k-usd", type=int, default=100)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    if args.features == "shortlist":
        feats = SHORTLIST_H90_5
    elif args.features == "all":
        feats = ratified_92()
    else:
        feats = [f.strip() for f in args.features.split(",") if f.strip()]
    load_feats = list(feats) + ([BUCKET_FEAT] if (args.volctrl and BUCKET_FEAT not in feats) else [])
    k_map = {"CAD": args.k_cad, "USD": args.k_usd}
    tag = args.target.replace("lbl_o_hit_", "H").replace("_", "U") + ("_volctrl" if args.volctrl else "")
    out_path = Path(args.out) if args.out else ROOT / f"reports/03_probe_{tag}.csv"

    print(f"[probe] target={args.target} feats={len(feats)} markets={args.markets} "
          f"volctrl={args.volctrl} k={k_map}", flush=True)
    df = L.load_store(load_feats, targets=[args.target])
    mask = L.load_mask(df)
    df = L.training_rows(df, mask)
    print(f"[probe] loaded N={len(df)} after quarantine mask", flush=True)

    rows, jump = [], (args.limit_folds or 1)
    best_iter = {}
    for mkt in [m.strip() for m in args.markets.split(",") if m.strip()]:
        sub = df[df["market"] == mkt].reset_index(drop=True)
        if not len(sub):
            continue
        if args.volctrl:
            sub = apply_volctrl(sub, feats)
        folds = L.fold_splits(sub)
        print(f"[probe] {mkt}: N={len(sub)} folds={len(folds)}", flush=True)
        rows.extend(run_market(mkt, sub, feats, args.target, folds, jump, best_iter,
                               max_rows=args.max_train_rows, k_map=k_map))

    res = pd.DataFrame(rows)
    key = ["market", "fold", "model", "year"]
    assert not res.duplicated(key).any(), f"duplicate rows on {key}"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    res.to_csv(out_path, index=False)
    summary = (res[res.model != "baseline"]
               .groupby(["market", "model"])[["prec_at_k", "lift", "base_rate", "auc"]]
               .mean().round(4))
    print(f"\n[probe] wrote {out_path}  rows={len(res)}  best_iter={best_iter}", flush=True)
    print(summary.to_string(), flush=True)


if __name__ == "__main__":
    main()
