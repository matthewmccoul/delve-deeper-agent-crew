# Failure report 04, T008

Written by development-failure-analyst, run T008-analyst-failure-04, 2026-12-27 at about 01:10 UTC.
Brief: `work/T008/briefs/analyst-failure-04.md`. This report follows `failure_report_03.md`.

## Summary
The Dev Theatre flagged ten quiet runs. **None of them is stalled or in a long command. All ten are dead** (EXECUTED).
- Two (sw-seer-north 225306Z and sw-hand-5 225304Z) were stopped by hand on Dec 25 for the weekly token cap. These are failure entries #5 and #7, and the runs have `.stopped` markers.
- The other eight lost their processes when **the whole crew died at once**. That happened three times: after about 12:17 UTC, at about 13:22 and at about 22:16 on Dec 26. Each time the checker saw 0 agent processes, and the Producer relaunched the batch.
- The launcher wrote **no failure entry** for any of these deaths. The Dev Theatre keeps listing dead streams as "quiet, not finished".
- Each death cost one more try of every piece in flight, plus two reviews that were written but never closed.
- None of this comes from the crew being stuck deciding instead of building. Every run that died was building, testing or reviewing.

## Groups

### G1: the whole crew died at once, three times on Dec 26 (pattern; cause unknown)
- **Evidence, EXECUTED** (last `"timestamp"` in each live stream, `work/T008/live/`):
  - **qa-wholegame-3 121224Z:** its last stamped write is 12:17:03. The checker brief at 12:16 still showed it live with 11 processes. The next brief, at 13:17:42, showed **0** (`work/T008/checker/briefs/`).
  - **13:18 batch:** sw-fewer 131801Z, sw-hand-5 131803Z, sw-seer-north 131802Z, plus sw-trap-looks, sw-outline-4, sw-hobb-rumor, sys-fights-look, style-chests-3 and analyst-systems-04. Their stamped writes stop at about 13:21 to 13:22. No stream from this batch has a stamp of 13:23 or later.
    - The brief's quiet minutes, read from file times, put the last writes later, at about 13:23 to 13:58. The two measures differ (see *Not checked*).
    - The checker showed **0** processes at 22:04:04.
  - **22:04 batch:** sw-fewer, sw-hand-5, sw-seer-north, qa-wholegame-3 (all 220426Z/220427Z), plus sw-outline-4, sw-toll, sw-trap-looks and sw-hobb-rumor. All went silent between **22:15:51 and 22:16:27**. They stopped in the middle of whatever they were doing:
    - seer-north: in `sleep 280` with a build running in the background;
    - outline-4 and toll: waiting in the editor queue;
    - hand-5: in the middle of an Edit to `DDViewArms.cpp`;
    - hobb-rumor: running a background test.

    The checker brief `20261227T000104Z.md` shows **0** agent processes and "Producer loop process is running: NO".
  - None of the eight streams has a `"type":"result"` line, and none has a `.stopped` marker. Only the Dec 25 pair have markers.
- **Judgement:** a pattern. Writes stopping within seconds across 8 to 9 separate runs means something outside the runs killed them all at once.
  - **SIMULATED:** the likeliest cause is that the parent process ended (the chat session, or whatever shell or Monitor started the launchers), taking its children with it. A WSL restart is another possibility. This is not proved.
- **File involved:** `orchestration/invoke_agent.sh`. It is the launcher, and it decides whether the runs are tied to their parent's life.

### G2: deaths nobody records (design problem)
- **Evidence:**
  - **STATIC:** `work/T008/failures.md` has 12 entries. The last is dated Dec 25 at 23:58:50, and none covers Dec 26.
  - **STATIC:** the digest (`analysis/digest.md`) says only "stopped with no closing reply" for about 14 runs, and still lists the Dec 25 runs that were stopped by hand as quiet, not finished.
  - **STATIC:** report 03 already noted (G4) that the Dec 26 restart was unrecorded.
- **Judgement:** a design problem.
  - The launcher logs a timeout, a guard refusal or a hand stop, but not a run whose process vanished.
  - The Dev Theatre judges a stall by file age alone, so dead runs come back as "stalls" every time it looks. This analyst run was started for ten of them.
- **Files involved:** `orchestration/invoke_agent.sh` (no entry when a run vanishes) and the Dev Theatre's script, `orchestration/dev_theatre.py` (it does not check for a live process or a `.stopped` marker). I read neither file's code.

### G3: work redone and loose ends after each death (pattern, caused by G1)
- **Evidence:**
  - **EXECUTED:** the live folder holds 3 tries of sw-fewer, 4 of sw-hand-5, 4 of sw-seer-north and 3 of qa-wholegame-3, counting Dec 25 and the 00:01 batch.
  - **STATIC:** checker brief `20261227T000104Z.md` shows sys-fights-look and style-chests-3 had written `REVIEW: approve`, but the runs died before their closing reply, so the record does not count those reviews.
  - **EXECUTED:** runs were killed during a build, a test and an edit. hand-5 died part-way through an Edit to `DDViewArms.cpp`. That can leave a half-made edit, a used turn ticket in `work/unreal_logs/turn_tickets`, or a results file from a test that never finished. Report 03, G2, saw lanes misled by exactly that kind of stale results file.
- **Good news, EXECUTED:** the 00:01 tries of sw-fewer (`…20261227T000126Z.jsonl`) and sw-seer-north (`…20261227T000127Z.jsonl`) finished with closing replies. sw-fewer reported 58/58 rows passing. seer-north reported 0 FAIL and 4 NOT RUN.
- **Judgement:** a pattern, caused by G1. The cost is in tokens and in the risk of acting on stale state.

### G4: runs waiting on each other's shared-file edits (pattern; repeats report 03, G1)
- **Evidence, STATIC:** checker brief `20261227T000104Z.md`, which gives the last lines of each stream.
  - seer-north and trap-looks were both sleeping until another agent finished a half-done edit to `DDGameStore.h/.cpp` (changes to how `AddDeed` and `MarkMonsterDead` are called).
  - outline-4 and toll were waiting their turn under the one-editor rule.
  - In the 13:18 batch, trap-looks and outline-4 were also sleeping, for 170 s and 540 s.
- **Judgement:** a pattern. Many lanes change the same store file, so they block each other, and a change to how a function is called can break the other lanes (report 03, G1). Much of the time that died in G1 was spent waiting.
- **Files involved:** briefs that give several lanes `DDGameStore.*` to edit (the Producer's lane briefs). See also `analysis/collision_map.md`, which I did not read.

## Proposed fixes
For the user to decide. I chose none of them.
1. **Find out why the whole crew died three times on Dec 26, and record each restart and why it happened.** The same thing could kill the current batch. Unless the cause is found, every long job is at risk.
2. **Have the launcher write a failure entry when a run's process disappears without a closing reply.** Today these deaths leave no trace in the failure log, so this analyst cannot see them except by digging through the live streams.
3. **Have the Dev Theatre leave out runs that have a `.stopped` marker or no live process when it lists stalls, and report them as "dead" instead.** That ends false alarms like the ten in this brief, each of which costs an analyst run.
4. **After a crew-wide death, before the relaunch, clear the turn tickets and mark the dead runs' results files as stale.** Then new tries are not misled (report 03, G2) and do not wait on a ticket nobody will release.
5. **Count reviews that were written but never closed (sys-fights-look and style-chests-3), or rerun them.** That decides whether those pieces were reviewed.
6. **Give one lane at a time ownership of `DDGameStore.*` signature changes** (a repeat of report 03). Fewer waits and fewer breaks in other lanes.

## Not checked
- **The cause of the deaths.** No log I had shows what ended the processes. The ledger, the shell history and the WSL logs are not in my reach or were not read.
- **The exact time of the 13:18 death.** The streams' timestamp fields stop at about 13:22. The brief's quiet minutes, which are file times, suggest writes up to about 13:58. Lines without a timestamp may explain the gap. I did not settle it.
- The code of `orchestration/invoke_agent.sh` and `orchestration/dev_theatre.py`.
- `analysis/collision_map.md`, `analysis/systems_05.md` and `analysis/systems_06.md`.
- `failures.jsonl`, because it mirrors `failures.md`.
- **Whether `DDViewArms.cpp` is still in the half-edited state hand-5 left at 22:15.** I did not open it, because this analyst does not read content files for state.

STATUS: built
OUTPUTS: work/T008/analysis/failure_report_04.md
ISSUES:
- The Producer should learn and record why all agent processes died at once at about 12:17, 13:22 and 22:16 UTC on Dec 26.
- Failure-log and Dev Theatre gaps: proposed fixes 2 and 3 (owner: the user, then the Producer).
- FACT-FINDERS: research team and Development Systems Analyst - On Dec 26 every running crew agent died at the same moment three times (about 12:17, 13:22 and 22:16 UTC; the checker saw 0 processes each time, and runs were killed mid-build and mid-edit). Find what ends them all at once (the parent chat session or Monitor ending, a WSL restart, or the launcher's process group), because the same cause can kill the batch that is running now and waste another round of work.

## In plain words
The watcher flagged ten helpers that seemed stuck. None of them was stuck. Two were stopped by hand on Christmas night to save the weekly budget. The other eight died, along with every other helper running at the time, because the whole team was shut off at once. That happened three times on December 26. Each time the team was started again, and the unfinished work had to be done over. Two finished reviews were lost because the helpers died before they could hand them in.

Nobody wrote these shutdowns down. The failure list doesn't show them, and the watcher keeps reporting dead helpers as if they were only slow. The helpers also spent much of their time waiting for each other, because many of them had to change the same shared file.

You need to decide whether to have someone find out what shut the whole team off, so it doesn't happen again. You also need to decide whether these shutdowns should be written down automatically, and whether the watcher should stop counting dead helpers as stuck. The latest tries of two of the pieces have since finished and pass their tests.
