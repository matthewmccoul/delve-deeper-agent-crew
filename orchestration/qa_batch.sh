#!/usr/bin/env bash
# The QA Tester's own helpers, on Haiku. Only the QA Tester has this command (the lead, December 28, 2026).
# Usage: orchestration/qa_batch.sh run   <batch-name> <brief.md> [<brief.md> ...]    the test runner: runs a test, or reads a log
#        orchestration/qa_batch.sh write <batch-name> <brief.md> [<brief.md> ...]    the test writer: writes or mends a test script
# It works through dispatch_batch.sh, so every guard there applies. Labels: <task>-qa-run-<batch>-<n> and <task>-qa-write-<batch>-<n>.
set -uo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  run)   export DD_BATCH_AGENT=development-qa-test-runner DD_BATCH_MARK=qa-run DD_CODER_TIMEOUT_S="${DD_QA_RUN_TIMEOUT_S:-3600}" ;;
  write) export DD_BATCH_AGENT=development-qa-test-writer DD_BATCH_MARK=qa-write ;;
  *) echo "usage: $0 run|write <batch-name> <brief.md> [<brief.md> ...]" >&2; exit 2 ;;
esac
shift
exec orchestration/dispatch_batch.sh "$@"
