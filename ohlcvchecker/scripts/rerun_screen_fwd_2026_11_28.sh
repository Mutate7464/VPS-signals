#!/usr/bin/env bash
# Finish the post-rebuild forward screen stages (A/B fwd labels) that the
# 2026-11-27 rerun left incomplete. The v2 (kept) and --set dropped stages
# already completed; only the 4 fwd stages run here. Resumable: phase2_screen_ab
# skips any feature whose ic_series_fwd_<tag>/<feature>.npz already exists.
set -u
cd ~/projects/signals/ohlcvchecker
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
LOG=logs/rerun_screen_fwd_2026_11_28.log
echo "=== fwd rerun start $(date -u) ===" > "$LOG"
run() {
  echo "--- START $* $(date -u) ---" >> "$LOG"
  /usr/bin/time -v .venv/bin/python "$@" >> "$LOG" 2>&1
  rc=$?
  echo "--- END $* rc=$rc $(date -u) ---" >> "$LOG"
}
run src/phase2_screen_fwd.py pers
run src/phase2_screen_fwd.py sign
run src/phase2_screen_fwd.py pers volctrl
run src/phase2_screen_fwd.py sign volctrl
echo "=== fwd rerun done $(date -u) ===" >> "$LOG"
