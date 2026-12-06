"""Build the split-contamination exclusion mask for features.parquet.

Reads config/quarantine.yaml, writes data/processed/quarantine/features_exclusion_mask.parquet
(market, ticker, date, excluded) and prints counts. Read-only on features.parquet.
Usage: .venv/bin/python scripts/build_quarantine_mask.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from quarantine import (FEATURE_LOOKBACK, FEATURES_PATH, LABEL_LOOKAHEAD,  # noqa: E402
                        exclusion_mask, load_feature_keys, load_quarantine_events)

OUT = ROOT / "data" / "processed" / "quarantine" / "features_exclusion_mask.parquet"


def main():
    events = load_quarantine_events()
    n_events = sum(len(v) for v in events.values())
    keys = load_feature_keys(FEATURES_PATH)
    mask, stats = exclusion_mask(keys, events)
    out = keys.assign(excluded=mask)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    print(f"quarantine events={n_events} (symbols={len(events)})")
    print(f"matched_exact={stats['events_matched_exact']} unmatched={stats['events_unmatched']} "
          f"no_symbol={stats['events_no_symbol']}")
    print(f"feature rows total={len(keys)} excluded={int(mask.sum())} "
          f"({100 * mask.mean():.3f}%)  windows: label_lookahead={LABEL_LOOKAHEAD} "
          f"feature_lookback={FEATURE_LOOKBACK}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
