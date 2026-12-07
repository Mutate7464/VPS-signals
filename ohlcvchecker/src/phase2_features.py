"""Phase 2 WI-06: causal, scale-free feature engine (families x windows) + 20-symbol pilot.

Windows: [3,5,8,13,21,34,45,55,89,144,233] (human-revised scale set 34/45/55; 250 retired).
Every feature uses bars <= t only (trailing rolling / ewm / shift(k>=0)), is normalised by
ATR, %, a ratio, or is a bounded oscillator, and is float32 with NaN during warm-up.
Rows follow the labels_c convention: ok==True, positive OHLC, date-sorted.

Families (per window unless noted):
  sma_ratio, ema_ratio, sma_slope5, hma_slope (ATR units), natr (TR mean / close),
  yz (Yang-Zhang vol), don_pos (position in W-bar range), don_width (range / ATR),
  roc, rsi (Wilder, 0-100), rvol (volume / SMA volume), cmf, mfi, amihud_log10,
  heat (drawdown from W-bar high, ATR units).
  Trailing percentile ranks: natr and rvol at windows 21/55/144 (rank over the same window).
  Window-free bar structure: ret1, close_loc, range_atr, gap_atr.
Deviation from Opus WI-06 family list: KAMA dropped (adaptive smoothing not in pandas and
low marginal value vs HMA/EMA); heat is the trailing W-bar drawdown, not a pivot-anchored one.
These are noted in the manifest.

Usage:
  .venv/bin/python src/phase2_features.py --pilot 20      # 10 USD + 10 CAD, writes pilot parts
  .venv/bin/python src/phase2_features.py                 # full run (WI-08), resumable
"""
import argparse
import glob
import os
import resource
import sys
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

sys.path.insert(0, os.path.dirname(__file__))
from phase1_metrics import yang_zhang  # noqa: E402

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
CFG = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
PROC = os.path.expanduser(CFG["paths"]["processed_dir"])
MINB = CFG["data"]["min_history_bars"]
WINDOWS = [3, 5, 8, 13, 21, 34, 45, 55, 89, 144, 233]
RANK_WINDOWS = [21, 55, 144]
PILOT_DIR = f"{PROC}/interim/features_pilot"
FULL_DIR = f"{PROC}/interim/features"
MANIFEST = f"{PROC}/interim/feature_manifest.yaml"


def _wma(x, W):
    """Causal weighted moving average (linear weights 1..W, newest heaviest)."""
    w = np.arange(1, W + 1, dtype=np.float64)
    out = np.full(len(x), np.nan)
    if len(x) >= W:
        sw = np.lib.stride_tricks.sliding_window_view(x, W)
        out[W - 1:] = sw @ w / w.sum()
    return out


def _hma(c, W):
    half = max(1, W // 2)
    sq = max(1, int(round(np.sqrt(W))))
    raw = 2 * _wma(c, half) - _wma(c, W)
    return _wma(raw, sq)


def build_features(o, h, l, c, v, prev_c=None, prev_tp=None):
    """Return (dict name -> pd.Series float64, dict name -> (family, window, normaliser)).

    prev_c / prev_tp: prior-session close and typical price per bar, taken from the raw
    sequence (including ok=False bars). A one-step quantity then spans one real session even
    when flagged bars were dropped from the rows passed in. Default (None): the previous row.
    Window statistics always run on the rows passed in.
    """
    O, H, L, C, V = (pd.Series(np.asarray(x, np.float64)) for x in (o, h, l, c, v))
    prev_c = C.shift(1) if prev_c is None else pd.Series(np.asarray(prev_c, np.float64))
    tp_prev = ((H + L + C) / 3).shift(1) if prev_tp is None else pd.Series(np.asarray(prev_tp, np.float64))
    tr = pd.concat([H - L, (H - prev_c).abs(), (L - prev_c).abs()], axis=1).max(axis=1)
    tr.iloc[0] = (H - L).iloc[0]
    atr = tr.ewm(alpha=1 / 14, adjust=False).mean()
    atrn = atr.where(atr > 0)
    f, meta = {}, {}

    def put(name, s, family, win, norm):
        f[name] = s
        meta[name] = (family, win, norm)

    ret = C / prev_c - 1
    for W in WINDOWS:
        sma = C.rolling(W, min_periods=W).mean()
        ema = C.ewm(span=W, adjust=False, min_periods=W).mean()
        hma = pd.Series(_hma(C.to_numpy(), W))
        put(f"sma_ratio_{W}", C / sma - 1, "trend", W, "pct")
        put(f"ema_ratio_{W}", C / ema - 1, "trend", W, "pct")
        put(f"sma_slope5_{W}", sma / sma.shift(5) - 1, "trend", W, "pct")
        put(f"hma_slope_{W}", (hma - hma.shift(1)) / atrn, "trend", W, "atr")
        natr = tr.rolling(W, min_periods=W).mean() / C
        put(f"natr_{W}", natr, "volatility", W, "ratio")
        yz = pd.Series(yang_zhang(o, h, l, c, W, prev_c=prev_c.to_numpy()))
        put(f"yz_{W}", yz, "volatility", W, "log")
        hi = H.rolling(W, min_periods=W).max()
        lo = L.rolling(W, min_periods=W).min()
        put(f"don_pos_{W}", (C - lo) / (hi - lo).where(hi > lo), "location", W, "unit")
        put(f"don_width_{W}", (hi - lo) / atrn, "location", W, "atr")
        put(f"roc_{W}", C / C.shift(W) - 1, "momentum", W, "pct")
        d = C - prev_c
        up = d.clip(lower=0).ewm(alpha=1 / W, adjust=False, min_periods=W).mean()
        dn = (-d).clip(lower=0).ewm(alpha=1 / W, adjust=False, min_periods=W).mean()
        put(f"rsi_{W}", 100 * up / (up + dn).where((up + dn) > 0), "momentum", W, "0-100")
        vsma = V.rolling(W, min_periods=W).mean()
        put(f"rvol_{W}", V / vsma.where(vsma > 0), "volume", W, "ratio")
        mfm = ((C - L) - (H - C)) / (H - L).where(H > L)
        put(f"cmf_{W}", (mfm * V).rolling(W, min_periods=W).sum() / V.rolling(W, min_periods=W).sum().where(lambda s: s > 0),
            "volume", W, "unit")
        tp = (H + L + C) / 3
        mf = tp * V
        pos = mf.where(tp > tp_prev, 0.0).rolling(W, min_periods=W).sum()
        neg = mf.where(tp < tp_prev, 0.0).rolling(W, min_periods=W).sum()
        put(f"mfi_{W}", 100 * pos / (pos + neg).where((pos + neg) > 0), "volume", W, "0-100")
        amihud = (ret.abs() / (C * V).where((C * V) > 0)).rolling(W, min_periods=W).mean()
        put(f"amihud_log10_{W}", np.log10(amihud.where(amihud > 0)), "liquidity", W, "log")
        put(f"heat_{W}", (hi - C) / atrn, "heat", W, "atr")

    for base in ("natr", "rvol"):
        for R in RANK_WINDOWS:
            src = f[f"{base}_{R}"]
            put(f"{base}_{R}_rk{R}", src.rolling(R, min_periods=R).rank(pct=True), "rank", R, "pct-rank")

    put("ret1", ret, "bar", 1, "pct")
    put("close_loc", (C - L) / (H - L).where(H > L), "bar", 1, "unit")
    put("range_atr", (H - L) / atrn, "bar", 1, "atr")
    put("gap_atr", (O - prev_c).abs() / atrn, "bar", 1, "atr")
    return f, meta


def clean_frame(df):
    df = df[df["ok"] == True]  # noqa: E712
    df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
    return df.sort_values("date").reset_index(drop=True)


def kept_with_prev(df):
    """Kept rows plus raw-sequence prior-session close and typical price, aligned to the kept rows.

    Prior values come from the full raw sequence (ok=False bars included, non-positive prices set
    to NaN). Keep rule is clean_frame's (ok==True, positive OHLC). Returns (frame, prev_c, prev_tp).
    """
    raw = df.sort_values("date").reset_index(drop=True)
    rawpos = (raw[["open", "high", "low", "close"]] > 0).all(axis=1)
    rc = raw["close"].where(rawpos)
    tp = (raw["high"] + raw["low"] + raw["close"]) / 3
    prev_c = rc.shift(1).to_numpy()
    prev_tp = tp.where(rawpos).shift(1).to_numpy()
    keep = ((raw["ok"] == True) & rawpos).to_numpy()  # noqa: E712 (same rule as clean_frame)
    return raw.loc[keep].reset_index(drop=True), prev_c[keep], prev_tp[keep]


def symbol_features(df):
    """df: raw processed frame (date, open, high, low, close, volume, ok). Returns feature frame.

    One-step quantities (ret1, prior close in TR/ATR/gap/Yang-Zhang, RSI diff, MFI prior typical
    price) use the raw previous session, including ok=False bars (see kept_with_prev).
    Window statistics run on kept rows. Ref: ohlcv-data-hygiene step 2 (returns before any filter).
    """
    df, prev_c, prev_tp = kept_with_prev(df)
    n = len(df)
    if n < MINB:
        return None
    f, _ = build_features(df["open"], df["high"], df["low"], df["close"], df["volume"],
                          prev_c=prev_c, prev_tp=prev_tp)
    out = pd.DataFrame({k: v.to_numpy(np.float32) for k, v in f.items()})
    out.insert(0, "date", pd.to_datetime(df["date"]).to_numpy())
    return out


def manifest_entries():
    dummy = np.linspace(10, 20, 400)
    _, meta = build_features(dummy, dummy * 1.01, dummy * 0.99, dummy, np.full(400, 1e6))
    return meta


def write_manifest(meta):
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    doc = [{"name": k, "family": fam, "window": int(w), "normaliser": nm} for k, (fam, w, nm) in meta.items()]
    with open(MANIFEST + ".tmp", "w") as fh:
        yaml.safe_dump(doc, fh, sort_keys=False)
    os.replace(MANIFEST + ".tmp", MANIFEST)
    return doc


def run_pilot(n_per_market):
    os.makedirs(PILOT_DIR, exist_ok=True)
    picked = []
    for mkt in ("USD", "CAD"):
        files = sorted(glob.glob(f"{PROC}/market={mkt}/symbol=*.parquet"))
        got = 0
        for f in files:
            if got >= n_per_market:
                break
            df = pq.read_table(f).to_pandas()
            if len(clean_frame(df)) >= MINB:
                picked.append((mkt, f, df))
                got += 1
    t0 = time.time()
    lines = []
    for mkt, f, df in picked:
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        ts = time.time()
        out = symbol_features(df)
        if out is None:
            continue
        out.insert(0, "ticker", sym)
        out.insert(0, "market", mkt)
        dest = f"{PILOT_DIR}/market={mkt}/symbol={sym}.parquet"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        pq.write_table(pa.Table.from_pandas(out, preserve_index=False), dest + ".tmp", compression="zstd")
        os.replace(dest + ".tmp", dest)
        lines.append(f"{mkt}/{sym} rows={len(out)} cols={out.shape[1]} {time.time() - ts:.2f}s")
    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print("\n".join(lines))
    print(f"pilot symbols={len(lines)} total={time.time() - t0:.1f}s maxrss={rss_mb:.0f}MB", flush=True)


def run_full():
    """WI-08: sequential per-symbol pass over every processed symbol, resumable via _done.txt."""
    os.makedirs(FULL_DIR, exist_ok=True)
    done_path = f"{FULL_DIR}/_done.txt"
    done = set(open(done_path).read().split()) if os.path.exists(done_path) else set()
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    t0 = time.time()
    n_new = 0
    for f in files:
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        key = f"{mkt}/{sym}"
        if key in done:
            continue
        out = symbol_features(pq.read_table(f).to_pandas())
        if out is not None:
            out.insert(0, "ticker", sym)
            out.insert(0, "market", mkt)
            dest = f"{FULL_DIR}/market={mkt}/symbol={sym}.parquet"
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            pq.write_table(pa.Table.from_pandas(out, preserve_index=False), dest + ".tmp", compression="zstd")
            os.replace(dest + ".tmp", dest)
            n_new += 1
        with open(done_path, "a") as fh:
            fh.write(key + "\n")
    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"full done symbols_written={n_new} total_done={len(done) + n_new} "
          f"{time.time() - t0:.0f}s maxrss={rss_mb:.0f}MB", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", type=int, default=0)
    args = ap.parse_args()
    meta = manifest_entries()
    doc = write_manifest(meta)
    print(f"manifest features={len(doc)} families={sorted({d['family'] for d in doc})}")
    if args.pilot:
        run_pilot(args.pilot // 2)
    else:
        run_full()


if __name__ == "__main__":
    main()
