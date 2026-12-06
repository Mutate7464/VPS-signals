#!/usr/bin/env bash
# Phase 3 probe: Precision@K on the gated C cell (H90 U5), both feature arms.
set -u
cd ~/projects/signals/ohlcvchecker
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
LOG=logs/phase3_probe_2026_11_28.log
echo "=== phase3 probe start $(date -u) ===" > "$LOG"
run() { echo "--- START $* $(date -u) ---" >> "$LOG"; .venv/bin/python "$@" >> "$LOG" 2>&1; echo "--- END $* rc=$? $(date -u) ---" >> "$LOG"; }
run src/phase3_probe.py --features shortlist --out reports/03_probe_H90U5_shortlist.csv
run src/phase3_probe.py --features all --max-train-rows 1200000 --out reports/03_probe_H90U5_all92.csv
echo "=== phase3 probe done $(date -u) ===" >> "$LOG"
