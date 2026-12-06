#!/usr/bin/env python3
"""Multi-seed shuffled-control probe for the P2-ML tune (read-only).

Replicates `fit_ridge(S, "vn", 1.0, shuffle=True)` exactly (same winsor, same
standardisation, same chunked normal equations) but permutes the train target
with N different seeds instead of the single SEED=0 the tune uses, to test
whether the observed |val mean_daily_ic| of the shuffled control is noise.

A = Z'Z is independent of y, so it is built once per group; only b = Z'y is
rebuilt per seed. Seed 0 must reproduce the tune's control_ridge_shuffled val IC.

Writes reports/p2ml_shuffle_multiseed_<date>.json (resumable per group).
"""
from __future__ import annotations
import json, os, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import phase2_ml_tune as M  # noqa: E402
import phase3_loader as L  # noqa: E402
import targets as T  # noqa: E402

N_SEEDS = int(os.environ.get("N_SEEDS", "50"))
MKT_ENV = os.environ.get("MKT")            # restrict to one market, e.g. CAD
FOLD_ENV = os.environ.get("FOLDS")         # comma list of folds, e.g. 2022,2018
ALPHA = 1.0
CHUNK = M.CHUNK
OUT = ROOT / "reports" / f"p2ml_shuffle_multiseed_{time.strftime('%Y_%m_%d')}.json"


def prepare(Xtr):
    """Standardiser + normal-equation matrix A = Z'Z (independent of y)."""
    d = Xtr.shape[1]
    med = np.empty(d); mu = np.empty(d); sd = np.empty(d)
    for j in range(d):
        col = Xtr[:, j]; med[j] = np.nanmedian(col)
        z = np.where(np.isnan(col), med[j], col); mu[j], sd[j] = z.mean(), z.std() + 1e-12
    A = np.zeros((d, d))
    for s in range(0, len(Xtr), CHUNK):
        Z = (np.where(np.isnan(Xtr[s:s + CHUNK]), med, Xtr[s:s + CHUNK]) - mu) / sd
        A += Z.T @ Z
    return med, mu, sd, A


def shuffled_ic(Xtr, Xva, dva, vtr, vva, seed, prep):
    """Return val mean_daily_ic for the shuffled-target ridge at `seed`."""
    med, mu, sd, A = prep
    lo, hi = np.nanquantile(vtr, T.P2ML["winsor"])
    yw = np.clip(vtr, lo, hi)
    yw = np.random.default_rng(seed).permutation(yw)
    d = Xtr.shape[1]
    b = np.zeros(d)
    for s in range(0, len(Xtr), CHUNK):
        Z = (np.where(np.isnan(Xtr[s:s + CHUNK]), med, Xtr[s:s + CHUNK]) - mu) / sd
        b += Z.T @ yw[s:s + CHUNK]
    beta = np.linalg.solve(A + ALPHA * np.eye(d), b)
    pv = np.empty(len(Xva))
    for s in range(0, len(Xva), CHUNK):
        Zv = (np.where(np.isnan(Xva[s:s + CHUNK]), med, Xva[s:s + CHUNK]) - mu) / sd
        pv[s:s + CHUNK] = Zv @ beta
    pv = pv + float(yw.mean())
    return float(M.daily_ic(dva, pv, vva)["mean_daily_ic"])


def main():
    feats = M.kept_features()
    results = {}
    if OUT.exists():
        results = json.loads(OUT.read_text())
    for mkt in ([MKT_ENV] if MKT_ENV else M.MARKETS):
        X, K, n_q = M.load_features(mkt, feats)
        D = K.merge(M.load_targets(mkt), on=["ticker", "date"], how="left", validate="many_to_one")
        print(f"{mkt}: features {len(X):,}", flush=True)
        for fold in ([int(x) for x in FOLD_ENV.split(",")] if FOLD_ENV else M.FOLDS):
            for H in M.HS:
                key = f"{mkt}_{fold}_H{H}"
                if key in results:
                    continue
                meta, tri, vai, tei = next((m, a, b, c) for (m, a, b, c) in
                    L.fold_splits(D, purge=H, embargo=H, t1=D[f"t1_{H}"].to_numpy()) if m["fold"] == fold)
                tcols = [f"{p}_{H}" for p in ("tb", "volreg", "rvol", "vnr", "fwd_ret")] + [f"xs_rank_{H}"]
                ok = np.ones(len(D), bool)
                for c in tcols:
                    ok &= np.isfinite(D[c].to_numpy(np.float64))
                tr, va = tri[ok[tri]], vai[ok[vai]]
                vn = D[f"vnr_{H}"].to_numpy(np.float64)
                Xtr, Xva = X[tr], X[va]
                dva = D["date"].to_numpy()[va]
                t0 = time.time()
                prep = prepare(Xtr)
                ics = [shuffled_ic(Xtr, Xva, dva, vn[tr], vn[va], s, prep) for s in range(N_SEEDS)]
                ics = np.array(ics)
                results[key] = {"n_train": len(tr), "n_val": len(va), "n_seeds": N_SEEDS,
                                "seed0_ic": float(ics[0]), "mean_ic": float(ics.mean()),
                                "std_ic": float(ics.std()), "max_abs_ic": float(np.abs(ics).max()),
                                "frac_abs_gt_0.02": float((np.abs(ics) > 0.02).mean()),
                                "ics": [float(x) for x in ics]}
                print(f"  {key}: seed0 {ics[0]:+.4f} mean {ics.mean():+.4f} std {ics.std():.4f} "
                      f"max|IC| {np.abs(ics).max():.4f} frac>0.02 {(np.abs(ics) > 0.02).mean():.2f} "
                      f"({time.time()-t0:.0f}s)", flush=True)
                OUT.write_text(json.dumps(results, indent=1))
        del X, D, K
    print(f"written {OUT}", flush=True)


if __name__ == "__main__":
    main()
