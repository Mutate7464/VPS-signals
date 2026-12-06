#!/usr/bin/env bash
# One-off: recompute the WI-008 xgb_tb_bin cells (mask bug: tb encoded +1/0/-1, not 0/1/2).
# Strips the degenerate tb_bin rows from the ext JSONLs so the resumable runner recomputes
# them, runs USD then CAD, then regenerates the ext summaries. Detached via systemd-run.
set -uo pipefail
cd "$HOME/projects/signals/ohlcvchecker" || exit 3
PY=.venv/bin/python
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
LOG="logs/p2ml_ext_tbbin_$(date -u +%Y%m%d).log"
log(){ echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" | tee -a "$LOG"; }
USD=reports/p2ml_ext_usd_2026_12_04.jsonl
CAD=reports/p2ml_ext_cad_2026_12_04.jsonl

for f in "$USD" "$CAD"; do
  [ -f "$f.pretbbin.bak" ] || cp "$f" "$f.pretbbin.bak"
  grep -v '"xgb_tb_bin"' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
done
log "stripped tb_bin rows; usd=$(grep -c . "$USD") cad=$(grep -c . "$CAD")"

for mkt in USD CAD; do
  f=$([ "$mkt" = USD ] && echo "$USD" || echo "$CAD")
  log "STAGE tb_bin_$mkt START"
  "$PY" src/phase2_ml_tune.py --market "$mkt" --folds all --families xgb_tb_bin --jsonl "$f" >>"$LOG" 2>&1
  log "STAGE tb_bin_$mkt END rc=$? rows=$(grep -c . "$f")"
  "$PY" src/phase2_ml_tune.py --summarize --jsonl "$f" --tag "ext_$(echo "$mkt" | tr A-Z a-z)_2026_12_04" >>"$LOG" 2>&1
  log "STAGE summarize_$mkt END rc=$?"
done
log "DONE"
