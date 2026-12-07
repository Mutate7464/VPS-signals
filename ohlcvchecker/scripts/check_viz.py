"""Viz DoD checker (Opus WI-15): size cap, no ticker-day arrays, no retired 250 option.

Usage: .venv/bin/python scripts/check_viz.py reports/viz/phase_2_features_regimes.html --max-mb 5
Exit 0 on pass, 1 on fail. Also checks the page is standalone (no local file refs).
"""
import argparse
import os
import re
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--max-mb", type=float, default=5.0)
    ap.add_argument("--max-array", type=int, default=1000, help="longest numeric array allowed in embedded data")
    args = ap.parse_args()
    fails = []
    size_mb = os.path.getsize(args.path) / 1e6
    if size_mb > args.max_mb:
        fails.append(f"size {size_mb:.2f} MB > {args.max_mb} MB")
    html = open(args.path, encoding="utf-8").read()
    for m in re.finditer(r"\[(-?[0-9.eE+,\s-]{2000,})\]", html):
        n = m.group(1).count(",") + 1
        if n > args.max_array:
            fails.append(f"numeric array of length {n} (ticker-day style data)")
            break
    if re.search(r"<option[^>]*value=['\"]?250['\"]?", html) or re.search(r"\b250 bars\b", html):
        fails.append("retired 250 horizon option present")
    if re.search(r"(src|href)=['\"](?!https?:|//|#)[^'\"]+", html):
        fails.append("local file reference (page not standalone)")
    print(f"{args.path}: {size_mb:.2f} MB")
    print("FAILS:", fails if fails else "none")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
