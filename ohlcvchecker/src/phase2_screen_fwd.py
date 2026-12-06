"""Phase 2 close-out extension (2026-11-26): gate for the two forward Target A options.

Runs the same fold gate as phase2_screen_ab (rank IC by date, HAC t, noise ceiling, BH q=0.10,
sign agreement, >=7/10 folds) on the forward labels from src/phase2_labels_fwd.py.

Families (run one at a time; memory ~6 GB peak):
  pers  Option 1, persistence:  lbl_fp{R}_{H}, R in {34,45,55}, H in {70,90,120}  (9 targets)
  sign  Option 2, price sign:   lbl_fs_{H},  H in {70,90,120}                    (3 targets)

Controls (must survive or the gate is broken):
  mut_y_{target}   the target column itself used as a feature. Rank IC against its own label is
                   large, so it must be a global survivor for that target.
Reported, not gated:
  mut_ret1_next    ret1 of bar t+1 (low power by design, as in phase2_screen_a_causal).

HAC lag = 120 for every forward target. Label windows overlap by up to H=120 bars; 55 (the A lag)
would understate autocorrelation for H>55.

Feature set: the 92 kept features (prune_v2.json). Case 'all' rows only.

Usage: .venv/bin/python src/phase2_screen_fwd.py pers|sign
Outputs: data/processed/viz_prep/phase2_screen_fwd_<fam>.json,
         reports/phase2_screen_summary_fwd_<fam>.csv,
         checkpoints data/processed/interim/ic_series_fwd_<fam>/
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
import phase2_screen_ab as ab  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
LAB = f"{PROC}/interim/labels_fwd"
RS = [34, 45, 55]
HS = [70, 90, 120]
FAMILIES = {
    "pers": [f"lbl_fp{r}_{h}" for r in RS for h in HS],
    "sign": [f"lbl_fs_{h}" for h in HS],
}


def load_base_fwd(targets):
    prune = json.load(open(ab.PRUNE))
    feats = prune["kept"]
    schema = pq.read_schema(ab.FEAT).names
    tcols = targets + [f"{t}_t1" for t in targets]
    base_cols = ["market", "ticker", "date", "ret1"]
    in_file = [f for f in feats if f in schema and f not in base_cols]
    missing = [f for f in feats if f not in schema]
    t = pq.read_table(ab.FEAT, columns=base_cols + in_file).to_pandas()
    if missing:
        frames = []
        for p in sorted(glob.glob(f"{PROC}/interim/features/market=*/symbol=*.parquet")):
            mkt = p.split("market=")[1].split("/")[0]
            sym = p.split("symbol=")[1].split(".parquet")[0]
            pt = pq.read_table(p, columns=["date"] + missing).to_pandas()
            pt["market"], pt["ticker"] = mkt, sym
            frames.append(pt)
        pm = pd.concat(frames, ignore_index=True)
        t = t.merge(pm, on=["market", "ticker", "date"], how="left", validate="one_to_one")
    labs = []
    for p in sorted(glob.glob(f"{LAB}/market=*/symbol=*.parquet")):
        mkt = p.split("market=")[1].split("/")[0]
        sym = p.split("symbol=")[1].split(".parquet")[0]
        lt = pq.read_table(p, columns=["date"] + tcols).to_pandas()
        lt["market"], lt["ticker"] = mkt, sym
        labs.append(lt)
    lab = pd.concat(labs, ignore_index=True)
    t = t.merge(lab, on=["market", "ticker", "date"], how="left", validate="one_to_one")
    t["_sym"] = t["market"].astype(str) + "|" + t["ticker"].astype(str)
    order = np.lexsort((t["date"].to_numpy(), t["_sym"].to_numpy()))
    t = t.iloc[order].reset_index(drop=True)

    mutants = []
    for tg in targets:
        t[f"mut_y_{tg}"] = t[tg].astype(np.float32)
        mutants.append(f"mut_y_{tg}")
    t["mut_ret1_next"] = t.groupby("_sym")["ret1"].shift(-1).astype(np.float32)
    mutants.append("mut_ret1_next")
    feats = feats + mutants

    dates = t["date"].to_numpy()
    udates = np.unique(dates)
    di = np.searchsorted(udates, dates).astype(np.int32)
    sym = pd.factorize(t["_sym"])[0].astype(np.int32)
    N = len(t)
    seg_start = np.r_[0, np.flatnonzero(np.diff(sym)) + 1]
    seg_end = np.r_[seg_start[1:], N]
    labels_a = {c: np.where(np.isfinite(t[c].to_numpy(np.float64)),
                            (t[c].to_numpy(np.float64) > 0).astype(np.float32), np.nan).astype(np.float32)
                for c in targets}
    t1 = {f"{c}_t1": pd.to_datetime(t[f"{c}_t1"]).to_numpy() for c in targets}
    labels_b = {}
    return {"t": t, "feats": feats, "udates": udates, "di": di, "seg_start": seg_start,
            "seg_end": seg_end, "N": N, "labels_b": labels_b, "labels_a": labels_a, "t1": t1,
            "missing": missing, "mutants": mutants}


def main():
    fam = sys.argv[1] if len(sys.argv) > 1 else ""
    mode = sys.argv[2] if len(sys.argv) > 2 else "plain"
    if fam not in FAMILIES or mode not in ("plain", "volctrl"):
        raise SystemExit("usage: phase2_screen_fwd.py pers|sign [plain|volctrl]")
    targets = FAMILIES[fam]
    tag = f"fwd_{fam}" + ("_volctrl" if mode == "volctrl" else "")
    ab.TB = []
    ab.TA = targets
    ab.T1A = [f"{t}_t1" for t in targets]
    ab.HAC_A = 120
    ab.CKPT = f"{PROC}/interim/ic_series_{tag}"
    ab.OUT = f"{PROC}/viz_prep/phase2_screen_{tag}.json"
    ab.OUT_CSV = f"{ROOT}/reports/phase2_screen_summary_{tag}.csv"
    base = lambda: load_base_fwd(targets)  # noqa: E731
    if mode == "volctrl":
        # within (date x natr_34 quintile) rank control, same as phase2_screen_b_volctrl
        from phase2_screen_b_volctrl import bucket_rank_loader
        base = bucket_rank_loader(base)
    ab.load_base = base
    ab.main()


if __name__ == "__main__":
    main()
