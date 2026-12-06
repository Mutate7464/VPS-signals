#!/usr/bin/env python3
"""Candidate-label mutant check (gate pre-condition) for the p2ml primary target.

Gate rule (`phase-gated-quant-research/references/gate-validation-checks.md` #1): the harness
must score a label-copy mutant ≈ its ceiling. The existing `control_ridge_mutant` copies the
`vnr` label; this runs the equivalent for the **candidate's own label** `xs_rank_H`.

For each (market, fold, H): build the purged train/val split, standardise on train, and fit a
ridge (chunked normal equations, same convention as the harness) on three arms:
  A mutant   : features + the label as a feature  -> val IC must be ≈ 1
  B shuffled : label permuted                     -> val IC must be ≈ 0
  C real     : features only                      -> the reference val IC
Read-only. Writes reports/p2ml_mutant_check_<date>.json.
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
import targets as T  # noqa: E402

ALPHA, CHUNK = 1.0, M.CHUNK
FOLDS, HS, MARKETS = [2019, 2023], [70, 120], ["USD", "CAD"]


def daily_ic(dates, pred, y, min_n=5):
    df = pd.DataFrame({"d": dates, "p": pred, "y": y})
    ics = [spearmanr(g["p"], g["y"]).statistic for _, g in df.groupby("d")
           if len(g) >= min_n and g["p"].nunique() > 1 and g["y"].nunique() > 1]
    return float(np.nanmean(ics))


def ridge_fit_predict(Xtr, ytr, Xva, alpha=ALPHA):
    d = Xtr.shape[1]
    med = np.empty(d); mu = np.empty(d); sd = np.empty(d)
    for j in range(d):
        col = Xtr[:, j]; med[j] = np.nanmedian(col)
        z = np.where(np.isnan(col), med[j], col); mu[j], sd[j] = z.mean(), z.std() + 1e-12
    A = np.zeros((d, d)); b = np.zeros(d)
    for s in range(0, len(Xtr), CHUNK):
        Z = (np.where(np.isnan(Xtr[s:s + CHUNK]), med, Xtr[s:s + CHUNK]) - mu) / sd
        A += Z.T @ Z; b += Z.T @ ytr[s:s + CHUNK]
    beta = np.linalg.solve(A + alpha * np.eye(d), b)
    pv = np.empty(len(Xva))
    for s in range(0, len(Xva), CHUNK):
        Zv = (np.where(np.isnan(Xva[s:s + CHUNK]), med, Xva[s:s + CHUNK]) - mu) / sd
        pv[s:s + CHUNK] = Zv @ beta
    return pv + float(ytr.mean())


def main():
    t0 = time.time()
    feats = M.kept_features()
    rep = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ"), "target": "xs_rank_H", "rows": []}
    for mkt in MARKETS:
        X, K, _ = M.load_features(mkt, feats)
        D = K.merge(M.load_targets(mkt), on=["ticker", "date"], how="left", validate="many_to_one")
        for fold in FOLDS:
            for H in HS:
                meta, tri, vai, tei = next((m, a, b, c) for (m, a, b, c) in
                    L.fold_splits(D, purge=H, embargo=H, t1=D[f"t1_{H}"].to_numpy()) if m["fold"] == fold)
                tcols = [f"{p}_{H}" for p in ("tb", "volreg", "rvol", "vnr", "fwd_ret")] + [f"xs_rank_{H}"]
                ok = np.ones(len(D), bool)
                for c in tcols:
                    ok &= np.isfinite(D[c].to_numpy(np.float64))
                tr, va = tri[ok[tri]], vai[ok[vai]]
                y = D[f"xs_rank_{H}"].to_numpy(np.float64)
                ytr, yva = y[tr], y[va]
                dva = D["date"].to_numpy()[va]
                Xtr, Xva = X[tr], X[va]
                rng = np.random.default_rng(0)
                # A mutant: append the label as a feature (train uses its own label; val uses the val label)
                Xtr_m = np.column_stack([Xtr, ytr]).astype(np.float32)
                Xva_m = np.column_stack([Xva, yva]).astype(np.float32)
                ic_mut = daily_ic(dva, ridge_fit_predict(Xtr_m, ytr, Xva_m), yva)
                # B shuffled
                ysh = rng.permutation(ytr)
                ic_shf = daily_ic(dva, ridge_fit_predict(Xtr, ysh, Xva), yva)
                # C real
                ic_real = daily_ic(dva, ridge_fit_predict(Xtr, ytr, Xva), yva)
                row = {"market": mkt, "fold": fold, "H": H, "n_train": len(tr), "n_val": len(va),
                       "ic_mutant": round(ic_mut, 4), "ic_shuffled": round(ic_shf, 4), "ic_real": round(ic_real, 4),
                       "mutant_ok": bool(ic_mut >= 0.9), "shuffled_ok": bool(abs(ic_shf) <= 0.10)}
                rep["rows"].append(row)
                print(f"{mkt} f{fold} H{H}: mutant {ic_mut:+.4f} | shuffled {ic_shf:+.4f} | real {ic_real:+.4f} "
                      f"({time.time()-t0:.0f}s)", flush=True)
        del X, D, K
    rep["all_ok"] = all(r["mutant_ok"] and r["shuffled_ok"] for r in rep["rows"])
    out = ROOT / "reports" / f"p2ml_mutant_check_{time.strftime('%Y_%m_%d')}.json"
    out.write_text(json.dumps(rep, indent=1))
    print(f"all_ok={rep['all_ok']} -> {out}")


if __name__ == "__main__":
    main()
