#!/usr/bin/env python3
"""P4 target-definition probe: recompute P2-ML targets from raw bars and match the store.

For a sample of symbols per market, recompute targets.symbol_targets() on the clean
processed bars and compare every modelled target column (fwd_ret, tb, volreg, rvol,
vnr, lvol, dist_ext, lmfemae, meta) at H in the ratified horizons against
data/processed/interim/p2ml/targets/. Also checks xs_rank is the within-(market,date)
rank of fwd_ret (Spearman == 1 on a sample of dates). Read-only.
Writes reports/p2ml_target_probe_<date>.json.
"""
from __future__ import annotations
import glob, json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.stats import spearmanr

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import targets as T  # noqa: E402
import phase3_loader as L  # noqa: E402

TDIR = ROOT / "data/processed/interim/p2ml/targets"
XSDIR = ROOT / "data/processed/interim/p2ml"
PROC = ROOT / "data/processed"
COLS = ["fwd_ret", "tb", "volreg", "rvol", "vnr", "lvol", "dist_ext", "lmfemae", "meta"]
SAMPLE = 3


def compare(mkt, sym, H):
    raw = pq.read_table(PROC / f"market={mkt}" / f"symbol={sym}.parquet").to_pandas()
    raw = raw.sort_values("date").reset_index(drop=True)
    bars = raw[raw["ok"] == True]  # noqa: E712
    bars = bars[(bars[["open", "high", "low", "close"]] > 0).all(axis=1)].reset_index(drop=True)
    bars["date"] = pd.to_datetime(bars["date"]).to_numpy()
    rec = T.symbol_targets(bars[["date", "open", "high", "low", "close", "volume"]])
    store = pq.read_table(TDIR / f"market={mkt}" / f"symbol={sym}.parquet").to_pandas()
    store = store.sort_values("date").reset_index(drop=True)
    if len(rec) != len(store):
        return {"symbol": sym, "H": H, "err": f"len {len(rec)} vs store {len(store)}"}
    out = {}
    for c in COLS:
        sc = f"{c}_{H}"
        if sc not in store.columns:
            continue
        a = rec[sc].to_numpy(np.float64)
        b = store[sc].to_numpy(np.float64)
        both_nan = np.isnan(a) & np.isnan(b)
        one_nan = np.isnan(a) ^ np.isnan(b)
        with np.errstate(all="ignore"):
            diff = np.abs(a - b)
        maxd = float(np.nanmax(diff)) if np.isfinite(diff).any() else 0.0
        ok = one_nan.sum() == 0 and maxd < 1e-4
        out[sc] = {"n": len(a), "max_abs_diff": round(maxd, 8), "nan_mismatch": int(one_nan.sum()), "ok": bool(ok)}
    return {"symbol": sym, "H": H, "cols": out}


def xs_check(mkt, n_dates=40):
    xs = pq.read_table(XSDIR / f"xs_{mkt}.parquet").to_pandas()
    xs["date"] = pd.to_datetime(xs["date"])
    # need fwd_ret to compare; read from targets store, join
    H = 70
    parts = []
    for f in sorted(glob.glob(str(TDIR / f"market={mkt}" / "symbol=*.parquet")))[:120]:
        t = pq.read_table(f, columns=["ticker", "date", f"fwd_ret_{H}"]).to_pandas()
        parts.append(t)
    tg = pd.concat(parts, ignore_index=True)
    tg["date"] = pd.to_datetime(tg["date"])
    m = xs.merge(tg, on=["ticker", "date"], how="inner")
    rhos = []
    for d, g in m.dropna(subset=[f"xs_rank_{H}", f"fwd_ret_{H}"]).groupby("date"):
        if len(g) >= 20:
            rhos.append(spearmanr(g[f"xs_rank_{H}"], g[f"fwd_ret_{H}"]).statistic)
        if len(rhos) >= n_dates:
            break
    return {"market": mkt, "n_dates": len(rhos), "min_rho": round(float(np.min(rhos)), 6),
            "max_rho": round(float(np.max(rhos)), 6), "all_one": bool(np.allclose(rhos, 1.0, atol=1e-6))}


def main():
    t0 = time.time()
    rep = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ"), "horizons": T.HORIZONS, "results": [], "xs": []}
    for mkt in ("USD", "CAD"):
        files = sorted(glob.glob(str(TDIR / f"market={mkt}" / "symbol=*.parquet")))[:SAMPLE]
        for f in files:
            sym = Path(f).stem.split("symbol=")[1]
            for H in T.HORIZONS:
                r = compare(mkt, sym, H)
                r["market"] = mkt
                rep["results"].append(r)
        rep["xs"].append(xs_check(mkt))
    allok = all(c["ok"] for r in rep["results"] if "cols" in r for c in r["cols"].values()) \
        and all(x["all_one"] for x in rep["xs"])
    rep["all_ok"] = allok
    out = ROOT / "reports" / f"p2ml_target_probe_{time.strftime('%Y_%m_%d')}.json"
    out.write_text(json.dumps(rep, indent=1))
    nbad = [r for r in rep["results"] if "cols" in r and not all(c["ok"] for c in r["cols"].values())]
    print(f"target-definition probe: {len(rep['results'])} symbol×H checks, mismatches {len(nbad)}; all_ok={allok}")
    for r in rep["xs"]:
        print(f"  xs_rank({r['market']} H70): {r['n_dates']} dates, rho [{r['min_rho']},{r['max_rho']}], all==1 {r['all_one']}")
    for r in nbad[:6]:
        print("  MISMATCH", r)
    print(f"wrote {out} ({time.time()-t0:.0f}s)")


if __name__ == "__main__":
    main()
