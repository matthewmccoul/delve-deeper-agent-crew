#!/usr/bin/env bash
# Take one screenshot of the Unreal editor window of the test that is running now, whenever the task needs it.
# Start the test in the background first (orchestration/unreal_test.sh), then run this while the editor is open.
# It leaves the focus alone, saves a PNG of the editor into that run's screenshot folder, and prints the path.
# Read the PNG with the Read tool. Usage: orchestration/unreal_shot.sh <label>   (letters, digits, underscore or hyphen, for example torch_close)
# It refuses when no test window is open. The timed screenshots every 30 seconds are taken by the test wrapper as well.
set -uo pipefail
cd "$(dirname "$0")/.."
source orchestration/unreal_common.sh
[[ $# -eq 1 ]] || refuse "usage: orchestration/unreal_shot.sh <label>"
LABEL="$1"
[[ "$LABEL" =~ ^[A-Za-z0-9_-]+$ ]] || refuse "the label must be letters, digits, underscore or hyphen"
ACTIVE="${DD_SHOT_ACTIVE:-$LOGDIR/shots/ACTIVE}"   # the override is only for testing this command with a program that is not the editor
[[ -f "$ACTIVE" ]] || refuse "no Unreal test window is open; start unreal_test.sh in the background, then take the screenshot while it runs"
DIR_WIN="$(sed -n 1p "$ACTIVE" | tr -d '\r')"
PID="$(sed -n 2p "$ACTIVE" | tr -d '\r')"
[[ "$PID" =~ ^[0-9]+$ ]] || refuse "the record of the open test window is damaged"
OUT_WSL="$(wslpath -u "$DIR_WIN")/manual_${LABEL}_$(date +%H-%M-%S).png"
OUT_WIN="$(wslpath -w "$OUT_WSL")"
OUT_B64="$(printf '%s' "$OUT_WIN" | base64 -w0)"
SCRIPT_WIN="$(wslpath -w "$(pwd -P)/orchestration/unreal_shot.ps1")"
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "$SCRIPT_WIN" -EditorPid "$PID" -OutB64 "$OUT_B64" < /dev/null
rc=$?
echo "screenshot: ${OUT_WSL#"$(pwd -P)"/}"
echo "EXIT=$rc"
exit 0
