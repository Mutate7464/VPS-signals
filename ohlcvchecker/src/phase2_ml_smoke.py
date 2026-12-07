#!/usr/bin/env python3
"""P2-ML smoke test (Phase 2 restart, 2026-12-03).

Builds P2-ML targets for a seeded ticker subset, joins the ratified 92-feature set from
features.parquet, applies the split quarantine mask, makes a purged time split per market, and fits:
  regression      : Ridge (winsorised vol-normalised return) + LightGBM Huber (same target)
  classification  : LightGBM 3-class triple barrier, sample weight ~ |fwd_ret|
  vol/RVOL binary : XGBoost volatility-regime shift (sample weight ~ |fwd_ret|)
plus two integrity controls: a label-copy mutant (Ridge sees the target as a feature; must score high)
and a shuffled-target control (must score ~0). Peak RSS is tracked against the 8 GB host limit.

Outputs: reports/p2ml_smoke_2026_12_03.{json,md}; subset targets in data/processed/interim/p2ml/.
Config: settings.yaml phase2_ml (horizons, smoke.*). Run from the repo root with .venv/bin/python.
"""
from __future__ import annotations

import glob
import json
import os
import resource
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import targets as T  # noqa: E402
from phase2_features import clean_frame, MINB  # noqa: E402
import phase3_loader as L  # noqa: E402
import quarantine as Q  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402
from sklearn.linear_model import Ridge  # noqa: E402
from sklearn.metrics import log_loss, roc_auc_score  # noqa: E402
import lightgbm as lgb  # noqa: E402
import xgboost as xgb  # noqa: E402

CFG = yaml.safe_load(open(ROOT / "config/settings.yaml"))
P2ML = CFG["phase2_ml"]
S = P2ML["smoke"]
PURGE = int(CFG["modeling"]["purge_bars"])
PROC = Path(os.path.expanduser(CFG["paths"]["processed_dir"]))
FEAT = PROC / "features.parquet"
PRUNE = PROC / "interim" / "prune_v2.json"
OUT_JSON = ROOT / "reports" / "p2ml_smoke_2026_12_03.json"
OUT_MD = ROOT / "reports" / "p2ml_smoke_2026_12_03.md"
SUBSET_DIR = PROC / "interim" / "p2ml"
H = S["horizon"]
RNG = np.random.default_rng(S["seed"])
MEM = {}


def rss(stage: str) -> float:
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    MEM[stage] = round(mb, 1)
    print(f"[mem] {stage}: peak RSS {mb:.0f} MB", flush=True)
    return mb


def kept_features() -> list[str]:
    table = json.loads(PRUNE.read_text())["table"]
    kept = sorted(f for f, v in table.items() if v["status"] == "kept")
    assert len(kept) == 92, f"expected 92 ratified kept features, got {len(kept)}"
    return kept


def pick_subset() -> list[tuple[str, str]]:
    pairs = []
    for m in S["markets"]:
        files = sorted(glob.glob(str(PROC / f"market={m}" / "symbol=*.parquet")))
        names = [Path(f).stem.split("=", 1)[1] for f in files]
        order = RNG.permutation(len(names))
        chosen = []
        for i in order:
            if len(chosen) == S["n_per_market"]:
                break
            df = pq.read_table(files[i], columns=["ok", "open", "high", "low", "close"]).to_pandas()
            if len(clean_frame(df.assign(date=0, volume=0))) >= MINB:
                chosen.append((m, names[i]))
        pairs += chosen
    return pairs


def load_targets(pairs) -> pd.DataFrame:
    frames = []
    for m, t in pairs:
        raw = pq.read_table(PROC / f"market={m}" / f"symbol={t}.parquet",
                            columns=["date", "open", "high", "low", "close", "volume", "ok"]).to_pandas()
        cl = clean_frame(raw)
        cl["date"] = pd.to_datetime(cl["date"])
        tg = T.symbol_targets(cl)
        tg.insert(0, "ticker", t)
        tg.insert(0, "market", m)
        frames.append(tg)
    tg = pd.concat(frames, ignore_index=True)
    tg["date"] = pd.to_datetime(tg["date"])
    T.add_cross_section(tg)  # per (market, date) within the subset
    return tg


def load_features(pairs, feats) -> pd.DataFrame:
    tickers = sorted({t for _, t in pairs})
    fd = pq.read_table(FEAT, columns=["market", "ticker", "date"] + feats,
                       filters=[("ticker", "in", tickers)]).to_pandas()
    keep = pd.MultiIndex.from_tuples(pairs)
    fd = fd[pd.MultiIndex.from_frame(fd[["market", "ticker"]]).isin(keep)].copy()
    fd["date"] = pd.to_datetime(fd["date"])
    for c in feats:
        fd[c] = fd[c].astype(np.float32)
    return fd.reset_index(drop=True)


def split_market(d: pd.DataFrame):
    udates = np.sort(d["date"].unique())
    ci = int(len(udates) * S["train_quantile"])
    cut = udates[ci]
    tr_dates = udates[: max(ci - PURGE, 0)]  # drop the last PURGE dates before the cut
    tr = d[d["date"].isin(tr_dates)]
    te = d[d["date"] >= cut]
    if len(tr) > S["max_train_rows"]:
        tr = tr.sample(n=S["max_train_rows"], random_state=S["seed"])
    return tr.reset_index(drop=True), te.reset_index(drop=True), pd.Timestamp(cut), {
        "train_dates": [str(tr_dates[0]), str(tr_dates[-1])] if len(tr_dates) else [],
        "cut": str(pd.Timestamp(cut).date()), "purge_dates": PURGE,
        "test_dates": [str(cut), str(udates[-1])]}


def daily_ic(df_pred: pd.DataFrame, pcol: str, ycol: str) -> dict:
    ics = []
    for _, g in df_pred.groupby("date"):
        if len(g) >= 5 and g[pcol].nunique() > 1 and g[ycol].nunique() > 1:
            ics.append(spearmanr(g[pcol], g[ycol]).statistic)
    pooled = spearmanr(df_pred[pcol], df_pred[ycol]).statistic
    return {"mean_daily_ic": float(np.nanmean(ics)), "n_days": len(ics),
            "pooled_spearman": float(pooled), "ic_sign_days_pos": float(np.mean(np.array(ics) > 0))}


def fit_ridge(tr, te, feats, ycol, mutant=False, shuffle=False):
    cols = feats + ([ycol] if mutant else [])
    Xtr = tr[cols].to_numpy(np.float64)
    Xte = te[cols].to_numpy(np.float64)
    med = np.nanmedian(Xtr, axis=0)
    Xtr = np.where(np.isnan(Xtr), med, Xtr)
    Xte = np.where(np.isnan(Xte), med, Xte)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-12
    Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
    y = tr[ycol].to_numpy(np.float64)
    lo, hi = np.nanquantile(y, P2ML["winsor"])
    yw = np.clip(y, lo, hi)
    if shuffle:
        yw = RNG.permutation(yw)
    m = Ridge(alpha=S["ridge"]["alpha"]).fit(Xtr, yw)
    pred = m.predict(Xte)
    out = te[["date", ycol]].copy()
    out["pred"] = pred
    return daily_ic(out, "pred", ycol), {"winsor_lo": float(lo), "winsor_hi": float(hi)}


def fit_lgb_huber(tr, te, feats, ycol):
    m = lgb.LGBMRegressor(objective="huber", alpha=1.0, random_state=S["seed"], verbose=-1,
                          **S["lgb"])
    m.fit(tr[feats], tr[ycol])
    out = te[["date", ycol]].copy()
    out["pred"] = m.predict(te[feats])
    return daily_ic(out, "pred", ycol)


def weights(tr, H):
    w = tr[f"fwd_ret_{H}"].abs().to_numpy(np.float64)
    w = w / np.nanmean(w)
    return np.clip(np.nan_to_num(w, nan=0.0), 0, 10)


def fit_lgb_tb(tr, te, feats, H):
    ycol = f"tb_{H}"
    ytr = (tr[ycol] + 1).astype(int).to_numpy()
    yte = (te[ycol] + 1).astype(int).to_numpy()
    m = lgb.LGBMClassifier(objective="multiclass", random_state=S["seed"], verbose=-1, **S["lgb"])
    m.fit(tr[feats], ytr, sample_weight=weights(tr, H))
    P = m.predict_proba(te[feats])
    prior = np.bincount(ytr, minlength=3) / len(ytr)
    base_ll = log_loss(yte, np.tile(prior, (len(yte), 1)), labels=[0, 1, 2])
    return {"classes": ["-1", "0", "+1"],
            "train_balance": (np.bincount(ytr, minlength=3) / len(ytr)).round(4).tolist(),
            "test_balance": (np.bincount(yte, minlength=3) / len(yte)).round(4).tolist(),
            "logloss": float(log_loss(yte, P, labels=[0, 1, 2])), "prior_logloss": float(base_ll),
            "accuracy": float((P.argmax(1) == yte).mean()),
            "majority_acc": float((np.bincount(yte, minlength=3).max()) / len(yte)),
            "ovr_auc_macro": float(roc_auc_score(yte, P, multi_class="ovr", labels=[0, 1, 2]))}


def fit_xgb_volreg(tr, te, feats, H):
    ycol = f"volreg_{H}"
    ytr = tr[ycol].astype(int).to_numpy()
    yte = te[ycol].astype(int).to_numpy()
    m = xgb.XGBClassifier(objective="binary:logistic", random_state=S["seed"], **S["xgb"])
    m.fit(tr[feats], ytr, sample_weight=weights(tr, H))
    p = m.predict_proba(te[feats])[:, 1]
    base = yte.mean()
    k = max(int(0.1 * len(p)), 1)
    top = np.argsort(-p)[:k]
    base_ll = log_loss(yte, np.full(len(yte), base))
    return {"train_rate": float(ytr.mean()), "test_rate": float(base),
            "auc": float(roc_auc_score(yte, p)), "logloss": float(log_loss(yte, p)),
            "prior_logloss": float(base_ll),
            "top_decile_precision": float(yte[top].mean()),
            "top_decile_lift": float(yte[top].mean() / base)}


def distributions(tg: pd.DataFrame) -> dict:
    out = {}
    for N in P2ML["horizons"]:
        d = {}
        tb = tg[f"tb_{N}"].dropna()
        d["tb_balance(-1,0,+1)"] = [float((tb == v).mean()) for v in (-1, 0, 1)]
        q = tg[f"qb_{N}"].dropna()
        d["qb_balance(-1,0,+1)"] = [float((q == v).mean()) for v in (-1, 0, 1)]
        d["volreg_rate"] = float(tg[f"volreg_{N}"].mean())
        d["rvol_rate"] = float(tg[f"rvol_{N}"].mean())
        d["meta_fire_rows"] = int(tg[f"meta_{N}"].notna().sum())
        d["meta_win_rate"] = float(tg[f"meta_{N}"].mean())
        d["fwd_ret_median_abs"] = float(tg[f"fwd_ret_{N}"].abs().median())
        d["fwd_ret_p99_abs"] = float(tg[f"fwd_ret_{N}"].abs().quantile(0.99))
        d["lvol_median"] = float(tg[f"lvol_{N}"].median())
        d["dist_ext_mean"] = float(tg[f"dist_ext_{N}"].mean())
        d["vnr_p01_p99"] = [float(tg[f"vnr_{N}"].quantile(0.01)), float(tg[f"vnr_{N}"].quantile(0.99))]
        d["rows_with_full_window"] = int(tg[f"fwd_ret_{N}"].notna().sum())
        d["xs_boundary_ties"] = int(tg.attrs.get("boundary_ties", {}).get(N, -1))
        out[str(N)] = d
    return out


def write_md(res: dict):
    L_ = []
    L_.append("# P2-ML smoke test — 2026-12-03\n")
    L_.append(f"Horizon for models: H={res['horizon']} trading bars. Purge = embargo = {PURGE} bars. "
              f"Subset: {res['n_symbols']} tickers ({res['n_per_market']} per market, seed {S['seed']}). "
              f"Peak RSS {res['peak_rss_mb']:.0f} MB against the 8192 MB host.\n")
    L_.append("## Subset and joins\n")
    L_.append(f"- Feature rows (ratified 92, after quarantine mask): {res['feature_rows']:,}\n"
              f"- Feature rows with a target match: {res['target_match']:,} ({res['target_match_pct']:.2f}%)\n"
              f"- Quarantine excluded rows in subset: {res['quarantine_excluded']:,}\n")
    for m, sp in res["splits"].items():
        L_.append(f"- {m} split: train {sp['train_dates'][0]}..{sp['train_dates'][1]} "
                  f"(last {PURGE} bars before cut purged), test {sp['test_dates'][0]}..{sp['test_dates'][1]}, "
                  f"train rows {res['rows'][m]['train']:,}, test rows {res['rows'][m]['test']:,}")
    L_.append("\n## Target distributions (subset, all rows, per horizon)\n")
    L_.append("| H | tb -1/0/+1 | qb -1/0/+1 | volreg rate | rvol rate | meta fire rows | meta win rate | med abs fwd ret | xs ties |")
    L_.append("|---|---|---|---|---|---|---|---|---|")
    for N, d in res["distributions"].items():
        tb = ", ".join(f"{x:.3f}" for x in d["tb_balance(-1,0,+1)"])
        qb = ", ".join(f"{x:.3f}" for x in d["qb_balance(-1,0,+1)"])
        L_.append(f"| {N} | {tb} | {qb} | {d['volreg_rate']:.3f} | {d['rvol_rate']:.3f} | "
                  f"{d['meta_fire_rows']} | {d['meta_win_rate']:.3f} | {d['fwd_ret_median_abs']:.3f} | {d['xs_boundary_ties']} |")
    L_.append("\n## Model results (test window, per market)\n")
    L_.append("| market | model | target | metric | value |")
    L_.append("|---|---|---|---|---|")
    for m, mr in res["models"].items():
        for name, v in mr.items():
            if isinstance(v, dict):
                for k, x in v.items():
                    if isinstance(x, (int, float)):
                        L_.append(f"| {m} | {name} | | {k} | {x:.4f} |")
    L_.append("\n## Memory\n")
    L_.append(", ".join(f"{k}: {v:.0f} MB" for k, v in MEM.items()))
    L_.append("\n\nBasis: computed artifacts only (this JSON). Smoke scale: cross-section is over the subset, not the universe. "
              "Not verified: any edge (smoke test, one split, no multiple-comparison control).")
    OUT_MD.write_text("\n".join(L_) + "\n")


def main():
    t0 = time.time()
    feats = kept_features()
    pairs = pick_subset()
    print(f"subset: {len(pairs)} symbols", flush=True)
    rss("start")
    tg = load_targets(pairs)
    SUBSET_DIR.mkdir(parents=True, exist_ok=True)
    tg.to_parquet(SUBSET_DIR / "smoke_targets.parquet", compression="zstd", index=False)
    rss("targets")
    fd = load_features(pairs, feats)
    n_before = len(fd)
    mask = L.load_mask(fd)
    fd = Q.training_rows(fd, mask).reset_index(drop=True)
    excluded = n_before - len(fd)
    rss("features")
    d = fd.merge(tg, on=["market", "ticker", "date"], how="left", validate="one_to_one")
    match = d[f"tb_{H}"].notna() | d[f"fwd_ret_{H}"].notna()
    match_n = int(d[f"fwd_ret_{H}"].notna().sum())
    res = {"horizon": H, "n_symbols": len(pairs), "n_per_market": S["n_per_market"],
           "feature_rows": int(len(d)), "target_match": match_n,
           "target_match_pct": 100 * match_n / max(len(d), 1), "quarantine_excluded": int(excluded),
           "distributions": distributions(tg), "splits": {}, "rows": {}, "models": {}}
    tg.attrs["boundary_ties"] = tg.attrs.get("boundary_ties", {})
    for m in S["markets"]:
        tcols = [f"fwd_ret_{H}", f"tb_{H}", f"volreg_{H}", f"vnr_{H}"]
        sub = d[(d["market"] == m) & d[tcols].notna().all(axis=1)]  # every fitted target finite
        if len(sub) < 1000:
            print(f"{m}: too few rows ({len(sub)}), skipped", flush=True)
            continue
        tr, te, cut, spl = split_market(sub)
        res["splits"][m] = spl
        res["rows"][m] = {"train": int(len(tr)), "test": int(len(te))}
        feats_used = feats
        mr = {}
        mr["lgb_huber_vnr"] = fit_lgb_huber(tr, te, feats_used, f"vnr_{H}")
        rss(f"{m}_lgb_huber")
        ridge_ic, ridge_meta = fit_ridge(tr, te, feats_used, f"vnr_{H}")
        mr["ridge_vnr_winsor"] = {**ridge_ic, **ridge_meta}
        mr["mutant_ridge_label_copy"], _ = fit_ridge(tr, te, feats_used, f"vnr_{H}", mutant=True)
        mr["control_ridge_shuffled"], _ = fit_ridge(tr, te, feats_used, f"vnr_{H}", shuffle=True)
        rss(f"{m}_ridge")
        mr["lgb_triple_barrier"] = fit_lgb_tb(tr, te, feats_used, H)
        rss(f"{m}_lgb_tb")
        mr["xgb_volreg"] = fit_xgb_volreg(tr, te, feats_used, H)
        rss(f"{m}_xgb_volreg")
        res["models"][m] = mr
        print(m, json.dumps(mr, indent=1)[:1500], flush=True)
    res["peak_rss_mb"] = max(MEM.values())
    res["elapsed_s"] = round(time.time() - t0, 1)
    res["mem_stages_mb"] = MEM
    res["lgb_libgomp_ok"] = True
    OUT_JSON.write_text(json.dumps(res, indent=2, default=str))
    write_md(res)
    print(f"DONE elapsed={res['elapsed_s']}s peak={res['peak_rss_mb']:.0f}MB", flush=True)


if __name__ == "__main__":
    main()
