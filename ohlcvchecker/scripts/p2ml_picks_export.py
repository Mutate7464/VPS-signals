#!/usr/bin/env python3
"""Re-score the primary Tier-A model (lgb_xs) on a fold and export per-day picks.

The tuning JSONLs store only aggregate metrics, so to overlay model *picks* on
candles this re-fits the exact `lgb_xs` config from the harness on the fold's
purged train slice and predicts val+test. Exports, per (market, fold, H):
  - val/test mean daily rank IC of the xs_rank target (must reproduce the summary)
  - top-K names per test day with pred, realized xs_rank and forward return
Deterministic (SEED=0). Read-only wrt stores.
Env: MKT, FOLD, H  (defaults USD / 2023 / 70)
"""
from __future__ import annotations
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import phase2_ml_tune as M  # noqa: E402
import phase3_loader as L  # noqa: E402

MKT = os.environ.get("MKT", "USD")
FOLD = int(os.environ.get("FOLD", "2023"))
H = int(os.environ.get("H", "70"))
TOPK_DAY = int(os.environ.get("TOPK_DAY", "5"))
OUT = ROOT / "reports" / f"p2ml_picks_{MKT}_f{FOLD}_H{H}.json"


def daily_ic(dates, pred, y, min_n=5):
    df = pd.DataFrame({"d": dates, "p": pred, "y": y})
    ics = [spearmanr(g["p"], g["y"]).statistic for _, g in df.groupby("d")
           if len(g) >= min_n and g["p"].nunique() > 1 and g["y"].nunique() > 1]
    return float(np.nanmean(ics))


def score(split_dates, split_pred, split_tk, split_xs, split_fwd):
    df = pd.DataFrame({"ticker": split_tk, "date": pd.to_datetime(split_dates),
                       "pred": split_pred, "xs": split_xs, "fwd_ret": split_fwd})
    df["rk"] = df.groupby("date")["pred"].rank(ascending=False, method="first")
    top = df[df["rk"] <= TOPK_DAY].copy()
    top["date"] = top["date"].dt.strftime("%Y-%m-%d")
    return df, top


def main():
    t0 = time.time()
    feats = M.kept_features()
    X, K, nq = M.load_features(MKT, feats)
    D = K.merge(M.load_targets(MKT), on=["ticker", "date"], how="left", validate="many_to_one")
    meta, tri, vai, tei = next((m, a, b, c) for (m, a, b, c) in
        L.fold_splits(D, purge=H, embargo=H, t1=D[f"t1_{H}"].to_numpy()) if m["fold"] == FOLD)
    tcols = [f"{p}_{H}" for p in ("tb", "volreg", "rvol", "vnr", "fwd_ret")] + [f"xs_rank_{H}"]
    ok = np.ones(len(D), bool)
    for c in tcols:
        ok &= np.isfinite(D[c].to_numpy(np.float64))
    tr, va, te = tri[ok[tri]], vai[ok[vai]], tei[ok[tei]]
    S = M.build_S(X, D, tr, va, te, H)
    m = M.lgb.LGBMRegressor(objective="l2", n_estimators=400, learning_rate=0.03, num_leaves=31,
                            min_child_samples=1000, colsample_bytree=0.5, max_bin=127, n_jobs=2,
                            random_state=M.SEED, verbose=-1)
    m.fit(S["Xtr"], S["xs"]["tr"], eval_set=[(S["Xva"], S["xs"]["va"])],
          callbacks=[M.lgb.early_stopping(50, verbose=False)])
    bi = int(m.best_iteration_ or m.n_estimators)
    pv, pt = m.predict(S["Xva"], num_iteration=bi), m.predict(S["Xte"], num_iteration=bi)
    ic_va = daily_ic(S["dva"], pv, S["xs"]["va"])
    ic_te = daily_ic(S["dte"], pt, S["xs"]["te"])
    fwd = D[f"fwd_ret_{H}"].to_numpy()
    _, top_te = score(S["dte"], pt, D["ticker"].to_numpy()[te], D[f"xs_rank_{H}"].to_numpy()[te], fwd[te])
    _, top_va = score(S["dva"], pv, D["ticker"].to_numpy()[va], D[f"xs_rank_{H}"].to_numpy()[va], fwd[va])
    out = {"market": MKT, "fold": FOLD, "H": H, "model": "lgb_xs", "best_iter": bi,
           "ic_val": ic_va, "ic_test": ic_te,
           "val_range": [str(pd.to_datetime(D["date"]).min().date()), str(pd.to_datetime(S["dte"]).min().date())],
           "test_year": int(pd.to_datetime(S["dte"]).min().year),
           "n_val": len(va), "n_test": len(te),
           "picks_test": top_te.to_dict("records"), "picks_val": top_va.to_dict("records"),
           "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ")}
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"{MKT} f{FOLD} H{H} lgb_xs: val IC {ic_va:+.4f} test IC {ic_te:+.4f} best_iter {bi} "
          f"picks {len(top_te)} -> {OUT} ({time.time()-t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
