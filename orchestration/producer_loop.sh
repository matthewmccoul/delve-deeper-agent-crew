#!/bin/bash
# producer_loop.sh <task> [max_runs]
# Restarts the Producer after each stop. It keeps going only while its last reply ends with
# "LOOP: continue". It stops on "LOOP: stop-done", on "LOOP: stop-serious",
# when a run is refused or fails, when no LOOP line is found, or at max_runs.
# Standard tools only. Started by the chat session. Never edited by agents.
set -u
cd "$(dirname "$0")/.." || exit 1
TASK="${1:?task, for example T002}"
MAX="${2:-30}"
export DD_TASK_PREFIX="${TASK}-"
BRIEF="work/${TASK}/briefs/producer-continue.md"
OUT="work/${TASK}/loop.out"

log() { echo "$(date -u +%Y%m%dT%H%M%SZ) $*" | tee -a "$OUT"; }

if [ ! -f "$BRIEF" ]; then
  log "NO BRIEF: $BRIEF"
  exit 1
fi

n=1
while [ "$n" -le "$MAX" ]; do
  label="${TASK}-producer-loop-${n}"
  log "RUN $n: $label"
  orchestration/invoke_agent.sh development-producer "$BRIEF" "$label" --timeout 14400 >> "$OUT" 2>&1
  rc=$?
  f=$(ls -t agent_design/tests/logs/ 2>/dev/null | grep "^${label}__" | head -n 1)
  reply=""
  if [ -n "$f" ]; then
    reply=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1])).get("result", ""))' "agent_design/tests/logs/$f" 2>/dev/null)
  fi
  last=$(printf '%s\n' "$reply" | grep -o 'LOOP: [a-z-]*' | tail -n 1)
  log "RUN $n: exit=$rc loop=${last:-none} log=${f:-none}"
  if [ "$rc" -ne 0 ]; then
    log "STOP: run $n failed or was refused (exit $rc); the chat session must read the log"
    exit 1
  fi
  case "$last" in
    "LOOP: continue") n=$((n + 1)) ;;
    "LOOP: stop-done") log "STOP: the work is done (run $n)"; exit 0 ;;
    "LOOP: stop-serious") log "STOP: a serious or critical question is waiting for the user (run $n)"; exit 0 ;;
    *) log "STOP: run $n gave no LOOP line; the chat session must read its reply"; exit 1 ;;
  esac
done
log "STOP: reached $MAX runs"
exit 0
