"""WI-08 full-run assertions (backlog defect: pilot-only leakage gate).

Checks over all parts in data/processed/interim/features/:
  - every part: feature columns == manifest names, all float32
  - no +/-inf anywhere
  - (market, ticker, date) keys equal the labels_c keys for the same symbol (row-aligned join)
  - NaN rate per feature reported; features with NaN rate > 60% flagged for review
Usage: .venv/bin/python scripts/verify_wi08_features.py
"""
import glob
import os
import sys

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
FEAT = f"{PROC}/interim/features"
LAB = f"{PROC}/interim/labels_c"
MAN = f"{PROC}/interim/feature_manifest.yaml"


def main():
    manifest = [m["name"] for m in yaml.safe_load(open(MAN))]
    parts = sorted(glob.glob(f"{FEAT}/market=*/symbol=*.parquet"))
    fails, n_rows = [], 0
    nan_cnt = np.zeros(len(manifest), np.int64)
    for p in parts:
        mkt = os.path.basename(os.path.dirname(p)).removeprefix("market=")
        sym = os.path.basename(p).removeprefix("symbol=").removesuffix(".parquet")
        t = pq.read_table(p)
        cols = [c for c in t.column_names if c not in ("market", "ticker", "date")]
        if sorted(cols) != sorted(manifest):
            fails.append(f"{mkt}/{sym}: column set differs from manifest")
            continue
        for c in cols:
            if t.schema.field(c).type != pa.float32():
                fails.append(f"{mkt}/{sym}: {c} not float32")
                break
        X = np.column_stack([t.column(c).to_numpy(zero_copy_only=False).astype(np.float64) for c in manifest])
        if np.isinf(X).any():
            fails.append(f"{mkt}/{sym}: inf values")
        nan_cnt += np.isnan(X).sum(0)
        n_rows += len(X)
        lp = f"{LAB}/market={mkt}/symbol={sym}.parquet"
        if os.path.exists(lp):
            lk = pq.read_table(lp, columns=["date"]).column("date").to_numpy()
            fk = t.column("date").to_numpy()
            if len(lk) != len(fk) or not (lk == fk).all():
                fails.append(f"{mkt}/{sym}: date keys differ from labels_c")
        else:
            fails.append(f"{mkt}/{sym}: no labels_c part to align with")
    rate = nan_cnt / max(n_rows, 1)
    flagged = [(manifest[i], round(float(rate[i]), 3)) for i in np.where(rate > 0.60)[0]]
    print(f"parts={len(parts)} rows={n_rows:,} features={len(manifest)}")
    print(f"nan rate min={rate.min():.4f} max={rate.max():.4f} median={np.median(rate):.4f}")
    print(f"flagged nan>60%: {flagged if flagged else 'none'}")
    print("FAILS:", fails[:10] if fails else "none")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
