"""Phase 2 DoD checks for WI-09/10/11 and the full-run assert (backlog M4) + defect confirmation.

Read-only. Writes reports/02_dod_checks.md. Usage: .venv/bin/python scripts/verify_phase2_dod.py
Column-chunked reads keep peak memory well under 2 GB on the 8 GB host.
"""
import json
import os
import re

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
FEAT = f"{ROOT}/data/processed/features.parquet"
MAN = f"{ROOT}/data/processed/interim/feature_manifest.yaml"
PRUNE = f"{ROOT}/data/processed/interim/prune_v2.json"  # ratified prune v2 (2026-11-25)
FOLDS = f"{ROOT}/data/processed/interim/folds.json"
OUT = f"{ROOT}/reports/02_dod_checks.md"
RHO_MAX = 0.90
CHUNK = 40
GAP_MIN_BARS = 120
# Bar-to-calendar note: 120 five-day bars is ~170 calendar days; gap is counted in trading dates present in the data.

lines = []
res = {}


def log(s=""):
    lines.append(s)


sch = pq.read_schema(FEAT)
names = sch.names
n_rows = pq.ParquetFile(FEAT).metadata.num_rows
log("# Phase 2 DoD checks (WI-09 / WI-10 / WI-11 / M4)")
log("")
log(f"features.parquet: {n_rows:,} rows x {len(names)} cols")

man = yaml.safe_load(open(MAN))
man_names = [m["name"] for m in man] if isinstance(man, list) else list(man.get("features", []))
prune = json.load(open(PRUNE))
kept = prune["kept"]
lbl_cols = [c for c in names if c.startswith("lbl_")]
meta_cols = ["vol_reg", "trd_reg", "rvol_hi", "gap_day", "atr_gap", "mkt_usd", "mwf", "wd", "t1_date", "z20",
             "xs_cmf_21", "xs_ret1", "xs_heat_21"]
keys = ["market", "ticker", "date"]

# ---------- WI-10 DoD: zero noise cols, N_f logged, pairwise rho on <=2015 sample
noise_cols = [c for c in names if c.startswith("noise_")]
log("")
log("## WI-10 prune + compaction")
log(f"- noise_* columns in features.parquet: **{len(noise_cols)}** (DoD: 0)")
log(f"- prune log: {prune['n_candidates']} candidates -> **N_f = {prune['n_kept']}** kept (logged); rho_max={prune['rho_max']}")
missing_kept = [c for c in kept if c not in names]
log(f"- kept features missing from features.parquet: {len(missing_kept)} {missing_kept[:5]}")
res["N_f"] = len(kept)
res["noise_cols"] = len(noise_cols)

# Sample: train bars <= 2015-12-31, 300k rows, fixed seed (prune used a different sample; this is an independent recheck)
dates = pq.read_table(FEAT, columns=["date"]).column("date").to_pandas()
train_mask = dates <= pd.Timestamp("2015-12-31")
idx_train = np.flatnonzero(train_mask.to_numpy())
rng = np.random.default_rng(20261125)
samp = np.sort(rng.choice(idx_train, size=min(300_000, idx_train.size), replace=False))
X = {}
in_file = [c for c in kept if c in names]
parts_only = [c for c in kept if c not in names]  # prune v2 keeps features only in per-symbol parts
for i in range(0, len(in_file), CHUNK):
    cols = in_file[i:i + CHUNK]
    t = pq.read_table(FEAT, columns=cols).to_pandas()
    for c in cols:
        X[c] = t[c].to_numpy(np.float64)[samp]
    del t
if parts_only:
    # same join as src/phase2_screen_v2.py load_base(): per-symbol parts keyed on (market, ticker, date)
    import glob
    keys = pq.read_table(FEAT, columns=["market", "ticker", "date"]).to_pandas()
    frames = []
    for p in sorted(glob.glob(f"{ROOT}/data/processed/interim/features/market=*/symbol=*.parquet")):
        mkt = p.split("market=")[1].split("/")[0]
        sym = p.split("symbol=")[1].split(".parquet")[0]
        pt = pq.read_table(p, columns=["date"] + parts_only).to_pandas()
        pt["market"], pt["ticker"] = mkt, sym
        frames.append(pt)
    parts = pd.concat(frames, ignore_index=True)
    parts["date"] = pd.to_datetime(parts["date"])
    keys["date"] = pd.to_datetime(keys["date"])
    joined = keys.merge(parts, on=["market", "ticker", "date"], how="left")
    for c in parts_only:
        X[c] = joined[c].to_numpy(np.float64)[samp]
    log(f"- parts-only kept features joined for the rho check: {parts_only}")
D = pd.DataFrame(X)[kept]
R = np.array(D.rank().corr().to_numpy(), copy=True)
np.fill_diagonal(R, 0.0)
mx = float(np.nanmax(np.abs(R)))
i_, j_ = np.unravel_index(np.nanargmax(np.abs(R)), R.shape)
res["max_abs_rho_kept_le2015"] = mx
log(f"- max |Spearman rho| among kept features, independent <=2015 sample of {samp.size:,} rows: **{mx:.3f}** "
    f"({kept[i_]} vs {kept[j_]}); DoD requires < {RHO_MAX}: **{'PASS' if mx < RHO_MAX else 'FAIL'}**")
del D, X

# ---------- WI-11 DoD: folds
folds = json.load(open(FOLDS))["folds"]
cal = pd.DatetimeIndex(np.unique(dates.to_numpy()))  # trading-date calendar present in data
log("")
log("## WI-11 folds + purge")
log("| fold | train_end | purge t1 cutoff | max train t1 (kept) | val start | gap (trading dates) | >=120 | thirds span days (min/max) |")
log("|---|---|---|---|---|---|---|---|")
fold_rows = []
# train t1 max computed from labels per fold (t1 columns are timestamps)
t1_cols = ["lbl_a34_t1", "lbl_a45_t1", "lbl_a55_t1"]
t1 = pq.read_table(FEAT, columns=["date"] + t1_cols).to_pandas()
all_pass = True
for f in folds:
    y = f["fold"]
    tr_s, tr_e = pd.Timestamp(f["train_start"]), pd.Timestamp(f["train_end"])
    cut = pd.Timestamp(f["purge_cutoff_t1_before"])
    val_s = pd.Timestamp(f["val"][0])
    sub = t1[(t1["date"] >= tr_s) & (t1["date"] <= tr_e)]
    kept_mask = (sub[t1_cols].max(axis=1) < cut)
    max_t1 = sub.loc[kept_mask, t1_cols].max().max()
    gap_bars = int(((cal > max_t1) & (cal < val_s)).sum())
    ok_gap = gap_bars >= GAP_MIN_BARS and pd.Timestamp(max_t1) < val_s
    all_pass &= ok_gap
    spans = [(pd.Timestamp(b) - pd.Timestamp(a)).days for a, b in zip([tr_s] + [pd.Timestamp(x[1]) + pd.Timedelta(days=1) for x in f["thirds"][:-1]], [pd.Timestamp(x[1]) for x in f["thirds"]])]
    smin, smax = min(spans), max(spans)
    fold_rows.append({"fold": y, "train_rows_kept": int(kept_mask.sum()), "train_rows_total": int(len(sub)),
                      "max_train_t1": str(pd.Timestamp(max_t1).date()), "gap_bars": gap_bars,
                      "spans": spans})
    log(f"| {y} | {f['train_end']} | {f['purge_cutoff_t1_before']} | {str(pd.Timestamp(max_t1).date())} | "
        f"{f['val'][0]} | {gap_bars} | {'PASS' if ok_gap else 'FAIL'} | {smin}/{smax} |")
res["folds_gap_pass"] = bool(all_pass)
log("")
log(f"Gap rule (DoD): max(train t1) < val start and >=120 trading dates between. Overall: **{'PASS' if all_pass else 'FAIL'}**")
log("Thirds: each training window split into three by date; spans shown in days (DoD ±1 day). Thirds spans are "
    "computed from the thirds recorded in folds.json.")
log("Note: fold 2026 test year is partial (data ends 2026-11-20).")
del t1

# ---------- M4 full-run assert: column set vs manifest + dtype + NaN + inf
log("")
log("## M4 full-run assert (features.parquet, all rows)")
allowed = set(man_names) | set(meta_cols) | set(keys) | set(lbl_cols)
extra = [c for c in names if c not in allowed]
missing = [c for c in man_names if c not in names]
log(f"- columns outside manifest+meta+labels+keys: {extra if extra else 'none'}")
log(f"- manifest features missing from file (expected: pruned away): {len(missing)}")
dtype_bad = []
nan_max = (0.0, "")
inf_cols = []
feat_cols = [c for c in names if c not in keys and not c.startswith("lbl_")]
for i in range(0, len(feat_cols), CHUNK):
    cols = feat_cols[i:i + CHUNK]
    t = pq.read_table(FEAT, columns=cols)
    for c in cols:
        arr = t.column(c)
        if str(arr.type) not in ("float", "float32", "int8", "int32", "int16", "int64", "double", "bool"):
            dtype_bad.append((c, str(arr.type)))
        v = arr.to_pandas()
        if v.dtype.kind == "f":
            if np.isinf(v.to_numpy()).any():
                inf_cols.append(c)
            r = float(v.isna().mean())
            if r > nan_max[0]:
                nan_max = (r, c)
    del t
log(f"- non-numeric / unexpected dtype: {dtype_bad if dtype_bad else 'none'}")
log(f"- columns with inf: {inf_cols if inf_cols else 'none'}")
log(f"- max NaN rate: **{nan_max[0]*100:.2f}%** ({nan_max[1]})")
log(f"- schema_types float32 check: {sum(1 for c in feat_cols if str(sch.field(c).type)=='float')} float columns, "
    f"{sum(1 for c in feat_cols if str(sch.field(c).type)=='double')} double columns")
res["extra_cols"] = extra
res["dtype_bad"] = dtype_bad
res["inf_cols"] = inf_cols
res["nan_max"] = nan_max

# ---------- G3: label/derived columns that are not allowed as features
log("")
log("## G3 label-derived / full-sample columns in the feature file")
g3 = [c for c in ["z20", "vol_reg", "trd_reg", "zone_prox_pct"] if c in names]
# t1_date is label metadata (event-based purge key for Target A); allowed in the file, never a kept feature.
t1_meta = [c for c in ["t1_date"] if c in names]
log(f"- present in features.parquet: {g3} (must not be kept)")
log(f"- label metadata (purge key, allowed in file, must not be kept): {t1_meta}")
log(f"- in prune kept list: {[c for c in g3 + t1_meta if c in kept] or 'none'} (must be none)")
res["g3_in_kept"] = [c for c in g3 + t1_meta if c in kept]

with open(OUT, "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
print(json.dumps({k: (v if not isinstance(v, (np.floating, np.integer)) else float(v)) for k, v in res.items()}, default=str, indent=1))
