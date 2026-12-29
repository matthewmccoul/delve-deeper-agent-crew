#!/usr/bin/env bash
# Start several inquiry helpers (Haiku researchers) at the same time and wait for all of them. Only the Development Systems Analyst has this command.
# Usage: orchestration/inquire_batch.sh <batch-name> <brief.md> [<brief.md> ...]     (at most DD_MAX_PARALLEL_INQUIRIES, default 6, briefs)
# Each brief becomes one run of development-inquiry-helper through orchestration/invoke_agent.sh (labels contain -inquiry-), so every guard there
# still applies (task budget, validation, ledger row, the helper's read-and-search-only tools and cost cap).
# Labels: <DD_TASK_PREFIX>inquiry-<batch>-<n>. Each helper gets its own spending cap (DD_INQUIRY_CAP_USD, default 0.25) and wall-clock limit
# (DD_INQUIRY_TIMEOUT_S, default 600).
# Output: one block per helper (label, exit code, that helper's reply). Exit 0 only if every helper exited 0.
set -uo pipefail
cd "$(dirname "$0")/.."
HELPER="development-inquiry-helper"
usage() { echo "usage: $0 <batch-name> <brief.md> [<brief.md> ...]" >&2; exit 2; }
[[ $# -ge 2 ]] || usage
BATCH="$1"; shift
[[ "$BATCH" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad batch name (letters, digits, . _ - only)" >&2; exit 2; }
MAXPAR="${DD_MAX_PARALLEL_INQUIRIES:-6}"
(( $# <= MAXPAR )) || { echo "at most ${MAXPAR} helpers per batch (you gave $#): send the rest in a later batch" >&2; exit 2; }
declare -A SEEN
for b in "$@"; do
  [[ -f "$b" ]] || { echo "brief not found: $b" >&2; exit 2; }
  [[ -z "${SEEN[$b]:-}" ]] || { echo "the same brief is listed twice: $b" >&2; exit 2; }
  SEEN[$b]=1
done
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
if [[ -n "${DD_INQUIRY_CAP_USD:-}" ]]; then export DD_MAX_BUDGET_USD="$DD_INQUIRY_CAP_USD"; fi   # a dollar cap only if one is set
TMO="${DD_INQUIRY_TIMEOUT_S:-600}"
PIDS=(); LABELS=(); n=0
for b in "$@"; do
  n=$(( n + 1 ))
  LABEL="${DD_TASK_PREFIX:-}inquiry-${BATCH}-${n}"
  LABELS+=("$LABEL")
  ( orchestration/invoke_agent.sh "$HELPER" "$b" "$LABEL" --timeout "$TMO" >"$OUT/$n.out" 2>&1; echo $? >"$OUT/$n.rc" ) &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p" 2>/dev/null; done
FAILED=0; n=0
for b in "$@"; do
  n=$(( n + 1 ))
  RC="$(cat "$OUT/$n.rc" 2>/dev/null || echo 1)"
  echo "=== helper ${n} of $#: ${LABELS[$((n-1))]} (brief ${b}) exit=${RC} ==="
  # the helper's reply is in its run log (JSON, field "result"); fall back to the end of what the runner printed
  python3 -I - "${LABELS[$((n-1))]}" "$OUT/$n.out" <<'PY'
import glob, json, sys
label, out = sys.argv[1], sys.argv[2]
text = ""
for f in sorted(glob.glob(f"agent_design/tests/logs/{label}__*.json")):
    try:
        text = json.load(open(f, encoding="utf-8")).get("result", "") or text
    except (OSError, ValueError):
        pass
if not text:
    try:
        text = open(out, encoding="utf-8", errors="replace").read()[-1800:]
    except OSError:
        text = "(no output)"
print(text[:4000])
PY
  echo
  [[ "$RC" == "0" ]] || FAILED=$(( FAILED + 1 ))
done
echo "=== batch ${BATCH}: $# started, ${FAILED} did not exit 0 ==="
(( FAILED == 0 ))
