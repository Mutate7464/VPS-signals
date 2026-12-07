"""Reconcile the |daily return| > 50% universe across the processed store and features.parquet.

Counts (a) rows where close-to-close |ret| > 0.5 on the processed ohlcv store, with and
without the ok flag and positive-OHLC filter, (b) the same on features.parquet ret1, and
(c) unique tickers behind the (market, ticker) pairs. Writes reports/02_jump_universe_reconcile.csv.
Usage: .venv/bin/python scripts/reconcile_jump_universe.py
"""
import glob
import os
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "reports" / "02_jump_universe_reconcile.csv"
rows = []
for p in sorted(glob.glob(str(PROC / "market=*" / "symbol=*.parquet"))):
    mkt = p.split("market=")[1].split("/")[0]
    tkr = os.path.basename(p)[len("symbol="):-len(".parquet")]
    cols = pq.ParquetFile(p).schema_arrow.names
    use = [c for c in ["date", "open", "high", "low", "close", "ok"] if c in cols]
    df = pq.read_table(p, columns=use).to_pandas().sort_values("date").reset_index(drop=True)
    ret = df["close"].pct_change()
    jump = ret.abs() > 0.5
    ok = df["ok"].astype(bool) if "ok" in df else pd.Series(True, index=df.index)
    pos = (df[["open", "high", "low", "close"]] > 0).all(axis=1)
    both_ok = ok & ok.shift(1, fill_value=False)
    rows.append({"market": mkt, "ticker": tkr, "bars": len(df),
                 "jump_all": int(jump.sum()),
                 "jump_ok_pos": int((jump & both_ok & pos).sum())})
out = pd.DataFrame(rows)
f = pq.read_table(PROC / "features.parquet", columns=["market", "ticker", "date", "ret1"]).to_pandas()
fj = f[f["ret1"].abs() > 0.5].groupby(["market", "ticker"]).size().rename("jump_features").reset_index()
out = out.merge(fj, on=["market", "ticker"], how="left").fillna({"jump_features": 0})
out.to_csv(OUT, index=False)
print(f"symbols={len(out)} unique_tickers={out['ticker'].nunique()}")
print(f"jump bars all={out.jump_all.sum()} symbols={(out.jump_all>0).sum()}")
print(f"jump bars ok+pos={out.jump_ok_pos.sum()} symbols={(out.jump_ok_pos>0).sum()}")
print(f"jump bars features ret1={out.jump_features.sum()} symbols={(out.jump_features>0).sum()}")
sel = out[out.jump_features > 0]
print(f"features-jump symbols: market-ticker={len(sel)} unique tickers={sel.ticker.nunique()}")
print(f"wrote {OUT}")
