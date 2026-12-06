"""Phase 0: audit raw OHLCV and materialize processed store.

Usage: .venv/bin/python src/phase0_audit.py
Reads config/settings.yaml. Raw data untouched; writes derived copy.
"""
import glob, os, time
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
RAW = os.path.expanduser(CFG["paths"]["raw_data_dir"])
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
LOGS = os.path.expanduser(CFG["paths"]["logs_dir"])
os.makedirs(PROC, exist_ok=True)

def audit_symbol(df: pd.DataFrame) -> dict:
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)
    dates = pd.to_datetime(df["date"])
    d = dates.astype("int64") // 86400
    gaps = np.diff(d.values)
    # missing bars: weekday gaps > 1 business day (gap>3 days over weekend/holiday ok)
    gap_events = int((gaps > 4).sum()) if n > 1 else 0
    ret = df["close"].pct_change().abs()
    zero_vol = int((df["volume"] <= 0).sum())
    zero_px = int((df["close"] <= 0).sum())
    bad_ohlc = int((df["high"] < df["low"]).sum())
    big_gap = int((ret > 0.5).sum())
    dv = (df["close"] * df["volume"]).astype("float32")
    return dict(
        n_rows=n, date_min=str(df["date"].min()), date_max=str(df["date"].max()),
        max_gap_days=int(gaps.max()) if n > 1 else 0, gap_events=gap_events,
        zero_vol=zero_vol, zero_px=zero_px, bad_ohlc=bad_ohlc,
        big_gap=big_gap,
        med_dollar_vol=float(np.median(dv)), p10_dollar_vol=float(np.quantile(dv, .1)),
        dup_dates=int(df["date"].duplicated().sum()),
    )

def main():
    t0 = time.time()
    files = sorted(glob.glob(f"{RAW}/market=*/symbol=*.parquet"))
    print(f"raw files: {len(files)}")
    audits, n_ok = [], 0
    for i, f in enumerate(files):
        sym = os.path.basename(f)[len("symbol="):-len(".parquet")]
        market = os.path.basename(os.path.dirname(f))[len("market="):]
        df = pq.read_table(f).to_pandas()
        a = audit_symbol(df)
        a.update(ticker=sym, market=market)
        audits.append(a)
        # cleaned derived copy (raw untouched)
        df = df.sort_values("date").drop_duplicates("date")
        df["dollar_volume"] = (df["close"] * df["volume"]).astype("float32")
        df["ok"] = ~((df["volume"] <= 0) | (df["close"] <= 0) | (df["high"] < df["low"]))
        for c in ["open", "high", "low", "close", "average", "volume"]:
            df[c] = df[c].astype("float32")
        out = f"{PROC}/market={market}/symbol={sym}.parquet"
        os.makedirs(os.path.dirname(out), exist_ok=True)
        pq.write_table(pa.Table.from_pandas(df, preserve_index=False), out, compression="zstd")
        if a["n_rows"] >= CFG["data"]["min_history_bars"]:
            n_ok += 1
        if (i + 1) % 200 == 0:
            print(f"  {i+1}/{len(files)} files, {time.time()-t0:.0f}s")
    aud = pd.DataFrame(audits)
    pq.write_table(pa.Table.from_pandas(aud, preserve_index=False),
                   f"{PROC}/audit_summary.parquet")
    aud.to_csv(f"{ROOT}/reports/phase0_audit_summary.csv", index=False)
    print(f"done {len(files)} symbols in {time.time()-t0:.0f}s; usable(>={CFG['data']['min_history_bars']} bars): {n_ok}")
    print(aud[["market", "n_rows", "date_min", "date_max", "zero_vol", "big_gap", "bad_ohlc"]]
          .groupby("market").agg({"n_rows": ["count", "median"], "date_min": "min",
                                  "date_max": "max", "zero_vol": "sum", "big_gap": "sum",
                                  "bad_ohlc": "sum"}))

if __name__ == "__main__":
    main()
