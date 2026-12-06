#!/usr/bin/env bash
# WI-004: throttled long-run wrapper — one heavy job at a time, CPU + memory capped.
# Usage: scripts/run_throttled.sh <log> <cmd...>
# Env: CPU_QUOTA (default 110%), MEM_MAX (default 6.5G)
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "usage: $0 <log> <cmd...>" >&2
  exit 2
fi

LOG="$1"; shift
CPU_QUOTA="${CPU_QUOTA:-110%}"
MEM_MAX="${MEM_MAX:-6.5G}"
CREDIT_LOG="$HOME/.hermes/cache/credit/credit.log"
CMD_STR="$*"
SELF=$$
utc() { date -u +%Y-%m-%dT%H:%M:%SZ; }

LOCKFILE="${XDG_RUNTIME_DIR:-$HOME/.hermes/cache}/run_throttled.lock"
exec 9>"$LOCKFILE"
if ! flock -n 9; then
  echo "REFUSE $(utc) another run_throttled.sh holds $LOCKFILE" >> "$LOG"
  exit 2
fi

{
  echo "START $(utc) quota=$CPU_QUOTA mem=$MEM_MAX cmd=$CMD_STR"
  echo "credit: $(tail -n1 "$CREDIT_LOG" 2>/dev/null || echo 'credit.log unavailable')"
} >> "$LOG"

t0="$(date +%s)"
rc=0
systemd-run --user --scope --quiet -p CPUQuota="$CPU_QUOTA" -p MemoryMax="$MEM_MAX" -- "$@" >> "$LOG" 2>&1 || rc=$?
t1="$(date +%s)"

{
  echo "END $(utc) EXIT $rc elapsed_s=$((t1 - t0))"
  echo "credit: $(tail -n1 "$CREDIT_LOG" 2>/dev/null || echo 'credit.log unavailable')"
} >> "$LOG"

if [ "$rc" -eq 137 ] || grep -qi 'oom' "$LOG"; then
  echo "OOM: rerun with --train-cap 1600000 (decision p2ml_decisions_2026_12_03.train_cap)" >> "$LOG"
fi

exit "$rc"
