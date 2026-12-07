#!/usr/bin/env python3
"""WI-107 — D-031 Task A5/A6 Stage-1 census CLI (thin entry point).

Smoke (5 symbols, self-contained ledger, never the frozen repo ledger):
  uv run python scripts/fractal_val_census.py --market USD --smoke --out /tmp/WI-107_smoke
Full-universe (PM-owned, appends to reports/fractal_val/ledger.csv):
  uv run python scripts/fractal_val_census.py --market USD --out reports/fractal_val/census_USD/

Invariants: cutoff 2025-08-20, symbol-sequential, float32, n_jobs=2, no secrets,
no live trading. Stdout <= 5 lines.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root -> src importable

from src.fractal_val.census import list_symbols, run_census  # noqa: E402

SMOKE_SYMBOLS = 5


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="D-031 Task A census (drop rules + STOP check)")
    ap.add_argument("--market", required=True, choices=["USD", "CAD"])
    ap.add_argument("--symbols", default="", help="comma-separated; default = all raw symbols")
    ap.add_argument("--out", required=True, help="output dir (never a frozen report name)")
    ap.add_argument("--smoke", action="store_true",
                    help=f"{SMOKE_SYMBOLS} symbols; ledger defaults inside --out")
    ap.add_argument("--limit", type=int, default=0, help="cap the symbol count (0 = no cap)")
    ap.add_argument("--ledger", default="", help="ledger CSV (default: repo ledger, or <out>/ledger.csv)")
    args = ap.parse_args(argv)

    symbols = [s for s in args.symbols.split(",") if s.strip()]
    if not symbols:
        cap = SMOKE_SYMBOLS if args.smoke else (args.limit or None)
        symbols = list_symbols(args.market, limit=cap)
    if not symbols:
        print(f"STATUS: BLOCKED | reason: no raw symbols for market={args.market}")
        return 1

    res = run_census(args.market, symbols, args.out, smoke=args.smoke,
                     ledger_path=args.ledger or None)
    v = res["verdicts"]
    print(f"market={args.market} symbols={len(symbols)} windows={len(v)} "
          f"keep={int((v['status'] == 'keep').sum())} "
          f"diagnostic={int((v['status'] == 'diagnostic').sum())} "
          f"exclude={int((v['status'] == 'exclude').sum())} "
          f"span_years={res['span_years']:.2f}")
    print(f"stop={res['stop']['verdict']} summary={res['stop']['stop_summary']} "
          f"out={res['out_dir']} ledger={res['ledger']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
