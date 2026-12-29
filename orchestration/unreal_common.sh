#!/usr/bin/env bash
# Shared by orchestration/unreal_build.sh and orchestration/unreal_test.sh (sourced, never run on its own).
# Runs from WSL on the user's PC and reaches Unreal through Windows interop. It can build and test any Unreal project:
# the project folder is an optional last argument of each wrapper (a Windows path like C:\Users\me\MyProject or a WSL path),
# and orchestration/unreal_project.conf names the default project used when none is given. It does not look at git or commits: whatever is in the project folder is built and tested as it is. Every refusal prints a reason and a last line EXIT=126.

refuse() { echo "$(basename "$0"): refused: $1" >&2; echo "EXIT=126"; exit 0; }

conf_get() {   # read KEY from the conf as plain text (the file is never sourced or executed)
  local v
  v="$(grep -m1 -E "^$1=" orchestration/unreal_project.conf 2>/dev/null | cut -d= -f2- | tr -d '\r')"
  [[ -n "$v" ]] || refuse "orchestration/unreal_project.conf has no $1"
  printf '%s' "$v"
}

UE_ROOT_WIN="$(conf_get UE_ROOT_WIN)"; REPO_WIN="$(conf_get REPO_WIN)"; PROJECT_REL="$(conf_get PROJECT_REL)"
UPROJECT="$(conf_get UPROJECT)"; EDITOR_TARGET="$(conf_get EDITOR_TARGET)"

for tool in wslpath git.exe powershell.exe base64 iconv; do
  command -v "$tool" >/dev/null 2>&1 || refuse "$tool not found: these wrappers only work from WSL on the user's PC"
done

REPO="$(wslpath -u "$REPO_WIN")"
UE_ROOT="$(wslpath -u "$UE_ROOT_WIN")"
[[ -d "$UE_ROOT/Engine" ]] || refuse "Unreal is not at $UE_ROOT_WIN"

# select_project [folder]: pick the project to work on. No folder: the default from the conf. A folder: any directory that holds one .uproject file.
select_project() {
  local arg="${1:-}" f n
  if [[ -z "$arg" ]]; then
    PROJECT="$REPO/$PROJECT_REL"
  else
    if [[ "$arg" =~ ^[A-Za-z]:[\\/] ]]; then PROJECT="$(wslpath -u "$arg")"; else PROJECT="$arg"; fi
    [[ -d "$PROJECT" ]] || refuse "there is no project folder $arg"
    PROJECT="$(cd "$PROJECT" && pwd -P)"
    n=0
    for f in "$PROJECT"/*.uproject; do [[ -f "$f" ]] && { n=$((n+1)); UPROJECT="$(basename "$f")"; }; done
    [[ $n -eq 1 ]] || refuse "$arg must hold exactly one .uproject file (found $n)"
    EDITOR_TARGET="${UPROJECT%.uproject}Editor"
    [[ "$PROJECT" == "$REPO/$PROJECT_REL" ]] && { UPROJECT="$(conf_get UPROJECT)"; EDITOR_TARGET="$(conf_get EDITOR_TARGET)"; }
  fi
  [[ -f "$PROJECT/$UPROJECT" ]] || refuse "the project is not there: $PROJECT/$UPROJECT"
  PROJECT_WIN="$(wslpath -w "$PROJECT")"
  UPROJECT_WIN="$PROJECT_WIN\\$UPROJECT"
}

# run_win <exe, Windows path> <argument string> <timeout seconds>
# Starts the program, waits, and if the time runs out stops only the process it started. Returns its exit code (124 on timeout).
run_win() {
  local ps
  ps="\$ProgressPreference='SilentlyContinue'; \$ErrorActionPreference='Stop'; \$p = Start-Process -FilePath '$1' -ArgumentList '$2' -PassThru -NoNewWindow; \$null = \$p.Handle; \
if (-not \$p.WaitForExit($(( $3 * 1000 )))) { & taskkill.exe /T /F /PID \$p.Id | Out-Null; Write-Output 'unreal wrapper: timed out; stopped the process it started'; exit 124 }; exit \$p.ExitCode"
  powershell.exe -NoProfile -NonInteractive -EncodedCommand "$(printf '%s' "$ps" | iconv -f UTF-8 -t UTF-16LE | base64 -w0)" < /dev/null 9>&-
}

# run_win_window <exe, Windows path> <argument string> <timeout seconds> <screenshot folder, WSL path>
# Starts the editor in its real window through orchestration/unreal_window.ps1: the window is maximized and brought
# to the front once, when it opens, and a picture is saved into the screenshot folder every 30 seconds. Returns the editor's exit code
# (124 on timeout; the process it started is the only one stopped).
run_win_window() {
  local script_win exe_b64 args_b64 shot_b64
  script_win="$(wslpath -w "$(pwd -P)/orchestration/unreal_window.ps1")"
  exe_b64="$(printf '%s' "$1" | base64 -w0)"
  args_b64="$(printf '%s' "$2" | base64 -w0)"
  shot_b64="$(printf '%s' "$(wslpath -w "$4")" | base64 -w0)"
  powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "$script_win" \
    -ExeB64 "$exe_b64" -ArgsB64 "$args_b64" -ShotDirB64 "$shot_b64" -TimeoutS "$3" < /dev/null 9>&-
}

LOGDIR="$(pwd -P)/work/unreal_logs"
mkdir -p "$LOGDIR"

# take_turn [build]: a build and an open editor get in each other's way, so they take turns. A waiting build goes before a
# waiting test (December 25, 2026): a build takes about a minute, and one good build serves everybody. The system gives the
# turn back when this script ends, however it ends. If it cannot be had within 60 minutes, the work goes on and says so
# A test started by an agent says how many tests are ahead of it, once a minute, and gives up cleanly (EXIT=125) 10 minutes
# before the agent's own time runs out, so that it can still write its report (December 27, 2026: three jobs had died in line).
# (it was 8 until 11:12 AM Eastern, December 25: with eight tests in line, five editors opened at once and blocked the builds).
take_turn() {
  local end=$((SECONDS + ${DD_TURN_WAIT_S:-3600})) got=""
  exec 9>"$LOGDIR/unreal_tool.lock" 8>"$LOGDIR/build_waiting.lock"
  if [[ "${1:-}" == build ]]; then
    flock -s 8                                  # "a build is waiting": seen by the tests below
    flock -w "${DD_TURN_WAIT_S:-3600}" 9 && got=1
  else
    # First come, first served (December 25, 2026, 12:20 PM Eastern): before, any test in line could be next, and one had
    # waited 29 minutes while newer ones went ahead. Each test leaves a ticket; only the oldest one still alive may go.
    local tickets="$LOGDIR/turn_tickets" mine first pid
    mkdir -p "$tickets"
    mine="$tickets/$(date +%s%N).$$"; : > "$mine"
    local ahead f said=0 left=""
    if [[ -n "${DD_RUNNER_DEADLINE:-}" ]]; then
      left=$(( DD_RUNNER_DEADLINE - $(date +%s) - 600 )); (( left < 60 )) && left=60
      (( SECONDS + left < end )) && end=$(( SECONDS + left ))
    fi
    while (( SECONDS < end )); do
      if (( SECONDS >= said )); then
        ahead=0
        for f in "$tickets"/*; do
          [[ "$f" == "$mine" ]] && break
          kill -0 "${f##*.}" 2>/dev/null && ahead=$((ahead + 1))
        done
        echo "TURN: $ahead test(s) ahead of this one in line, besides any test or build running now"
        said=$((SECONDS + 60))
      fi
      first=""
      for first in "$tickets"/*; do
        pid="${first##*.}"
        if kill -0 "$pid" 2>/dev/null; then break; fi
        rm -f "$first"; first=""
      done
      if [[ "$first" == "$mine" ]] && flock -n 8; then flock -u 8; if flock -n 9; then got=1; break; fi; fi
      sleep 2
    done
    rm -f "$mine"
    if [[ -z "$got" && -n "$left" ]]; then
      echo "TURN: gave up. The editor did not come free in time and this run is nearly over. No test was run: write the report now, say NOT RUN, and name the script so that the next run can start it."
      echo "EXIT=125"; exit 0
    fi
  fi
  exec 8>&-
  [[ -n "$got" ]] || echo "note: another build or test still had the turn after 60 minutes; going on anyway"
}
