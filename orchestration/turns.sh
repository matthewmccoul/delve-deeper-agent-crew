#!/usr/bin/env bash
# Shows who has the Unreal editor now and who is waiting for it. It only looks. (The Producer, December 25, 2026.)
cd "$(dirname "$0")/.." || exit 1
echo "$(TZ=America/New_York date '+%-I:%M %p') Eastern"
last=$(ls -t work/unreal_logs/build_2*.log work/unreal_logs/test_*.log 2>/dev/null | head -1)
echo "Last to start: $(basename "$last"), $(( ($(date +%s) - $(stat -c %Y "$last")) / 60 )) minutes since it last wrote (a test writes nothing here while it runs)"
echo "Running or in line (a build goes before a test; the time is since it asked):"
ps -eo etime=,args= | grep -E 'bash [^ ]*orchestration/unreal_(build|test)\.sh' | grep -vE 'claude|bash -c|grep' \
  | sed -E 's#^ *([^ ]+) .*orchestration/unreal_(build|test)\.sh ?#  \1  \2 #' | sort -u -k2,3 | sort -r
echo "Waiting here is not a stall. Start yours in the foreground with a timeout of 4500000; it takes its turn by itself and comes back when it is done."
