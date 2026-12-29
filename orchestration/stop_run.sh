#!/usr/bin/env bash
# Stop one run by hand and leave a line saying why, so nobody takes it for a stall.
# Usage: orchestration/stop_run.sh <full label, for example T008-sw-chests> "<why>"
set -uo pipefail
cd "$(dirname "$0")/.."
[[ $# -eq 2 && -n "$2" ]] || { echo "usage: $0 <label> \"<why>\"" >&2; exit 2; }
LABEL="$1"; TASK="${LABEL%%-*}"
PIDS="$(ps -eo pid=,args= | awk -v l="$LABEL" '{for(i=3;i<=NF;i++) if($i ~ /invoke_agent\.sh$/ && $(i-1) ~ /bash$/ && $(i+3)==l) print $1; if(/token_pace\.py run/ && index($0,"--label " l " ")) print $1}')"
LIVE="$(ls -t work/"$TASK"/live/"$LABEL"__*.jsonl 2>/dev/null | head -1)"
[[ -n "$PIDS" ]] || { echo "no run called $LABEL is going now" >&2; exit 1; }
[[ -n "$LIVE" ]] && printf '%s\n' "$2" > "${LIVE%.jsonl}.stopped"
tree() { local c; for c in $(ps -o pid= --ppid "$1"); do tree "$c"; done; echo "$1"; }
for p in $PIDS; do for k in $(tree "$p"); do kill -TERM "$k" 2>/dev/null; done; done
python3 -I orchestration/failure_log.py append --task "$TASK" --label "$LABEL" --kind stopped-by-hand --summary "stopped by hand: $2" --evidence "$LIVE" --source producer || true
echo "stopped $LABEL: $2"
