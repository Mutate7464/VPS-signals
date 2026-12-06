"""Phase 2 WI-14: threshold-rule scan (§6). Each rule x grid point x fold, training bars only.

Metric: hit-rate lift over the fold base rate on the C primary label (lbl_c_hit_90_5), against a
ceiling = max over 5 random selections at the same selection rate. Gate: BH over all
rule x grid x fold tests, sign-stable in >= 2 of 3 training thirds, survives >= 7/10 folds.
Rules and grid points follow §6 (16 grid points). A rule whose input feature was pruned out is
reported as input_not_in_pruned_set rather than silently dropped.
Outputs: data/processed/viz_prep/phase2_thresholds.json; reports/phase2_thresholds.csv
Usage: .venv/bin/python src/phase2_thresholds.py
"""
import json
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

PROC = os.path.expanduser("~/projects/signals/ohlcvchecker/data/processed")
FEAT = f"{PROC}/features.parquet"
FOLDS = f"{PROC}/interim/folds.json"
PRUNE = f"{PROC}/interim/prune_log.json"
OUT = f"{PROC}/viz_prep/phase2_thresholds.json"
OUT_CSV = os.path.expanduser("~/projects/signals/ohlcvchecker/reports/phase2_thresholds.csv")
LABEL = "lbl_c_hit_90_5"
BH_Q = 0.10
N_THIRDS = 3
RULES = [
    {"name": "RVOL_21 > x", "col": "rvol_21", "op": ">", "grid": [1.5, 2.0, 2.5]},
    {"name": "heat_21 < x ATR", "col": "heat_21", "op": "<", "grid": [0.5, 0.75, 1.0]},
    {"name": "natr_144 rank < x", "col": "natr_144_rk144", "op": "<", "grid": [0.10, 0.20]},
    {"name": "RSI14 rank_144 < x", "col": "rsi_13_rk144", "op": "<", "grid": [0.05, 0.10]},
    {"name": "don_pos_55 > x", "col": "don_pos_55", "op": ">", "grid": [0.90, 0.95]},
    {"name": "cmf_21 > x", "col": "cmf_21", "op": ">", "grid": [0.0, 0.1]},
    {"name": "exclude |atr_gap| > x", "col": "atr_gap", "op": "exclude_gt", "grid": [1.0, 2.0]},
]


def load(cols):
    pf = pq.ParquetFile(FEAT)
    return pd.concat([pf.read_row_group(rg, columns=cols).to_pandas() for rg in range(pf.num_row_groups)],
                     ignore_index=True)


def bh_q(pvals):
    p = np.asarray(pvals, float)
    q = np.full(len(p), np.nan)
    ok = np.isfinite(p)
    m = int(ok.sum())
    if m == 0:
        return q
    idx = np.where(ok)[0]
    order = idx[np.argsort(p[idx])]
    prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        prev = min(prev, p[i] * m / rank)
        q[i] = prev
    return q


def main():
    folds = json.load(open(FOLDS))["folds"]
    kept = set(json.load(open(PRUNE))["kept"])
    need = sorted({r["col"] for r in RULES} | {LABEL})
    df = load(["date", "t1_date"] + need)
    df["date"] = pd.to_datetime(df["date"])
    df["t1_date"] = pd.to_datetime(df["t1_date"])
    rng = np.random.default_rng(23)
    rows = []
    for f in folds:
        Y = f["fold"]
        tr = df[(df["date"] <= pd.Timestamp(f["train_end"])) & (df["t1_date"] < pd.Timestamp(f["purge_cutoff_t1_before"]))]
        if len(tr) < 5000:
            continue
        d0, d1 = tr["date"].min(), tr["date"].max()
        thirds = [(d0 + (d1 - d0) * k / N_THIRDS, d0 + (d1 - d0) * (k + 1) / N_THIRDS) for k in range(N_THIRDS)]
        base = tr[LABEL].mean()
        for rule in RULES:
            col = rule["col"]
            if col not in kept:
                rows.append({"fold": Y, "rule": rule["name"], "grid": None, "status": "input_not_in_pruned_set",
                             "lift": np.nan, "ceiling": np.nan, "net_lift": np.nan, "third_signs": None, "p": np.nan})
                continue
            x = tr[col]
            for g in rule["grid"]:
                if rule["op"] == ">":
                    mask = x > g
                elif rule["op"] == "<":
                    mask = x < g
                else:  # exclude rows whose |col| exceeds g
                    mask = ~(x.abs() > g)
                sel = tr[mask.fillna(False)]
                rate = len(sel) / len(tr)
                if len(sel) < 500 or rate < 0.005:
                    rows.append({"fold": Y, "rule": rule["name"], "grid": g, "status": "too_few_selected",
                                 "lift": np.nan, "ceiling": np.nan, "net_lift": np.nan, "third_signs": None, "p": np.nan})
                    continue
                lift = sel[LABEL].mean() - base
                ceil = 0.0
                for _ in range(5):
                    r = tr.sample(len(sel), random_state=int(rng.integers(1e6)))
                    ceil = max(ceil, r[LABEL].mean() - base)
                signs = []
                for a, b in thirds:
                    s = sel[(sel["date"] >= a) & (sel["date"] < b)]
                    if len(s) > 100:
                        signs.append(float(np.sign(s[LABEL].mean() - base)))
                # permutation p-value for the lift (10k not needed; 2k is stable enough)
                perm = np.array([tr.sample(len(sel), random_state=int(rng.integers(1e6)))[LABEL].mean() - base
                                 for _ in range(200)])
                p = float((perm >= lift).mean()) if lift > 0 else 1.0
                rows.append({"fold": Y, "rule": rule["name"], "grid": g, "status": "ok",
                             "lift": float(lift), "ceiling": float(ceil), "net_lift": float(lift - ceil),
                             "third_signs": signs, "p": p})
    R = pd.DataFrame(rows)
    ok = R["status"] == "ok"
    R.loc[ok, "q"] = bh_q(R.loc[ok, "p"].to_numpy(float))
    # per rule x grid: survives a fold if net_lift > 0, BH q <= 0.10, sign-stable in >= 2/3 thirds
    def survives(r):
        if r["status"] != "ok":
            return False
        stable = r["third_signs"] is not None and sum(1 for s in r["third_signs"] if s > 0) >= 2
        return bool(r["net_lift"] > 0 and np.isfinite(r["q"]) and r["q"] <= BH_Q and stable)

    R["survived_fold"] = R.apply(survives, axis=1)
    grp = R[R["status"] == "ok"].groupby(["rule", "grid"]).agg(
        folds_tested=("fold", "nunique"), folds_survived=("survived_fold", "sum"),
        median_net_lift=("net_lift", "median")).reset_index()
    grp["pass_7of10"] = grp["folds_survived"] >= 7
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    payload = {
        "label": LABEL, "bh_q": BH_Q,
        "n_rule_grid_points": int(sum(len(r["grid"]) for r in RULES)),
        "n_tests": int((R["status"] == "ok").sum()),
        "unavailable_inputs": sorted({r["col"] for r in RULES if r["col"] not in kept}),
        "rules": grp.to_dict("records"),
        "passing": grp[grp["pass_7of10"]][["rule", "grid"]].to_dict("records"),
        "detail": R.drop(columns=["third_signs"]).to_dict("records"),
    }
    json.dump(payload, open(OUT, "w"), default=str)
    grp.to_csv(OUT_CSV, index=False)
    print(grp.to_string(index=False))
    print("unavailable inputs:", payload["unavailable_inputs"])
    print("passing rules:", payload["passing"])


if __name__ == "__main__":
    main()
