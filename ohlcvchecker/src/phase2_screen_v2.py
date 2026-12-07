"""Phase 2 WI-12 v2: survival screen on the full C grid, open(t+1) entry, two special-case runs.

Gate design (SCQA memo: reports/02_screen_brief.md):
  Targets  C grid = lbl_o_hit_{H}_{U}, H in {70,90,120}, U in {3,5,8,12} (12 cells, open(t+1) entry).
           A and B are NOT gated here (no open(t+1) variant built yet); see the brief.
  Cases    'all'  = every row (primary, per ruling); 'excl' = rows whose label window [t, t+120]
           contains a |ret1| > 50% bar (sensitivity). Event rows counted in the output.
  Metric   daily cross-sectional rank IC (rank of feature vs binary label, per date); binned MI
           (20 bins of per-date rank, on every 21st date) with G-test p-value.
  Test     per fold: mean IC over the fold's training dates, Newey-West t (lag 90), p normal;
           MI p by G-test (chi2, df 19). BH q=0.10 over the 2*N_f family per target cell per fold.
  Noise    ceiling = max |mean IC| over 4 global controls (iid uniform x2, per-symbol random walk,
           AR(1) phi=0.98) and the per-feature within-symbol permutation control.
  Survive  fold: |mean IC| > ceiling AND (BH on IC or MI) AND sign agrees in >=2 of 3 thirds.
           global: survives >=7 of 10 folds.
  Purge    training dates idx <= idx(val_start) - 121 (calendar-index purge = 120 bars, covers H=120),
           and date <= train_end. Dates are the calendar of features.parquet.
Checkpoint: one npz per feature in data/processed/interim/ic_series_v2/ (resumes).
Outputs:   data/processed/viz_prep/phase2_screen_v2.json, reports/phase2_screen_summary_v2.csv
Usage:     .venv/bin/python src/phase2_screen_v2.py [--max-features N]
"""
import argparse
import json
import os
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import signal, stats

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
FEAT = f"{PROC}/features.parquet"
PRUNE = f"{PROC}/interim/prune_v2.json"
FOLDS = f"{PROC}/interim/folds.json"
CKPT = f"{PROC}/interim/ic_series_v2"
OUT = f"{PROC}/viz_prep/phase2_screen_v2.json"
OUT_CSV = f"{ROOT}/reports/phase2_screen_summary_v2.csv"
HS = [70, 90, 120]
US = [3, 5, 8, 12]
TARGETS = [f"lbl_o_hit_{h}_{u}" for h in HS for u in US]
CASES = ["all", "excl"]
PURGE_BARS = 120
HAC_LAG = 90
BH_Q = 0.10
N_BINS = 20
MI_STEP = 21
MIN_XS = 20
EVENT_ABS = 0.50
N_FOLDS_NEED = 7
SEED = 20261125


def load_base(feat_set="kept"):
    prune = json.load(open(PRUNE))
    kept = prune["kept"]
    if feat_set == "kept":
        feats = kept
    elif feat_set == "dropped":
        feats = [n for n in prune["table"] if n not in set(kept)]  # pruned as redundant (never screened before)
    else:
        feats = list(prune["table"])
    cols = ["market", "ticker", "date", "ret1"] + TARGETS
    extra = [f for f in feats if f not in cols and f in pq.read_schema(FEAT).names]
    t = pq.read_table(FEAT, columns=cols + extra).to_pandas()
    missing = [f for f in feats if f not in t.columns]
    if missing:
        # v1 dropped these; v2 keeps them. Pull from per-symbol feature parts and join on keys.
        import glob
        frames = []
        for p in sorted(glob.glob(f"{PROC}/interim/features/market=*/symbol=*.parquet")):
            mkt = p.split("market=")[1].split("/")[0]
            sym = p.split("symbol=")[1].split(".parquet")[0]
            pt = pq.read_table(p, columns=["date"] + missing).to_pandas()
            pt["market"], pt["ticker"] = mkt, sym
            frames.append(pt)
        pm = pd.concat(frames, ignore_index=True)
        t = t.merge(pm, on=["market", "ticker", "date"], how="left", validate="one_to_one")
        print(f"joined {len(missing)} parts-only features {missing}; NaN after join: "
              f"{int(t[missing].isna().all(axis=1).sum()):,} rows all-NaN", flush=True)
    # sort by symbol then date (contiguous symbol segments)
    t["_sym"] = t["market"].astype(str) + "|" + t["ticker"].astype(str)
    order = np.lexsort((t["date"].to_numpy(), t["_sym"].to_numpy()))
    t = t.iloc[order].reset_index(drop=True)
    dates = t["date"].to_numpy()
    udates = np.unique(dates)
    di = np.searchsorted(udates, dates).astype(np.int32)
    sym_codes, sym_start = np.unique(t["_sym"].to_numpy(), return_index=True)
    sym = pd.factorize(t["_sym"])[0].astype(np.int32)
    N = len(t)
    seg_start = np.r_[0, np.flatnonzero(np.diff(sym)) + 1]
    seg_end = np.r_[seg_start[1:], N]
    # special flag: label window [t, t+120] contains an event bar of this symbol
    ret = t["ret1"].to_numpy(np.float64)
    ev = np.abs(np.nan_to_num(ret, nan=0.0)) > EVENT_ABS
    pos = np.arange(N)
    cand = np.where(ev, pos, N + PURGE_BARS + 10)
    nxt = np.minimum.accumulate(cand[::-1])[::-1]
    nxt_c = np.minimum(nxt, N - 1)
    special = (nxt - pos <= PURGE_BARS) & (nxt < N) & (sym[nxt_c] == sym)
    labels = {c: t[c].to_numpy(np.float32) for c in TARGETS}
    return {"t": t, "feats": feats, "udates": udates, "di": di, "sym": sym, "seg_start": seg_start,
            "seg_end": seg_end, "special": special, "ev": ev, "labels": labels, "N": N, "ret": ret}


def ic_series(r, y, di, valid_base, case_mask, nd):
    """Daily cross-sectional Pearson(rank feature, binary label) = rank IC for binary y."""
    out = np.full(nd, np.nan, np.float32)
    m = valid_base & case_mask
    d = di[m]
    rr = r[m].astype(np.float64)
    yy = y[m].astype(np.float64)
    n = np.bincount(d, minlength=nd).astype(np.float64)
    sr = np.bincount(d, rr, minlength=nd)
    sy = np.bincount(d, yy, minlength=nd)
    srr = np.bincount(d, rr * rr, minlength=nd)
    syy = np.bincount(d, yy * yy, minlength=nd)
    sry = np.bincount(d, rr * yy, minlength=nd)
    num = n * sry - sr * sy
    den = np.sqrt(np.maximum(n * srr - sr * sr, 0) * np.maximum(n * syy - sy * sy, 0))
    with np.errstate(invalid="ignore", divide="ignore"):
        ic = num / den
    ic[(n < MIN_XS) | (den == 0)] = np.nan
    out[:] = ic
    return out


def mi_counts(r, y, di, valid_base, case_mask, sample_mask, fold_masks):
    """Counts [fold, bin, y] on sampled dates (every MI_STEP bars) for MI / G-test."""
    res = np.zeros((len(fold_masks), N_BINS, 2), np.int64)
    b = np.clip(np.floor(r * N_BINS).astype(np.int64), 0, N_BINS - 1)
    for f, fm in enumerate(fold_masks):
        m = valid_base & case_mask & sample_mask & fm
        if not m.any():
            continue
        code = b[m] * 2 + y[m].astype(np.int64)
        res[f] = np.bincount(code, minlength=N_BINS * 2).reshape(N_BINS, 2)
    return res


def rank_by_date(x, di):
    return pd.Series(x).groupby(di).rank(pct=True).to_numpy(np.float32)


def build_controls(B, rng):
    N = B["N"]
    di = B["di"]
    nd = len(B["udates"])
    ctrl = {}
    ctrl["iid_uniform_a"] = rng.random(N).astype(np.float32)
    ctrl["iid_uniform_b"] = rng.random(N).astype(np.float32)
    e = rng.standard_normal(N)
    rw = np.empty(N)
    ar = np.empty(N)
    for s, e_ in zip(B["seg_start"], B["seg_end"]):
        rw[s:e_] = np.cumsum(e[s:e_])
        ar[s:e_] = signal.lfilter([1.0], [1.0, -0.98], e[s:e_])
    ctrl["random_walk"] = rank_by_date(rw, di)
    ctrl["ar1_098"] = rank_by_date(ar, di)
    series = {}
    for name, r in ctrl.items():
        for case in CASES:
            cm = np.ones(B["N"], bool) if case == "all" else ~B["special"]
            for tg in TARGETS:
                series.setdefault((case, tg), []).append(
                    ic_series(r, B["labels"][tg], di, np.isfinite(r) & np.isfinite(B["labels"][tg]), cm, nd))
    # control series per (case,target) -> [n_controls, nd]
    return {k: np.vstack(v) for k, v in series.items()}


def process_feature(B, feat, ctrl_rng, nd, fold_masks, sample_mask, x):
    di = B["di"]
    r = rank_by_date(x, di)
    # within-symbol permutation control (same feature, rows shuffled inside each symbol)
    perm = np.arange(B["N"])
    for s, e_ in zip(B["seg_start"], B["seg_end"]):
        perm[s:e_] = s + ctrl_rng.permutation(e_ - s)
    rp = rank_by_date(x[perm], di)
    ic = np.full((len(CASES), len(TARGETS), nd), np.nan, np.float32)
    pic = np.full_like(ic, np.nan)
    mi = np.zeros((len(CASES), len(TARGETS), len(fold_masks), N_BINS, 2), np.int64)
    for ci, case in enumerate(CASES):
        cm = np.ones(B["N"], bool) if case == "all" else ~B["special"]
        for ti, tg in enumerate(TARGETS):
            y = B["labels"][tg]
            vb = np.isfinite(r) & np.isfinite(y)
            ic[ci, ti] = ic_series(r, y, di, vb, cm, nd)
            vp = np.isfinite(rp) & np.isfinite(y)
            pic[ci, ti] = ic_series(rp, y, di, vp, cm, nd)
            mi[ci, ti] = mi_counts(r, y, di, vb, cm, sample_mask, fold_masks)
    return ic, pic, mi


def hac_t(series, lag=HAC_LAG):
    """Newey-West t-stat for the mean of a (possibly NaN) daily series."""
    s = series[np.isfinite(series)].astype(np.float64)
    T = len(s)
    if T < 50:
        return np.nan, np.nan, T
    mu = s.mean()
    u = s - mu
    L = min(lag, T - 2)
    g0 = np.dot(u, u) / T
    var = g0
    for k in range(1, L + 1):
        gk = np.dot(u[k:], u[:-k]) / T
        var += 2 * (1 - k / (L + 1)) * gk
    se = np.sqrt(max(var, 1e-18) / T)
    t = mu / se
    return mu, t, T


def mi_and_g(counts):
    n = counts.sum()
    if n < 200:
        return np.nan, np.nan
    p = counts / n
    px = p.sum(1, keepdims=True)
    py = p.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        term = np.where(p > 0, p * np.log(p / (px * py)), 0.0)
    mi = float(term.sum())
    G = 2.0 * n * mi
    pval = float(stats.chi2.sf(G, (N_BINS - 1) * (2 - 1)))
    return mi, pval


def bh_pass(pvals, q):
    p = np.asarray(pvals, float)
    m = np.isfinite(p).sum()
    passed = np.zeros(len(p), bool)
    if m == 0:
        return passed
    idx = np.argsort(np.where(np.isfinite(p), p, np.inf))
    ps = p[idx]
    thr = -1.0
    for k, pv in enumerate(ps, start=1):
        if not np.isfinite(pv):
            break
        if pv <= q * k / m:
            thr = pv
    if thr >= 0:
        passed = np.isfinite(p) & (p <= thr)
    return passed


def clean(o):
    """Recursively convert numpy scalars and NaN/inf to JSON-safe values."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-features", type=int, default=0)
    ap.add_argument("--set", choices=["kept", "dropped", "all"], default="kept",
                    help="kept = ratified 93; dropped = the 82 pruned redundant candidates (diagnostic)")
    ap.add_argument("--tag", default="", help="suffix for checkpoint dir and outputs (diagnostic runs)")
    args = ap.parse_args()
    global CKPT, OUT, OUT_CSV
    if args.tag:
        CKPT = f"{PROC}/interim/ic_series_v2_{args.tag}"
        OUT = f"{PROC}/viz_prep/phase2_screen_v2_{args.tag}.json"
        OUT_CSV = f"{ROOT}/reports/phase2_screen_summary_v2_{args.tag}.csv"
    os.makedirs(CKPT, exist_ok=True)
    t0 = time.time()
    B = load_base(args.set)
    feats = B["feats"][: args.max_features] if args.max_features else B["feats"]
    nd = len(B["udates"])
    folds = json.load(open(FOLDS))["folds"]
    udates = B["udates"]
    fold_masks = []
    fold_meta = []
    for f in folds:
        vs = np.searchsorted(udates, np.datetime64(pd.Timestamp(f["val"][0])))
        lo = np.searchsorted(udates, np.datetime64(pd.Timestamp(f["train_start"])))
        hi_end = np.searchsorted(udates, np.datetime64(pd.Timestamp(f["train_end"])), side="right") - 1
        hi = min(hi_end, vs - 1 - PURGE_BARS)  # calendar purge: t + 120 < val start
        di = B["di"]
        fm = (di >= lo) & (di <= hi)
        fold_masks.append(fm)
        dt = np.arange(nd)
        th = []
        for a, b in f["thirds"]:
            ia = np.searchsorted(udates, np.datetime64(pd.Timestamp(a)))
            ib = np.searchsorted(udates, np.datetime64(pd.Timestamp(b)), side="right") - 1
            th.append((int(max(ia, lo)), int(min(ib, hi))))
        fold_meta.append({"fold": f["fold"], "idx_lo": int(lo), "idx_hi": int(hi), "thirds_idx": th,
                          "train_dates": int(hi - lo + 1)})
    sample_mask = (B["di"] % MI_STEP) == 0
    print(f"base loaded N={B['N']:,} dates={nd} features={len(feats)} special_rows={int(B['special'].sum()):,} "
          f"events={int(B['ev'].sum())} ({time.time()-t0:.0f}s)", flush=True)
    rng = np.random.default_rng(SEED)
    ctrl_path = f"{CKPT}/_controls.npz"
    ctrl = build_controls(B, rng)
    np.savez(ctrl_path, **{f"{c}|{t}": v for (c, t), v in ctrl.items()})
    print(f"controls built ({time.time()-t0:.0f}s)", flush=True)
    for i, feat in enumerate(feats):
        path = f"{CKPT}/{feat}.npz"
        if os.path.exists(path):
            continue
        x = B["t"][feat].to_numpy(np.float32)
        frng = np.random.default_rng(SEED + i)
        ic, pic, mi = process_feature(B, feat, frng, nd, fold_masks, sample_mask, x)
        np.savez(path, ic=ic, pic=pic, mi=mi)
        print(f"[{i+1}/{len(feats)}] {feat} ({time.time()-t0:.0f}s)", flush=True)
    # ---------- fold statistics
    nf = len(feats)
    ctrl_mean = {}
    for (case, tg), arr in ctrl.items():
        ctrl_mean[(case, tg)] = arr
    results = {}
    summary_rows = []
    for ci, case in enumerate(CASES):
        for ti, tg in enumerate(TARGETS):
            per_fold = []
            # gather IC & MI per feature
            ic_all = np.stack([np.load(f"{CKPT}/{f}.npz")["ic"][ci, ti] for f in feats])
            pic_all = np.stack([np.load(f"{CKPT}/{f}.npz")["pic"][ci, ti] for f in feats])
            mi_all = np.stack([np.load(f"{CKPT}/{f}.npz")["mi"][ci, ti] for f in feats])
            C_arr = ctrl[(case, tg)]
            for fi, fm in enumerate(fold_meta):
                lo, hi = fm["idx_lo"], fm["idx_hi"]
                sl = slice(lo, hi + 1)
                rows = []
                ic_p, mi_p, ics, mis = [], [], [], []
                for j, feat in enumerate(feats):
                    mu, tstat, T = hac_t(ic_all[j, sl], lag=int(tg.split("_")[3]))
                    p_ic = 2 * stats.norm.sf(abs(tstat)) if np.isfinite(tstat) else np.nan
                    mi, p_mi = mi_and_g(mi_all[j, fi])
                    cmu = [np.nanmean(C_arr[k, sl]) for k in range(C_arr.shape[0])]
                    pm = np.nanmean(pic_all[j, sl]) if np.isfinite(pic_all[j, sl]).any() else np.nan
                    ceiling = float(np.nanmax(np.abs(np.r_[cmu, pm])))
                    ics.append(mu); mis.append(mi); ic_p.append(p_ic); mi_p.append(p_mi)
                    rows.append({"feature": feat, "mean_ic": float(mu) if np.isfinite(mu) else None,
                                 "t_nw": float(tstat) if np.isfinite(tstat) else None,
                                 "p_ic": float(p_ic) if np.isfinite(p_ic) else None,
                                 "mi": float(mi) if np.isfinite(mi) else None,
                                 "p_mi": float(p_mi) if np.isfinite(p_mi) else None,
                                 "ceiling": ceiling, "n_dates": T})
                fam = np.r_[np.asarray(ic_p, float), np.asarray(mi_p, float)]
                passed = bh_pass(fam, BH_Q)
                pic_pass = passed[: len(feats)]
                pmi_pass = passed[len(feats):]
                for j, rw in enumerate(rows):
                    segs = fm["thirds_idx"]
                    sg = []
                    for a, b in segs:
                        m3 = np.nanmean(ic_all[j, a:b + 1]) if b >= a else np.nan
                        sg.append(np.sign(m3) if np.isfinite(m3) else 0)
                    mu = rw["mean_ic"]
                    agree = sum(1 for s_ in sg if mu is not None and s_ == np.sign(mu)) if mu is not None else 0
                    stable = agree >= 2
                    cond_ceiling = (mu is not None) and (abs(mu) > rw["ceiling"])
                    cond_bh = bool(pic_pass[j] or pmi_pass[j])
                    rw.update({"bh_ic": bool(pic_pass[j]), "bh_mi": bool(pmi_pass[j]), "sign_stable": bool(stable),
                               "thirds_sign": [int(s_) for s_ in sg],
                               "survived": bool(cond_ceiling and cond_bh and stable)})
                per_fold.append(rows)
            # global survival
            tab = []
            for j, feat in enumerate(feats):
                surv_folds = [per_fold[fi][j]["survived"] for fi in range(len(fold_meta))]
                mus = [per_fold[fi][j]["mean_ic"] for fi in range(len(fold_meta)) if per_fold[fi][j]["mean_ic"] is not None]
                tab.append({"feature": feat, "folds_survived": int(sum(surv_folds)),
                            "global_survivor": bool(sum(surv_folds) >= N_FOLDS_NEED),
                            "mean_ic_avg": float(np.mean(mus)) if mus else None,
                            "per_fold": [per_fold[fi][j] for fi in range(len(fold_meta))]})
            results[f"{case}|{tg}"] = {"case": case, "target": tg, "features": tab,
                                       "n_global_survivors": int(sum(1 for r_ in tab if r_["global_survivor"])),
                                       "n_fold_survivors": [int(sum(per_fold[fi][j]["survived"] for j in range(nf)))
                                                            for fi in range(len(fold_meta))],
                                       "ceiling_by_fold": [float(np.nanmax([per_fold[fi][j]["ceiling"]
                                                                            for j in range(nf)]))
                                                           for fi in range(len(fold_meta))]}
            for r_ in tab:
                summary_rows.append({"case": case, "target": tg, "feature": r_["feature"],
                                     "folds_survived": r_["folds_survived"],
                                     "global_survivor": r_["global_survivor"],
                                     "mean_ic_avg": r_["mean_ic_avg"]})
    out = {"method": "see module docstring", "targets": TARGETS, "features": feats, "cases": CASES,
           "folds": fold_meta, "bh_q": BH_Q, "hac_lag": "H per cell (70/90/120)", "purge_bars": PURGE_BARS,
           "family_size_per_cell_per_fold": 2 * len(feats), "n_special_rows": int(B["special"].sum()),
           "n_event_bars": int(B["ev"].sum()), "event_abs_ret": EVENT_ABS, "results": results,
           "run_seconds": round(time.time() - t0, 1)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(clean(out), open(OUT, "w"), allow_nan=False)
    pd.DataFrame(summary_rows).to_csv(OUT_CSV, index=False)
    print(f"done: wrote {OUT} and {OUT_CSV} ({time.time()-t0:.0f}s)", flush=True)
    for k, v in results.items():
        print(k, "global survivors:", v["n_global_survivors"], "fold survivors:", v["n_fold_survivors"], flush=True)


if __name__ == "__main__":
    main()
