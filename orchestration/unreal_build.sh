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
take_turn build

STARTED="$(mktemp "$LOGDIR/.build_started_XXXXXX")"   # for the late edits, below
LOG="$LOGDIR/build_$(date -u +%Y%m%dT%H%M%SZ).log"
run_win "$UE_ROOT_WIN\\Engine\\Build\\BatchFiles\\Build.bat" \
  "$EDITOR_TARGET Win64 Development -Project=\"$UPROJECT_WIN\" -WaitMutex" "${DD_UNREAL_TIMEOUT_S:-3000}" > "$LOG" 2>&1
rc=$?
# The late edits: a file saved while this build ran may have been compiled as it was before, and the next build would then call it
# up to date. Its time is set to now, so that the next build compiles it. Nothing in the file changes.
LATE="$(find "$PROJECT/Source" -newer "$STARTED" \( -name '*.cpp' -o -name '*.h' \) -print 2>/dev/null)"
rm -f "$STARTED"
if [[ -n "$LATE" ]]; then
  while IFS= read -r f; do touch -c "$f" 2>/dev/null || echo "could not set the time of $(basename "$f"): save it again before you build"; done <<< "$LATE"
  echo "SAVED WHILE THIS BUILD RAN, so perhaps not in it (build again if one of these is yours): $(basename -a $LATE | tr '\n' ' ')"
fi
echo "log: ${LOG#"$(pwd -P)"/}"
echo "--- last 25 lines ---"
tr -d '\r' < "$LOG" | tail -n 25
echo "--- error lines (first 15) ---"
tr -d '\r' < "$LOG" | grep -i -E "error|failed" | head -n 15
echo "EXIT=$rc"
exit 0
