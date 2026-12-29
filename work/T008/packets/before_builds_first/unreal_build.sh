#!/usr/bin/env bash
# Build an Unreal project's editor target (Win64, Development) with the engine's own Build.bat.
# Usage: orchestration/unreal_build.sh [project folder]     (a folder holding one .uproject; no folder: the default in orchestration/unreal_project.conf)
# Prints where the full log is, the end of it, the error lines, and a last line EXIT=<code>.
# Time limit: DD_UNREAL_TIMEOUT_S seconds (default 3000).
set -uo pipefail
cd "$(dirname "$0")/.."
source orchestration/unreal_common.sh
[[ $# -le 1 ]] || refuse "usage: orchestration/unreal_build.sh [project folder]"
select_project "${1:-}"
take_turn

LOG="$LOGDIR/build_$(date -u +%Y%m%dT%H%M%SZ).log"
run_win "$UE_ROOT_WIN\\Engine\\Build\\BatchFiles\\Build.bat" \
  "$EDITOR_TARGET Win64 Development -Project=\"$UPROJECT_WIN\" -WaitMutex" "${DD_UNREAL_TIMEOUT_S:-3000}" > "$LOG" 2>&1
rc=$?
echo "log: ${LOG#"$(pwd -P)"/}"
echo "--- last 25 lines ---"
tr -d '\r' < "$LOG" | tail -n 25
echo "--- error lines (first 15) ---"
tr -d '\r' < "$LOG" | grep -i -E "error|failed" | head -n 15
echo "EXIT=$rc"
exit 0
