# Failure report 03, T008 (analyst-failure-03)

Read at about 11:53 to 12:05 UTC on 2026-12-26. It covers entries #4 to #12, which are new since report 02. Entries #1 to #3 were judged in report 02 and are mentioned here only where they repeat.

## Summary

The log has nine new entries. One (#4) is a refusal caused by a wrong agent name. It is the same mistake as #1, and the corrected run started 18 seconds later. Eight (#5 to #12) are runs the Producer stopped by hand at 23:58 UTC because the week's token use had reached 98%. The stops themselves are not failures of the work. They were deliberate, and they were handed off cleanly in `work/T008/packets/stopped_jobs_dec25.md`. The real finding is what those eight runs were doing when they were stopped. At least six of them, plus the QA walk-through and sw-fights, had each run into the same breakage on their own: the shared "make a new hero" call returned None after its signature changed to take a race, and a crash in the hands-view code (`DDViewArms.cpp:126`, `ArmsTintsFor`) went off every time the character store broadcast a change. Each engineer was diagnosing that same cause separately. A good share of the week's tokens went into that repeated digging, and the token cap ended it. Four of those runs were started again today at 11:53 UTC. That is earlier than the "Wednesday, December 30" the stop notes give, and I found no lead's words recording the change (see G4). Nothing here is the crew deciding instead of building. The engineers were building and testing, but they were blocked by one shared fault.

## Groups

**G1. One shared breakage blocked most of the build lanes, and each lane diagnosed it alone (pattern, a cascade; EXECUTED + STATIC).**
- Entries: #5 sw-seer-north, #6 sw-outline-4, #7 sw-hand-5, #9 sw-races-3, #10 sw-talk-hooks and #12 sw-toll. sw-after-death (#8) was on a neighbouring harness failure.
- Evidence, EXECUTED: the line `new_character: None` appears in these Dec 25 live streams: sw-seer-north (8), sw-outline-4 (10), sw-hand-5 (5), sw-talk-hooks (13), sw-toll (13), sw-after-death (3), sw-fights (13, …205533Z) and qa-wholegame-2 (11, …175200Z). `ArmsTintsFor` / `DDViewArms.cpp:126` appears in sw-races-3 (16), sw-talk-hooks (5) and sw-hand-5 (11), and in every sw-hand* run.
- Evidence, STATIC: in `stopped_jobs_dec25.md`, each engineer's last words name the cause from their own side. Seer-north: "The game now needs a race and the helper does not pass one, so every hero-start fails." Hand-5: "The live `new_character` takes a race argument as the seventh parameter … My script predates both." Outline-4: the `call` helper returns `(True, value)` even when the game refused, so a refusal looks like success. Races-3 and talk-hooks: a crash reached through `OnChanged.Broadcast()` → `UDDViewArmsComponent::Refresh` → `ApplyTints`/`TintPart`, in "another engineer's file".
- Judgement: this is a design problem in how changes to shared code are handed over, not a set of one-offs. A change to a shared signature (the race parameter) and a fragile listener in shared hands-view code reached every test that creates a hero. No one owned the fix for everyone, so each lane paid to rediscover it. The shared test helper (`dd_moves.py`, named in the streams) and the `call` helper that hides refusals make it worse. This is the second time `DDViewArms.cpp` has broken other pieces: report 02 G3 was its private `IsTownWorld` call blocking sw-fetch. SIMULATED: whether one owner fixing the helper and the hands-view code would have unblocked all six. It is likely, but it was not tested.

**G2. Stale results files mislead runs (now a pattern; EXECUTED + STATIC).**
- Entry #2 (report 02 G4), and again in #7: sw-hand-5's last words say "the dump file is stale from the first run". sw-trap-looks (#11) and sw-toll (#12) were both waiting on results files that were "still empty".
- Judgement: this has now happened twice in separate pieces. The harness still writes results to fixed names with no run id, so a reader can't tell an old file from a new one. The fix proposed in report 02 still stands.

**G3. A wrong agent name refused twice (pattern, minor; STATIC).**
- Entries #1 and #4: `development-systems-analyst` was refused with "agent not active". The real name in `orchestration/allowlists.json` line 19 is `development-development-systems-analyst`. For #4, the corrected run `T008-inquiry-systems-sendback-7__development-development-systems-analyst__20261225T205917Z` started 18 s later and finished (one result line).
- Judgement: this is a naming trap, because the doubled "development-" is easy to drop. It costs seconds, not work. The scripts (dev_theatre.py line 60, request_desk.py line 322) use the right name, so the slips came from hand-typed starts.

**G4. A weekly token cap the pacing can't see (design gap; STATIC + EXECUTED).**
- Entries #5 to #12, all stopped at 23:58:49 to 23:58:50 UTC for "the week's tokens are at 98 percent".
- Evidence: `orchestration/` has no mention of a week anywhere (a search for "week" found nothing). The pacing counts only the hour and the 5-hour window. The digest shows "Full speed" and 1% of the 5-hour window right now.
- Judgement: this is a design gap in `orchestration/token_pace.py` and the launcher. The weekly limit is what actually stopped the crew, and the pacing doesn't track it, so the crew ran at full pace into a wall. Also, four of the stopped runs (sw-toll, sw-races-3, sw-talk-hooks, sw-after-death) and sw-fetch-3, sw-carving and analyst-systems-02 started again at 2026-12-26 11:53:08 UTC. `work_order.md` line 5 still says they start over on Wednesday, December 30, and `producer_talk.md` has no newer entry than "have at it" (2026-12-25). The restart may be right. If the weekly meter was read again and allows it, it is fine. But the record doesn't say why it happened. I am not judging that decision, only noting that nothing records it.

**G5. The stops were handled well (no failure).**
- `stopped_jobs_dec25.md` and `work_order.md` lines 3 to 18 record where each job stood and the order to resume. Each stopped run has a `.stopped` marker. The restarted runs read that file (sw-toll …115308Z stream mentions "stopped_j").

## Proposed fixes (for the user to decide)

1. **Name one owner to fix hero creation for everyone, before the lanes go on (G1).** That means the shared test helper passing a race to `new_character`, the `call` helper reporting a refusal as a failure, and the crash in `DDViewArms.cpp` `ArmsTintsFor` on store broadcasts. Reason: at least eight runs hit the same break and diagnosed it separately. The runs restarted today will hit it again unless the fix has landed.
2. **Make the person who changes a shared signature or a shared listener also update the shared test helper, and tell the Producer which pieces it touches (G1).** Reason: the race parameter and the hands-view listener each broke other lanes, and the hands-view file has now done it twice.
3. **Stamp results files with a run id and clear them before each test (G2).** Reason: stale or empty files misled runs in two separate pieces.
4. **Add the weekly limit to the token pacing, or have the chat session enter it with the hourly meter reading (G4).** Reason: the weekly cap stopped the whole crew while the pacing still said full speed.
5. **Have the Producer record why the crew restarted on December 26 instead of December 30 (G4).** If it was the lead's word, record it in the lead's words. Reason: the work order still gives the later date, and the next reader can't tell which one holds.
6. **No change is needed for the wrong-name refusals (G3),** unless the user wants a short alias. Reason: they cost seconds each.

## Not checked

- I did not check whether anyone has fixed the hero-creation break yet. The restarted runs' streams (…20261226T115308Z) were only searched, not read.
- I did not read the launcher (`orchestration/invoke_agent.sh`) or `token_pace.py` beyond a search for "week". The question from report 02 about how the 4500 s limit is measured is still open.
- I did not read the evidence for #1 again (judged in report 02). I didn't open the brief for #4 beyond its file name.
- I didn't read the code in `DDViewArms.cpp` or `dd_moves.py`. The causes in G1 come from the engineers' own words and the stream counts.
- I didn't read the full streams of the eight stopped runs, only their recorded last words and keyword counts.
- I didn't check the weekly usage figure. It is only in the stop notes.

## STATUS: built
OUTPUTS: work/T008/analysis/failure_report_03.md
ISSUES:
- Producer: the hero-creation break (race parameter in `new_character`, the shared helper, the `call` helper hiding refusals, and the `DDViewArms.cpp:126` crash on store broadcasts) needs one owner before the restarted lanes go further (G1). Owner: Producer to assign, likely the Software Engineer who owns the hands-view code.
- Producer: record why the crew restarted on 2026-12-26 and not December 30, and update `work_order.md` line 5 (G4).
- Producer / user: the weekly token limit isn't tracked by the pacing (G4).
- FACT-FINDERS: research - Please check, in today's restarted runs (T008-sw-toll, sw-races-3, sw-talk-hooks, sw-after-death, sw-fetch-3, the 20261226T115308Z streams), whether `new_character` still returns None and whether the `DDViewArms.cpp:126` `ArmsTintsFor` crash still happens, and whether any one agent has fixed the shared helper `dd_moves.py`. It matters because at least eight runs on December 25 hit this same break and each diagnosed it alone, and the restarted lanes will burn tokens on it again if it isn't fixed once.

## In plain words

Nine new problems were logged. One was a typing mistake in an agent's name. It has happened twice, and it was fixed in seconds each time. The other eight were jobs the Producer stopped on purpose, because the week's usage was almost gone. Those stops were handled well, and each job's place was written down.

The bigger story is what those jobs were stuck on. Most of them had run into the same broken piece: the step that makes a new hero stopped working after it was changed, and a part that draws the hero's hands kept crashing. Each engineer was tracking down that same problem on their own, which used up a lot of the week's budget. Some of the jobs started again today, earlier than the date that was written down, and nothing yet records why.

The user should decide whether to have one person fix the hero step for everyone before the jobs go on. They should also decide whether the usage pacing should watch the weekly limit too, since that limit is what stopped the crew.
