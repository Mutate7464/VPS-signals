#!/usr/bin/env python3
"""P2-ML dataset audit (read-only, 2026-12-03).

Full-universe label audit, no model fitting. For every (market, ticker) clean bar series:
  - build P2-ML targets at ratified horizons (70/90/120) and alternative triple-barrier widths
  - build alternative RVOL definitions (max-window vs mean-window forward volume)
  - count class balance per market, horizon, label, and year
  - estimate effective sample size under overlapping forward windows (n_eff ~ rows / H)
Writes reports/p2ml_dataset_audit_2026_12_03.{json,md}. Single process, per-symbol streaming, no
feature matrix loaded, so the 8 GB limit is not a concern here.
"""
from __future__ import annotations

import glob
import json
import os
import resource
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
sys.path.insert(0, str(ROOT / "src"))
import targets as T  # noqa: E402
from phase2_features import clean_frame  # noqa: E402

CFG = yaml.safe_load(open(ROOT / "config/settings.yaml"))
PROC = Path(os.path.expanduser(CFG["paths"]["processed_dir"]))
HZ = list(T.HORIZONS)
ATR_GRID = [2.0, 3.0, 4.0, 6.0]
OUT_JSON = ROOT / "reports" / "p2ml_dataset_audit_2026_12_03.json"
OUT_MD = ROOT / "reports" / "p2ml_dataset_audit_2026_12_03.md"


def main():
    t0 = time.time()
    counts = defaultdict(lambda: defaultdict(lambda: np.zeros(4, dtype=np.int64)))  # key -> [n, pos, neg, zero]
    syms = defaultdict(int)
    neff = defaultdict(float)
    year_counts = defaultdict(lambda: np.zeros((0, 0)))
    yrs = {}

    def add(key, market, year, vals):
        vals = np.asarray(vals, dtype=float)
        ok = np.isfinite(vals)
        v = vals[ok]
        yy = year[ok]
        n = len(v)
        arr = counts[key][(market, "all")]
        arr += np.array([n, (v > 0).sum(), (v < 0).sum(), (v == 0).sum()])
        for y in np.unique(yy):
            m = yy == y
            ya = counts[key][(market, int(y))]
            ya += np.array([m.sum(), (v[m] > 0).sum(), (v[m] < 0).sum(), (v[m] == 0).sum()])

    tickers = 0
    for mkt in ["USD", "CAD"]:
        for f in sorted(glob.glob(str(PROC / f"market={mkt}" / "symbol=*.parquet"))):
            t = Path(f).stem.split("=", 1)[1]
            raw = pq.read_table(f, columns=["date", "open", "high", "low", "close", "volume", "ok"]).to_pandas()
            cl = clean_frame(raw)
            if len(cl) < CFG["data"]["min_history_bars"]:
                continue
            cl["date"] = pd.to_datetime(cl["date"])
            year = cl["date"].dt.year.to_numpy()
            tickers += 1
            c = cl["close"].to_numpy(np.float64)
            h = cl["high"].to_numpy(np.float64)
            l = cl["low"].to_numpy(np.float64)
            v = cl["volume"].to_numpy(np.float64)
            base = T.symbol_targets(cl)
            tr = T.trailing_stats(c, h, l, v)
            for N in HZ:
                full = np.isfinite(base[f"fwd_ret_{N}"].to_numpy())
                neff[(mkt, N)] += full.sum() / N
                add(("fwd_sign", N), mkt, year, np.sign(base[f"fwd_ret_{N}"].to_numpy()))
                add(("volreg", N), mkt, year, base[f"volreg_{N}"].to_numpy())
                add(("rvol_max", N), mkt, year, base[f"rvol_{N}"].to_numpy())
                # alternative: mean of the forward window vs 2x trailing MA20
                Vw = T._fwd_windows(v, N)
                with np.errstate(all="ignore"):
                    vmean = np.nanmean(Vw, axis=1)
                    rmean = np.where(np.isfinite(vmean) & (tr["ma_v"] > 0), (vmean / tr["ma_v"]) > CFG["phase2_ml"]["rvol_mult"], np.nan)
                add(("rvol_mean", N), mkt, year, rmean.astype(float))
                add(("meta", N), mkt, year, base[f"meta_{N}"].to_numpy())
                for k in ATR_GRID:
                    cfg_k = dict(CFG["phase2_ml"], tb_atr_mult=k)
                    tbk = T.symbol_targets(cl, cfg_k)[f"tb_{N}"].to_numpy()
                    add(("tb", N, k), mkt, year, tbk)
            syms[mkt] += 1
        print(f"{mkt} done, symbols so far {tickers}, elapsed {time.time()-t0:.0f}s", flush=True)

    def table(key):
        rows = []
        for (mkt, yr), arr in counts[key].items():
            if yr != "all":
                continue
            n, p, q, z = [int(x) for x in arr]
            rows.append({"market": mkt, "n": n, "pos": p, "neg": q, "zero": z,
                         "pos_rate": p / n if n else np.nan, "neg_rate": q / n if n else np.nan})
        return rows

    def year_stability(key, mkt):
        rates = []
        for (m, yr), arr in counts[key].items():
            if m == mkt and yr != "all" and arr[0] >= 200:
                rates.append((yr, arr[0], arr[1] / arr[0]))
        rates.sort()
        return rates

    report = {"tickers": tickers, "symbols_by_market": dict(syms), "n_eff": {f"{k[0]}_{k[1]}": v for k, v in neff.items()},
              "elapsed_s": round(time.time() - t0, 1), "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
              "tables": {}, "year_stability": {}}
    for key in list(counts.keys()):
        name = "_".join(str(x) for x in key)
        report["tables"][name] = table(key)
        if key[0] in ("tb", "rvol_max", "rvol_mean", "volreg", "meta", "fwd_sign") and key[1] in (70,):
            report["year_stability"][name] = {m: year_stability(key, m) for m in ["USD", "CAD"]}
    OUT_JSON.write_text(json.dumps(report, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))

    lines = ["# P2-ML dataset audit — 2026-12-03\n",
             f"Tickers audited: {tickers} (USD {syms['USD']}, CAD {syms['CAD']}). Peak RSS {report['peak_rss_mb']:.0f} MB. Elapsed {report['elapsed_s']} s.\n",
             "## Effective sample size (non-overlapping windows ~ rows / H)\n",
             "| market | H | rows with full window | n_eff |", "|---|---|---|---|"]
    for mkt in ["USD", "CAD"]:
        for N in HZ:
            rows = [r for r in table(("fwd_sign", N)) if r["market"] == mkt]
            n = rows[0]["n"] if rows else 0
            lines.append(f"| {mkt} | {N} | {n:,} | {neff[(mkt, N)]:,.0f} |")
    lines.append("\n## Class balance per label (all years)\n")
    lines.append("| label (tb: barrier ATR) | market | H | n | pos (+1 / 1) | neg (-1) | zero (0 / label-0) | pos rate | neg rate |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for key in counts:
        name = "_".join(str(x) for x in key)
        for r in table(key):
            N = key[1]
            lines.append(f"| {name} | {r['market']} | {N} | {r['n']:,} | {r['pos']:,} | {r['neg']:,} | {r['zero']:,} | {r['pos_rate']:.3f} | {r['neg_rate']:.3f} |")
    OUT_MD.write_text("\n".join(lines) + "\n")
    print(f"DONE in {report['elapsed_s']}s", flush=True)


def write_md_from_json():
    """Re-render the markdown from the JSON (no recompute). Used when only the table layout changed."""
    r = json.loads(OUT_JSON.read_text())
    lines = ["# P2-ML dataset audit — 2026-12-03\n",
             f"Tickers audited: {r['tickers']} (USD {r['symbols_by_market']['USD']}, CAD {r['symbols_by_market']['CAD']}). "
             f"Peak RSS {r['peak_rss_mb']:.0f} MB. Elapsed {r['elapsed_s']} s.\n",
             "## Effective sample size (rows with full window / H)\n",
             "| market | H | rows with full window | n_eff (rows / H) |", "|---|---|---|---|"]
    for mkt in ["USD", "CAD"]:
        for N in HZ:
            n = next(x["n"] for x in r["tables"][f"fwd_sign_{N}"] if x["market"] == mkt)
            lines.append(f"| {mkt} | {N} | {n:,} | {r['n_eff'][f'{mkt}_{N}']:,.0f} |")
    lines.append("\n## Class balance per label (all years)\n")
    lines.append("Binary labels: pos = count of 1, neg = 0 (by construction), zero = count of 0. tb: pos=+1, neg=-1, zero=0 (vertical expiry).\n")
    lines.append("| label | market | H | n | pos | neg | zero | pos rate | neg rate |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for name, rows in r["tables"].items():
        N = name.split("_")[1]
        for x in rows:
            lines.append(f"| {name} | {x['market']} | {N} | {x['n']:,} | {x['pos']:,} | {x['neg']:,} | {x['zero']:,} | {x['pos_rate']:.3f} | {x['neg_rate']:.3f} |")
    OUT_MD.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    if "--md-only" in sys.argv:
        write_md_from_json()
    else:
        main()
