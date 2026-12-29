#!/usr/bin/env bash
# Start up to 4 coder agents at the same time and wait for all of them. Only the Software Engineer has this command.
# (qa_batch.sh, which only the QA Tester has, uses it for the QA Tester's two helpers.)
# Usage: orchestration/dispatch_batch.sh <batch-name> <brief.md> [<brief.md> ...]     (at most DD_MAX_PARALLEL, default 4, briefs)
# Each brief becomes one run of development-coder through orchestration/invoke_agent.sh, so every guard there still
# applies (task budget, validation, ledger row). Labels: <DD_TASK_PREFIX>coder-<batch>-<n>.
# Each coder gets its own spending cap (DD_CODER_CAP_USD, default 0.50) and wall-clock limit (DD_CODER_TIMEOUT_S, default 900).
# Output: one block per piece (label, exit code, the end of that coder's reply). Exit 0 only if every piece exited 0.
# Pieces run concurrently, so the task budget can be passed by what the pieces in flight cost (each is capped).
set -uo pipefail
cd "$(dirname "$0")/.."
usage() { echo "usage: $0 <batch-name> <brief.md> [<brief.md> ...]" >&2; exit 2; }
[[ $# -ge 2 ]] || usage
BATCH="$1"; shift
[[ "$BATCH" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad batch name (letters, digits, . _ - only)" >&2; exit 2; }
MAXPAR="${DD_MAX_PARALLEL:-4}"
(( $# <= MAXPAR )) || { echo "at most ${MAXPAR} pieces per batch (you gave $#): send the rest in a later batch" >&2; exit 2; }
declare -A SEEN
for b in "$@"; do
  [[ -f "$b" ]] || { echo "brief not found: $b" >&2; exit 2; }
  [[ -z "${SEEN[$b]:-}" ]] || { echo "the same brief is listed twice: $b" >&2; exit 2; }
  SEEN[$b]=1
done
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
if [[ -n "${DD_CODER_CAP_USD:-}" ]]; then export DD_MAX_BUDGET_USD="$DD_CODER_CAP_USD"; fi   # a dollar cap only if one is set
TMO="${DD_CODER_TIMEOUT_S:-900}"
PIDS=(); LABELS=(); n=0
for b in "$@"; do
  n=$(( n + 1 ))
  LABEL="${DD_TASK_PREFIX:-}${DD_BATCH_MARK:-coder}-${BATCH}-${n}"
  LABELS+=("$LABEL")
  ( orchestration/invoke_agent.sh "${DD_BATCH_AGENT:-development-coder}" "$b" "$LABEL" --timeout "$TMO" >"$OUT/$n.out" 2>&1; echo $? >"$OUT/$n.rc" ) &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p" 2>/dev/null; done
FAILED=0; n=0
for b in "$@"; do
  n=$(( n + 1 ))
  RC="$(cat "$OUT/$n.rc" 2>/dev/null || echo 1)"
  echo "=== piece ${n} of $#: ${LABELS[$((n-1))]} (brief ${b}) exit=${RC} ==="
  tail -c 1800 "$OUT/$n.out" 2>/dev/null
  echo
  [[ "$RC" == "0" ]] || FAILED=$(( FAILED + 1 ))
done
echo "=== batch ${BATCH}: $# started, ${FAILED} did not exit 0 ==="
(( FAILED == 0 ))
