"""A/B test on |daily return| > 50% events, and event table for a potential target.

Event classes (priority order, for each bar t with |ret_t| > 50%, ret = close_t/close_{t-1} - 1):
  penny        prev close < 1.00                       (tick / penny-price artefact)
  split_like   close_t/close_{t-1} within 3% of a split or reverse-split ratio
  spike        close_{t+k}/close_{t-1} in [0.7, 1.3] for some k in 1..3  (prints that revert)
  real_candidate  none of the above (possible genuine gap / news move)

A/B arms, evaluated on Target C labels (close entry, H = 90, both marginal and by ladder):
  A  all windows                                   (current labels)
  B  drop windows (t+1..t+H) containing a penny/split_like/spike event   (artefact quarantine)
  C  drop windows containing ANY >50% event        (strict quarantine)
Outcome metrics: P(MFE >= U) for U in {3, 8, 12} ATR, mean MFE (ATR), P(barrier hit) U3/F1.0 ...
plus per-arm row counts. Usage: .venv/bin/python scripts/event_ab_test.py
"""
import glob
import os
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
sys.path.insert(0, f"{ROOT}/src")
from phase1_metrics import atr14  # noqa: E402

PROC = f"{ROOT}/data/processed"
LAB = f"{PROC}/interim/labels_c"
ZONE = f"{PROC}/interim/zone_entry_h70120"
OUT_EVENTS = f"{PROC}/jump_events.parquet"
OUT_MD = f"{ROOT}/reports/02_jump_events_ab.md"
OUT_CSV = f"{ROOT}/reports/02_jump_ab.csv"
H = 90
SPLIT_RATIOS = np.array([1/2, 1/3, 1/4, 1/5, 1/8, 1/10, 1/20, 2, 3, 4, 5, 10, 20], float)
ARTIFACT = {"penny", "split_like", "spike"}


def classify(close, prev_close, ret):
    n = len(close)
    cls = np.array(["real_candidate"] * n, dtype=object)
    ratio = close / prev_close
    rev = np.zeros(n, bool)
    for k in (1, 2, 3):
        idx = np.arange(n)
        ok = idx - 1 >= 0
        fut = np.full(n, np.nan)
        fut[: n - k] = close[k:]
        rel = fut / prev_close
        rev |= (rel >= 0.7) & (rel <= 1.3)
    split = np.zeros(n, bool)
    for r in SPLIT_RATIOS:
        split |= np.abs(ratio / r - 1) < 0.03
    evt = np.abs(ret) > 0.5
    cls[evt & rev] = "spike"
    cls[evt & split] = "split_like"
    cls[evt & (prev_close < 1.0)] = "penny"
    return cls, evt


def main():
    rows, events = [], []
    for f in sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet")):
        mkt = f.split("market=")[1].split("/")[0]
        sym = f.split("symbol=")[1][:-8]
        df = pq.read_table(f, columns=["date", "open", "high", "low", "close", "ok"]).to_pandas()
        df = df[df["ok"] == True]  # noqa: E712
        df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)].sort_values("date").reset_index(drop=True)
        n = len(df)
        if n < 250:
            continue
        c = df["close"].to_numpy(float)
        prev = np.concatenate([[np.nan], c[:-1]])
        ret = c / prev - 1
        cls, evt = classify(c, prev, ret)
        dates = pd.to_datetime(df["date"]).to_numpy()
        for i in np.where(evt)[0]:
            events.append((mkt, sym, dates[i], prev[i], c[i], ret[i], c[i] / prev[i], cls[i]))
        # forward-window contamination for H: any event in bars i+1..i+H
        art = np.isin(cls, list(ARTIFACT)) & evt
        anyev = evt
        cs_art = np.concatenate([[0], np.cumsum(art)])
        cs_any = np.concatenate([[0], np.cumsum(anyev)])
        t = np.arange(n - H)  # entries with full window
        win_art = cs_art[t + H + 1] - cs_art[t + 1]
        win_any = cs_any[t + H + 1] - cs_any[t + 1]
        # labels + zone (continuous MFE) aligned by date
        lp = f"{LAB}/market={mkt}/symbol={sym}.parquet"
        zp = f"{ZONE}/{mkt}_{sym}.parquet"
        if not (os.path.exists(lp) and os.path.exists(zp)):
            continue
        L = pq.read_table(lp, columns=["date", f"lbl_c_mfe_{H}_3", f"lbl_c_mfe_{H}_8", f"lbl_c_mfe_{H}_12",
                                       f"lbl_c_hit_{H}_3", f"lbl_c_hit_{H}_8"]).to_pandas()
        Z = pq.read_table(zp, columns=["date", f"mfe_c{H}"]).to_pandas()
        if len(L) != n:
            continue
        L["date"] = pd.to_datetime(L["date"])
        Z["date"] = pd.to_datetime(Z["date"])
        M = L.merge(Z, on="date", how="left")  # same length and order as labels (t = 0..n-1)
        if len(M) != n or M[f"mfe_c{H}"].isna().sum() > H:
            continue
        keep_t = np.arange(n - H)
        sel = M.iloc[: n - H].copy()
        sel["t"] = keep_t
        sel["win_art"] = win_art[sel["t"].to_numpy()]
        sel["win_any"] = win_any[sel["t"].to_numpy()]
        sel["mkt"], sel["sym"] = mkt, sym
        sel["is_event"] = evt[sel["t"].to_numpy()]
        sel["ret_t"] = ret[sel["t"].to_numpy()]
        # MFE normalised by PRE-event ATR (t-1): removes the ATR jump on event bars
        hh = df["high"].to_numpy(float)
        fwd_max = np.lib.stride_tricks.sliding_window_view(hh[1:], H)[: n - H].max(1)
        atr_full = atr14(df["high"].to_numpy(float), df["low"].to_numpy(float), c)
        atr_prev = np.concatenate([[np.nan], atr_full[:-1]])
        with np.errstate(divide="ignore", invalid="ignore"):
            mfe_pre_all = (fwd_max - c[: n - H]) / atr_prev[: n - H]
        sel["mfe_pre"] = mfe_pre_all[sel["t"].to_numpy()]
        sel["mfe_pre"] = sel["mfe_pre"].replace([np.inf, -np.inf], np.nan)  # zero-ATR rows
        sel["ev_cls"] = cls[sel["t"].to_numpy()]
        rows.append(sel[["mkt", "sym", "date", "win_art", "win_any", "is_event", "ev_cls", "ret_t",
                         f"lbl_c_mfe_{H}_3", f"lbl_c_mfe_{H}_8", f"lbl_c_mfe_{H}_12",
                         f"lbl_c_hit_{H}_3", f"lbl_c_hit_{H}_8", f"mfe_c{H}", "mfe_pre"]])
    E = pd.DataFrame(events, columns=["market", "ticker", "date", "prev_close", "close", "ret", "ratio", "cls"])
    os.makedirs(os.path.dirname(OUT_EVENTS), exist_ok=True)
    pq.write_table(pa.Table.from_pandas(E, preserve_index=False), OUT_EVENTS, compression="zstd")
    R = pd.concat(rows, ignore_index=True)
    arms = {
        "A_all": np.ones(len(R), bool),
        "B_quarantine_artifacts": R["win_art"].to_numpy() == 0,
        "C_exclude_all_50pct": R["win_any"].to_numpy() == 0,
    }
    cols = {"n": None, "P_MFE>=3": f"lbl_c_mfe_{H}_3", "P_MFE>=8": f"lbl_c_mfe_{H}_8",
            "P_MFE>=12": f"lbl_c_mfe_{H}_12", "P_hit_U3F1": f"lbl_c_hit_{H}_3", "P_hit_U8F2": f"lbl_c_hit_{H}_8",
            "mean_MFE_ATR": "mfe_pre"}
    out = []
    for name, m in arms.items():
        s = R.loc[m]
        rec = {"arm": name, "n": int(len(s))}
        for k, col in cols.items():
            if col is None:
                continue
            rec[k] = float(s[col].mean()) if k != "mean_MFE_ATR" else float(s[col].mean())
        out.append(rec)
    A = pd.DataFrame(out)
    A.to_csv(OUT_CSV, index=False)
    # event-level: forward profile of real_candidate events (entry at close, H=90)
    ev_real = R[(R["is_event"]) & (R["ev_cls"] == "real_candidate")]
    base = R[~R["is_event"]]
    ev_up = ev_real[ev_real["ret_t"] > 0]
    ev_dn = ev_real[ev_real["ret_t"] < 0]
    ev_up100 = ev_up[ev_up["ret_t"] > 1.0]
    groups = {"real_candidate, up >50%": ev_up, "real_candidate, down >50%": ev_dn,
              "real_candidate, up >100%": ev_up100,
              "causal set: >50% not penny/split (incl. spikes)": R[(R["is_event"]) & (R["ev_cls"].isin(["real_candidate", "spike"]))],
              "all other bars": base}

    def stats(g):
        p3 = g[f"lbl_c_mfe_{H}_3"].mean()
        pre = g["mfe_pre"].replace([np.inf, -np.inf], np.nan).dropna()
        return {"n": len(g), "P_MFE>=3": p3,
                "SE_P>=3": float(np.sqrt(p3 * (1 - p3) / max(len(g), 1))),
                "P_MFE>=8": g[f"lbl_c_mfe_{H}_8"].mean(),
                "median_MFE_ATR": g["mfe_pre"].median(),
                "P_preATR>=3": (pre >= 3).mean()}

    prof = pd.DataFrame([{"group": k, **stats(v)} for k, v in groups.items()])
    prof.to_csv(f"{ROOT}/reports/02_jump_profile.csv", index=False)
    counts = E.groupby("cls").size().rename("events")
    by_year = E.assign(year=pd.to_datetime(E["date"]).dt.year).groupby(["year", "cls"]).size().unstack(fill_value=0)
    lines = []
    lines.append("# >50% daily move: classification and A/B test (H=90, close entry)\n")
    lines.append(f"Events |ret| > 50%: {len(E)} across {E['ticker'].nunique()} symbols.\n")
    lines.append("## Classes\n\n" + counts.to_frame().to_markdown() + "\n")
    lines.append("## A/B: Target C outcome by quarantine arm\n\n" + A.to_markdown(index=False, floatfmt=".4f") + "\n")
    lines.append("## Forward profile: real-candidate events vs other bars\n\n" + prof.to_markdown(index=False, floatfmt=".4f") + "\n")
    lines.append("## Events by year and class\n\n" + by_year.to_markdown() + "\n")
    top = E[E["cls"] == "real_candidate"].sort_values("ret", ascending=False).head(15)
    lines.append("## Largest real-candidate events (up)\n\n" + top.to_markdown(index=False, floatfmt=".3f") + "\n")
    with open(OUT_MD, "w") as fh:
        fh.write("\n".join(lines))
    print(A.to_string(index=False))
    print(prof.to_string(index=False))
    print(counts.to_string())


if __name__ == "__main__":
    main()
