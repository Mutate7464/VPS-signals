"""Phase 2: strictly causal features + all three Gate-1 labels (A/B/C).

Features (all use data <= t): ret_{1,5,10,21}, vol_21, atr14/close, rsi14,
close/sma50-1, close/sma200-1, 52w position, dollar-volume z(63), gap,
vol ratio vol5/vol63.
Labels (config modeling.labels):
  A: triple-barrier ±barrier_atr, horizon horizon_bars → {-1,0,+1}
  B: 1 if mfe_atr >= tail_atr within tail_horizon_bars else 0
  C: velocity over velocity_horizon_bars (continuous)
"""
import glob, os, time
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
LB = CFG["modeling"]["labels"]
MINB = CFG["data"]["min_history_bars"]
OUT = f"{PROC}/features_labels.parquet"
CKPT = f"{PROC}/_phase2_ckpt.parquet"
FEATS = ["ret_1", "ret_5", "ret_10", "ret_21", "vol_21", "atr_ratio", "rsi14",
         "sma50_ratio", "sma200_ratio", "pos_52w", "dv_z63", "gap", "vol_ratio"]

def rsi(c, n=14):
    d = np.diff(c, prepend=c[0])
    up = np.where(d > 0, d, 0.0); dn = np.where(d < 0, -d, 0.0)
    au = pd.Series(up).ewm(alpha=1/n, min_periods=n).mean().to_numpy()
    ad = pd.Series(dn).ewm(alpha=1/n, min_periods=n).mean().to_numpy()
    return 100 - 100 / (1 + au / np.maximum(ad, 1e-9))

def wilder_atr(h, l, c, n=14):
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    a = tr.copy()
    for i in range(1, len(tr)):
        a[i] = (a[i-1] * (n-1) + tr[i]) / n
    return a

def labels(h, l, c, atr, n):
    """A: triple barrier ±1.5 ATR within H (first touch wins); B: mfe>=3ATR within 5; C: velocity H10."""
    H = LB["horizon_bars"]; k = LB["barrier_atr"]
    kU = c + k * atr; kL = c - k * atr
    labA = np.zeros(n, np.int8)          # 0 = time barrier, no touch
    done = np.zeros(n, bool)
    for j in range(1, H + 1):
        fh = np.full(n, np.nan, np.float32); fh[:n-j] = h[j:]
        fl = np.full(n, np.nan, np.float32); fl[:n-j] = l[j:]
        newU = (~done) & ~np.isnan(fh) & (fh >= kU)
        newL = (~done) & ~np.isnan(fl) & (fl <= kL)
        both = newU & newL               # same bar touches both: nearer barrier wins
        labA[newU & ~newL] = 1
        labA[newL & ~newU] = -1
        labA[both] = np.where((fh[both] - c[both]) <= (c[both] - fl[both]), 1, -1)
        done |= newU | newL
    # label B
    labB = np.zeros(n, np.int8); HB = LB["tail_horizon_bars"]; mfeB = np.full(n, np.nan, np.float32)
    for j in range(1, HB + 1):
        fh = np.full(n, np.nan, np.float32); fh[:n-j] = h[j:]
        mfeB = np.where(np.isnan(mfeB) | (fh > mfeB), fh, mfeB)
    labB = (mfeB >= c + LB["tail_atr"] * atr).astype(np.int8)
    labB[np.isnan(mfeB)] = 0
    # label C
    Hc = LB["velocity_horizon_bars"]
    vel = np.full(n, np.nan, np.float32)
    vel[:n-Hc] = (c[Hc:] - c[:n-Hc]) / np.maximum(atr[:n-Hc], 1e-6) / np.sqrt(Hc)
    return labA, labB, vel

def main():
    t0 = time.time()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    rows = []
    for i, f in enumerate(files):
        sym = os.path.basename(f)[7:-8]; mkt = os.path.basename(os.path.dirname(f))[7:]
        df = pq.read_table(f).to_pandas().sort_values("date").reset_index(drop=True)
        if len(df) < MINB + LB["horizon_bars"] or not df["ok"].all():
            df = df[df["ok"]].reset_index(drop=True)
            if len(df) < MINB + LB["horizon_bars"]:
                continue
        c = df["close"].to_numpy(np.float32); h = df["high"].to_numpy(np.float32)
        l = df["low"].to_numpy(np.float32); v = df["volume"].to_numpy(np.float32)
        atr = wilder_atr(h, l, c)
        r = pd.Series(c).pct_change()
        dv = pd.Series(df["dollar_volume"].to_numpy(np.float32))
        F = pd.DataFrame({
            "ret_1": r, "ret_5": pd.Series(c).pct_change(5),
            "ret_10": pd.Series(c).pct_change(10), "ret_21": pd.Series(c).pct_change(21),
            "vol_21": r.rolling(21).std(), "atr_ratio": atr / c, "rsi14": rsi(c),
            "sma50_ratio": pd.Series(c).rolling(50).mean().to_numpy() / c - 1,
            "sma200_ratio": pd.Series(c).rolling(200).mean().to_numpy() / c - 1,
            "pos_52w": (c - pd.Series(c).rolling(252).min().to_numpy()) /
                       np.maximum(pd.Series(c).rolling(252).max().to_numpy() -
                                  pd.Series(c).rolling(252).min().to_numpy(), 1e-9),
            "dv_z63": ((dv - dv.rolling(63).mean()) / dv.rolling(63).std()).to_numpy(),
            "gap": df["open"].to_numpy(np.float32) / np.roll(c, 1) - 1,
            "vol_ratio": pd.Series(v).rolling(5).mean().to_numpy() /
                         pd.Series(v).rolling(63).mean().to_numpy(),
        }, dtype=np.float32).to_numpy(np.float32)
        labA, labB, vel = labels(h, l, c, atr, len(c))
        n = len(c)
        out = pd.DataFrame(F[:n], columns=FEATS)
        out.insert(0, "date", df["date"].to_numpy())
        out.insert(0, "ticker", sym); out.insert(0, "market", mkt)
        out["labelA"] = labA; out["labelB"] = labB; out["labelC"] = vel
        out = out.iloc[:-LB["horizon_bars"]]          # drop rows with incomplete label windows
        out = out.iloc[200:]                          # warmup (sma200/52w)
        rows.append(out)
        if (i + 1) % 200 == 0:
            pd.concat(rows, ignore_index=True).to_parquet(CKPT, index=False)
            print(f"{i+1}/{len(files)} {time.time()-t0:.0f}s")
    res = pd.concat(rows, ignore_index=True)
    res.to_parquet(OUT, index=False)
    print(f"done {time.time()-t0:.0f}s rows={len(res):,} -> {OUT}")

if __name__ == "__main__":
    main()
