version: 2
task: T008
piece: watchers (label T008-sw-errands-2)
author: development-software-engineer
status: built (the game module compiles; the acceptance test is NOT RUN, so no behaviour is verified)
inputs read: work/T008/briefs/T008-sw-errands-2.md; work/T008/design/errand-rules.md (sections 1-7, targeted); work/T008/design/decisions-errands.md; work/T008/fact_finding/sw-errands.1-analyst.md; temp notes gdd-first.md, lead-team-decides.md, t008-debug-readout.md; DDTownFigure.cpp/.h, DDGameStore.h/.cpp, DDGameStore_Haggle.cpp, DDWatchers.h, DDGameTypes.h, watcher_lines.json (figure entries, lines 74-173), items.json (ids only)
evidence labels: STATIC (code reading and grep) for the logic; EXECUTED for the compile only (logs below). No SIMULATED or EXECUTED evidence of runtime behaviour exists.

## What was done (code, all in Source/DelveDeeperTest/)

1. Errand state on FDDCharacter (DDGameTypes.h): new struct FDDErrandState (Round, Phase 0 none / 1 offered / 2 accepted, ReadyDay, AcceptDay, KillBase) and member `Errand` on FDDCharacter.
2. Save/load (DDGameStore.cpp): errand_round, errand_phase, errand_ready_day, errand_accept_day, errand_kill_base; load defaults Phase 0, ReadyDay -1, AcceptDay -1, KillBase 0.
3. Store methods (DDGameStore.h; implemented in new DDGameStore_Errand.cpp): FigureStage, CurrentDay, ErrandPhase, ErrandRound, ErrandTarget (round mod 3: mon_1, mon_3, mon_2), ErrandKills (kills since accept, from a summed kill:<monster> Count baseline), ErrandMayOffer, ErrandOffered, ErrandAccept, ErrandDecline (stays on offer, adds errand:refused), ErrandNoteOreLift (ReadyDay = today), ErrandDropIfIdle (10 days since accept, adds errand:dropped), ErrandReport (kills >= 1 -> round + 1, adds errand:done, 10% chance of one of arm_mail / hlm_dwarf / shd_dwarf).
4. Figure (DDTownFigure.h/.cpp):
   - Bug 1 (day, old line 53): local `int32 Day = 1` and `++Day` removed; the day now comes from Store->CurrentDay().
   - Bug 2 (stage, old lines 98, 103, 114): literal 0 replaced by Store->FigureStage(CharacterId) (score band of mysterious_figure, as the shopkeeper does).
   - Slay errand from offer to report through PressErrand: offer (cold/warm line by stage), accept (accepted_ack; Use "Accept the task", Alt "Decline"), progress (not_done_yet), report (done line, then item or none line), hostile (hostile_no_offer), no new offer until a later calendar day (nothing_to_give). Lines are read from watcher_lines.json at call time.
   - Report of the ore lift calls ErrandNoteOreLift when the core record is "completed".
   - Bring errand not built (allowed by the brief); round advances at slay report.
   - Rename: local/parameter `Id` renamed to `CharacterId` in Interact and PressErrand (C4458 fix, see Build).

## Build (EXECUTED: compile only)

- Full build, log `work/unreal_logs/build_20261227T082105Z.log`: the build did compile (44 actions; DDGameStore_Errand.cpp compiled as [13/44]). It FAILED (Result: Failed, OtherCompilationError) on two errors, both in DDTownFigure.cpp: line 136 and line 283, "error C4458: declaration of 'Id' hides class member" (the local in Interact and the parameter of PressErrand, shadowing ADDDemoInteractable::Id). The earlier "up to date" builds (logs 080446Z, 080451Z, 080454Z) were a stale cache and are superseded: they did not compile these edits. This corrects the earlier report, which said nothing had compiled.
- Fix: every `Id` in Interact and PressErrand renamed to `CharacterId` (12 edits). A grep after the edits shows no `Id` left in those functions; the only remaining `\bId\b` is in the free helper ErrandEntry, which is not a member and is fine.
- Rebuild, log `work/unreal_logs/build_20261227T083048Z.log` (background task bwgzsrooe): 4 actions: Compile DDTownFigure.cpp, Link the .lib, Link the .dll, WriteMetadata. Result: Succeeded, EXIT=0. The output binary is the editor DLL in UE_5.8 Win64.
- Log `build_20261227T083107Z.log` is a different lane's build, cut off after "UbaServer - Listening"; it is not relied on here.
- Two builds were started by mistake in this run (task IDs b7a4e697f and bsryxgy96; the second was a foreground check that ran past the limit and moved to background). That broke the one-build rule. b7a4e697f finished (its output is the failed 082105Z build); bsryxgy96 was killed at its time limit with no build output.

## Items checked

- arm_mail, hlm_dwarf, shd_dwarf, wpn_knife, con_crystal, hlm_iron all exist in Plugins/DelveDeeperContent/Content/Data/items.json (STATIC).

## NOT RUN

- Acceptance test from the brief ("after the ore lift is reported, the next day he asks for a crawler; a kill after accepting counts, one before does not"): NOT RUN. No errand test script exists. Tests/dd_moves.py only moves the hero. This agent was not named to write a new test script. Needs a test script and an editor run (QA or a named engineer).
- Runtime behaviour of the core "completed" state after Report: not verified (core source tree is missing from this fork).
- Daily-update check for the 10-day withdrawal (only the press-time check is built).
- "too slow" line after 5 days: not built.
- Bring errand: not built (allowed by the brief).

## Open ISSUES (owner in brackets)

1. [Producer / QA] The acceptance test needs an errand test script in Tests/ and an editor run via orchestration/unreal_test.sh. Not written by this agent.
2. [Team, errand-rules] Bring passed over: the round advances at the slay report. Team to confirm.
3. [Team / DDDemoDirector] `DDDemoDirector.cpp` (~line 1722, `Quest->Observe`) must use the round key `<hero>#r<round>` for rounds after 0. Not this job.
4. [Narrative] Creature display names are hard-coded in CreatureName (cave crawler, mine wraith, ore golem); `{node_name}` is hard-coded to "mine"; `{reward_item}` shows the item id; the withdrawn log line is my own wording; watcher_lines.json has no decline line; the after_done_repeat line is unused.
5. [UI/UX] The labels "Accept the task", "Decline", "Report the kill" are my own text.
6. [Systems / core] The core Report leaving the state at "completed" is assumed, not verified by a run. Core source tree is missing from this fork (per the analyst).
7. [Systems] Saves from before this change with a completed ore lift but ReadyDay -1 never get an offer (migration gap).
8. [Systems] Cold/warm by stage > 0 is rough; ErrandDropIfIdle runs only at press time.
9. [Producer] The stale-cache "up to date" builds (080446Z to 080454Z) were a build-system issue; the 082105Z full build did recompile. Whether the build cache needs a clean is open; the full build shows it compiles now.

FACT-FINDERS: CTP - the errand design passes over the bring step and advances the round at the slay report: is that the right reading of errand-rules.md, and does the 10% reward and three-item pool need a team decision before the acceptance test?

STATUS: built
OUTPUTS: work/T008/software_report_sw-errands-2.md; Source/DelveDeeperTest/DDGameTypes.h; Source/DelveDeeperTest/DDGameStore.h; Source/DelveDeeperTest/DDGameStore.cpp; Source/DelveDeeperTest/DDGameStore_Errand.cpp (new); Source/DelveDeeperTest/DDTownFigure.h; Source/DelveDeeperTest/DDTownFigure.cpp; logs work/unreal_logs/build_20261227T082105Z.log (failed, C4458 x2) and work/unreal_logs/build_20261227T083048Z.log (succeeded, EXIT=0)
ISSUES: see the numbered list above (owners in brackets). The compile is proved; the acceptance test is not run, so the errand rule is unverified at runtime.
