#!/usr/bin/env bash
# P2-ML continuous runner (supervisor) — one large continuous run.
# Stages run one at a time (per market → RAM released on exit), auto-restart on
# error (backoff), auto-advance on completion, summarize at the end.
#
# Detached start (survives Hermes / session end) — recommended:
#   systemd-run --user --unit=p2ml-continuous --collect \
#     -p CPUQuota=110% -p MemoryMax=6.5G -p MemorySwapMax=0 \
#     bash ~/projects/signals/ohlcvchecker/scripts/p2ml_continuous.sh
# Status / stop:
#   systemctl --user status p2ml-continuous ; systemctl --user stop p2ml-continuous
# Logs:
#   tail -f ~/projects/signals/ohlcvchecker/logs/p2ml_continuous_$(date -u +%Y%m%d).log
#
# Env: SLEEP (retry backoff s, 60) · MAX_ATTEMPTS (1000)
set -uo pipefail
cd "$HOME/projects/signals/ohlcvchecker" || exit 3

PY=".venv/bin/python"
LOG="logs/p2ml_continuous_$(date -u +%Y%m%d).log"
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
SLEEP="${SLEEP:-60}"
MAX_ATTEMPTS="${MAX_ATTEMPTS:-1000}"

TUNE_JSONL="reports/p2ml_tune_2026_12_03.jsonl"
WF_USD="reports/p2ml_wf_usd_2026_12_04.jsonl";   WF_CAD="reports/p2ml_wf_cad_2026_12_04.jsonl"
EXT_USD="reports/p2ml_ext_usd_2026_12_04.jsonl"; EXT_CAD="reports/p2ml_ext_cad_2026_12_04.jsonl"
# Tier A families (walk-forward) + controls; WI-008 deferred targets + controls
TIER_A="lgb_xs,xgb_volreg,xgb_rvol,lgb_huber_vnr,control_ridge_mutant,control_ridge_shuffled"
EXT="lgb_huber_lvol,ridge_lvol,lgb_huber_dist_ext,ridge_dist_ext,lgb_huber_lmfemae,ridge_lmfemae,xgb_tb_bin,xgb_meta,control_ridge_mutant,control_ridge_shuffled"

utc(){ date -u +%Y-%m-%dT%H:%M:%SZ; }
log(){ echo "[$(utc)] $*" | tee -a "$LOG"; }
purge(){ sync; }
ge(){ [ "$(grep -c . "$1" 2>/dev/null || echo 0)" -ge "$2" ]; }

# stage table: name | completion_probe | command
STAGES=(
  "tune_USD|ge $TUNE_JSONL 160|$PY src/phase2_ml_tune.py --market USD --jsonl $TUNE_JSONL"
  "tune_CAD|ge $TUNE_JSONL 160|$PY src/phase2_ml_tune.py --market CAD --jsonl $TUNE_JSONL"
  "wf_USD|ge $WF_USD 160|$PY src/phase2_ml_tune.py --market USD --folds all --families $TIER_A --jsonl $WF_USD"
  "wf_CAD|ge $WF_CAD 160|$PY src/phase2_ml_tune.py --market CAD --folds all --families $TIER_A --jsonl $WF_CAD"
  "ext_USD|ge $EXT_USD 420|$PY src/phase2_ml_tune.py --market USD --folds all --families $EXT --jsonl $EXT_USD"
  "ext_CAD|ge $EXT_CAD 380|$PY src/phase2_ml_tune.py --market CAD --folds all --families $EXT --jsonl $EXT_CAD"
)

# Self-test: exercises the retry/restart + completion path (no real compute).
sel_cmd(){ c=$(cat /tmp/p2ml_selftest.c 2>/dev/null); c=${c:-0}; c=$((c+1)); echo "$c" > /tmp/p2ml_selftest.c; echo "selftest-run-$c"; [ "$c" -ge 2 ] && touch /tmp/p2ml_selftest.done; }
if [ "${SELFTEST:-0}" = "1" ]; then
  rm -f /tmp/p2ml_selftest.c /tmp/p2ml_selftest.done
  STAGES=("selftest|[ -f /tmp/p2ml_selftest.done ]|sel_cmd")
  SLEEP=1; MAX_ATTEMPTS=5
fi

run_stage(){
  local name="$1" probe="$2" cmd="$3" a=0 rc
  if eval "$probe"; then log "STAGE $name already COMPLETE — skip"; return 0; fi
  if [ "${DRYRUN:-0}" = "1" ]; then log "DRYRUN would run [$name]: $cmd"; return 0; fi
  while [ "$a" -lt "$MAX_ATTEMPTS" ]; do
    a=$((a+1))
    log "STAGE $name attempt $a START memavail=$(awk '/MemAvailable/{print $2}' /proc/meminfo)kB"
    purge
    eval "$cmd" >> "$LOG" 2>&1
    rc=$?
    log "STAGE $name attempt $a END rc=$rc"
    if [ "$rc" -eq 0 ] && eval "$probe"; then log "STAGE $name COMPLETE"; return 0; fi
    log "STAGE $name not complete (rc=$rc); retry in ${SLEEP}s"
    sleep "$SLEEP"
  done
  log "STAGE $name GAVE UP after $MAX_ATTEMPTS attempts"; return 1
}

log "SUPERVISOR START pid=$$"
fail=0
for s in "${STAGES[@]}"; do
  IFS='|' read -r name probe cmd <<< "$s"
  run_stage "$name" "$probe" "$cmd" || { fail=1; break; }
done
if [ "$fail" -eq 0 ] && [ "${SELFTEST:-0}" != "1" ]; then
  log "ALL STAGES COMPLETE — summarizing"
  for pair in "$TUNE_JSONL:tune_2026_12_04" "$WF_USD:wf_usd_2026_12_04" "$WF_CAD:wf_cad_2026_12_04" "$EXT_USD:ext_usd_2026_12_04" "$EXT_CAD:ext_cad_2026_12_04"; do
    f="${pair%%:*}"; tag="${pair##*:}"
    [ -s "$f" ] && "$PY" src/phase2_ml_tune.py --summarize --jsonl "$f" --tag "$tag" >> "$LOG" 2>&1
  done
  log "SUMMARIES DONE"
fi
log "SUPERVISOR END fail=$fail"
exit "$fail"
