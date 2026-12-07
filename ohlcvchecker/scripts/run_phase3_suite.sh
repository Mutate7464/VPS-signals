#!/usr/bin/env bash
# Phase 3 full tabular suite (human 2026-11-28). Sequential, resumable, checkpointed.
#   A) per-cell shortlist arm across the whole C grid (12 cells)
#   B) 92-feature arm on the priority cell (H90 U5)
# Sequence models (1D-CNN/TCN/GRU) are a separate stage and are NOT in this run.
set -u
cd /home/yycuser/projects/signals/ohlcvchecker
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
LOG=logs/phase3_suite_2026_11_28.log
echo "=== phase3 suite start $(date -u) ===" > "$LOG"
run() { echo "--- START $* $(date -u) ---" >> "$LOG"; .venv/bin/python "$@" >> "$LOG" 2>&1; echo "--- END $* rc=$? $(date -u) ---" >> "$LOG"; }
run src/phase3_suite.py --arm shortlist --cells all --families linear_l2,linear_l1,linear_en,lightgbm,xgboost,catboost \
    --out reports/03_suite_shortlist.csv
run src/phase3_suite.py --arm all92 --cells lbl_o_hit_90_5 --families linear_l2,linear_en,lightgbm,xgboost,catboost \
    --out reports/03_suite_all92_H90U5.csv
echo "=== phase3 suite done $(date -u) ===" >> "$LOG"
