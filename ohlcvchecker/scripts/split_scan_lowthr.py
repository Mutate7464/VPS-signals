"""Split scan at a lower threshold (2026-11-26, human request: find and quarantine split events).

The 2026-11-25 audit (scripts/split_ratio_audit.py) tested only |ret| > 50%. An exact 2:1 split is a
-50% move and sits on that threshold, so it could be missed. This scan uses |ret| >= 0.20, the same
ratio rules and 3% tolerance, and reports every event that matches a rule that the old audit did
not already list.

Rules (identical to the audit): ratio = close / prev_close. Match if ratio is within 3% of
k or 1/k for k = 2..30, or of p/q (p, q <= 10, coprime).
Tier 1 (split-type): integer k:1 / 1:k (k >= 2) within 1%. Only tier 1 is eligible for quarantine.
Tier 2 (fraction, within 3%): reported for review only. Fractions at this threshold match
ordinary crash-day moves (e.g. 7/10 = -30%), so they are never quarantined.

Only consecutive bars at most 5 calendar days apart are compared (no cross-gap ratios).
Outputs: config/quarantine_scan_2026_11_26.csv (all new matches, with tier),
         reports/02_split_scan_2026_11_26.md.
Usage  : .venv/bin/python scripts/split_scan_lowthr.py
"""
import glob
import os
from fractions import Fraction

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PROC = f"{ROOT}/data/processed"
THR = 0.20
TOL = 0.01          # integer split rules: tight tolerance (fraction rules at 3% match ordinary moves)
TOL_FRAC = 0.03     # fraction candidates: review only, never tier1
OLD_THR = 0.50
OUT_CSV = f"{ROOT}/config/quarantine_scan_2026_11_26.csv"
OUT_MD = f"{ROOT}/reports/02_split_scan_2026_11_26.md"


def rule_match(ratio):
    """Return (rule_text, tier) for a split-like ratio, or (None, None)."""
    best = None
    for k in range(2, 31):
        for target, text in ((1.0 / k, f"{k}:1 split"), (float(k), f"1:{k} reverse")):
            rel = abs(ratio / target - 1.0)
            if rel <= TOL and (best is None or rel < best[0]):
                best = (rel, text, 1)
    for p in range(1, 11):
        for q in range(1, 11):
            if p == q or Fraction(p, q).denominator != q:
                continue
            target = p / q
            rel = abs(ratio / target - 1.0)
            if rel <= TOL_FRAC and (best is None or rel < best[0]):
                best = (rel, f"{p}/{q} ratio", 2)  # fractions are review-only (tier 2)
    if best is None:
        return None, None, None
    return best[1], best[2], best[0]


def main():
    import yaml
    q = yaml.safe_load(open(f"{ROOT}/config/quarantine.yaml"))
    known = {(r["market"], r["ticker"], str(r["date"])) for r in q.get("remove_rows", [])}
    # audit list (|ret|>50%) is in reports/02_split_ratio_audit.md; keys = (mkt, ticker, date)
    audit_keys = set()
    with open(f"{ROOT}/reports/02_split_ratio_audit.md") as fh:
        for line in fh:
            if line.startswith("| tier"):
                parts = [x.strip() for x in line.split("|")]
                audit_keys.add((parts[4], parts[3], parts[2]))

    rows = []
    files = sorted(glob.glob(f"{PROC}/market=*/symbol=*.parquet"))
    for f in files:
        mkt = os.path.basename(os.path.dirname(f)).removeprefix("market=")
        sym = os.path.basename(f).removeprefix("symbol=").removesuffix(".parquet")
        df = pq.read_table(f, columns=["date", "close"]).to_pandas()
        df = df.sort_values("date").reset_index(drop=True)
        d = pd.to_datetime(df["date"])
        c = df["close"].to_numpy(np.float64)
        gap = (d.diff().dt.days.to_numpy())
        for i in np.flatnonzero(np.isfinite(c[1:]) & np.isfinite(c[:-1])) + 1:
            if c[i - 1] <= 0 or c[i] <= 0 or not (gap[i] <= 5):
                continue
            ratio = c[i] / c[i - 1]
            ret = ratio - 1.0
            if abs(ret) < THR:
                continue
            rule, tier, rel = rule_match(ratio)
            if rule is None:
                continue
            key_d = str(d.iloc[i].date())
            if (mkt, sym, key_d) in known or (mkt, sym, key_d) in audit_keys:
                continue
            # reversal: a split persists; a bad print returns to the pre-event level within 10 bars
            win = c[i + 1:min(i + 11, len(c))]
            reversal = bool(c[i - 1] > 0 and win.size and np.any(np.isfinite(win)
                            & (np.abs(win / c[i - 1] - 1.0) <= TOL_FRAC)))
            rows.append({"market": mkt, "ticker": sym, "date": key_d, "prev_close": c[i - 1],
                         "close": c[i], "ratio": ratio, "ret": ret, "rule": rule, "tier": tier,
                         "rel_diff": rel, "reverses_next_bar": reversal,
                         "quarantine_candidate": bool(tier == 1 and not reversal)})
    out = pd.DataFrame(rows).sort_values(["tier", "date"]) if rows else pd.DataFrame()
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    out.to_csv(OUT_CSV, index=False)
    n1 = int((out["tier"] == 1).sum()) if len(out) else 0
    n2 = int((out["tier"] == 2).sum()) if len(out) else 0
    nq = int(out["quarantine_candidate"].sum()) if len(out) else 0
    nrev = int(((out["tier"] == 1) & out["reverses_next_bar"]).sum()) if len(out) else 0
    with open(OUT_MD, "w") as fh:
        fh.write("# Split scan at |ret| >= 20% (2026-11-26)\n\n")
        fh.write(f"Files scanned: {len(files)}. Threshold {THR:.0%} (old audit {OLD_THR:.0%}). Tolerance {TOL:.0%}.\n\n")
        fh.write(f"New events not in the 2025-11-25 audit or quarantine: tier1 = {n1} "
                 f"(of which reversing bad-print pattern = {nrev}; quarantine candidates = {nq}), tier2 = {n2}.\n\n")
        if len(out):
            fh.write(out.to_markdown(index=False))
            fh.write("\n")
    print(f"files={len(files)} new_tier1={n1} reversing={nrev} quarantine_candidates={nq} new_tier2={n2}")
    if len(out):
        print(out.head(30).to_string())


if __name__ == "__main__":
    main()
