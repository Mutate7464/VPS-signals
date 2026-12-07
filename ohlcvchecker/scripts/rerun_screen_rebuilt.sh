#!/usr/bin/env bash
# Rerun the Phase-2 screen suite on the rebuilt (ret1-fixed) features store.
# Checkpoints under data/processed/interim/ic_series_* resume automatically.
set -u
cd ~/projects/signals/ohlcvchecker
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
LOG=logs/rerun_screen_rebuilt_2026_11_27.log
echo "=== rerun start $(date -u) ===" > "$LOG"
run() {
  echo "--- START $* $(date -u) ---" >> "$LOG"
  /usr/bin/time -v .venv/bin/python "$@" >> "$LOG" 2>&1
  rc=$?
  echo "--- END $* rc=$rc $(date -u) ---" >> "$LOG"
}
run src/phase2_screen_v2.py
run src/phase2_screen_v2.py --set dropped --tag dropped
run src/phase2_screen_fwd.py pers
run src/phase2_screen_fwd.py sign
run src/phase2_screen_fwd.py pers volctrl
run src/phase2_screen_fwd.py sign volctrl
echo "=== rerun done $(date -u) ===" >> "$LOG"
