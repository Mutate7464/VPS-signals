"""Phase 2 WI-12: survival screen (per-fold, leak-free), fully vectorised.

Method (Opus spec with human rulings R1/R3: per-fold train bars only; C is the gating target):
  1. Daily cross-sectional rank-IC series per feature x target over full history. Leak-free:
     each date uses only that date's features and its forward label. Targets:
       C_primary = lbl_c_hit_90_5    (upper U=5 ATR before floor -1.5 ATR, H=90)
       B_context = lbl_b_mfe_pre_90  (continuous forward MFE, pre-event ATR)
       A_context = lbl_a45_atr       (leg outcome; defined only inside a confirmed leg)
  2. Per fold (Y=2017..2026): slice the IC series to the fold's purged training dates.
     Mean IC, HAC (Newey-West lag=90) t-test, and the sign in each of 3 equal-date thirds.
  3. Noise ceiling: max |mean IC| over 5 controls per feature (C primary only), generated on the
     fly and never persisted: gaussian iid, AR(1) phi=0.98, per-symbol random walk, a second iid
     series, and a within-date shuffle of the feature.
  4. BH q=0.10 over 2 x N_f gated tests per fold (IC and MI on C primary).
  5. Survive a fold if it beats the ceiling AND passes BH on IC or MI AND is sign-stable in >=2/3
     thirds. Global survivors: >= 7/10 folds.
Outputs: data/processed/viz_prep/phase2_screen.json; reports/phase2_screen_summary.csv
Usage: .venv/bin/python src/phase2_screen.py [--folds 2017,2018] [--max-features N]
"""
import argparse
import json
import os
import resource
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy import signal, stats

PROC = os.path.expanduser("~/projects/signals/ohlcvchecker/data/processed")
FEAT = f"{PROC}/features.parquet"
FOLDS = f"{PROC}/interim/folds.json"
PRUNE = f"{PROC}/interim/prune_log.json"
OUT = f"{PROC}/viz_prep/phase2_screen.json"
OUT_CSV = os.path.expanduser("~/projects/signals/ohlcvchecker/reports/phase2_screen_summary.csv")
TARGETS = {"C_primary": "lbl_c_hit_90_5", "B_context": "lbl_b_mfe_pre_90", "A_context": "lbl_a45_atr"}
HAC_LAG = 90
BH_Q = 0.10
N_THIRDS = 3
MIN_XS = 20  # min symbols per date for a cross-sectional statistic


def load(cols):
    pf = pq.ParquetFile(FEAT)
    return pd.concat([pf.read_row_group(rg, columns=cols).to_pandas() for rg in range(pf.num_row_groups)],
                     ignore_index=True)


def grank(x, g):
    """Within-group average rank of x (NaN preserved)."""
    return pd.Series(x).groupby(g).rank().to_numpy(float)


def grp_sum(g, x, ng):
    return np.bincount(g, weights=np.nan_to_num(x), minlength=ng)


def ic_series(xr, g, ng, yr, sy, syy):
    """Per-group Pearson correlation of within-group ranks (= Spearman IC)."""
    n = grp_sum(g, np.ones(len(g)), ng)
    sx = grp_sum(g, xr, ng)
    sxx = grp_sum(g, xr * xr, ng)
    sxy = grp_sum(g, xr * yr, ng)
    with np.errstate(divide="ignore", invalid="ignore"):
        cov = sxy - sx * sy / n
        vx = sxx - sx * sx / n
        vy = syy - sy * sy / n
        r = cov / np.sqrt(vx * vy)
    bad = (n < MIN_XS) | (vx <= 0) | (vy <= 0) | ~np.isfinite(r)
    r[bad] = np.nan
    return r


def hac_t(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 30:
        return np.nan, np.nan, np.nan
    mu = x.mean()
    xc = x - mu
    s = (xc @ xc) / n
    for l in range(1, min(HAC_LAG, n - 1) + 1):
        s += 2 * (1 - l / (HAC_LAG + 1)) * (xc[l:] @ xc[:-l]) / n
    se = np.sqrt(max(s, 1e-18) / n)
    t = mu / se if se > 0 else np.nan
    p = 2 * stats.t.sf(abs(t), df=n - 1) if np.isfinite(t) else np.nan
    return float(mu), float(t), float(p)


def bh_q(pvals):
    """Benjamini-Hochberg q-values in input order. NaN p-values stay NaN."""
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


def mi_p(x, y, bins=20):
    """Binned MI G-test p-value (20 quantile bins)."""
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 500 or np.nanstd(x) == 0 or np.nanstd(y) == 0:
        return np.nan
    qx = pd.qcut(pd.Series(x), bins, labels=False, duplicates="drop").to_numpy()
    qy = pd.qcut(pd.Series(y), bins, labels=False, duplicates="drop").to_numpy()
    ct = np.zeros((int(np.nanmax(qx)) + 1, int(np.nanmax(qy)) + 1))
    np.add.at(ct, (qx, qy), 1)
    n = ct.sum()
    exp = ct.sum(1, keepdims=True) @ ct.sum(0, keepdims=True) / n
    mask = ct > 0
    gstat = 2 * np.sum(ct[mask] * np.log(ct[mask] / exp[mask]))
    dof = (ct.shape[0] - 1) * (ct.shape[1] - 1)
    return float(stats.chi2.sf(gstat, dof)) if dof > 0 else np.nan


def within_date_shuffle(x, g, rng):
    """Permute x within each date group (vectorised)."""
    perm = np.lexsort((rng.random(len(g)), g))
    out = np.empty_like(x)
    out[perm] = x
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folds", default="")
    ap.add_argument("--max-features", type=int, default=0)
    args = ap.parse_args()
    t0 = time.time()
    folds = json.load(open(FOLDS))["folds"]
    if args.folds:
        want = {int(x) for x in args.folds.split(",")}
        folds = [f for f in folds if f["fold"] in want]
    kept = json.load(open(PRUNE))["kept"]
    if args.max_features:
        kept = kept[: args.max_features]

    df = load(["date", "ticker", "t1_date"] + kept + list(TARGETS.values()))
    dates = pd.to_datetime(df["date"]).to_numpy()
    t1 = pd.to_datetime(df["t1_date"]).to_numpy()
    g, uniq = pd.factorize(dates, sort=True)
    ng = len(uniq)
    sym_codes = pd.factorize(df["ticker"].to_numpy())[0]
    X = {k: df[k].to_numpy(np.float32).astype(np.float64) for k in kept}
    print(f"loaded rows={len(df):,} features={len(kept)} dates={ng} ({time.time() - t0:.0f}s)", flush=True)

    Y = {}
    for tname, col in TARGETS.items():
        yv = df[col].to_numpy(float)
        yr = grank(yv, g)
        Y[tname] = (yr, grp_sum(g, yr, ng), grp_sum(g, yr * yr, ng), yv)
    print(f"target ranks done ({time.time() - t0:.0f}s)", flush=True)

    rng = np.random.default_rng(11)
    n = len(g)
    ic = {t: {} for t in TARGETS}
    ceiling = {}
    yr_c, sy_c, syy_c, _ = Y["C_primary"]
    for i, name in enumerate(kept):
        x = X[name]
        xr = grank(x, g)
        for tname in TARGETS:
            yr, sy, syy, _ = Y[tname]
            ic[tname][name] = ic_series(xr, g, ng, yr, sy, syy)
        ceil = 0.0
        for cx in (rng.normal(size=n),
                   signal.lfilter([1.0], [1.0, -0.98], rng.normal(size=n)),
                   pd.Series(rng.normal(size=n)).groupby(sym_codes).cumsum().to_numpy(),
                   rng.normal(size=n),
                   within_date_shuffle(x, g, rng)):
            cr = grank(cx, g)
            m = np.nanmean(np.abs(ic_series(cr, g, ng, yr_c, sy_c, syy_c)))
            if np.isfinite(m):
                ceil = max(ceil, float(m))
        ceiling[name] = ceil
        if (i + 1) % 20 == 0:
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
            print(f"  {i + 1}/{len(kept)} features ({time.time() - t0:.0f}s, rss {rss:.0f}MB)", flush=True)
    print(f"IC series + ceilings done ({time.time() - t0:.0f}s)", flush=True)

    per_fold = {}
    for f in folds:
        Yr = f["fold"]
        tr_mask = (dates <= np.datetime64(pd.Timestamp(f["train_end"]))) & \
                  (t1 < np.datetime64(pd.Timestamp(f["purge_cutoff_t1_before"])))
        if tr_mask.sum() < 5000:
            continue
        d0 = dates[tr_mask].min()
        d1 = dates[tr_mask].max()
        edges = [d0 + (d1 - d0) * k / N_THIRDS for k in range(N_THIRDS + 1)]
        ic_mask = (uniq >= d0) & (uniq <= d1)
        dd = uniq[ic_mask]
        idx_tr = np.where(tr_mask)[0][::21]  # cross-sections sampled every 21 bars
        yv = Y["C_primary"][3][idx_tr]
        rows = []
        for name in kept:
            rec = {"feature": name, "noise_ceiling_C": ceiling[name]}
            for tname in TARGETS:
                s = ic[tname][name][ic_mask]
                mu, tt, pp = hac_t(s)
                signs = []
                for k in range(N_THIRDS):
                    seg = s[(dd >= edges[k]) & (dd < edges[k + 1])]
                    seg = seg[np.isfinite(seg)]
                    signs.append(float(np.sign(seg.mean())) if len(seg) > 5 else 0.0)
                rec[f"{tname}_ic"] = mu
                rec[f"{tname}_t"] = tt
                rec[f"{tname}_p"] = pp
                rec[f"{tname}_third_signs"] = signs
            rec["C_mi_p"] = mi_p(X[name][idx_tr], yv)
            rows.append(rec)
        R = pd.DataFrame(rows)
        R["C_ic_q"] = bh_q(R["C_primary_p"].to_numpy(float))
        R["C_mi_q"] = bh_q(R["C_mi_p"].to_numpy(float))
        R["fold"] = Yr
        R["n_f"] = len(R)
        R["n_tests"] = 2 * len(R)
        per_fold[Yr] = R
        print(f"fold {Yr}: n_f={len(R)} tests={2 * len(R)} ({time.time() - t0:.0f}s)", flush=True)

    allf = pd.concat(per_fold.values(), ignore_index=True)
    surv = []
    for name, gdf in allf.groupby("feature"):
        wins = 0
        for r in gdf.itertuples():
            if not np.isfinite(r.C_primary_ic):
                continue
            sign = np.sign(r.C_primary_ic)
            beat = abs(r.C_primary_ic) > r.noise_ceiling_C
            bh = (np.isfinite(r.C_ic_q) and r.C_ic_q <= BH_Q) or (np.isfinite(r.C_mi_q) and r.C_mi_q <= BH_Q)
            stable = sum(1 for s in r.C_primary_third_signs if s == sign and s != 0) >= 2
            if beat and bh and stable:
                wins += 1
        surv.append({"feature": name, "folds_survived": int(wins)})
    S = pd.DataFrame(surv).sort_values("folds_survived", ascending=False)
    payload = {
        "targets": TARGETS, "hac_lag": HAC_LAG, "bh_q": BH_Q, "n_f": len(kept),
        "n_tests_per_fold": 2 * len(kept), "n_folds": len(per_fold),
        "per_fold_summary": {str(k): {"n_f": int(v["n_f"].iloc[0]), "n_tests": int(v["n_tests"].iloc[0])}
                             for k, v in per_fold.items()},
        "fold_wins": S.to_dict("records"),
        "survivors_7of10": S[S["folds_survived"] >= 7]["feature"].tolist(),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), default=str)
    S.to_csv(OUT_CSV, index=False)
    print("survivors >=7/10:", payload["survivors_7of10"])
    print(f"done ({time.time() - t0:.0f}s) -> {OUT}")


if __name__ == "__main__":
    main()
