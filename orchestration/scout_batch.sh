#!/usr/bin/env bash
# Start up to 3 asset scouts at the same time and wait for all of them. Only the Asset Curator has this command.
# Usage: orchestration/scout_batch.sh <batch-name> <brief.md> [<brief.md> <brief.md>]
# Each brief becomes one run of development-asset-scout (haiku, medium) through orchestration/invoke_agent.sh, so
# every guard there applies. Each scout has its own cap (DD_SCOUT_CAP_USD, default 0.50) and limit (900 s).
# Output: one block per scout with the end of its reply. Exit 0 only if every scout exited 0.
set -uo pipefail
cd "$(dirname "$0")/.."
[[ $# -ge 2 && $# -le 4 ]] || { echo "usage: $0 <batch-name> <brief.md> [<brief.md> <brief.md>]  (at most 3 scouts at once)" >&2; exit 2; }
BATCH="$1"; shift
[[ "$BATCH" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad batch name (letters, digits, . _ - only)" >&2; exit 2; }
for b in "$@"; do [[ -f "$b" ]] || { echo "brief not found: $b" >&2; exit 2; }; done
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
if [[ -n "${DD_SCOUT_CAP_USD:-}" ]]; then export DD_MAX_BUDGET_USD="$DD_SCOUT_CAP_USD"; fi   # a dollar cap only if one is set
PIDS=(); n=0
for b in "$@"; do
  n=$(( n + 1 ))
  ( orchestration/invoke_agent.sh development-asset-scout "$b" "${DD_TASK_PREFIX:-}scout-${BATCH}-${n}" --timeout 900 >"$OUT/$n.out" 2>&1; echo $? >"$OUT/$n.rc" ) &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p" 2>/dev/null; done
FAILED=0; n=0
for b in "$@"; do
  n=$(( n + 1 ))
  RC="$(cat "$OUT/$n.rc" 2>/dev/null || echo 1)"
  echo "=== scout ${n} of $#: brief ${b} exit=${RC} ==="
  tail -c 4000 "$OUT/$n.out" 2>/dev/null
  echo
  [[ "$RC" == "0" ]] || FAILED=$(( FAILED + 1 ))
done
echo "=== batch ${BATCH}: $# started, ${FAILED} did not exit 0 ==="
(( FAILED == 0 ))
