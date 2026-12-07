"""Phase 2 WI-13: barrier-side test. Which side of the C event carries the edge, per fold?

Components of the primary C event (H=90, U=5, floor -1.5):
  upper_touch  lbl_c_mfe_90_5            (upper barrier reached within H)
  floor_hold   1 - lbl_c_floor_any_90_5  (floor never breached within H)

Per fold: for each surviving feature, take the fold's purged training bars, and within each
calendar year select the top 200 rows by the feature (signed by the feature's training IC sign).
Compute the selected mean of each component; lift = selected mean - fold base rate. Ceiling =
max lift over 5 random selections at the same rate per year. Net lift = lift - ceiling.
A side wins the fold if its net lift is larger and positive. Output names the side per fold and
the winner over >= 7/10 folds; also writes the rung table over H=70/90/120.
Outputs: data/processed/viz_prep/phase2_barrier_side.json
Usage: .venv/bin/python src/phase2_barrier_side.py
"""
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

PROC = os.path.expanduser("~/projects/signals/ohlcvchecker/data/processed")
FEAT = f"{PROC}/features.parquet"
FOLDS = f"{PROC}/interim/folds.json"
SCREEN = f"{PROC}/viz_prep/phase2_screen.json"
OUT = f"{PROC}/viz_prep/phase2_barrier_side.json"
K_PER_YEAR = 200
RUNGS = [(70, 5), (90, 5), (120, 5)]


def load(cols):
    pf = pq.ParquetFile(FEAT)
    return pd.concat([pf.read_row_group(rg, columns=cols).to_pandas() for rg in range(pf.num_row_groups)],
                     ignore_index=True)


def main():
    folds = json.load(open(FOLDS))["folds"]
    scr = json.load(open(SCREEN))
    survivors = scr["survivors_7of10"] or [r["feature"] for r in scr["fold_wins"][:20]]
    rung_cols = []
    for H, U in RUNGS:
        rung_cols += [f"lbl_c_mfe_{H}_{U}", f"lbl_c_floor_any_{H}_{U}"]
    cols = ["date", "t1_date", "ticker"] + survivors + rung_cols
    df = load(cols)
    df["date"] = pd.to_datetime(df["date"])
    df["t1_date"] = pd.to_datetime(df["t1_date"])
    rng = np.random.default_rng(7)
    per_fold, rung_rows = {}, []
    for f in folds:
        Y = f["fold"]
        tr = df[(df["date"] <= pd.Timestamp(f["train_end"])) & (df["t1_date"] < pd.Timestamp(f["purge_cutoff_t1_before"]))].copy()
        if len(tr) < 5000:
            continue
        tr["yr"] = tr["date"].dt.year
        base_up = tr["lbl_c_mfe_90_5"].mean()
        base_hold = 1 - tr["lbl_c_floor_any_90_5"].mean()
        res = {}
        for name in survivors:
            x = tr[name]
            ic = pd.Series(dtype=float)
            # signed by correlation on the fold's own train bars
            ok = x.notna() & tr["lbl_c_mfe_90_5"].notna()
            sign = np.sign(x[ok].rank().corr(tr.loc[ok, "lbl_c_mfe_90_5"].rank())) if ok.sum() > 100 else 1.0
            sel = tr.assign(_x=x * (sign if sign != 0 else 1)).dropna(subset=["_x"])
            picks = sel.groupby("yr", group_keys=False).apply(
                lambda g: g.nlargest(min(K_PER_YEAR, len(g)), "_x"))
            if len(picks) == 0:
                continue
            lift_up = picks["lbl_c_mfe_90_5"].mean() - base_up
            lift_hold = (1 - picks["lbl_c_floor_any_90_5"].mean()) - base_hold
            ceil_up = ceil_hold = 0.0
            for s in range(5):
                r = sel.sample(min(len(picks), len(sel)), random_state=int(rng.integers(1e6)))
                ceil_up = max(ceil_up, r["lbl_c_mfe_90_5"].mean() - base_up)
                ceil_hold = max(ceil_hold, (1 - r["lbl_c_floor_any_90_5"].mean()) - base_hold)
            res[name] = {"net_up": float(lift_up - ceil_up), "net_hold": float(lift_hold - ceil_hold),
                         "base_up": float(base_up), "base_hold": float(base_hold)}
        if not res:
            continue
        up_wins = sum(1 for v in res.values() if v["net_up"] > v["net_hold"])
        per_fold[Y] = {"n_features": len(res), "upper_wins": up_wins,
                       "floor_wins": len(res) - up_wins,
                       "side": "upper" if up_wins > len(res) - up_wins else "floor",
                       "median_net_up": float(np.median([v["net_up"] for v in res.values()])),
                       "median_net_hold": float(np.median([v["net_hold"] for v in res.values()]))}
    for H, U in RUNGS:
        tr = df
        rung_rows.append({"H": H, "U": U,
                          "base_P_upper": float(tr[f"lbl_c_mfe_{H}_{U}"].mean()),
                          "base_P_floor_hold": float(1 - tr[f"lbl_c_floor_any_{H}_{U}"].mean())})
    upper_folds = sum(1 for v in per_fold.values() if v["side"] == "upper")
    floor_folds = len(per_fold) - upper_folds
    payload = {"rungs": rung_rows, "per_fold": per_fold, "n_folds": len(per_fold),
               "upper_fold_wins": upper_folds, "floor_fold_wins": floor_folds,
               "winner": "upper" if upper_folds >= 7 else ("floor" if floor_folds >= 7 else "inconclusive")}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), default=str)
    print(json.dumps({k: payload[k] for k in ("n_folds", "upper_fold_wins", "floor_fold_wins", "winner")}, indent=1))


if __name__ == "__main__":
    main()
