#!/bin/bash
# Runs researchers as their own processes (not subagents), all at once, then the reviewer. Run it inside Ubuntu.
# run.sh <folder> [folder ...]   Each folder holds one team:
#   q1.web.md, q2.data.md ...  one question per file; the middle word picks the web or the data researcher
#   review.md                  optional: what the reviewer must do once all the notes are in
# Researchers compact at 80k tokens: Claude Code takes 20k off the window, then 80% of the rest (120000 - 20000) x 0.8.
# Notes go to n1.md, n2.md ...; the reviewer writes report.md. Sizes and costs go to usage.txt.
# One-hour prompt cache for every run, on plan use or extra usage (the user, 2026-12-26).
export ENABLE_PROMPT_CACHING_1H=1
HERE="$(cd "$(dirname "$0")" && pwd)"
one() { # kind, question file, note file
  local dir tools allow; dir="$(dirname "$2")"
  if [ "$1" = web ]; then tools="WebSearch,WebFetch,Bash"; allow="WebSearch,WebFetch,Bash(readpage:*)"
  else tools="Read,Grep,Glob,Write,WebSearch,WebFetch"; allow="Read,Grep,Glob,WebSearch,WebFetch,Edit(/$dir/**)"; fi
  { cat "$2"; [ "$1" = web ] || printf '\n\nWrite your note to %s\n' "$3"; } |
  ( cd "$dir" && PATH="$HERE/bin:$PATH" CLAUDE_CODE_AUTO_COMPACT_WINDOW=120000 CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=80 timeout 900 claude -p --model haiku --system-prompt-file "$HERE/researcher_$1.md" --tools "$tools" \
      --allowedTools "$allow" --disallowedTools "Read(//home/*/.claude/**),Read(//mnt/c/Users/*/.claude/**),Read(//mnt/c/src/**/Config/**)" \
      --strict-mcp-config --setting-sources "" --settings '{"bashOutputMaxChars":60000}'  --disable-slash-commands --output-format json ) > "$3.json" 2> "$3.err"
  python3 -I - "$1" "$3" >> "$dir/usage.txt" <<'P'
import json,os,sys
kind,note=sys.argv[1:]
try: d=json.load(open(note+'.json'))
except Exception: print(os.path.basename(note),'FAILED',open(note+'.err').read()[:300]); sys.exit()
if kind=='web' and not d.get('is_error'): open(note,'w').write(d['result'])
u=d['usage']; t=sum(u.get(k) or 0 for k in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens'))
print(os.path.basename(note),kind,'ok' if os.path.exists(note) and not d.get('is_error') else 'FAILED '+str(d.get('result'))[:300],d['num_turns'],'turns',t,'tokens $%.4f'%d['total_cost_usd'])
P
}
team() {
  local d q b; d="$(realpath "$1")"; rm -f "$d/usage.txt"
  for q in "$d"/q*.web.md "$d"/q*.data.md; do
    [ -f "$q" ] || continue
    b="$(basename "$q")"; b="${b#q}"
    case "$q" in *.web.md) one web "$q" "$d/n${b%%.*}.md" & ;; *) one data "$q" "$d/n${b%%.*}.md" & ;; esac
  done; wait
  if [ -f "$d/review.md" ]; then
    { cat "$d/review.md"; printf '\n\nYour team'"'"'s notes, and no other team'"'"'s:\n'; ls "$d"/n[0-9]*.md; } > "$d/review_full.md"
    one data "$d/review_full.md" "$d/report.md"
  fi
}
for t in "$@"; do team "$t" & done; wait
for t in "$@"; do echo "== $t"; cat "$t/usage.txt"; [ -f "$t/report.md" ] && cat "$t/report.md"; done
exit 0
