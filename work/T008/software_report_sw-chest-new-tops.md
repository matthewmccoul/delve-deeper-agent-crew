version: 0.1
task: T008
author role: development-software-engineer (Software Engineer), job sw-chest-new-tops (label prefix T008-sw-chest-new-tops)
status: blocked (chest did not open in the look test; hoard-hold runtime behaviour UNVERIFIED)
inputs read: work/T008/briefs/T008-sw-chest-new-tops.md; work/T008/software_report_sw-chest-looks.md; work/T008/assets/chests/build_log.txt; Tests/t008_chest_import_result.txt; DDChest.cpp, DDChest.h; DDDemoCharacter.cpp (focus, lines ~624-690); DDDemoInteractable.cpp (DDTargetInSight); Tests/t008_chest_look.py; Tests/dd_moves.py (grep); plugin chests.json; build and test logs below; temp notes for T008.
evidence labels: STATIC (code and file times), EXECUTED (build and editor runs, logs below), NOT RUN (see list).

## 1. Third chest set (brief a)
- Files: work/T008/assets/chests/chest_base_PLACEHOLDER.glb (320000 bytes), chest_lid_PLACEHOLDER.glb (347156 bytes), chest_hoard_PLACEHOLDER.glb (1110612 bytes). Picture chests.png (1120x1156). Sizes match the import result.
- Import: already in the project. Tests/t008_chest_import_result.txt (run 20:45:34Z, 15:45 ET) shows each MODEL "new" imported to /Game/T007/chest_base, chest_lid, chest_hoard; nanite off, collision removed; "RESULT: ALL IN". Listing confirmed (work/unreal_logs/test_t008_chest_list_20261225T205041Z.log, EXIT=0).
- Discrepancy for ISSUES: the brief says the set was finished at 3:49 PM; the file times show 3:25 PM ET. No re-import was done.
- Material gem_blue keeps its name. STATIC.

## 2. Hoard shown on opening (brief c)
- Root cause (STATIC, DDChest.cpp OpenForHero): GiveContents() emptied State.Gold and State.Contents into the store in the same frame the lid went up, and UpdateHoardVisibility() hid the heap at once. So the open chest looked empty.
- Change (STATIC):
  - DDChest.h, after `float GlintLeft = 0.f;`: `float HoardHoldLeft = 0.f;` (with a T008 comment).
  - DDChest.cpp: `constexpr float kHoardHoldSeconds = 3.f;` after kGlintSeconds.
  - UpdateHoardVisibility(): if HoardHoldLeft > 0, show the hoard and return.
  - OpenForHero(): before GiveContents(), if there is gold or contents, set HoardHoldLeft = 3 s and log `DDEVENT chest_hoard_hold <id> seconds 3.0`.
  - Tick(): count HoardHoldLeft down; when it reaches 0, call UpdateHoardVisibility().
- The 3 s hold is a PROPOSAL. The brief asked for "a second or two at least"; 3 s is my choice and the user has not approved it.

## 3. Sound and glint on lid open (brief d)
- STATIC (code): snd_chest_open (DDSound::PlayAt) and the glint light (kGlintSeconds 1.2 s, intensity 2000 x GlintLeft / kGlintSeconds) are called in OpenForHero only on the first open (bFirst), in the same call that raises the lid. The sound has no log line of its own. The editor log grep for snd_chest_open found nothing.
- Runtime: NOT CONFIRMED (the chest did not open in the test, see 5).

## 4. Build
- work/unreal_logs/build_20261225T215354Z.log: FAILED, EXIT=6. Errors in DDChest.h (lines 132-135, C2143 before class head), C4430, and DDChest.cpp(602) 'OnWorldBeginPlay' not a member of USubsystem, plus follow-on DDChest.gen.cpp errors.
- The header on disk was well formed when read later (ADDChest closes at 129, UDDChestSubsystem at 133, includes present). The error was not reproduced. Cause unconfirmed; the shared header may have been mid-edit by another engineer (side-by-side note). I waited and rebuilt, with no edit by me.
- work/unreal_logs/build_20261225T215815Z.log: SUCCEEDED, "Target is up to date", 0 actions, EXIT=0. The compiled binary is newer than my edits (inferred from 0 actions; the DLL time could not be checked from WSL).

## 5. Look test (brief b) — NOT PASSED
- Test: Tests/t008_chest_look.py, edited by me: first stand at y=815, then at y=785 (about 150 cm from chest_01 at y=635); a second E press added after the first. Level /Game/Maps/DemoLevel; warrior Ada.
- Run 1: work/unreal_logs/test_t008_chest_look_20261225T221258Z.log, EXIT=0. Run 2: work/unreal_logs/test_t008_chest_look_20261225T225105Z.log, EXIT=0; run folder work/unreal_logs/shots/test_t008_chest_look_20261225T225105Z/.
- Both runs: script rows PASS (start_hero, two pictures, END). These checks only confirm that the pictures were taken; the script has no open check.
- Editor logs (both runs): no `DDEVENT chest_hoard_hold` line and no chest-open evidence. Only `DDEVENT chests_spawned 7` and `DDEVENT chests_listed_only 7`.
- Pictures (run 1, viewed): chest_look_shut and chest_look_open look nearly identical; the lid looks shut in both; no heap visible. So the open state was not reached.
- Pictures are at Saved/Screenshots/T008/chest_look_shut.png and chest_look_open.png (also in the run folders). Copying them into work/T008/assets/chests/in_game_shut.png and in_game_open.png was refused (path outside the crew folder needed approval). NOT DONE.
- Open question for diagnosis (not confirmed): the single or double E press does not reach a focus on chest_01. Reach is 280 cm (no override in DDChest), so the distance is fine. Remaining suspects: DDTargetInSight (eye trace to the chest's bounds centre, aimed at +25 cm above root), the focus-cone or Z-difference test (must be under 250 cm), or GetPrompt() being empty for the chest. Not checked further.

## 6. Other log findings (EXECUTED logs above)
- Warnings only: two minimap footprint overlaps (foreman_office / puzzle_clue_site; smelter_hall / puzzle_controls_site) and the TSR 16-bit VALU driver warning. No chest errors.
- The debug readout lines are test/debug (temp note t008-debug-readout); not judged.

## NOT RUN
- Runtime proof of the 3 s hoard hold and the open picture with the heap.
- Runtime proof that snd_chest_open and the glint fire on lid open.
- Copies of the pictures into work/T008/assets/chests/ (approval needed).
- Ledger check: agent_design/tests/run_ledger.csv (label prefix T008-sw-chest-new-tops) was not read in this run.

## Files changed
- DDChest.h (hoard hold member); DDChest.cpp (constant, UpdateHoardVisibility, OpenForHero, Tick). Source/DelveDeeperTest/ in the game project.
- Tests/t008_chest_look.py (stand y and second E press).

## Outputs (confirmed by crew-side ls at write time)
- work/T008/software_report_sw-chest-new-tops.md (this file)
- Not created: work/T008/assets/chests/in_game_shut.png, in_game_open.png

## ISSUES
- Producer / Software Engineer: the chest does not open in the look test; the E press does not reach chest_01 (diagnose focus/sight/prompt). Owner: next Software Engineer run. Consider a Systems Analyst or FACT-FINDERS request on the focus path.
- Producer: copy of pictures needs approval, or a crew-side path the user allows. Owner: Producer.
- Producer: 3:49 PM (brief) vs 3:25 PM (files) for the third chest set. Owner: Asset Curator to confirm.
- Producer / Systems Designer: 3 s hoard hold is a PROPOSAL, not an approved value. Owner: Systems Designer / user.
- Software Engineer: first build failure in DDChest.h (EXIT=6) not reproduced; cause unconfirmed. Owner: next engineer to check the shared header history.
- World Designer / Style Guide: whether the visible heap reads well in the picture is a judgement for them; I have no picture to show yet.

FACT-FINDERS: Systems Analyst - the chest look test, run twice, never reaches chest_01's focus, so the E press does nothing; the script's rows still pass. Need: why the E focus fails at 150 cm (DDTargetInSight, GetPrompt, Z difference) and whether the test script should check the open state, so a passing test means the chest opened.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-chest-new-tops.md; code: DDChest.h, DDChest.cpp (game project Source/DelveDeeperTest/); test: Tests/t008_chest_look.py; logs: work/unreal_logs/build_20261225T215815Z.log, work/unreal_logs/test_t008_chest_look_20261225T225105Z.log
ISSUES: see list above (chest does not open in test; picture copies not done; 3:49/3:25 date discrepancy; 3 s hold is a PROPOSAL; first build failure unconfirmed)
