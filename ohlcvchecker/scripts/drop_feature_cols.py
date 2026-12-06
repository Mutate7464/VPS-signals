"""Drop named columns from data/processed/features.parquet (streaming row-group rewrite).

Used for handover open item 6: z20 is zone-derived, label-side, and not in the prune-v2 kept
list, so it is removed. t1_date is NOT dropped by default: it is the event-based purge key
that the Target A gate requires (see reports/02_*). Pass --cols to choose.

Safety: the live file is hard-linked into data/processed/archive/<date>/ first (no data copy,
old inode kept), the rewrite goes to <file>.tmp and is atomically renamed at the end, and the
row count is asserted equal before/after.

Usage: .venv/bin/python scripts/drop_feature_cols.py --cols z20
"""
import argparse
import datetime as dt
import os
import sys
import time

import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
LIVE = f"{ROOT}/data/processed/features.parquet"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cols", required=True, help="comma-separated column names to drop")
    args = ap.parse_args()
    drop = [c.strip() for c in args.cols.split(",") if c.strip()]

    t0 = time.time()
    pf = pq.ParquetFile(LIVE)
    names = pf.schema_arrow.names
    missing = [c for c in drop if c not in names]
    if missing:
        sys.exit(f"not in file: {missing}")
    keep = [c for c in names if c not in drop]
    n_rows = pf.metadata.num_rows
    print(f"before: {n_rows:,} rows x {len(names)} cols; dropping {drop}")

    arch_dir = f"{ROOT}/data/processed/archive/{dt.date.today().isoformat()}"
    os.makedirs(arch_dir, exist_ok=True)
    arch = f"{arch_dir}/features.parquet.pre_drop"
    if not os.path.exists(arch):
        os.link(LIVE, arch)  # hard link: same inode, no extra disk
    print(f"archived (hard link): {arch}")

    tmp = f"{LIVE}.tmp"
    writer = None
    n_written = 0
    for i in range(pf.metadata.num_row_groups):
        tbl = pf.read_row_group(i, columns=keep)
        if writer is None:
            writer = pq.ParquetWriter(tmp, tbl.schema, compression="zstd")
        writer.write_table(tbl)
        n_written += tbl.num_rows
    writer.close()
    assert n_written == n_rows, (n_written, n_rows)
    out_rows = pq.ParquetFile(tmp).metadata.num_rows
    assert out_rows == n_rows, (out_rows, n_rows)
    os.replace(tmp, LIVE)
    print(f"after: {out_rows:,} rows x {len(keep)} cols; renamed into place")
    print(f"elapsed_s={time.time() - t0:.0f}")


if __name__ == "__main__":
    main()
