"""Phase 2 prune v2 (WI-10 defect fix): complete-case pairwise Spearman, same greedy order as v1.

v1 (src/phase2_compact.py) median-imputed warm-up NaNs before ranking; that hid collinear pairs
(amihud_log10_3 vs amihud_log10_233: 0.961 complete-case vs 0.891 imputed). v2 uses pairwise-complete
ranks, so NaNs never move a rank. Sample: <=2015 train bars, ~300k rows, fixed seed (same design as v1).

Outputs:
  data/processed/interim/prune_v2.json        kept list, drop reasons, full 175-candidate table
  data/processed/viz_prep/prune_v2_kept_corr.json   correlation matrix among kept features (viz)
Usage: .venv/bin/python scripts/phase2_prune_v2.py
"""
import glob
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
PARTS = f"{PROC}/interim/features"
MAN = f"{PROC}/interim/feature_manifest.yaml"
V1 = f"{PROC}/interim/prune_log.json"
OUT = f"{PROC}/interim/prune_v2.json"
VIZ = f"{PROC}/viz_prep/prune_v2_kept_corr.json"
TRAIN_END = pd.Timestamp("2015-12-31")
SAMPLE_ROWS = 300_000
RHO_MAX = 0.90
FAM_ORDER = {"trend": 0, "momentum": 1, "volatility": 2, "location": 3, "volume": 4, "liquidity": 5,
             "heat": 6, "rank": 7, "bar": 8}


def main():
    man = yaml.safe_load(open(MAN))
    names = [m["name"] for m in man]
    fam = {m["name"]: m["family"] for m in man}
    win = {m["name"]: m["window"] for m in man}
    parts = sorted(glob.glob(f"{PARTS}/market=*/symbol=*.parquet"))
    cols = pq.read_schema(parts[0]).names
    names = [n for n in names if n in cols]
    rng = np.random.default_rng(20260124)
    # pass 1: count train rows for the sampling rate
    total = 0
    for p in parts:
        d = pq.read_table(p, columns=["date"]).column("date").to_pandas()
        total += int((d <= TRAIN_END).sum())
    rate = min(1.0, SAMPLE_ROWS / max(total, 1))
    frames = []
    for p in parts:
        t = pq.read_table(p, columns=["date"] + names).to_pandas()
        m = (t["date"] <= TRAIN_END).to_numpy()
        keep = m & (rng.random(len(m)) < rate)
        if keep.any():
            frames.append(t.loc[keep, names].astype(np.float64))
    X = pd.concat(frames, ignore_index=True)
    print(f"train rows={total:,} sample={len(X):,} candidates={len(names)}", flush=True)
    # pairwise-complete Spearman (NaN never moves a rank)
    R = X.rank(pct=True)
    C = np.array(R.corr(min_periods=50).to_numpy(), copy=True)
    idx = {n: i for i, n in enumerate(names)}
    order = sorted(names, key=lambda n: (win[n], FAM_ORDER.get(fam[n], 99), n))
    kept, table = [], {}
    for n in order:
        if not kept:
            kept.append(n)
            table[n] = {"status": "kept", "partner": None, "abs_rho": None}
            continue
        j = [idx[k] for k in kept]
        rho = np.nan_to_num(np.abs(C[idx[n], j]), nan=0.0)
        k = int(np.argmax(rho))
        if rho[k] >= RHO_MAX:
            table[n] = {"status": "dropped", "partner": kept[k], "abs_rho": round(float(rho[k]), 4)}
        else:
            kept.append(n)
            table[n] = {"status": "kept", "partner": None, "abs_rho": round(float(rho[k]), 4)}
    for n in names:
        table[n].update({"family": fam[n], "window": int(win[n])})
    v1 = json.load(open(V1))["kept"]
    out = {"method": "pairwise-complete Spearman, greedy in (window, family, name) order, rho_max=0.90",
           "sample_rows": int(len(X)), "train_rows_total": int(total), "rho_max": RHO_MAX,
           "n_candidates": len(names), "n_kept": len(kept), "kept": kept,
           "dropped_vs_v1": sorted(set(v1) - set(kept)), "kept_vs_v1": sorted(set(kept) - set(v1)),
           "table": table}
    json.dump(out, open(OUT, "w"), indent=1)
    kc = [k for k in kept]
    sub = np.array(C[np.ix_([idx[k] for k in kc], [idx[k] for k in kc])], copy=True)
    json.dump({"names": kc, "corr": np.round(sub, 3).tolist()}, open(VIZ, "w"))
    print(f"kept={len(kept)} v1_kept={len(v1)}", flush=True)
    print("dropped_vs_v1:", out["dropped_vs_v1"], flush=True)
    print("kept_vs_v1:", out["kept_vs_v1"], flush=True)
    # guard: no retained pair at or above the threshold on the v2 sample
    mx = np.nanmax(np.abs(sub - np.eye(len(kc))))
    print(f"max |rho| among kept = {mx:.4f}", flush=True)
    assert mx < RHO_MAX, "v2 DoD failed"


if __name__ == "__main__":
    main()
