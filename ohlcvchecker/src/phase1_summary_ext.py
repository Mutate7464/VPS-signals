"""Phase 1 extended: summary tables from excursions_ext.parquet.

Outputs:
  reports/phase1_horizon_summary_ext.csv  (per market x H: quantile bands,
      medians, occurrence rates, frequent-thresholds, duration/velocity/eff)
  reports/phase1_regime_summary_ext.csv   (per market x H x vol/trd regime)
  reports/phase1_pivot_summary_ext.csv    (per market x H: pivot counts/rates)
Exact quantiles from full arrays for mfe_atr/mae_atr; other metrics from a
200k-per-group sample (sample size recorded in the CSV).
"""
import os
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
SRC = f"{ROOT}/data/processed/excursions_ext.parquet"
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
HZS = list(CFG.get("target_eda", {}).get("horizons_bars") or [3, 5, 8, 13, 21, 34, 55, 89, 144, 233])
KEYS = [(m, H) for m in ("USD", "CAD") for H in HZS]
THR = [1.0, 1.5, 2.0, 3.0]

acc = {(m, H): {"mfe_atr": [], "mae_atr": []} for (m, H) in KEYS}
samp = {(m, H): {c: [] for c in ["mfe_pct", "mae_pct", "ret_pct", "dur_peak",
        "dur_bottom", "vel_pct_net", "vel_atr_net", "vel_pct", "vel_atr", "dd_before_peak_atr",
        "path_eff", "piv_hi_win", "piv_lo_win", "piv_hi_conf_win",
        "piv_lo_conf_win"]} for (m, H) in KEYS}
rsamp = {("vol", m, H, r): [] for m in ("USD", "CAD") for H in (5, 21) for r in (0, 1, 2)}
rsamp.update({("trd", m, H, r): [] for m in ("USD", "CAD") for H in (5, 21) for r in (-1, 0, 1)})
# each rsamp value: list of [mfe_list, mae_list]

pf = pq.ParquetFile(SRC)
CAP = 200_000
for batch in pf.iter_batches(batch_size=1_000_000, columns=[
        "market", "H", "mfe_atr", "mae_atr", "mfe_pct", "mae_pct", "ret_pct",
        "dur_peak", "dur_bottom", "vel_pct_net", "vel_atr_net", "vel_pct", "vel_atr",
        "dd_before_peak_atr", "path_eff", "piv_hi_win", "piv_lo_win",
        "piv_hi_conf_win", "piv_lo_conf_win", "vol_reg", "trd_reg"]):
    b = batch.to_pandas()
    b = b.replace([np.inf, -np.inf], np.nan).dropna(subset=["mfe_atr", "mae_atr"])
    for (m, H), g in b.groupby(["market", "H"], sort=False):
        key = (m, int(H))
        if key not in acc:
            continue
        acc[key]["mfe_atr"].append(g["mfe_atr"].to_numpy(np.float32))
        acc[key]["mae_atr"].append(g["mae_atr"].to_numpy(np.float32))
        n_need = CAP - sum(len(v) for v in samp[key]["ret_pct"])
        if n_need > 0:
            take = g.sample(min(n_need, len(g)), random_state=0)
            for c in samp[key]:
                samp[key][c].append(take[c].to_numpy(np.float32))
        for rt in ("vol", "trd"):
            col = "vol_reg" if rt == "vol" else "trd_reg"
            for r in sorted(set(b[col].unique())):
                rk = (rt, m, int(H), int(r))
                if rk in rsamp:
                    gr = g[g[col] == r]
                    if len(gr):
                        used = sum(len(p[0]) for p in rsamp[rk]) if rsamp[rk] else 0
                        need = CAP - used
                        if need > 0:
                            t = gr.sample(min(need, len(gr)), random_state=0)
                            rsamp[rk].append([t["mfe_atr"].to_numpy(np.float32),
                                              t["mae_atr"].to_numpy(np.float32)])

rows = []
for (m, H) in KEYS:
    mfe = np.concatenate(acc[(m, H)]["mfe_atr"]); mae = np.concatenate(acc[(m, H)]["mae_atr"])
    s = {c: np.concatenate(v) for c, v in samp[(m, H)].items()}
    n_samp = len(s["ret_pct"])
    r = {"market": m, "H": H, "n": len(mfe), "n_samp": n_samp}
    for nm, a in [("mfe_atr", mfe), ("mae_atr", mae)]:
        for q, lab in [(0.5, "med"), (0.25, "p25"), (0.75, "p75"), (0.125, "p12_5"),
                       (0.875, "p87_5"), (0.05, "p05"), (0.95, "p95")]:
            r[f"{nm}_{lab}"] = float(np.quantile(a, q))
    for c, nm in [("mfe_pct", "mfe_pct"), ("mae_pct", "mae_pct"), ("ret_pct", "ret"),
                  ("dur_peak", "dur_peak"), ("dur_bottom", "dur_bottom"),
                  ("vel_pct_net", "vel_pct_net"), ("vel_atr_net", "vel_atr_net"), ("vel_pct", "vel_pct"), ("vel_atr", "vel_atr"),
                  ("dd_before_peak_atr", "dd_peak"), ("path_eff", "eff")]:
        a = s[c]
        r[f"{nm}_med"] = float(np.nanmedian(a)) if len(a) else np.nan
        r[f"{nm}_p25"] = float(np.nanquantile(a, .25)) if len(a) else np.nan
        r[f"{nm}_p75"] = float(np.nanquantile(a, .75)) if len(a) else np.nan
    for k in THR:
        r[f"P_mfe_ge_{k}"] = float((mfe >= k).mean())
        r[f"P_mae_le_-{k}"] = float((mae <= -k).mean())
    # "happens frequently": largest barrier (0.25 ATR grid) reached by >=50%
    grid = np.arange(0.25, 5.01, 0.25)
    r["frequent_up_atr"] = float(grid[(mfe[:, None] >= grid[None, :]).mean(0) >= .5].max())
    r["frequent_dn_atr"] = float(grid[(mae[:, None] <= -grid[None, :]).mean(0) >= .5].max())
    rows.append(r)
hdf = pd.DataFrame(rows)
hdf.to_csv(f"{ROOT}/reports/phase1_horizon_summary_ext.csv", index=False)

rrows = []
for (rt, m, H, reg), v in rsamp.items():
    if not v:
        continue
    mfe = np.concatenate([p[0] for p in v]); mae = np.concatenate([p[1] for p in v])
    mfe = mfe[np.isfinite(mfe)]; mae = mae[np.isfinite(mae)]
    if min(len(mfe), len(mae)) < 100:
        continue
    rrows.append({"reg_type": rt, "market": m, "H": H, "reg": reg, "n_samp": len(mfe),
                  "mfe_atr_med": float(np.median(mfe)),
                  "mae_atr_med": float(np.median(mae)),
                  "mfe_atr_p75": float(np.quantile(mfe, .75)),
                  "mae_atr_p25": float(np.quantile(mae, .25))})
pd.DataFrame(rrows).sort_values(["reg_type", "market", "H", "reg"]).to_csv(
    f"{ROOT}/reports/phase1_regime_summary_ext.csv", index=False)

prows = []
for (m, H) in KEYS:
    s = samp[(m, H)]
    hi = np.concatenate(s["piv_hi_win"]); lo = np.concatenate(s["piv_lo_win"])
    hic = np.concatenate(s["piv_hi_conf_win"]); loc = np.concatenate(s["piv_lo_conf_win"])
    prows.append({"market": m, "H": H, "n_samp": len(hi),
                  "piv_hi_mean": float(hi.mean()), "piv_lo_mean": float(lo.mean()),
                  "piv_hi_conf_mean": float(hic.mean()), "piv_lo_conf_mean": float(loc.mean()),
                  "P_any_piv_conf": float(((hic > 0) | (loc > 0)).mean()),
                  "P_2plus_piv_conf": float(((hic >= 2) | (loc >= 2)).mean())})
pd.DataFrame(prows).to_csv(f"{ROOT}/reports/phase1_pivot_summary_ext.csv", index=False)
print("summaries written:", len(hdf), "horizon rows,", len(rrows), "regime rows")
