#!/usr/bin/env bash
# Run ONE test script from an Unreal project's Tests folder in the real editor window: visible, maximized, brought to the front.
# Every run saves the screen into work/unreal_logs/shots/<run> every 30 seconds, so the QA Tester can read the pictures.
# Usage: orchestration/unreal_test.sh <name>.py [project folder]     (a plain file name, for example smoke_test.py; the folder holds one .uproject, no folder: the default in orchestration/unreal_project.conf)
# A test may rewrite its own result file in Tests/.
# Prints the test's result file if it has one (<name minus _test>_result.txt), the end of the editor log, the screenshot folder, and a last line EXIT=<code>.
# The wrapper's own log file is empty in this mode; the editor's log is in the project folder under Saved/Logs.
# Time limit: DD_UNREAL_TIMEOUT_S seconds (default 1200).
set -uo pipefail
cd "$(dirname "$0")/.."
source orchestration/unreal_common.sh
[[ $# -ge 1 && $# -le 2 ]] || refuse "usage: orchestration/unreal_test.sh <name>.py [project folder]"
NAME="$1"
[[ "$NAME" =~ ^[A-Za-z0-9_]+\.py$ ]] || refuse "the test must be a plain file name like smoke_test.py (letters, digits, underscore)"
select_project "${2:-}"
[[ -f "$PROJECT/Tests/$NAME" ]] || refuse "there is no test Tests/$NAME"

take_turn
SCRIPT_WIN="$PROJECT_WIN\\Tests\\$NAME"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
LOG="$LOGDIR/test_${NAME%.py}_$STAMP.log"
SHOTDIR="$LOGDIR/shots/test_${NAME%.py}_$STAMP"
# Every test runs in the real editor window: visible, maximized, brought to the front. The editor runs the test, then
# holds the window open for 45 seconds (orchestration/unreal_hold.py) so it can be seen and screenshotted, then closes
# itself. The screen is saved into $SHOTDIR while it runs.
HOLD_WIN="$(wslpath -w "$(pwd -P)/orchestration/unreal_hold.py")"
run_win_window "$UE_ROOT_WIN\\Engine\\Binaries\\Win64\\UnrealEditor.exe" \
  "\"$UPROJECT_WIN\" -ExecCmds=\"py $SCRIPT_WIN, py $HOLD_WIN\" -unattended -nosplash" "${DD_UNREAL_TIMEOUT_S:-1200}" "$SHOTDIR" > "$LOG" 2>&1
rc=$?
echo "log: ${LOG#"$(pwd -P)"/}"
echo "screenshots: ${SHOTDIR#"$(pwd -P)"/} ($(ls "$SHOTDIR" 2>/dev/null | wc -l) files)"
for cand in "${NAME%_test.py}_result.txt" "${NAME%.py}_result.txt"; do
  if [[ -f "$PROJECT/Tests/$cand" ]]; then
    echo "--- Tests/$cand (first 80 lines) ---"
    sed 's/^\xEF\xBB\xBF//' "$PROJECT/Tests/$cand" | tr -d '\r' | head -n 80
    break
  fi
done
EDLOG="$PROJECT/Saved/Logs/${UPROJECT%.uproject}.log"
if [[ -f "$EDLOG" ]]; then echo "--- end of the editor log ---"; tr -d '\r' < "$EDLOG" | tail -n 15; fi
tr -d '\r' < "$LOG" | tail -n 5
if [[ -f "$EDLOG" ]]; then echo "--- warnings and errors in the editor log: read these and report the new ones ---"; python3 -I orchestration/editor_log.py "$EDLOG"; fi
echo "EXIT=$rc"
exit 0
