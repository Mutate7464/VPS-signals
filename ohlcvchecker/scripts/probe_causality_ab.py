"""Causality probe for Target A and Target B inputs (Phase 2 close-out, 2026-11-26).

Checks, on a seeded random sample of symbols:
  P1  Truncation invariance: each top-ranked feature (top 3 per target from
      reports/phase2_screen_summary_ab.csv, union) is recomputed on the history
      truncated at several cut points. Any value at row i that changes when rows
      > i are removed means the feature reads the future. Expected max diff = 0.
  P2  Stored-artifact match: recomputed features equal data/processed/features.parquet.
  P3  Target A timing: lbl_a{R}_dir equals the direction of the most recent pivot
      CONFIRMED at or before t (pivot at ci is confirmed at ci+R). Expected: all match.
  P4  Target B definition: recomputed lbl_o_mfe_{H}_3 (open[t+1], ATR[t-1], highs t+1..t+H)
      equals the stored column.

Usage: .venv/bin/python scripts/probe_causality_ab.py
Output: data/processed/interim/causality_probe_ab.json (printed as a summary)
"""
import glob
import json
import os
import random
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
sys.path.insert(0, f"{ROOT}/src")
from phase1_metrics import pivot_flags  # noqa: E402
from phase2_features import build_features, clean_frame  # noqa: E402
from phase2_labels_c import symbol_labels  # noqa: E402

PROC = f"{ROOT}/data/processed"
FEAT = f"{PROC}/features.parquet"
SCREEN = f"{ROOT}/reports/phase2_screen_summary_ab.csv"
OUT = f"{PROC}/interim/causality_probe_ab.json"
SEED = 20261126
N_PER_MKT = 6
TOL = 1e-9
CUTS = (0.4, 0.6, 0.8)
RS = [34, 45, 55]
HS = [70, 90, 120]


def top3_union():
    s = pd.read_csv(SCREEN)
    s["abs_ic"] = s["mean_ic_avg"].abs()
    feats, per_target = [], {}
    for tg, g in s.groupby("target", sort=False):
        top = g.sort_values("abs_ic", ascending=False).head(3)["feature"].tolist()
        per_target[tg] = top
        feats += [f for f in top if f not in feats]
    return feats, per_target


def pick_symbols():
    rng = random.Random(SEED)
    out = []
    for mkt in ("USD", "CAD"):
        files = sorted(glob.glob(f"{PROC}/market={mkt}/symbol=*.parquet"))
        rng.shuffle(files)
        got = 0
        for f in files:
            df = clean_frame(pq.read_table(f).to_pandas())
            if len(df) >= 400:
                out.append((mkt, os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet"), df))
                got += 1
            if got >= N_PER_MKT:
                break
    return out


def same(a, b):
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    return bool(np.all((np.isnan(a) & np.isnan(b)) | (np.abs(a - b) <= TOL * np.maximum(1.0, np.abs(a)))))


def causal_dir(h, l, c, R):
    """State at each bar t from pivots confirmed at <= t: +1 last confirmed = low (up leg), -1 = high."""
    n = len(c)
    f_hi = pivot_flags(h, True, R)
    f_lo = pivot_flags(l, False, R)
    ev = np.zeros(n, np.int8)
    for ci in np.flatnonzero(f_hi | f_lo):
        conf = ci + R
        if conf < n:
            ev[conf] = 1 if (f_lo[ci] and not f_hi[ci]) else (-1 if (f_hi[ci] and not f_lo[ci]) else 0)
    idx = np.where(ev != 0, np.arange(n), -1)
    last = np.maximum.accumulate(idx)
    st = np.where(last >= 0, ev[np.maximum(last, 0)], 0)
    return st


def main():
    feats, per_target = top3_union()
    syms = pick_symbols()
    print(f"top-3 per target -> union {len(feats)} features: {feats}")
    print(f"symbols sampled: {len(syms)} ({[s[1] for s in syms]})")

    schema = pq.read_schema(FEAT).names
    not_in_file = [f for f in feats if f not in schema]  # screen merges these from interim/features
    print(f"features absent from features.parquet (P2 skipped): {not_in_file}")
    feat_tbl = pq.read_table(FEAT, columns=["market", "ticker", "date"] +
                             [f for f in feats if f in schema] +
                             [f"lbl_o_mfe_{h}_3" for h in HS]).to_pandas()
    feat_tbl["date"] = pd.to_datetime(feat_tbl["date"])

    p1 = {f: 0.0 for f in feats}
    p1_fail = []
    p2 = {f: 0 for f in feats}
    p2_n = 0
    p3 = {R: [0, 0] for R in RS}  # [match, total]
    p3_ex = []
    p4 = {H: [0, 0] for H in HS}
    p4_fail = 0

    for mkt, sym, df in syms:
        o, h, l, c, v = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
        n = len(df)
        full, _ = build_features(o, h, l, c, v)
        dates = pd.to_datetime(df["date"]).to_numpy()
        sub_feat = feat_tbl[(feat_tbl["market"] == mkt) & (feat_tbl["ticker"] == sym)].set_index("date")

        # P1 truncation invariance
        for cf in CUTS:
            k = int(n * cf)
            fk, _ = build_features(o[:k], h[:k], l[:k], c[:k], v[:k])
            for f in feats:
                d = np.nanmax(np.abs(np.where(np.isnan(full[f].to_numpy()[:k]) & np.isnan(fk[f].to_numpy()),
                                              0.0, full[f].to_numpy()[:k] - fk[f].to_numpy()))) if k else 0.0
                if not np.isfinite(d):
                    d = float("inf") if not same(full[f].to_numpy()[:k], fk[f].to_numpy()) else 0.0
                p1[f] = max(p1[f], float(d))
                if not same(full[f].to_numpy()[:k], fk[f].to_numpy()):
                    p1_fail.append((mkt, sym, f, cf))

        # P2 stored artifact vs recomputation
        idx = pd.DatetimeIndex(dates)
        for f in feats:
            if len(sub_feat) and f in sub_feat.columns:
                stored = sub_feat[f].reindex(idx).to_numpy(np.float64)
                rec = full[f].to_numpy(np.float64)
                ok = same(rec.astype(np.float32), stored)
                p2[f] += 0 if ok else 1
        p2_n += n

        # P3 Target A: label dir vs causal state at t
        for R in RS:
            lp = f"{PROC}/interim/labels_a/market={mkt}/symbol={sym}.parquet"
            if not os.path.exists(lp):
                continue
            la = pq.read_table(lp, columns=["date", "R", "dir"]).to_pandas()
            la = la[la["R"] == R]
            if not len(la):
                continue
            st = causal_dir(h, l, c, R)
            pos = np.searchsorted(dates, la["date"].to_numpy())
            p3[R][1] += len(la)
            m = int(np.sum(st[pos] == la["dir"].to_numpy()))
            p3[R][0] += m
            if m < len(la) and len(p3_ex) < 10:
                bad = np.flatnonzero(st[pos] != la["dir"].to_numpy())[:2]
                p3_ex.append({"sym": f"{mkt}/{sym}", "R": R, "n_bad": int(len(la) - m),
                              "examples": [{"date": str(pd.Timestamp(la['date'].iloc[i]).date()),
                                            "label_dir": int(la['dir'].iloc[i]), "causal_state": int(st[pos][i])}
                                           for i in bad]})

        # P4 Target B definition
        lab = symbol_labels(o, h, l, c)
        for H in HS:
            col = f"lbl_o_mfe_{H}_3"
            if col not in sub_feat.columns:
                continue
            stored = sub_feat[col].reindex(idx).to_numpy(np.float64)
            rec = lab[f"lbl_o_mfe_{H}_3"].astype(np.float64)
            ok = ~np.isnan(stored) & ~np.isnan(rec)
            p4[H][1] += int(ok.sum())
            p4[H][0] += int(np.sum(stored[ok] == rec[ok]))

    res = {
        "features_tested": feats,
        "top3_per_target": per_target,
        "symbols": [f"{m}/{s}" for m, s, _ in syms],
        "cuts": list(CUTS),
        "P1_truncation_max_abs_diff": p1,
        "P1_failures": p1_fail[:20],
        "P1_n_failures": len(p1_fail),
        "P2_stored_mismatch_symbols_by_feature": p2,
        "P2_rows_checked": p2_n,
        "P3_A_dir_match": {f"R{R}": {"match": v[0], "total": v[1]} for R, v in p3.items()},
        "P3_examples_mismatch": p3_ex,
        "P4_B_label_match": {f"H{H}": {"match": v[0], "total": v[1]} for H, v in p4.items()},
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, default=str)
    print(json.dumps({k: res[k] for k in ("P1_n_failures", "P1_truncation_max_abs_diff",
                                          "P2_stored_mismatch_symbols_by_feature", "P2_rows_checked",
                                          "P3_A_dir_match", "P4_B_label_match")}, indent=1, default=str))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
