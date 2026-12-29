Here is my reply to the inquiry. I wrote no file, as the run asked. I read the code but did not run anything.

---

version: 1 · task: T008 (inquiry-systems-sw-night-resume-1, piece `watchers`) · author role: development-systems-analyst
inputs read: `work/T008/briefs/T008-sw-night-resume.md`; the job's reply `agent_design/tests/logs/T008-sw-night-resume__20261227T093113Z.json`; `work/T008/software_report_watchers.md`; GDD "Saving and loading", "Death and Persistent World State", "Time"; the code at `DDGameStore.cpp` lines 985–1166 and 1424–1447, and `DDGameStore_World.cpp` lines 332–368, 548–601 and 792–817
evidence label: STATIC (from reading the code). Nothing was run. The job's own report also says nothing was tested in the editor.

## Summary
Of the three cases, (a) and (c) are fine under the GDD's saving rules. (b) is a real gap, because a Wait that ends with the body at home and no revival breaks the GDD's Wait rule. It also breaks the lead's own ruling of 2026-12-24 that the healer revives the body at once. The gap is small today, because the stand-in mind finishes a night in an instant, so only a crash in that instant hits it. It becomes a real risk once a networked mind can spend up to ten calls, each with a 15-second timeout, on one judgment. The fix is small: put "this night came from a Wait, so finish the Wait" into the open-night record that is already saved. One thing deserves a question: the job split the night out of the day advance, but the Wait's ending sits after the day advance, outside anything that resumes.

## What I noticed
**(a) Morning lines kept in the save and restored on load: acceptable, and it serves the rule.** The GDD says completed assessments "are kept and are not rerun". A morning line is what a finished judgment produced, so keeping it is part of keeping that judgment. Without it, a reload after a cut-short night would keep the scores but lose the words the player is meant to read. The design works this way in the code:
- `AssessAll` saves after each judgment through its `AfterEach` callback (`RunNight`, DDGameStore.cpp:1138).
- `GameToJson` copies in the current lines.
- `ResumeLoaded` puts them back with `SetMorning(Game.Morning)` before anything else (1149).
- The lines are cleared at the start of the next day advance (World.cpp:356) and on a new game (1037), not on load.

One small presentation point: after a plain reload with no night open, the morning page shows the last night's lines again. That is correct, since they are still the latest judgments. It is cosmetic and not a rule problem.

**(b) Close mid-night after a Wait leaves the body at home and dead: not acceptable as it stands.** I confirmed the order in the code:
1. `ChooseWait` (World.cpp:564–568) sets the body to Waiting and calls `AdvanceDay`.
2. Inside `AdvanceDay`, `BringBodyHome` runs (343).
3. The night is opened and **saved** with the body at Home (357–361).
4. Then `RunNight` runs.
5. Only after `AdvanceDay` returns does `ChooseWait` revive the body (575–579) and set the Wait note (596–598).

On resume, `ResumeLoaded` finishes only the judgments, so the revival and the "wait_woke / wait_no_gold / wait_gone" line never happen. The GDD says Wait "advances time until someone finds the body and returns it for revival". The game's rule, from the lead's ruling, is "the healer revives it at once, paid from the dead character's own gold" (World.cpp:570–571).

The player is not stuck: a healer can still revive the body for gold (report §6.2). But the Wait was meant to do it, and the player is never told what happened. The rule "no game rule is left out" (gdd-first note) means this should be closed.

Why I think it is small today (an inference): the stand-in mind runs synchronously, so a "mid-night" close means a crash in a window of milliseconds. The same window is what makes the future API mind dangerous.

**(c) autosave_previous holding a mid-night state: acceptable.** autosave_previous is the crash fallback, not a backup. The GDD's "deliberately clunky" rule is about backups. A mid-night state is self-consistent because the open-night record (`night_open`, `night_day`, `night_days`, `night_character`) is saved with it. Loading it through `LoadGame`'s fallback (1070–1073) calls `ResumeLoaded`, and that finishes the night without rerunning finished judgments, because those are gated by each watcher's LastDay. So that is the GDD rule working as written.

It is also not new. Every important change already rotated the slot through `MarkChanged(true)` and `StartAutosaveWrite` (1432–1436), so autosave_previous has always been "one change ago". The night saves only make rotation more frequent: about nine per night, one at opening, seven judgments, one at closing. After a normal night, the slot usually holds the "all seven done, night still open" state. Loading that runs `AssessAll`, which skips all seven and closes the night. That is harmless.

The one real hazard in (c) is the same as (b). If the fallback lands on a mid-night state from a Wait, the revival is lost the same way. Fixing (b) fixes this too.

## Patterns
This job is the same kind of gap the job closed, one level down (an inference). The job taught the night to resume, but resuming covers only what is inside `RunNight`. The day advance before it was saved, which is good: no day is advanced twice and no respawn is redone. The caller's ending after it was not covered. Any other caller that does work after `AdvanceDay` returns could have the same gap. I checked only `ChooseWait`. Rest's code after `AdvanceDay` (rest outcome, healing, pending levels) should be checked the same way. That is worth asking about, not assuming either way.

## Questions I asked
- *What happens downstream of this?* It turned up (b): the revival and the Wait note are downstream of the saved state, and nothing replays them.
- *When will this be a problem?* Not now, with the synchronous stand-in mind. It will be once a networked mind is in place (GDD: 15-second timeout, up to 10 calls per judgment).
- *Is this new or already true?* It showed that autosave_previous's "one change ago" behaviour came before this job. That makes (c) a smaller worry than the report suggests.
- *What is missing?* The GDD says unfinished assessments resume "where they left off on the five-model fallback ladder". The ladder position is not saved. That is fine for the stand-in mind, which has no ladder, but whoever builds the real mind (`FDDAnthropicMind`) needs it.

## What I looked into
I had no helpers and did no web search in this run (Read, Grep, Glob and WebSearch only). Everything above comes from the code and records named, at high confidence on what the code says. Its behaviour at runtime is untested.

## Questions for the developer
None need the lead. The lead's note of Dec 27 gives these decisions to the team.

## Proposals
- **PROPOSAL (b), recommended:** save a pending-Wait marker with the open night (for example `NightWaitCharacterId` and `NightWaitDays`). Move the end of `ChooseWait` (lines 570–599) into a `FinishWait(DeadId, Days)` helper. `ChooseWait` calls it after `AdvanceDay`; `ResumeLoaded` calls it after `RunNight` when the marker is set, then clears the marker. A body that is already revived is skipped by `ReviveCharacter`'s own checks, so the revival cannot roll twice.
  *Alternative:* revive inside `AdvanceDay` right after `BringBodyHome` when the reason is "wait", before the night opens and the save. It is simpler, but the revival would then come before the judgments. The GDD does not fix that order, so it would be the team's call. It also puts Wait logic into the shared day advance.
  This does not change constraints or authority.
- **PROPOSAL (c):** keep it as it is. No change.
- **PROPOSAL (a):** keep it as it is. QA's test of a cut-short night should check three things: the morning page after reload shows the finished judgments' lines, the remaining judgments run once, and none run twice.
- **PROPOSAL (check):** the next Software Engineer run should read the rest path (`Rest...` after `AdvanceDay`) for work done after the night that a resume would skip.

STATUS: done
OUTPUTS: none
ISSUES:
- (b) Wait revival not redone on resume: owner Software Engineer, through the Producer. Fix sketch above. It also covers the Wait case of (c).
- Check rest's code after `AdvanceDay` for the same gap: owner Software Engineer.
- The ladder position for resuming on the fallback ladder is not saved; this matters only for the future networked mind: owner AI Integration Engineer, later.
- All of this is STATIC. The cut-short night has had no editor test: owner QA Tester.
- The 093727Z build failure ("MorningSnapshot is not a member") is still unexplained. I did not look into it; it was outside this question: owner Software Engineer.
