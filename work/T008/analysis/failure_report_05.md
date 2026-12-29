# Failure report 05, T008

Written by development-failure-analyst, run T008-analyst-failure-05, 2026-12-27 at about 05:45 UTC.
Brief: `work/T008/briefs/analyst-failure-05.md`. This report follows `failure_report_04.md`, which covered entries up to #12.

## Summary
Three new entries, #13 to #15. All three are hand stops by the Producer, and none is a crash, a timeout or a refusal (STATIC, `failures.jsonl` n13 to n15). Two of them (#13, #14) put the lead's "GDD elements first" order into effect. That is the crew turning away from polish and checks and toward building, which is what the lead asked for. The third (#15) stopped a run 90 seconds after it started, because it was not needed. The one real pattern is behind #13: the target-outline piece was started **nine times** before it was cut, without converging. The Systems Analyst traces that to a shared fault in the focus picker, which the outline runs worked around in their tests and never fixed. There are two small record problems: entry #14 is a run that never started, and it has no evidence path. The crew-wide deaths of Dec 26 (report 04) still have no failure entries.

## Groups

### G1: the target-outline loop, nine starts, cut as polish (#13; pattern, now ended)
- **Evidence, EXECUTED** (`work/T008/live/`): the streams are sw-outline (Dec 25 17:50), -2 (17:57), -3 (18:59), -4 four times (Dec 25 22:50 stopped, Dec 26 13:18 and 22:04 died, Dec 27 00:01), -5 (01:27) and -6 (04:20, stopped at 04:46). That is nine starts on one piece, two of them lost to the crew-wide deaths in report 04.
- **Evidence, STATIC** (`analysis/systems_06.md`):
  - line 64: outline-4 "tests passed, but the picture failed";
  - line 193: outline-5 "got further by measuring, then took its ruler away one run too early";
  - line 398: the targeting inquiry found that the picker ignores up and down, and falls back to the nearest thing in reach when nothing is in its cone, "and the crew fixed the test (turning the hero) and not the picker".
- **Judgement:** a send-back loop that was not converging. It is partly a brief design problem: each outline brief (`work/T008/briefs/T008-sw-outline*.md`) scoped the piece as the frame, and the fault lay in the shared picker (`DDDemoCharacter::Tick`, `DDTargetInSight`). Stopping it was right under the lead's order. The frame's look is polish, but clearly showing what the hero has selected is a GDD element ("Selection and targeting"). **The picker fault did not go away with the stop.** The Systems Analyst links it to locks (E at chest_03 does nothing) and to the puzzle carving that can't be focused (systems_06 lines 395 to 400, Proposal R). Both of those block the demo.
- **Stuck deciding instead of building?** A little. The outline inquiry sent the lead two questions: whether a one-run measuring log line needs his approval, and whether the frame includes Hobb's crate (systems_06 lines 51 and 52). The first is a decision about how to decide. The loop was mostly rebuilding and retesting, not waiting on decisions.

### G2: stops that put the lead's "GDD elements first" order into effect (#13, #14; one-off course correction)
- **Evidence, STATIC:** both entries cite "the lead: GDD elements first". The lead's words and the gdd-first temporary note are quoted in systems_06 line 387.
- **Judgement:** these are not failures of the work. They are the Producer acting on the lead's order. Nothing needs fixing.
- **Record problem, STATIC:** #14 (qa-seer-rows) never ran. `work/T008/lanes/join.md` line 15 and `join.qa-seer-rows.out` say "did not start: … is waiting its turn … CRAWLING". There is no live stream, and the failure entry has no evidence path. Logging a queued run as "stopped by hand" makes it look like work was lost when none was.
- **Side note, STATIC, not checked:** that pace message counts in dollars ("$11.32 of $15.00 … CRAWLING"). It held the run while under the cap, at 75% of the hour. The digest's pace line counts in tokens. The user replaced the dollar budget with a token pace on 2026-12-23. One part of the pacer may still be using the old dollar measure. I did not read `orchestration/token_pace.py`.

### G3: a run started, then stopped 90 seconds later as not needed (#15; one-off)
- **Evidence, EXECUTED:**
  - `T008-sw-body-spot…20261227T053701Z.jsonl`: the first stamp is 05:37:13 and the last is 05:38:25. The entry is stamped 05:38:30.
  - The brief (`work/T008/briefs/T008-sw-body-spot.md`) asked it to record the room the hero fell in, from fault 3 of `software_report_sw-walk-faults-2.md`.
- **Check of the stop, EXECUTED in `T008-analyst-systems-06…001130Z.jsonl`, about line 25385:** the Systems Analyst checked after the stop and found "The seer finds a body by its Position, not its spot ID, so stopping the run doesn't break the seer." The claim itself is STATIC, from the analyst's reading of the code.
- **Judgement:** a one-off. The cost was small, but the order was backwards: the run was started, then the question "is it needed?" was answered, then the run was checked for harm. The analyst checked only the seer. Other readers of the recorded spot (the message log, Switch retrieval, the minimap) were not checked (see *Not checked*). The stream also shows a context compaction within its first minute (around line 1300), which is unusual for so short a run.

### G4: earlier gaps still open (carried from report 04)
- **Unrecorded deaths, STATIC:** `failures.md` still has no entry for the three crew-wide deaths on Dec 26 (report 04, G1 and G2).
- **Dead runs no longer counted as stalls, STATIC:** the digest now says "Runs quiet for a while and not finished: 0" and lists the dead runs as "stopped with no closing reply". Report 04's fix 3 looks done, or is no longer needed.

## Proposed fixes
For the user to decide. I chose none of them.
1. **Don't let the picker fault leave with the outline piece.** Decide whether one run owns the focus picker and fixes it once for locks, puzzle and targeting (the Systems Analyst's Proposal R, systems_06 line 406). Reason: three pieces that block the demo share it. The outline loop shows what happens when each run fixes its own end.
2. **Cap re-starts per piece, and route to an inquiry before the third.** Reason: nine starts on one piece, several judging a picture, before anyone asked what the shared cause was. The cap could go in the Producer's role file or in a temporary note.
3. **Log a run that never started as "cancelled before start", not "stopped by hand", and give it its queue record as evidence.** Reason: entry #14 has no evidence and reads as lost work.
4. **Check whether the pacer still holds runs by a dollar measure.** Reason: the 23:46 Eastern hold said "$11.32 of $15.00, CRAWLING", while the user's rule is a token pace.
5. **Before starting a fix run, check whether it is needed, and what else reads the thing it changes.** Reason: #15 was reversed within 90 seconds, and only one reader (the seer) was checked afterwards.
6. **Still open from report 04:** have the launcher log a run whose process disappears, and find out what killed the whole crew three times on Dec 26.

## Not checked
- Whether anything other than the seer (the message log, Switch body retrieval, the minimap, saving) reads the death "spot" that #15 would have fixed. I did not read game code.
- `orchestration/token_pace.py`, and whether the dollar-worded hold is a stale message or a real dollar check.
- Why sw-body-spot compacted within its first minute.
- The outline briefs -1 to -5 and their software reports, one by one. I relied on systems_06 and the stream names.
- The ledger, `analysis/collision_map.md`, and `checker/reports/20261227T044203Z.md`.

STATUS: built
OUTPUTS: work/T008/analysis/failure_report_05.md
ISSUES:
- The focus-picker fault behind the outline loop still blocks locks and the puzzle. Routing it is the Producer's call (Proposal R); the lead decides whether E should have no target when facing nothing.
- Failure-log wording for runs that never started, and a possible dollar-based hold in the pacer (owner: the user, then the Producer).
- FACT-FINDERS: Development Systems Analyst - sw-body-spot (fault 3 of software_report_sw-walk-faults-2.md) was stopped as "not needed" after checking only that the seer finds bodies by Position. Check whether anything else (the message log, Switch body retrieval, the minimap, the save) reads the death spot that still says "town hall", because a wrong body location would break the GDD's Wait/Switch recovery.

## In plain words
Three helpers were stopped by hand since the last report. Two were stopped on purpose, because you asked the team to put game features in first and leave polish and extra checks for later. One of those two had never even started; it was still waiting in line. The third was started and stopped a minute and a half later, once someone saw it wasn't needed. None of these is a crash.

The real lesson is the selection frame around Hobb. The team tried to fix it nine times without getting it right. The reason seems to be a deeper bug in how the game decides what the hero is looking at. That same bug also stops a chest lock and the puzzle from working, so it still needs fixing, even though the frame work was stopped.

You may want to decide three things. Should one helper fix that "what am I looking at" bug once, for all three features? Should a piece get a set number of tries before someone stops to ask why it keeps failing? And should the team check whether the speed limit is still counting dollars instead of tokens?
