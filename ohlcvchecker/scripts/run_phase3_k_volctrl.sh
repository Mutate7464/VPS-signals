#!/usr/bin/env bash
# Phase 3 probe v2: K = 300/yr total (200 CAD + 100 USD, human 2026-11-28),
# plus the volatility-bucket control (option A) on both feature arms.
set -u
cd /home/yycuser/projects/signals/ohlcvchecker
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
LOG=logs/phase3_probe_k300_2026_11_28.log
echo "=== phase3 probe v2 (K300 + volctrl) start $(date -u) ===" > "$LOG"
run() { echo "--- START $* $(date -u) ---" >> "$LOG"; .venv/bin/python "$@" >> "$LOG" 2>&1; echo "--- END $* rc=$? $(date -u) ---" >> "$LOG"; }
run src/phase3_probe.py --features shortlist --out reports/03_probe_H90U5_shortlist.csv
run src/phase3_probe.py --features all --max-train-rows 1200000 --out reports/03_probe_H90U5_all92.csv
run src/phase3_probe.py --features shortlist --volctrl --out reports/03_probe_H90U5_shortlist_volctrl.csv
run src/phase3_probe.py --features all --max-train-rows 1200000 --volctrl --out reports/03_probe_H90U5_all92_volctrl.csv
echo "=== phase3 probe v2 done $(date -u) ===" >> "$LOG"
