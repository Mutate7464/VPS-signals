"""Aggregate the zone-band / entry-variant store into the two Phase-2 questions:

Q1 (turning band): does the 20% band separate forward outcomes better than 5/10/30%?
   -> class shares, chop share, per-class forward MFE/MAE medians, and the
      directional spread (max-min over top_turn/bot_turn/mid_up/mid_down).
Q2 (entry convention): how much optimism does close-entry add over open(t+1)?
   -> ladder hit rates and median MFE/MAE deltas, close vs next-open.

Outputs:
  reports/phase2_zone_bands.csv
  reports/phase2_entry_variant.csv
  data/processed/viz_prep/phase2_zone_entry.json
Usage: .venv/bin/python src/phase2_zone_aggregate.py
"""
import glob
import json
import os

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

ROOT = os.path.expanduser("~/projects/signals/ohlcvchecker")
PARTS = f"{ROOT}/data/processed/interim/zone_entry_h70120"
BANDS = (5, 10, 20, 30)
HORIZONS = (70, 90, 120)
LADDER = (3.0, 5.0, 8.0, 12.0)
CLASS = {2: "top_turn", -2: "bot_turn", 1: "mid_up", -1: "mid_down", 0: "chop"}
DIRECTIONAL = ["top_turn", "bot_turn", "mid_up", "mid_down"]

cols = [f"z{b:02d}" for b in BANDS] + ["zone_prox_pct"]
for e in ("c", "o"):
    for H in HORIZONS:
        cols += [f"mfe_{e}{H}", f"mae_{e}{H}"]

files = sorted(glob.glob(f"{PARTS}/*.parquet"))
print(f"parts={len(files)}")
dset = ds.dataset(PARTS, format="parquet")
tab = dset.to_table(columns=cols)
df = tab.to_pandas()
del tab
print(f"rows={len(df):,}")

valid = np.isfinite(df["mfe_c120"].to_numpy()) & np.isfinite(df["mae_c120"].to_numpy())
print(f"rows with complete H=120 forward window: {int(valid.sum()):,} "
      f"({valid.mean() * 100:.1f}%)")
d = df[valid]

# ---------- Q1: band comparison ----------
rows = []
for b in BANDS:
    z = d[f"z{b:02d}"].map(CLASS)
    share = z.value_counts(normalize=True)
    for H in HORIZONS:
        mfe = d[f"mfe_c{H}"]
        mae = d[f"mae_c{H}"]
        med = {}
        for cls in CLASS.values():
            m = z == cls
            med[cls] = (float(mfe[m].median()), float(mae[m].median()), int(m.sum()))
        dir_vals = [med[c_][0] for c_ in DIRECTIONAL]
        spread = max(dir_vals) - min(dir_vals)
        for cls in CLASS.values():
            rows.append({
                "band_pct": b, "H": H, "class": cls,
                "share_of_bars": round(float(share.get(cls, 0.0)), 4),
                "n_bars": med[cls][2],
                "mfe_atr_med": round(med[cls][0], 3),
                "mae_atr_med": round(med[cls][1], 3),
                "directional_spread_atr": round(spread, 3),
            })
bands_df = pd.DataFrame(rows)
bands_df.to_csv(f"{ROOT}/reports/phase2_zone_bands.csv", index=False)

# ---------- Q2: entry convention ----------
rows = []
for H in HORIZONS:
    for name, e in (("close_t", "c"), ("open_t1", "o")):
        mfe = d[f"mfe_{e}{H}"]
        mae = d[f"mae_{e}{H}"]
        rec = {"H": H, "entry": name, "n": int(len(mfe)),
               "mfe_atr_med": round(float(mfe.median()), 3),
               "mae_atr_med": round(float(mae.median()), 3),
               "mae_atr_p10": round(float(mae.quantile(0.10)), 3)}
        for U in LADDER:
            rec[f"p_mfe_ge_{int(U)}"] = round(float((mfe >= U).mean()), 4)
        rows.append(rec)
entry_df = pd.DataFrame(rows)
entry_df.to_csv(f"{ROOT}/reports/phase2_entry_variant.csv", index=False)

# delta table: open minus close, same rows
rows = []
for H in HORIZONS:
    mc, mo = d[f"mfe_c{H}"], d[f"mfe_o{H}"]
    ac, ao = d[f"mae_c{H}"], d[f"mae_o{H}"]
    rec = {"H": H,
           "d_mfe_atr_med": round(float((mo - mc).median()), 3),
           "d_mae_atr_med": round(float((ao - ac).median()), 3)}
    for U in LADDER:
        rec[f"d_hitrate_{int(U)}_pp"] = round(float(((mo >= U).mean() - (mc >= U).mean()) * 100), 2)
    rows.append(rec)
delta_df = pd.DataFrame(rows)

print("\n--- Q1 zone bands (share of bars / directional spread at H=90) ---")
print(bands_df[bands_df.H == 90][["band_pct", "class", "share_of_bars", "mfe_atr_med",
                                  "mae_atr_med"]].to_string(index=False))
print("\nchop share by band:", {b: round(float((d[f'z{b:02d}'] == 0).mean()), 4) for b in BANDS})
print("\ndirectional spread (ATR) by band x H:")
print(bands_df[bands_df["class"] == "top_turn"]
      .pivot(index="band_pct", columns="H", values="directional_spread_atr").to_string())

print("\n--- Q2 entry convention ---")
print(entry_df.to_string(index=False))
print("\ndelta open-minus-close:")
print(delta_df.to_string(index=False))

os.makedirs(f"{ROOT}/data/processed/viz_prep", exist_ok=True)
json.dump({"zone_bands": bands_df.to_dict("records"),
           "entry": entry_df.to_dict("records"),
           "entry_delta": delta_df.to_dict("records"),
           "rows_total": int(len(df)), "rows_complete_h120": int(valid.sum())},
          open(f"{ROOT}/data/processed/viz_prep/phase2_zone_entry.json", "w"), indent=1)
print("\nwrote reports/phase2_zone_bands.csv, reports/phase2_entry_variant.csv, "
      "data/processed/viz_prep/phase2_zone_entry.json")