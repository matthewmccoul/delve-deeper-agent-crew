version: 1
task: T008
job: sw-ship-code (done-list item 18: no developer buttons on the player's screens)
author role: development-software-engineer
status: built (compiled in the Development editor target; not seen working, not tested)
inputs read: work/T008/briefs/T008-sw-ship-code.md; demo_done_list.md (item 18); temp_notes T008 (gdd-first, lead-team-decides, t008-debug-readout, t008-run-command, t008-one-editor, t008-own-report, t008-small-jobs, t008-test-scripts, t008-write-once, t008-walls, t008-town-daylight); DDDemoHUD.cpp (lines 462-530, 790-810); DDMenu.cpp (lines 1020-1125); DDMenuStyle.h (Row, Column signatures)
evidence: STATIC (inspection of edits, preprocessor balance, call sites); EXECUTED for the Development editor build only (log: work/unreal_logs/build_20261227T074419Z.log, exit 0)

## What changed

Game project: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`. Each edit was made in the project's own file (no copy in work/). Guard used: `#if !UE_BUILD_SHIPPING`, the same guard already used in DDMenuCreate.cpp and DDTestInput.cpp.

1. **DDDemoHUD.cpp, `DDLogTalkerFrame` (temporary outline measure, about line 471 to 530).** The whole function is inside `#if !UE_BUILD_SHIPPING ... #endif`. Its one call site (about line 802 to 808, `if (Outlined->IsA<ADDTalker>()) DDLogTalkerFrame(...)`) is inside the same guard. The helpers `DDTalkerBodyBox`, `DDPersonSized` and `DDPersonBoxAt` are not guarded: the outline bounds code (about line 545 to 550) also uses them, so they stay in every build and no unused-function warning is created. The debug readout box is not touched (lead's).

2. **DDMenu.cpp, Save & Load page, debugSAVE and debugLOAD buttons (about line 1094 to 1104).** The slot holding `save_debugsave` and `save_debugload` is inside `#if !UE_BUILD_SHIPPING`. The following slot (New Character / New Game) is unchanged; the `+` chain still reads correctly in both configurations.

3. **DDMenu.cpp, per-save rows (about line 1062 to 1071). A decision beyond the literal brief, for the team to see.** Each save row also showed a "Debug saves: N" line and a "Load debug save" button. Both are developer tools on the same player's page, and done-list item 18 says "the packaged game shows none" of them. They are guarded the same way: the text line is removed from shipping, and the "Load debug save" button is removed from shipping. "Load autosave" is kept in every build. The store functions (`DebugSave`, `DebugLoad`, `HasDebugSave`) are not changed, since `Row.DebugSaveCount` still reads `HasDebugSave` and that is harmless.

Kept in every build (for tests): the menu functions `PressDebugSave`, `PressDebugLoad`, `PressLoadDebugSave`, `DoDebugSave` and the store functions. In the editor and development builds the buttons are still there, so the test scripts that use them keep working.

## Build

- Command: `orchestration/unreal_build.sh` (short form, run in the background, timeout 4500000). Log: `work/unreal_logs/build_20261227T074419Z.log`. Exit 0, "Result: Succeeded".
- The build said "Target is up to date" with 0 actions. Checked with Glob (oldest first): `DDDemoHUD.cpp` and `DDMenu.cpp` are older than `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll`. So another run's build had already compiled my edits and linked the DLL after my last edit. My code is in the editor DLL. No further build was needed.
- No headers were changed, so the stale-header note did not apply.

## NOT RUN

- **Shipping configuration compile.** The allowed commands build only the Development editor target. The shipping branch (the removed code) has not been compiled. The risk is small (only preprocessor-removed code, plus a trailing comma inside a braced `Row({...})` list, which is valid for TArray), but it is NOT RUN until a shipping build is allowed. `NOT RUN - no shipping build command on the allowed list`.
- **Packaged game check.** Not run (done-list item 20 is the packaged build; the "packaged game shows none" test belongs to QA later).
- **Test or play.** Not run, as the brief says compile only. The Save & Load page and the talker frame were not looked at in the editor.
- The done-list (`demo_done_list.md`) was not edited. Item 18 stays `queued` until a test shows the packaged game with no developer buttons. The Producer ticks it.

## Review findings

- The preprocessor blocks balance: DDDemoHUD.cpp open at 471 and 802, close at 530 and 808; DDMenu.cpp open at 1062, 1068 and 1094, close at 1064, 1071 and 1104.
- No other code calls the removed UI elements; `PressDebugSave` and the related members are defined but no longer called in shipping (member functions, so no warning).
- The three debug-save Press functions in DDMenu.h are declared as before; no header change.

## Open ISSUES

- Decision for the team (item 3 above): I also took out the per-save "Load debug save" button and "Debug saves: N" line in shipping. The brief named only the two buttons. Done-list item 18 ("No developer buttons on the player's screens") needs it. If the team wants those two kept in shipping, revert the `#if` around lines 1062 to 1071 only.
- A shipping compile has not been run (NOT RUN, above). QA or the Producer should check when a shipping build command is allowed.
- Ledger rows to look at: `agent_design/tests/run_ledger.csv`, label prefix `T008-sw-ship-code`.

FACT-FINDERS: Systems Analyst - please look once at the decision that the per-save "Load debug save" button and "Debug saves: N" line are also taken out of shipping (not only the two named buttons). The done-list item 18 "No developer buttons on the player's screens" supports it; the brief named only the two buttons. Why it matters: it changes what a packaged player sees on the Save & Load page, and the team owns that call.

STATUS: built
OUTPUTS: work/T008/software_report_sw-ship-code.md; work/unreal_logs/build_20261227T074419Z.log; game edits in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoHUD.cpp and DDMenu.cpp
ISSUES: (1) team decision on the extra per-save debug button and count line in shipping, owner: team/Systems Analyst; (2) shipping configuration compile NOT RUN, owner: Producer/QA when a shipping build command is allowed; (3) item 18 stays queued in demo_done_list.md until a packaged-game test, owner: Producer/QA.
