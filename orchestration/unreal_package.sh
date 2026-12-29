#!/usr/bin/env bash
# Package the game for Windows (Shipping), from a fresh copy, so the crew's builds and tests are not held up.
# Usage: orchestration/unreal_package.sh        The Producer runs this. Written December 27, 2026.
# Copies the project (without Saved, Intermediate and Binaries) to C:\src\a8_package\DelveDeeperTest, packages the copy there,
# and puts the finished game in C:\src\a8_package\out. The crew's own project is only read.
set -uo pipefail
cd "$(dirname "$0")/.."
source orchestration/unreal_common.sh
select_project ""
LOG="$LOGDIR/package_$(date -u +%Y%m%dT%H%M%SZ).log"
DST='C:\src\a8_package\DelveDeeperTest'; OUT='C:\src\a8_package\out'
mkdir -p /mnt/c/src/a8_package
# Copy only when no build or test is running, so no half-written file is taken.
# And copy only a game that builds: half-finished code from another job failed the third packaging (3:50 AM, December 27).
ok=""
for try in 1 2 3 4 5 6; do
  take_turn build
  run_win "$UE_ROOT_WIN\\Engine\\Build\\BatchFiles\\Build.bat" "$EDITOR_TARGET Win64 Development -Project=\"$UPROJECT_WIN\" -WaitMutex" 3000 > "$LOG.check" 2>&1 && { ok=1; break; }
  flock -u 9; exec 9>&-; echo "the game does not build right now (try $try); waiting 3 minutes"; sleep 180
done
[[ -n "$ok" ]] || { echo "the game never built in six tries, see $LOG.check"; echo "EXIT=6"; exit 0; }
run_win 'C:\Windows\System32\robocopy.exe' "\"$PROJECT_WIN\" \"$DST\" /MIR /XD \"$PROJECT_WIN\\Saved\" \"$PROJECT_WIN\\Intermediate\" \"$PROJECT_WIN\\Binaries\" \"$PROJECT_WIN\\DerivedDataCache\" \"$DST\\Saved\" \"$DST\\Intermediate\" \"$DST\\Binaries\" Intermediate Binaries /NFL /NDL /NP /R:2 /W:2" 900 > "$LOG" 2>&1
rc=$?; flock -u 9; exec 9>&-
(( rc < 8 )) || { echo "the copy failed ($rc), see $LOG"; echo "EXIT=$rc"; exit 0; }
COMMON="-project=\"$DST\\$UPROJECT\" -noP4 -unattended -utf8output -platform=Win64 -clientconfig=Shipping"
UAT="$UE_ROOT_WIN\\Engine\\Build\\BatchFiles\\RunUAT.bat"
# Compiling takes the crew's turn: only one Unreal build can run on this machine at a time. Cooking and packing do not.
take_turn build
run_win "$UAT" "BuildCookRun $COMMON -build -skipcook" "${DD_UNREAL_TIMEOUT_S:-5400}" >> "$LOG" 2>&1
rc=$?; flock -u 9; exec 9>&-
if [[ $rc -eq 0 ]]; then
  run_win "$UAT" "BuildCookRun $COMMON -skipbuild -cook -stage -pak -archive -archivedirectory=\"$OUT\"" "${DD_UNREAL_TIMEOUT_S:-5400}" >> "$LOG" 2>&1
  rc=$?
fi
echo "log: $LOG"
tr -d '\r' < "$LOG" | tail -n 25 | cut -c1-300
echo "--- error lines (first 25) ---"
tr -d '\r' < "$LOG" | grep -E "[Ee]rror:|ERROR|BUILD FAILED" | sort -u | head -n 25 | cut -c1-300
echo "EXIT=$rc"
