"""Phase 1 spec-aligned: metric summary per (market, H, regime) from excursions_ext.parquet.

Outputs: reports/phase1_metrics_summary.csv
- Exact counts: n, boundary_rate (= share of dur_peak == H), first-touch rates P(ft_m > 0).
- Quantiles and medians: from a capped sample of 200k rows per group (n_samp recorded).
Regimes: all, vol0/1/2 (vol_reg), trd-1/0/1 (trd_reg), mwf (wd in {0,2,4}), tue_thu (wd in {1,3}).
"""
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
SRC = f"{ROOT}/data/processed/excursions_ext.parquet"
OUT = f"{ROOT}/reports/phase1_metrics_summary.csv"
CAP = 200_000
COLS = ["market", "H", "wd", "vol_reg", "trd_reg", "dur_peak", "mfe_atr", "mae_atr",
        "mae_before_peak_atr", "payoff_ratio", "close_giveback", "oc_H", "gap_share",
        "up_down_ratio", "path_eff", "ft_1atr", "ft_1p5atr", "ft_2atr", "vel_atr", "vel_pct"]
QCOLS = ["mfe_atr", "mae_atr", "mae_before_peak_atr", "payoff_ratio", "close_giveback",
         "oc_H", "gap_share", "up_down_ratio", "path_eff", "vel_atr", "vel_pct"]


def regime_masks(g):
    return {
        "all": np.ones(len(g), bool),
        "vol0": g["vol_reg"].to_numpy() == 0,
        "vol1": g["vol_reg"].to_numpy() == 1,
        "vol2": g["vol_reg"].to_numpy() == 2,
        "trd-1": g["trd_reg"].to_numpy() == -1,
        "trd0": g["trd_reg"].to_numpy() == 0,
        "trd1": g["trd_reg"].to_numpy() == 1,
        "mwf": np.isin(g["wd"].to_numpy(), [0, 2, 4]),
        "tue_thu": np.isin(g["wd"].to_numpy(), [1, 3]),
    }


acc = {}     # (market, H, reg) -> dict of exact counts
samp = {}    # (market, H, reg) -> list of DataFrames (capped)
pf = pq.ParquetFile(SRC)
for batch in pf.iter_batches(batch_size=1_000_000, columns=COLS):
    b = batch.to_pandas()
    for (m, H), g in b.groupby(["market", "H"], sort=False):
        H = int(H)
        for reg, mask in regime_masks(g).items():
            if not mask.any():
                continue
            gr = g[mask]
            k = (m, H, reg)
            a = acc.setdefault(k, {"n": 0, "boundary": 0, "ft1": 0, "ft15": 0, "ft2": 0,
                                   "ft_n": 0})
            a["n"] += len(gr)
            a["boundary"] += int((gr["dur_peak"].to_numpy() == H).sum())
            a["ft1"] += int((gr["ft_1atr"].to_numpy() > 0).sum())
            a["ft15"] += int((gr["ft_1p5atr"].to_numpy() > 0).sum())
            a["ft2"] += int((gr["ft_2atr"].to_numpy() > 0).sum())
            cur = sum(len(x) for x in samp.get(k, []))
            if cur < CAP:
                take = gr[QCOLS].replace([np.inf, -np.inf], np.nan)
                take = take.sample(min(CAP - cur, len(take)), random_state=0)
                samp.setdefault(k, []).append(take)

rows = []
for k in sorted(acc):
    m, H, reg = k
    a = acc[k]
    s = pd.concat(samp[k])
    r = {"market": m, "H": H, "reg": reg, "n": a["n"], "n_samp": len(s),
         "boundary_rate": a["boundary"] / a["n"],
         "P_ft_1atr": a["ft1"] / a["n"], "P_ft_1p5atr": a["ft15"] / a["n"],
         "P_ft_2atr": a["ft2"] / a["n"]}
    for c in QCOLS:
        x = s[c].dropna().to_numpy(float)
        r[f"{c}_med"] = float(np.median(x)) if len(x) else np.nan
        for q, lab in [(0.25, "p25"), (0.75, "p75"), (0.125, "p12_5"), (0.875, "p87_5")]:
            r[f"{c}_{lab}"] = float(np.quantile(x, q)) if len(x) else np.nan
    rows.append(r)

pd.DataFrame(rows).to_csv(OUT, index=False)
print("wrote", OUT, len(rows), "rows")
