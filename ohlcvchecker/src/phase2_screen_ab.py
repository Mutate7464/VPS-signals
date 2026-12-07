"""Phase 2 gate extension: Target A and Target B, binarised, with the same fold gate as screen v2.

Why this file exists: the 2026-11-24 ruling makes A+B+C co-equal. The v2 screen gates only the
12 open(t+1) C cells. This script gates the two missing families on the ratified 93-feature set.

Targets (binary, 1 = event happened):
  B  lbl_o_mfe_{H}_3, H in {70, 90, 120}. Open(t+1) entry; 1 if any high in t+1..t+H reaches
     open[t+1] + 3*ATR(t-1). The 3-ATR tail is settings.yaml modeling.labels.tail_atr. Already in
     features.parquet (no new build): it is the MFE-only column of the C ladder at U=3.
  A  lbl_a{R}_dir > 0, R in {34, 45, 55}. 1 if the leg in progress at t is an UP leg. The leg
     outcome comes from pivots and does not read the entry bar, so the open(t+1) and close(t)
     variants are identical by construction. Rows are sparse: only bars inside a leg are labelled.
     Event-based purge: a training row is kept only if its label end t1 < purge_cutoff_t1_before
     of the fold (folds.json), as the DoD check defines it.

Gate (per feature, per target, per fold): identical to screen v2 (rank IC vs binary label, HAC t,
noise ceiling from 4 global controls + within-symbol permutation, BH q=0.10 over 2*N_f per target
per fold on IC and MI, sign agreement in >=2 of 3 thirds; global = >=7 of 10 folds).
HAC lag: H for B, 55 for A (longest leg-window scale; A labels overlap across consecutive bars).
Case: 'all' rows only (the special-case sensitivity is run for C in v2; not repeated here).

Outputs:  data/processed/viz_prep/phase2_screen_ab.json, reports/phase2_screen_summary_ab.csv
Checkpoint per feature: data/processed/interim/ic_series_ab/<feature>.npz (resumable)
Usage:    .venv/bin/python src/phase2_screen_ab.py
"""
import glob
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import signal, stats

sys.path.insert(0, os.path.dirname(__file__))
from phase2_screen_v2 import (  # noqa: E402
    BH_Q, MI_STEP, N_BINS, N_FOLDS_NEED, PURGE_BARS, bh_pass, hac_t, ic_series,
    mi_and_g, rank_by_date, clean,
)

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
FEAT = f"{PROC}/features.parquet"
PRUNE = f"{PROC}/interim/prune_v2.json"
FOLDS = f"{PROC}/interim/folds.json"
CKPT = f"{PROC}/interim/ic_series_ab"
OUT = f"{PROC}/viz_prep/phase2_screen_ab.json"
OUT_CSV = f"{ROOT}/reports/phase2_screen_summary_ab.csv"
HS = [70, 90, 120]
RS = [34, 45, 55]
TB = [f"lbl_o_mfe_{h}_3" for h in HS]
TA = [f"lbl_a{r}_dir" for r in RS]
T1A = [f"lbl_a{r}_t1" for r in RS]
HAC_A = 55
SEED = 20261125
N_CTRL = 4  # iid_a, iid_b, random_walk, ar1


def load_base():
    prune = json.load(open(PRUNE))
    feats = prune["kept"]
    schema = pq.read_schema(FEAT).names
    base_cols = ["market", "ticker", "date", "ret1"] + TB + TA + T1A
    in_file = [f for f in feats if f in schema and f not in base_cols]  # ret1 is both a base key and a kept feature
    missing = [f for f in feats if f not in schema]
    t = pq.read_table(FEAT, columns=base_cols + in_file).to_pandas()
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
    t["_sym"] = t["market"].astype(str) + "|" + t["ticker"].astype(str)
    order = np.lexsort((t["date"].to_numpy(), t["_sym"].to_numpy()))
    t = t.iloc[order].reset_index(drop=True)
    dates = t["date"].to_numpy()
    udates = np.unique(dates)
    di = np.searchsorted(udates, dates).astype(np.int32)
    sym = pd.factorize(t["_sym"])[0].astype(np.int32)
    N = len(t)
    seg_start = np.r_[0, np.flatnonzero(np.diff(sym)) + 1]
    seg_end = np.r_[seg_start[1:], N]
    labels_b = {c: t[c].to_numpy(np.float32) for c in TB}
    labels_a = {c: np.where(np.isfinite(t[c].to_numpy(np.float64)),
                            (t[c].to_numpy(np.float64) > 0).astype(np.float32), np.nan).astype(np.float32)
                for c in TA}
    t1 = {c: pd.to_datetime(t[c]).to_numpy() for c in T1A}
    return {"t": t, "feats": feats, "udates": udates, "di": di,
            "seg_start": seg_start, "seg_end": seg_end, "N": N, "labels_b": labels_b,
            "labels_a": labels_a, "t1": t1, "missing": missing}


def controls(B, rng):
    N, di, nd = B["N"], B["di"], len(B["udates"])
    e = rng.standard_normal(N)
    rw = np.empty(N)
    ar = np.empty(N)
    for s, e_ in zip(B["seg_start"], B["seg_end"]):
        rw[s:e_] = np.cumsum(e[s:e_])
        ar[s:e_] = signal.lfilter([1.0], [1.0, -0.98], e[s:e_])
    return [rng.random(N).astype(np.float32), rng.random(N).astype(np.float32),
            rank_by_date(rw, di), rank_by_date(ar, di)]


def folds_meta(B):
    folds = json.load(open(FOLDS))["folds"]
    udates = B["udates"]
    nd = len(udates)
    out = []
    for f in folds:
        vs = np.searchsorted(udates, np.datetime64(pd.Timestamp(f["val"][0])))
        lo = np.searchsorted(udates, np.datetime64(pd.Timestamp(f["train_start"])))
        hi_end = np.searchsorted(udates, np.datetime64(pd.Timestamp(f["train_end"])), side="right") - 1
        hi = min(hi_end, vs - 1 - PURGE_BARS)
        th = []
        for a, b in f["thirds"]:
            ia = np.searchsorted(udates, np.datetime64(pd.Timestamp(a)))
            ib = np.searchsorted(udates, np.datetime64(pd.Timestamp(b)), side="right") - 1
            th.append((int(max(ia, lo)), int(min(ib, hi))))
        out.append({"fold": f["fold"], "idx_lo": int(lo), "idx_hi": int(hi), "thirds_idx": th,
                    "cut_t1": np.datetime64(pd.Timestamp(f["purge_cutoff_t1_before"])), "nd": nd})
    return out


def process_feature(B, x, ctrl, fm_list, perm_rng, sample_mask):
    di, nd, N = B["di"], len(B["udates"]), B["N"]
    r = rank_by_date(x, di)
    perm = np.arange(N)
    for s, e_ in zip(B["seg_start"], B["seg_end"]):
        perm[s:e_] = s + perm_rng.permutation(e_ - s)
    rp = rank_by_date(x[perm], di)
    nf = len(fm_list)
    res = {"ic_b": np.full((len(TB), nd), np.nan, np.float32), "pic_b": np.full((len(TB), nd), np.nan, np.float32),
           "mi_b": np.zeros((len(TB), nf, N_BINS, 2), np.int64),
           "ic_a": np.full((len(TA), nf, nd), np.nan, np.float32), "pic_a": np.full((len(TA), nf, nd), np.nan, np.float32),
           "mi_a": np.zeros((len(TA), nf, N_BINS, 2), np.int64)}
    ones = np.ones(N, bool)
    for ti, tg in enumerate(TB):
        y = B["labels_b"][tg]
        vb = np.isfinite(r) & np.isfinite(y)
        res["ic_b"][ti] = ic_series(r, y, di, vb, ones, nd)
        res["pic_b"][ti] = ic_series(rp, y, di, np.isfinite(rp) & np.isfinite(y), ones, nd)
        res["mi_b"][ti] = _mi_all_folds(r, y, vb, di, sample_mask, fm_list)
    for ti, tg in enumerate(TA):
        y = B["labels_a"][tg]
        t1 = B["t1"][T1A[ti]]
        for fi, fm in enumerate(fm_list):
            ok_t1 = t1 < fm["cut_t1"]  # NaT compares False -> excluded
            v = np.isfinite(r) & np.isfinite(y) & ok_t1
            res["ic_a"][ti, fi] = ic_series(r, y, di, v, ones, nd)
            vp = np.isfinite(rp) & np.isfinite(y) & ok_t1
            res["pic_a"][ti, fi] = ic_series(rp, y, di, vp, ones, nd)
            res["mi_a"][ti, fi] = _mi_one_fold(r, y, v, sample_mask, fm)
    return res


def _mi_one_fold(r, y, valid, sample_mask, fm):
    b = np.clip(np.floor(r * N_BINS).astype(np.int64), 0, N_BINS - 1)
    m = valid & sample_mask
    out = np.zeros((N_BINS, 2), np.int64)
    if not m.any():
        return out
    # training rows only: date index within [lo, hi] (the calendar purge)
    m = m & (fm["_di"] >= fm["idx_lo"]) & (fm["_di"] <= fm["idx_hi"])
    if m.any():
        out = np.bincount(b[m] * 2 + y[m].astype(np.int64), minlength=N_BINS * 2).reshape(N_BINS, 2)
    return out


def _mi_all_folds(r, y, valid, di, sample_mask, fm_list):
    out = np.zeros((len(fm_list), N_BINS, 2), np.int64)
    for f, fm in enumerate(fm_list):
        out[f] = _mi_one_fold(r, y, valid, sample_mask, {**fm, "_di": di})
    return out


def main():
    os.makedirs(CKPT, exist_ok=True)
    t0 = time.time()
    B = load_base()
    feats = B["feats"]
    nd = len(B["udates"])
    fmeta = folds_meta(B)
    for fm in fmeta:
        fm["_di"] = B["di"]
    sample_mask = (B["di"] % MI_STEP) == 0
    print(f"base N={B['N']:,} dates={nd} features={len(feats)} missing_from_file={len(B['missing'])} "
          f"({time.time()-t0:.0f}s)", flush=True)
    rng = np.random.default_rng(SEED)
    ctrl = controls(B, rng)
    # fold-level control series per target (same validity rules as the feature)
    ctrl_ic = {"b": np.zeros((len(TB), N_CTRL, nd), np.float32), "a": np.zeros((len(TA), len(fmeta), N_CTRL, nd), np.float32)}
    ones = np.ones(B["N"], bool)
    for ci, cr in enumerate(ctrl):
        for ti, tg in enumerate(TB):
            y = B["labels_b"][tg]
            ctrl_ic["b"][ti, ci] = ic_series(cr, y, B["di"], np.isfinite(cr) & np.isfinite(y), ones, nd)
        for ti, tg in enumerate(TA):
            y = B["labels_a"][tg]
            t1 = B["t1"][T1A[ti]]
            for fi, fm in enumerate(fmeta):
                v = np.isfinite(cr) & np.isfinite(y) & (t1 < fm["cut_t1"])
                ctrl_ic["a"][ti, fi, ci] = ic_series(cr, y, B["di"], v, ones, nd)
    print(f"controls done ({time.time()-t0:.0f}s)", flush=True)
    perm_rng = np.random.default_rng(SEED + 1)
    for i, feat in enumerate(feats):
        path = f"{CKPT}/{feat}.npz"
        if os.path.exists(path):
            continue
        x = B["t"][feat].to_numpy(np.float32)
        res = process_feature(B, x, ctrl, fmeta, perm_rng, sample_mask)
        np.savez(path, **res)
        print(f"[{i+1}/{len(feats)}] {feat} ({time.time()-t0:.0f}s)", flush=True)

    # ---------- fold statistics (mirrors phase2_screen_v2.main)
    targets = [("b", i, tg, int(tg.split("_")[3])) for i, tg in enumerate(TB)] + \
              [("a", i, tg, HAC_A) for i, tg in enumerate(TA)]
    arrs = {f: dict(np.load(f"{CKPT}/{f}.npz")) for f in feats}  # load once (NpzFile re-reads per access)
    results = {}
    summary = []
    nf = len(feats)
    for kind, ti, tg, lag in targets:
        per_fold_all = [[None] * len(fmeta) for _ in feats]
        tab = []
        for fi, fm in enumerate(fmeta):
            lo, hi = fm["idx_lo"], fm["idx_hi"]
            sl = slice(lo, hi + 1)
            rows, ic_p, mi_p = [], [], []
            for j, feat in enumerate(feats):
                a = arrs[feat]
                if kind == "b":
                    ic_series_j = a["ic_b"][ti]
                    pic_series_j = a["pic_b"][ti]
                    mi_c = a["mi_b"][ti, fi]
                    C = ctrl_ic["b"][ti]
                else:
                    ic_series_j = a["ic_a"][ti, fi]
                    pic_series_j = a["pic_a"][ti, fi]
                    mi_c = a["mi_a"][ti, fi]
                    C = ctrl_ic["a"][ti, fi]
                mu, tstat, T = hac_t(ic_series_j[sl], lag=lag)
                p_ic = 2 * stats.norm.sf(abs(tstat)) if np.isfinite(tstat) else np.nan
                mi, p_mi = mi_and_g(mi_c)
                cmu = [np.nanmean(C[k, sl]) for k in range(C.shape[0])]
                pm = np.nanmean(pic_series_j[sl]) if np.isfinite(pic_series_j[sl]).any() else np.nan
                ceiling = float(np.nanmax(np.abs(np.r_[cmu, pm])))
                ic_p.append(p_ic); mi_p.append(p_mi)
                rows.append({"feature": feat, "mean_ic": float(mu) if np.isfinite(mu) else None,
                             "t_nw": float(tstat) if np.isfinite(tstat) else None,
                             "p_ic": float(p_ic) if np.isfinite(p_ic) else None,
                             "mi": float(mi) if np.isfinite(mi) else None,
                             "p_mi": float(p_mi) if np.isfinite(p_mi) else None,
                             "ceiling": ceiling, "n_dates": T})
            fam = np.r_[np.asarray(ic_p, float), np.asarray(mi_p, float)]
            passed = bh_pass(fam, BH_Q)
            for j, rw in enumerate(rows):
                a = arrs[feats[j]]
                ic_arr = a["ic_b"][ti] if kind == "b" else a["ic_a"][ti, fi]
                sg = []
                for s0, s1 in fm["thirds_idx"]:
                    m3 = np.nanmean(ic_arr[s0:s1 + 1]) if s1 >= s0 else np.nan
                    sg.append(int(np.sign(m3)) if np.isfinite(m3) else 0)
                mu = rw["mean_ic"]
                agree = sum(1 for s_ in sg if mu is not None and s_ == np.sign(mu)) if mu is not None else 0
                cond_c = (mu is not None) and (abs(mu) > rw["ceiling"])
                cond_bh = bool(passed[j] or passed[nf + j])
                rw.update({"bh_ic": bool(passed[j]), "bh_mi": bool(passed[nf + j]), "sign_stable": agree >= 2,
                           "thirds_sign": sg, "survived": bool(cond_c and cond_bh and agree >= 2)})
                per_fold_all[j][fi] = rw
        for j, feat in enumerate(feats):
            pf = per_fold_all[j]
            surv = [p["survived"] for p in pf]
            mus = [p["mean_ic"] for p in pf if p["mean_ic"] is not None]
            tab.append({"feature": feat, "folds_survived": int(sum(surv)),
                        "global_survivor": bool(sum(surv) >= N_FOLDS_NEED),
                        "mean_ic_avg": float(np.mean(mus)) if mus else None, "per_fold": pf})
        results[f"all|{tg}"] = {"case": "all", "target": tg, "kind": kind, "hac_lag": lag, "features": tab,
                                "n_global_survivors": int(sum(1 for r_ in tab if r_["global_survivor"])),
                                "n_fold_survivors": [int(sum(per_fold_all[j][fi]["survived"] for j in range(nf)))
                                                     for fi in range(len(fmeta))]}
        for r_ in tab:
            summary.append({"target": tg, "kind": kind, "feature": r_["feature"], "folds_survived": r_["folds_survived"],
                            "global_survivor": r_["global_survivor"], "mean_ic_avg": r_["mean_ic_avg"]})
        print(f"{tg}: global survivors {results[f'all|{tg}']['n_global_survivors']} / {nf}", flush=True)
    out = {"targets": TB + TA, "features": feats, "folds": [{k: (str(v) if k == 'cut_t1' else v) for k, v in fm.items() if not k.startswith('_')} for fm in fmeta],
           "bh_q": BH_Q, "family_size_per_target_per_fold": 2 * nf, "purge_bars": PURGE_BARS,
           "a_purge": "event t1 < folds.json purge_cutoff_t1_before (per fold)", "results": results,
           "run_seconds": round(time.time() - t0, 1)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(clean(out), open(OUT, "w"), allow_nan=False)
    pd.DataFrame(summary).to_csv(OUT_CSV, index=False)
    print(f"done: {OUT}, {OUT_CSV} ({time.time()-t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
