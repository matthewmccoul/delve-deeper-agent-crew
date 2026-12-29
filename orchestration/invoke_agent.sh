#!/usr/bin/env bash
# Run one named agent as an independent headless Claude Code session (separate process, separate log).
# Freeform crew (a7): no program sits above this script. The chat session starts the Producer, and the Producer starts the others.
# Usage: orchestration/invoke_agent.sh <agent-name> <task-brief.md> <run-label> [--staged] [--timeout <s>]
#   --staged : load agents from agent_design/development_candidates/ via --agents (session-only). Definition-readiness TEST use only.
#   --timeout: wall-clock limit for THIS run. Default 3600 for a run started from the chat session, 1500 for a nested run.
#              A nested run is also capped by the deadline of the run that started it (DD_RUNNER_DEADLINE).
# Limits that stay:
#   - Nesting: at most three levels of runs below the chat session (DD_RUNNER_DEPTH). A run at depth 3 may not start another.
#   - Token pace (orchestration/token_pace.py): 80% of a fifth of the 5-hour token limit per hour. At the cap a new run waits its
#     turn and running agents pause between steps, until the next hour. It replaced the dollar budget (the user, 2026-12-23).
#     DD_TASK_BUDGET_USD (a task) and DD_MAX_BUDGET_USD (one run) still work as dollar caps, but only when someone sets them.
#   - Consultations (label contains -consult-) and inquiries (label contains -inquiry-) are read-only, run on haiku, and have their own caps.
#   - Tools come only from orchestration/allowlists.json. Deny rules from its "_deny" section apply. Compaction folders are denied.
#   - The agent file is checked (orchestration/validate_agents.py) before every run; what it finds goes to the Producer as a note. Hashes of the agent file and the brief go in the ledger.
# Log: agent_design/tests/logs/<run-label>__<UTC timestamp>.json (never overwritten): the run's final result.
# Live stream: work/<task>/live/<run-label>__<agent>__<UTC timestamp>.jsonl (agent_design/tests/logs/live/ for a run
#   with no task), written as the run goes: messages, thinking text and tool use. orchestration/live_status.py reads it.
# Ledger: one row per run in agent_design/tests/run_ledger.csv.
# Exit 6 means a limit above refused the run; the reason is printed on stderr.
set -euo pipefail
# One-hour prompt cache for every run, on plan use or extra usage (the user, 2026-12-26).
export ENABLE_PROMPT_CACHING_1H=1
# A build or test runs in the foreground and comes back the second it is done; this lets one take up to 75 minutes (December 28, 2026).
export BASH_MAX_TIMEOUT_MS=4500000
cd "$(dirname "$0")/.."
usage() { echo "usage: $0 <agent> <brief> <label> [--staged] [--timeout <s>]" >&2; exit 2; }
[[ $# -ge 3 ]] || usage
AGENT="$1"; BRIEF="$2"; LABEL="$3"; shift 3

# flog <kind> <summary> [evidence...]: one entry in the task's failure log. Best effort; never changes this script's exit code.
flog() {
  local kind="$1" summary="$2"; shift 2
  [[ -n "${DD_TASK_PREFIX:-}" ]] || return 0
  python3 -I orchestration/failure_log.py append --task "${DD_TASK_PREFIX%-}" --label "$LABEL" --box "${DD_BOX:-}" \
    --agent "$AGENT" --kind "$kind" --summary "$summary" --evidence "$@" --action "this run was refused or failed; see the evidence" \
    >/dev/null 2>&1 || true
}
# note <text>: one line for the Producer in work/<task>/packets/producer_notes.md. The run goes on: a check that trips tells
# the Producer and never stops the work (the user, 2026-12-25: trust over authority, freedom over mechanization).
note() {
  echo "note: $*" >&2
  [[ -n "${DD_TASK_PREFIX:-}" ]] || return 0
  { mkdir -p "work/${DD_TASK_PREFIX%-}/packets" && printf -- '- %s Eastern: %s: %s\n' "$(TZ=America/New_York date '+%b %-d, %-I:%M %p')" "$LABEL" "$*" \
    >> "work/${DD_TASK_PREFIX%-}/packets/producer_notes.md"; } 2>/dev/null || true
}
refuse() { echo "run refused: $*" >&2; flog guard-refusal "run refused: $*" "$BRIEF"; exit 6; }

# The task comes from the job's own name (T008-...) when nobody set it, so a job started by hand gets its notes and records too.
if [[ -z "${DD_TASK_PREFIX:-}" && "$LABEL" =~ ^(T[0-9]+-) ]]; then export DD_TASK_PREFIX="${BASH_REMATCH[1]}"; fi

STAGED=False; TMO_ARG=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --staged) STAGED=True; shift ;;
    --timeout) [[ $# -ge 2 && "$2" =~ ^[0-9]+$ ]] || usage; TMO_ARG="$2"; shift 2 ;;
    *) usage ;;
  esac
done
[[ -f "$BRIEF" ]] || { echo "brief not found: $BRIEF" >&2; flog guard-refusal "brief not found: $BRIEF"; exit 2; }
[[ "$LABEL" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad label" >&2; flog guard-refusal "bad label: $LABEL" "$BRIEF"; exit 2; }

# Mode: work (a normal job), consult (a read-only consultation), inquiry (a read-only helper's search).
MODE=work
case "$LABEL" in
  *-consult-*) MODE=consult ;;
  *-inquiry-*) MODE=inquiry ;;
esac

# Nesting limit: the chat session starts depth 1 (the Producer), its engineer depth 2, that engineer's coder depth 3.
DEPTH="${DD_RUNNER_DEPTH:-0}"
(( DEPTH < 3 )) || refuse "nesting limit reached (run depth ${DEPTH}; at most three levels below the chat session)"

# Token pace: at the hour's cap this waits until it is this run's turn.
python3 -I orchestration/token_pace.py gate "$LABEL" || true

# Task budget, only if one is set: refuse once the task's ledger total has reached the approved budget.
if [[ -n "${DD_TASK_BUDGET_USD:-}" && -n "${DD_TASK_PREFIX:-}" ]]; then
  python3 -I orchestration/ledger_total.py "$DD_TASK_PREFIX" --max "$DD_TASK_BUDGET_USD" >/dev/null \
    || refuse "this task has reached its approved budget of ${DD_TASK_BUDGET_USD} USD"
fi

# Timeout: the default is set by depth; a nested run never outlives the run that started it.
if [[ "$DEPTH" == "0" ]]; then DEF_TMO=3600; else DEF_TMO=1500; fi
TMO="${TMO_ARG:-${DD_TIMEOUT_S:-$DEF_TMO}}"
NOW="$(date -u +%s)"
if [[ -n "${DD_RUNNER_DEADLINE:-}" ]]; then
  SLOWED="$(python3 -I orchestration/token_pace.py slowed-since "${DD_RUNNER_STARTED:-$NOW}" || echo 0)"   # crawl time does not count
  LEFT=$(( DD_RUNNER_DEADLINE + SLOWED - NOW - 60 ))
  (( LEFT > 0 )) || { echo "parent run deadline reached; refusing nested run" >&2; flog guard-refusal "parent run deadline reached; nested run refused" "$BRIEF"; exit 4; }
  (( TMO > LEFT )) && TMO=$LEFT
fi
DEADLINE=$(( NOW + TMO ))

# Validation of the agent set this run loads.
ACTIVE=.claude/agents; CAND=agent_design/development_candidates
run_validator() {
  local out
  if ! out="$(python3 -I orchestration/validate_agents.py "$@")"; then
    note "the check of the agent files found something, and the run went on with .claude/agents: $(echo "$out" | python3 -I -c 'import json,sys;print("; ".join(json.load(sys.stdin)["errors"])[:500])' 2>/dev/null || echo "the check itself failed")"
  fi
}
EXTRA=()
if [[ "$STAGED" == "True" ]]; then
  run_validator "$CAND" development- --against "$ACTIVE"
  AGENTS_JSON="$(python3 -I orchestration/staged_agents_json.py)"
  EXTRA+=(--agents "$AGENTS_JSON")
  if [[ -f "$CAND/${AGENT}.md" ]]; then AFILE="$CAND/${AGENT}.md"; else AFILE="$ACTIVE/${AGENT}.md"; fi
  KEY="$AGENT"; python3 -I -c "import json,sys;a=json.load(open('orchestration/allowlists.json'));sys.exit(0 if sys.argv[1] in a else 1)" "$KEY" || KEY="_staged_default"
else
  [[ -f "$ACTIVE/${AGENT}.md" ]] || { echo "agent not active: $AGENT" >&2; flog guard-refusal "agent not active: $AGENT" "$BRIEF"; exit 2; }
  run_validator "$ACTIVE" definition-,development- --against "$CAND"
  AFILE="$ACTIVE/${AGENT}.md"; KEY="$AGENT"
fi
[[ -f "$AFILE" ]] || { echo "agent file not found for $AGENT" >&2; flog guard-refusal "agent file not found for $AGENT" "$BRIEF"; exit 2; }
ASHA="$(sha256sum "$AFILE" | cut -d' ' -f1)"; BSHA="$(sha256sum "$BRIEF" | cut -d' ' -f1)"
ALLOW="$(python3 -I -c "import json,sys;a=json.load(open('orchestration/allowlists.json'));print(a.get(sys.argv[1], a['_test_default']))" "$KEY")"

# Which piece of the game the job is on, so its results can be found together later. A brief that does not say still runs.
if [[ "$MODE" == "work" && "$LABEL" != *-analyst-* ]] && ! head -c 1500 "$BRIEF" | grep -qiE '^piece: *[a-z0-9]'; then
  note "its brief does not name its piece (a first line such as 'piece: chests')"
fi

# Dollar cap for this run, only if one is set.
CAP="${DD_MAX_BUDGET_USD:-}"
[[ "$MODE" == "consult" ]] && CAP="${DD_CONSULT_BUDGET_USD:-}"
[[ "$MODE" == "inquiry" ]] && CAP="${DD_MAX_BUDGET_USD:-${DD_INQUIRY_CAP_USD:-}}"
[[ -n "$CAP" ]] && EXTRA+=(--max-budget-usd "$CAP")

# Model and effort.
MODEL="$(python3 -I -c "import json,sys;m=json.load(open('orchestration/models.json'));print(m.get(sys.argv[1], m['_default']))" "$AGENT")"
# Consultations and inquiries run on Opus, except for the Producer, the Software Engineer, the Status Checker and the inquiry helpers, which keep their own setting.
[[ ( "$MODE" == "consult" || "$MODE" == "inquiry" ) && "$AGENT" != "development-producer" && "$AGENT" != "development-software-engineer" && "$AGENT" != "development-status-checker" && "$AGENT" != "development-inquiry-helper" ]] && MODEL="opus"
AEFFORT="$(python3 -I -c "import json,sys;m=json.load(open('orchestration/models.json'));print(m.get('_efforts',{}).get(sys.argv[1],''))" "$AGENT")"
[[ -n "$AEFFORT" ]] && export CLAUDE_CODE_EFFORT_LEVEL="$AEFFORT"
[[ "$MODE" == "consult" ]] && export CLAUDE_CODE_EFFORT_LEVEL="medium"
[[ "$MODE" == "inquiry" ]] && export CLAUDE_CODE_EFFORT_LEVEL="${DD_INQUIRY_EFFORT:-medium}"

TS="$(date -u +%Y%m%dT%H%M%SZ)"
LOG="agent_design/tests/logs/${LABEL}__${TS}.json"
[[ -e "$LOG" ]] && { echo "log exists, refusing overwrite: $LOG" >&2; flog guard-refusal "log exists, refusing overwrite: $LOG" "$LOG"; exit 3; }
# Live stream: written as the run goes. A task run keeps its stream in work/<task>/live/.
LIVE="agent_design/tests/logs/live/${LABEL}__${AGENT}__${TS}.jsonl"
if [[ -n "${DD_TASK_PREFIX:-}" ]]; then LIVE="work/${DD_TASK_PREFIX%-}/live/${LABEL}__${AGENT}__${TS}.jsonl"; fi
mkdir -p "$(dirname "$LIVE")"
[[ -e "$LIVE" ]] && { echo "live stream exists, refusing overwrite: $LIVE" >&2; flog guard-refusal "live stream exists, refusing overwrite: $LIVE" "$LIVE"; exit 3; }

# Who started this run, and with which brief: the crew chat shows both.
printf '%s\t%s\n' "${AGENT_NAME:-}" "$BRIEF" > "${LIVE%.jsonl}.by" 2>/dev/null || true

# Deny rules for this agent (allowlists.json "_deny"): paths it may not read even though it holds Read.
DENY="$(python3 -I -c "import json,sys;a=json.load(open('orchestration/allowlists.json')).get('_deny',{});print(a.get(sys.argv[1],''))" "$KEY")"
# Compaction folders live under CTX_ROOT, outside this crew folder. An agent may read and write only its own folder.
CTX_ROOT="/home/matth/crew-compaction/ctx"
HOOKS_SETTINGS="/home/matth/crew-compaction/settings.json"
COMPACT_START="${DD_COMPACT_START:-$(date -u +%Y%m%dT%H%M%SZ)-$$}"
export DD_COMPACT_START="$COMPACT_START"
mkdir -p "$CTX_ROOT/$COMPACT_START/$AGENT/snapshots"
CDENY="$(python3 -I orchestration/compaction_deny.py "$AGENT" "$CTX_ROOT")"
# Paths closed to every agent for one task (allowlists.json "_deny_task"), and kinds of file one agent has no use for ("_deny_kinds").
TASK_NOW="${DD_TASK_PREFIX:-}"; TASK_NOW="${TASK_NOW%-}"
TDENY="$(python3 -I -c "import json,sys;a=json.load(open('orchestration/allowlists.json'));print((a.get('_deny_task',{}).get(sys.argv[1],'')+' '+a.get('_deny_kinds',{}).get(sys.argv[2],'')).strip())" "$TASK_NOW" "$KEY" 2>/dev/null || true)"
DENY_ALL="${DENY:+$DENY }${TDENY:+$TDENY }$CDENY"
DENY_ALL="${DENY_ALL% }"
[[ -n "$DENY_ALL" ]] && EXTRA+=(--disallowedTools "$DENY_ALL")
# Settings for this run: the compaction hooks, plus showThinkingSummaries so the thinking text reaches the live stream.
# One file per run: coders started together share the folder, and two of them writing one file cost a coder on December 28, 2026.
RUN_SETTINGS="$CTX_ROOT/$COMPACT_START/$AGENT/settings-$LABEL-$$.json"
python3 -I orchestration/live_run.py settings "$HOOKS_SETTINGS" "$RUN_SETTINGS" \
  || { echo "could not prepare this run's settings; run aborted" >&2; flog guard-refusal "could not prepare this run's settings" "$HOOKS_SETTINGS"; exit 2; }
# Temporary task notes (temp_notes/): a hook puts the ones for this task and agent in front of the agent.
python3 -I orchestration/task_notes.py settings "$RUN_SETTINGS" \
  || { echo "could not add the task-note hook; run aborted" >&2; flog guard-refusal "could not add the task-note hook" "$RUN_SETTINGS"; exit 2; }
# Token pace: a hook pauses the agent between steps while the crew is crawling.
python3 -I orchestration/token_pace.py settings "$RUN_SETTINGS" \
  || { echo "could not add the token-pace hook; run aborted" >&2; flog guard-refusal "could not add the token-pace hook" "$RUN_SETTINGS"; exit 2; }
# No naps: a hook refuses long sleeps, because a sleeping agent can't hear that its job is done (the lead, December 28, 2026).
python3 -I orchestration/no_naps.py settings "$RUN_SETTINGS" \
  || { echo "could not add the no-naps hook; run aborted" >&2; flog guard-refusal "could not add the no-naps hook" "$RUN_SETTINGS"; exit 2; }
# The Software Engineer hands code to the coders (the lead, December 28, 2026): a hook holds him to it.
if [[ "$AGENT" == "development-software-engineer" ]]; then
  python3 -I orchestration/coders_first.py settings "$RUN_SETTINGS" \
    || { echo "could not add the coders-first hook; run aborted" >&2; flog guard-refusal "could not add the coders-first hook" "$RUN_SETTINGS"; exit 2; }
fi
# The QA Tester judges, and its helpers run and write the tests (the lead, December 28, 2026): a hook holds it to that.
if [[ "$AGENT" == "development-qa-tester" ]]; then
  python3 -I orchestration/qa_helpers_first.py settings "$RUN_SETTINGS" \
    || { echo "could not add the QA helpers hook; run aborted" >&2; flog guard-refusal "could not add the QA helpers hook" "$RUN_SETTINGS"; exit 2; }
fi
EXTRA+=(--settings "$RUN_SETTINGS")
# The helpers carry only what they use (the lead, December 28, 2026): no connected accounts and no skills.
case "$AGENT" in development-coder|development-qa-test-writer|development-qa-test-runner) EXTRA+=(--strict-mcp-config --disable-slash-commands) ;; esac
# An agent with deny rules may not read work/<task>/briefs/. It gets a copy of its brief in work/<task>/review_briefs/ and reads that copy.
[[ -n "$DENY" && "$BRIEF" == "$PWD"/* ]] && BRIEF="${BRIEF#"$PWD"/}"
if [[ -n "$DENY" && "$BRIEF" == work/*/briefs/* ]]; then
  CDIR="${BRIEF%/briefs/*}/review_briefs"; mkdir -p "$CDIR"
  cp -f -- "$BRIEF" "$CDIR/$(basename "$BRIEF")"; BRIEF="$CDIR/$(basename "$BRIEF")"
fi

PROMPT="You are running as agent '${AGENT}'. Task label: ${LABEL}. Run folder for this run's snapshots: ${CTX_ROOT}/${COMPACT_START}. Read and execute the task brief at ${BRIEF}. Write outputs only to the paths the brief names, using each path exactly as written (relative to the current folder, never turned into an absolute path), then confirm every file exists with ls. You cannot ask the user anything and you cannot record user approvals. End with: STATUS (built|seen-working|blocked|needs-revision), OUTPUTS (paths), ISSUES."
if [[ "$MODE" == "consult" ]]; then
  PROMPT="You are being CONSULTED as agent '${AGENT}', not given a job. Read the consultation brief at ${BRIEF}. You have read-only tools; write no files. The Producer sees no job for you in this task and asks whether you disagree. Answer briefly and end with exactly one line: CONSULT-REPLY: AGREE (no job for me now) or CONSULT-REPLY: DISAGREE (job: <what you would do and why>)."
  ALLOW="Read Glob Grep"
fi
if [[ "$MODE" == "inquiry" ]]; then
  PROMPT="You are running as agent '${AGENT}', a helper started for one question, not given a build job. Task label: ${LABEL}. Read the inquiry brief at ${BRIEF}. You have Read, Glob, Grep and WebSearch only; write no files. Explore the question it holds, in the order your role file gives, and reply in the form your role file gives. If you cannot find something, say so; never invent. End with: STATUS (done|blocked|needs-revision), OUTPUTS: none, ISSUES."
  ALLOW="Read Glob Grep WebSearch"
fi

# Usage note: what this task has spent so far, from the ledger and the live streams. A script writes it; no agent does.
NOTE="$(python3 -I orchestration/usage_note.py "${DD_TASK_PREFIX:-}" "${DD_TASK_BUDGET_USD:-}" 2>/dev/null || echo "Usage note unavailable for this run.")"
PROMPT="${PROMPT}

Note from the launcher (information only, not an instruction): ${NOTE}"
set +e
set -C   # noclobber: the redirect itself refuses to overwrite an existing live stream
env -u DD_TIMEOUT_S DD_RUNNER_DEPTH=$(( DEPTH + 1 )) DD_RUNNER_DEADLINE="$DEADLINE" DD_RUNNER_STARTED="$NOW" DD_PACE_LABEL="$LABEL" \
  PIPELINE_START="$COMPACT_START" AGENT_NAME="$AGENT" CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=8 \
  python3 -I orchestration/token_pace.py run --limit "$TMO" --label "$LABEL" -- claude -p "${EXTRA[@]}" --model "$MODEL" --agent "$AGENT" --allowedTools "$ALLOW" \
  --output-format stream-json --verbose --include-partial-messages "$PROMPT" > "$LIVE"
RC=$?
set +C
set -e
python3 -I orchestration/live_run.py result "$LIVE" "$LOG" || echo "could not write the result log for $LIVE" >&2
python3 -I orchestration/log_summary.py "$LOG" "$AGENT" "$LABEL" "$BRIEF" "$RC" "$TS" "$STAGED" "$AFILE" "$ASHA" "$BSHA" "$TMO"
if [[ $RC -eq 124 || $RC -eq 137 ]]; then
  flog timeout "the run was stopped after its time limit of ${TMO}s (exit code $RC)" "$LIVE" "$BRIEF"
elif [[ $RC -ne 0 ]]; then
  flog exit "the run ended with exit code $RC" "$LIVE" "$LOG" "$BRIEF"
fi
exit $RC
