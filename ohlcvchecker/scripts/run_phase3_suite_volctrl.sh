#!/usr/bin/env bash
# Phase 3 controlled pass (human 2026-11-28): same families/grid as the raw suite but
# under the volatility-bucket control (features ranked within (date, natr_34 quintile)),
# so raw lifts are comparable evidence. Waits for the raw suite to finish first, then runs
# sequentially, resumable, checkpointed.
set -u
cd /home/yycuser/projects/signals/ohlcvchecker
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
LOG=logs/phase3_suite_volctrl_2026_11_28.log
echo "=== volctrl suite: waiting for the raw suite $(date -u) ===" > "$LOG"
# wait for the raw suite to finish (or die) before starting a second heavy job
while pgrep -f "phase3_suite.py" >/dev/null; do sleep 120; done
echo "raw suite no longer running; starting controlled pass $(date -u)" >> "$LOG"
run() { echo "--- START $* $(date -u) ---" >> "$LOG"; .venv/bin/python "$@" >> "$LOG" 2>&1; echo "--- END $* rc=$? $(date -u) ---" >> "$LOG"; }
run src/phase3_suite.py --arm shortlist --cells all --volctrl \
    --families linear_l2,linear_l1,linear_en,lightgbm,xgboost,catboost \
    --out reports/03_suite_shortlist_volctrl.csv
run src/phase3_suite.py --arm all92 --cells lbl_o_hit_90_5 --volctrl \
    --families linear_l2,linear_en,lightgbm,xgboost,catboost \
    --out reports/03_suite_all92_H90U5_volctrl.csv
echo "=== volctrl suite done $(date -u) ===" >> "$LOG"
