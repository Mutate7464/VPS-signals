"""Split-ratio audit of the >50% daily-move events (handover follow-up 2026-11-25).

The jump classifier (scripts/event_ab_test.py) uses a fixed split list, so ratios such as 10/3 or
15x fall into real_candidate. This script rebuilds the split set from a rule (integers k and 1/k
for k=2..30, plus p/q for p,q<=10 coprime) and re-tests every real_candidate event.

Price-continuity test per event: close/prev_close within TOL of a rule ratio r. A genuine split
also keeps the price level continuous after adjustment; here we only report the ratio match and
the closest rule ratio. A match is a CANDIDATE for quarantine, pending human confirmation.

Outputs:
  data/processed/quarantine/split_ratio_candidates.csv   (one row per matched event)
  reports/02_split_ratio_audit.md
Usage: .venv/bin/python scripts/split_ratio_audit.py
"""
import math
import os

import pandas as pd

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
EV = f"{ROOT}/data/processed/jump_events.parquet"
OUT_CSV = f"{ROOT}/data/processed/quarantine/split_ratio_candidates.csv"
OUT_MD = f"{ROOT}/reports/02_split_ratio_audit.md"
TOL = 0.03  # relative tolerance on close/prev_close


def rule_ratios():
    s = {}
    for k in range(2, 31):
        s[f"{k}:1 split"] = 1.0 / k          # close falls by k (forward split reads as ratio 1/k)
        s[f"1:{k} reverse"] = float(k)       # close rises by k
    for p in range(1, 11):
        for q in range(1, 11):
            if p != q and math.gcd(p, q) == 1:
                s[f"{p}/{q} ratio"] = p / q
    return s


def tier(rule_name):
    """Tier 1 = split-type ratio: integer k:1 / 1:k (k>=2) or a fraction with a term >= 10 (e.g. 10/3, 3/10).
    Tier 2 = small-integer fractions (3/2, 5/3, 8/5, ...): common ordinary price moves, not split-like."""
    if "split" in rule_name or "reverse" in rule_name:
        return "tier1"
    p, q = (int(x) for x in rule_name.split(" ")[0].split("/"))
    return "tier1" if max(p, q) >= 10 else "tier2"


def main():
    ev = pd.read_parquet(EV)
    rc = ev[ev["cls"] == "real_candidate"].copy()
    rules = rule_ratios()
    names = list(rules)
    vals = [rules[n] for n in names]
    rows = []
    for _, r in rc.iterrows():
        x = r["ratio"]
        best = None
        for n, v in zip(names, vals):
            rel = abs(x - v) / v
            if rel <= TOL and (best is None or rel < best[1]):
                best = (n, rel, v)
        if best:
            rows.append({"market": r["market"], "ticker": r["ticker"], "date": pd.Timestamp(r["date"]).date(),
                         "prev_close": r["prev_close"], "close": r["close"], "ratio": round(x, 6),
                         "rule_ratio": best[0], "tier": tier(best[0]), "rule_value": round(best[2], 6), "rel_diff": round(best[1], 4)})
    out = pd.DataFrame(rows).sort_values(["tier", "date", "ticker"]) if rows else pd.DataFrame(columns=["ticker"])
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    out.to_csv(OUT_CSV, index=False)
    lines = [
        "# Split-ratio audit (real_candidate events, |ret| > 50%)",
        "",
        f"Real-candidate events tested: {len(rc)}. Rule set: k:1 and 1:k for k=2..30, plus p/q (p,q<=10, coprime). Tolerance: {TOL:.0%}.",
        f"Matched a rule ratio: **{len(out)}**. Tier 1 (split-type: integer k:1 / 1:k, or a fraction with a term >= 10): **{int((out['tier']=='tier1').sum()) if len(out) else 0}**. Tier 2 (small-integer fractions such as 3/2, 5/3, 8/5, usually ordinary moves): **{int((out['tier']=='tier2').sum()) if len(out) else 0}**.",
        "",
        "| tier | date | ticker | mkt | prev close | close | ratio | matched rule | rel diff |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in out.iterrows():
        lines.append(f"| {r['tier']} | {r['date']} | {r['ticker']} | {r['market']} | {r['prev_close']} | {r['close']} | {r['ratio']} | {r['rule_ratio']} | {r['rel_diff']} |")
    open(OUT_MD, "w").write("\n".join(lines) + "\n")
    print(f"real_candidate={len(rc)} matched={len(out)} -> {OUT_CSV}")
    if len(out):
        print(out.groupby("tier").size().to_string())
        print(out[out["tier"] == "tier1"][["date", "ticker", "mkt" if False else "market", "prev_close", "close", "ratio", "rule_ratio"]].to_string())


if __name__ == "__main__":
    main()
