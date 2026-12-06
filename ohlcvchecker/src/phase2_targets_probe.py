"""Phase-2 target probe: 70/90/120-day windows.

For the Phase-2 target list we need, at the 70/90/120-bar windows:
  1. high/low leg stats (pivot R = (W-1)/2 = 35/45/60)
  2. forward MFE/MAE at H = 70/90/120, unconditional + per zone class
  3. zone classes at the 20% proximity band, split:
       top turn (zone=+2), bottom turn (zone=-2),
       middle up (zone=+1), middle down (zone=-1), chop (0)
  4. the MFE/MAE barrier frontier (hit rates + clean U/floor combos)

Streams per symbol; aggregates only (no big store written).
Output: data/processed/viz_prep/phase2_targets_probe.json  (+ prints)
Run: ./.venv/bin/python src/phase2_targets_probe.py
"""
import glob, json, os, sys, time
import numpy as np, pandas as pd, pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
from phase1_metrics import atr14, fwd_window_metrics, swing_legs_for_symbol, zone_series

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
OUT = f"{PROC}/viz_prep/phase2_targets_probe.json"
MINB = 250
H_LIST = [70, 90, 120]
R_LIST = [35, 45, 60]          # pivot window (2R+1) = 71 / 91 / 121 bars ~ the 70/90/120-day windows
BAND = 0.20                    # 20% turning band
U_SET = [2, 3, 5, 8, 12]       # MFE barrier levels (ATR)
FLOORS = [1.0, 1.5, 2.0, 3.0]  # MAE floors (ATR)
QLEV = [0.10, 0.25, 0.50, 0.75, 0.90]
CLASSES = {2: "top_turn20", -2: "bot_turn20", 1: "mid_up", -1: "mid_down", 0: "chop"}
PER_SYM_CAP = 300


def qlist(a):
    a = a[np.isfinite(a)]
    if a.size == 0:
        return [None] * len(QLEV)
    return [round(float(x), 5) for x in np.quantile(a, QLEV)]


def main():
    t0 = time.time()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    htmlist = {H: {"n": 0, "hit": {float(u): 0 for u in U_SET},
                   "clean": {f"{u}|{l}": 0 for u in U_SET for l in FLOORS}} for H in H_LIST}
    samp = {H: [] for H in H_LIST}                       # (mfe_atr, mae_atr, mae_bpeak, ret_pct, dur_peak)
    cls = {H: {c: [] for c in CLASSES} for H in H_LIST}  # per (H,class) sample of [mfe_atr,mae_atr,mae_bpeak,ret,pct_dur]
    legs = {R: {"dur": [], "cd": [], "pct": [], "atr": [], "vel": [], "eff": [], "year": [], "n": 0}
            for R in R_LIST}
    rng = np.random.default_rng(20261123)
    for i, f in enumerate(files):
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        df = pq.read_table(f, columns=["date", "open", "high", "low", "close", "volume", "ok"]).to_pandas()
        df = df[df.ok == True]  # noqa: E712
        df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)].sort_values("date").reset_index(drop=True)
        n = len(df)
        if n < MINB:
            continue
        o, h, l, c, v = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
        atr = atr14(h, l, c)
        dates = df["date"].to_numpy()
        ones = np.ones(n)
        # --- legs at the 70/90/120 windows ---
        for R in R_LIST:
            for leg in swing_legs_for_symbol(h, l, c, atr, R_list=(R,)):
                i0, i1 = leg["i_start"], leg["i_end"]
                G = legs[R]
                G["n"] += 1
                G["dur"].append(leg["dur_bars"])
                G["cd"].append((dates[i1] - dates[i0]) / np.timedelta64(1, "D"))
                G["pct"].append(abs(leg["pct_chg"]))
                G["atr"].append(abs(leg["atr_chg"]))
                G["vel"].append(abs(leg["vel_atr"]))
                G["eff"].append(leg["path_eff"])
                G["year"].append(str(pd.Timestamp(dates[i1]).year))
        # --- zone at 20% band (causal, R=3 confirmation) ---
        zone, _prox = zone_series(h, l, c, R=3, band=BAND, trail=20)
        # --- forward MFE/MAE at 70/90/120 ---
        for H in H_LIST:
            m = fwd_window_metrics(o, h, l, c, v, atr, H, ones, ones)
            mfe = m["mfe_atr"]; mae = m["mae_atr"]; mbp = m["mae_before_peak_atr"]
            ret = m["ret_pct"]; dp = m["dur_peak"]
            nv = len(mfe)
            d = htmlist[H]
            d["n"] += nv
            for u in U_SET:
                d["hit"][float(u)] += int(np.sum(mfe >= u))
                for lf in FLOORS:
                    d["clean"][f"{u}|{lf}"] += int(np.sum((mfe >= u) & (mae >= -lf)))
            idx = np.arange(0, nv, max(1, nv // PER_SYM_CAP))
            zz = zone[:nv][idx]
            arr = np.column_stack([mfe[idx], mae[idx], mbp[idx], ret[idx], dp[idx]])
            samp[H].append(arr)
            for cv in CLASSES:
                m2 = zz == cv
                if m2.any():
                    cls[H][cv].append(arr[m2])
        if (i + 1) % 200 == 0:
            print(f"{i+1}/{len(files)} {time.time()-t0:.0f}s", flush=True)
    # --- aggregate ---
    out = {"H": H_LIST, "R": R_LIST, "band": BAND, "classes": CLASSES,
           "uncond": {}, "zone20": {}, "frontier": {}, "legs": {}}
    for H in H_LIST:
        A = np.vstack(samp[H])
        out["uncond"][str(H)] = {
            "n_sample": int(len(A)),
            "mfe_atr": qlist(A[:, 0]), "mae_atr": qlist(A[:, 1]), "mae_bpeak_atr": qlist(A[:, 2]),
            "ret_pct": qlist(A[:, 3] * 100), "dur_peak": qlist(A[:, 4]),
            "hit_frac": {str(u): round(htmlist[H]["hit"][float(u)] / htmlist[H]["n"], 5) for u in U_SET},
            "n_full": int(htmlist[H]["n"]),
        }
        zz = {}
        for cv, name in CLASSES.items():
            parts = cls[H][cv]
            B = np.vstack(parts) if parts else np.empty((0, 5))
            zz[name] = {"n_sample": int(len(B)),
                        "mfe_atr": qlist(B[:, 0]) if len(B) else [None]*5,
                        "mae_atr": qlist(B[:, 1]) if len(B) else [None]*5,
                        "mae_bpeak_atr": qlist(B[:, 2]) if len(B) else [None]*5,
                        "ret_pct": qlist(B[:, 3]*100) if len(B) else [None]*5}
        out["zone20"][str(H)] = zz
        n_full = htmlist[H]["n"]
        out["frontier"][str(H)] = {
            "hit_frac": {str(u): round(htmlist[H]["hit"][float(u)] / n_full, 5) for u in U_SET},
            "clean": {k: round(val / n_full, 5) for k, val in htmlist[H]["clean"].items()},
            "clean_evyr": {k: round(val / n_full * n_full / 20, 0) for k, val in htmlist[H]["clean"].items()},
        }
    for R in R_LIST:
        G = legs[R]
        if G["n"] == 0:
            continue
        dur = np.array(G["dur"]); cd = np.array(G["cd"])
        yr = pd.Series(G["year"])
        yc = yr.value_counts()
        full = [y for y in yc.index if y not in ("2006", "2026")]
        out["legs"][str(R)] = {
            "window": 2 * R + 1, "n": G["n"], "legs_per_yr": round(G["n"] / 20.0),
            "dur_med": float(np.median(dur)), "dur_mean": float(dur.mean()),
            "cd_med": float(np.median(cd)), "cd_mean": float(cd.mean()),
            "pct_med": float(np.median(G["pct"])), "atr_med": float(np.median(G["atr"])),
            "vel_atr_med": float(np.median(G["vel"])), "eff_med": float(np.median(G["eff"])),
            "min_full_year": (min(full, key=lambda y: yc[y]) if full else None),
            "min_year_legs": (int(yc[min(full, key=lambda y: yc[y])]) if full else None),
        }
    json.dump(out, open(OUT, "w"), separators=(",", ":"))
    print("wrote", OUT, os.path.getsize(OUT), "bytes", f"{time.time()-t0:.0f}s")
    # console summary
    print("\nLEGS @ 70/90/120 windows")
    for R in R_LIST:
        s = out["legs"].get(str(R))
        if s:
            print(f"  R={R} (win {s['window']}): n={s['n']:,} legs/yr={s['legs_per_yr']:,} dur_med={s['dur_med']:.0f}b/{s['cd_med']:.0f}d "
                  f"|%|={s['pct_med']:.1f} |ATR|={s['atr_med']:.2f} vel={s['vel_atr_med']:.2f} eff={s['eff_med']:.2f} thin={s['min_year_legs']} ({s['min_full_year']})")
    for H in H_LIST:
        u = out["uncond"][str(H)]
        print(f"\nH={H} uncond (n={u['n_full']:,}): MFE_atr {u['mfe_atr']} MAE_atr {u['mae_atr']} ret% {u['ret_pct']}")
        for name in CLASSES.values():
            z = out["zone20"][str(H)][name]
            print(f"   {name:12s} n_s={z['n_sample']:>7,} MFE {z['mfe_atr'][2]} MAE {z['mae_atr'][2]} ret% {z['ret_pct'][2]}")


if __name__ == "__main__":
    main()
