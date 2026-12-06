"""WI-01 verification: swing_legs.parquet invariants + supply at R=34/45/55.

Checks (from the re-scoped WI-01 DoD):
  1. R set matches config exactly.
  2. conf_bar == i_end + R on every row.
  3. No two consecutive emitted legs (per symbol/R, ordered by i_start) share a direction.
  4. Legs per full calendar year >= 200 at each Phase-2 scale (34/45/55).
  5. dur_bars >= 1, 0 <= path_eff <= 1.
"""
import pandas as pd
import pyarrow.parquet as pq
import yaml

ROOT = "/home/yycuser/projects/signals/ohlcvchecker"
cfg = yaml.safe_load(open(f"{ROOT}/config/settings.yaml"))
want = cfg["target_eda"]["pivot_R"]
p2 = yaml.safe_load(open(f"{ROOT}/config/tuning_overrides.yaml"))["phase2_targets"]["pivot_R"]

df = pq.read_table(f"{ROOT}/data/processed/swing_legs.parquet").to_pandas()
print("rows", len(df), "cols", list(df.columns))

got = sorted(df["R"].unique().tolist())
print("R set   :", got)
print("R config:", sorted(want), "MATCH" if got == sorted(want) else "MISMATCH")

print("conf_bar == i_end + R :", bool((df["conf_bar"] == df["i_end"] + df["R"]).all()))
print("dur_bars >= 1         :", bool((df["dur_bars"] >= 1).all()))
print("path_eff in [0,1]     :", bool(((df["path_eff"] >= 0) & (df["path_eff"] <= 1)).all()))

# 3. same-direction adjacency
d = df.sort_values(["market", "ticker", "R", "i_start"])
same = d.groupby(["market", "ticker", "R"], observed=True)["dir"].apply(
    lambda s: int((s.values[1:] == s.values[:-1]).sum()))
print("same-dir adjacent legs per R:")
print(same.groupby(level="R").sum().to_string())

# 4. supply per full calendar year
df["year"] = pd.to_datetime(df["date_end"]).dt.year
for R in p2:
    sub = df[df["R"] == R]
    yr = sub.groupby("year").size()
    full = yr[(yr.index >= 2007) & (yr.index <= 2025)]  # 2006 starts Oct; 2026 partial
    print(f"R={R}: legs={len(sub):,}  min_full_year={int(full.min())} ({int(full.idxmin())})"
          f"  years_below_200={int((full < 200).sum())}")
    print("   ", {int(k): int(v) for k, v in yr.items()})