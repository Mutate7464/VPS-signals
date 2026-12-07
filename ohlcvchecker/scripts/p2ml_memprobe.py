#!/usr/bin/env python3
"""Measure peak RSS for the two full-run steps the 8 GB host must survive (P2-ML, 2026-12-03).

Step A: read one full market (USD or CAD) of features.parquet, ratified 92 columns, float32.
Step B: Ridge fit at the 1.2M-row training cap (float64 design matrix, standardised copy).
Each step runs in its own process so ru_maxrss is per step. Prints one line per step.
"""
import json
import os
import resource
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.path.expanduser("~/projects/signals/ohlcvchecker"))
PY = str(ROOT / ".venv/bin/python")

STEP_A = r'''
import json, resource, numpy as np, pyarrow.parquet as pq
kept = sorted(f for f, v in json.load(open("{root}/data/processed/interim/prune_v2.json"))["table"].items() if v["status"] == "kept")
t = pq.read_table("{root}/data/processed/features.parquet", columns=["market","ticker","date"]+kept,
                  filters=[("market","=","{mkt}")])
rows = t.num_rows
df = t.to_pandas()
for c in kept:
    df[c] = df[c].astype(np.float32)
print(json.dumps({{"step":"A_read_market_{mkt}", "rows": rows, "cols": len(kept),
                   "maxrss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}}))
'''

STEP_A2 = r'''
import json, resource, numpy as np, pyarrow.parquet as pq, pyarrow.compute as pc
kept = sorted(f for f, v in json.load(open("{root}/data/processed/interim/prune_v2.json"))["table"].items() if v["status"] == "kept")
pf = pq.ParquetFile("{root}/data/processed/features.parquet")
cols = ["market","ticker","date"]+kept
rows = 0
mats = []
for g in range(pf.num_row_groups):
    t = pf.read_row_group(g, columns=cols, use_threads=False)
    t = t.filter(pc.equal(t["market"], "{mkt}"))
    if t.num_rows == 0:
        continue
    X = np.column_stack([t[c].to_numpy(zero_copy_only=False).astype(np.float32) for c in kept])
    mats.append(X); rows += X.shape[0]
    del t
X = np.vstack(mats) if mats else None
print(json.dumps({{"step":"A2_stream_market_{mkt}", "rows": rows, "row_groups": pf.num_row_groups,
                   "maxrss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}}))
'''

STEP_B = r'''
import json, resource, numpy as np
from sklearn.linear_model import Ridge
n, p = 1_200_000, 92
rng = np.random.default_rng(0)
X = rng.standard_normal((n, p), dtype=np.float32)
y = rng.standard_normal(n)
Xf = X.astype(np.float64)                 # design cast as in phase3 ridge path
mu, sd = Xf.mean(0), Xf.std(0) + 1e-12
Xf = (Xf - mu) / sd                       # standardised copy
m = Ridge(alpha=1.0).fit(Xf, y)
print(json.dumps({"step":"B_ridge_1.2M_x92_float64", "rows": n, "cols": p,
                  "maxrss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}))
'''


def run(code: str) -> dict:
    out = subprocess.run([PY, "-c", code], capture_output=True, text=True, cwd=ROOT)
    if out.returncode != 0:
        return {"error": out.stderr[-800:]}
    return json.loads(out.stdout.strip().splitlines()[-1])


def main():
    res = []
    for mkt in ("USD", "CAD"):
        res.append(run(STEP_A.format(root=ROOT, mkt=mkt)))
        print(res[-1], flush=True)
    res.append(run(STEP_A2.format(root=ROOT, mkt="USD")))
    print(res[-1], flush=True)
    res.append(run(STEP_B))
    print(res[-1], flush=True)
    out = ROOT / "reports" / "p2ml_memprobe_2026_12_03.json"
    out.write_text(json.dumps(res, indent=2))
    print("wrote", out)


if __name__ == "__main__":
    main()
