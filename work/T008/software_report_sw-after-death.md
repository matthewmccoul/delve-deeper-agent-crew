version: 1
task: T008
piece: whole-game
job: sw-after-death
author: development-software-engineer
status: built (not seen working; QA tests, Producer marks)
inputs read: work/T008/briefs/T008-sw-after-death.md; work/T008/packets/stopped_jobs_dec25.md; work/T008/fact_finding/qa-wholegame-2.1-ctp.md; agent_design/tests/logs/T008-inquiry-systems-after-death__20261225T220959Z.json; agent_design/tests/logs/T008-qa-wholegame-2__20261225T175200Z.json; DDBodies.cpp, DDDemoGameMode.cpp, DDMenu.cpp, DDMenuCreate.cpp, DDGameStore_Play.cpp, dd_moves.py, t008_after_death_test.py; temp notes for T008
evidence: EXECUTED (test run and builds, logs below); STATIC (code reading and edits)

## What was wrong (STATIC, from code reading and the QA and CTP reports)

- New Game and Load did not reach the one place that ends the fallen state. `ApplyActiveCharacter` (DDDemoGameMode.cpp) returned early when no active hero existed, and `ClearFallenState` ran only from there. So the death page, the held view and the dark screen stayed up, and `NoPageOpen` blocked play keys (walks, swings, chest, door E).
- `RouteAfterLoad` (DDMenu.cpp) returned before any clear when there was no active hero.
- The whole-game harness `Tests/t008_whole_game.py` `_start_hero` never calls `apply_active`, so its heroes were placed by nothing.

## Changes made (all in `Source/DelveDeeperTest/`, written once each)

1. `DDDemoGameMode.cpp` `ApplyActiveCharacter`: the one clear point. It now calls `UDDBodiesSubsystem::ClearFallenState()` before the early return when there is no active hero, and also when the active hero is living. Placement is unchanged (same level: place from store; other level: stash, travel, fade, open). `DebugApplyActiveCharacter` forwards to it.
2. `DDMenu.cpp` `Links.StartNewGame` (after `Store->NewGame`): calls `Mode->ApplyActiveCharacter()`. New Game now ends any fallen view.
3. `DDMenu.cpp` `RouteAfterLoad`: calls `Mode->ApplyActiveCharacter()` before the `!bHasActive` check. Page routing is unchanged (no active: creation; dead active: death page; living: close).
4. Earlier mend already in place and reviewed (not re-edited): `DDBodies.cpp` `ClearFallenState` closes the death page for a living active hero and clears the held flags through `RestoreAfterDeath`. New character (`DDMenuCreate.cpp` `DoBegin`) and Switch already call `ApplyActiveCharacter`.
5. `Tests/t008_after_death_test.py` (my file): fixed `alive_monsters()` and `hurt_a_creature()` to use the spot id through `is_monster_dead` (new helper `creature_fallen`); fixed the Hobb talk to look for the prompt "Talk to Hobb" (was "Well now", which is not in the prompt).
6. `Tests/dd_moves.py`: NOT edited. Its `start_hero` and `load_game` already call `apply_active()`, so the test's own way in is not the bug. Brief step 2 is satisfied without a dd_moves change.

## Build evidence (EXECUTED)

- `work/unreal_logs/build_20261226T115718Z.log`: compiled `DDDemoGameMode.cpp` and `DDMenu.cpp` (with the others in the set), linked `UnrealEditor-DelveDeeperTest.dll`, "Result: Succeeded". This is the build that includes my source edits.
- `build_20261226T115803Z.log` and `build_20261226T115921Z.log`: "Target is up to date", "Result: Succeeded" (wrapper exit 0). No source changed after 115718; the DLL holds the current source.
- Build warning (not mine, not new): `DDTestInput.cpp(170)` C4996 `APlayerController::InputKey` deprecation.

## Test evidence (EXECUTED)

- Command: `orchestration/unreal_test.sh t008_after_death_test.py` (visible editor, background, one run). Wrapper exit 0.
- Results: `DelveDeeperTest/Saved/Screenshots/T008/t008_after_death_test_results.txt` (39 rows, END PASS). Every row PASS:
  - Brann (warrior) dies in the mine (monster mon_1, hp 0 after 7.5 s); death page open; store dead flag True.
  - New game: a new hero Maren is placed by ApplyActiveCharacter, in TownLevel, place TOWN, hp 13, dead flag False, camera roll 0.00 / pitch 0.00.
  - Talks to Hobb Teague ("Talk to Hobb", said 0 to 1).
  - Saves in town (debug_save slot 1), goes down, opens DDFloorDoor_0 (plain, open False to True), kills creature mon_1 (spot fig_enc_mess_1_1, 4 swings, hp 13 to 6).
  - Second death (monster mon_3, hp 0 after 13.5 s); death page; dead flag True.
  - Load slot 1: "placed by ApplyActiveCharacter", in TownLevel, hp 13, alive; talks to Hobb; goes down; opens a door; kills mon_1 (9 swings).
- Pictures (all in `Saved/Screenshots/T008/`): `first_death_page.png`, `new game_town.png`, `second_death_page.png`, `load_town.png`.
- Editor log `Saved/Logs/DelveDeeperTest.log`: only one warning and no errors: `LogD3D12RHI` TSR 16-bit VALU disabled on NVIDIA drivers older than 610.00 (user's PC; known, not new).

## What the evidence does NOT show (read this before you rely on the PASS)

- **Brightness and daylight are not confirmed by the picture.** `new game_town.png` and `load_town.png` are the same close view: a wooden door filling the frame with an "Open" prompt and blue-grey walls. No sky is in frame. The "bright screen" row is a proxy (camera roll and pitch), not a light reading. A wide town picture, or a human look, is needed before anyone says the town is in broad daylight (temp note t008-town-daylight).
- **The menu buttons were not pressed.** The test calls `start_hero` and `load_game`, which call `apply_active()`. The menu's New Game hook (`StartNewGame`) and Load (`RouteAfterLoad`) are therefore exercised by STATIC reading only. Brief step 3 names "start a new game" and "load a save"; the test reaches the same placement path but not the menu buttons. Driving them (Switch, creation, Begin, the death page's Wait/Switch buttons, the pause menu) needs the death-page buttons, which I have not read or verified.
- **The death-page close is inferred** from the store flag and the pictures, not read from the menu's open state. The test does not read the menu. The death page pictures show no overlay in the new-game and load rows (judged by eye at the picture step only, not by a row).
- **No before-fix run.** I did not run the test on the unfixed code, so I cannot show that it would have FAILED before the mend. NOT RUN.
- Chests: none in these pictures; the chest-size note (t008-giant-chests) does not bear on this run.

## Open items for the next agent (not decided here)

1. **Back from creation** (`DDMenuCreate.cpp` ~745–748): closes the page with no store call and no clear, so `bHeldAfterDeath` may stay true after Switch then Back. Design question for the developer, not settled by code: should Back from creation return to the death page (keeping Wait/Switch), or close it? I did not change this.
2. **Menu route not exercised** (see above). Needs a test that clicks New Game, Load, and the death-page buttons, once the death page's buttons are read.
3. **`Tests/t008_whole_game.py`** (not mine; not rewritten without a note): `_start_hero` never calls `apply_active`, so its heroes are placed by nothing. `_dead_probe` passes when the hero is not in town, which would pass a stalled walk. Both should be fixed or flagged by their owner.
4. **`DyingCharacterId`** is not cleared in `ClearFallenState`. Left as is; `HandleChanged` compares it with the active id, so it matters only if a dying id is reused.
5. **CTP claim** that `RestoreAfterDeath` runs only from `HandleChanged` is wrong: `ClearFallenState` calls it too (`DDBodies.cpp` ~464).
6. `DDFloorDoor` has no `get_prompt_text` (the test logs it as a probe, harmless); the door open itself was verified by `is_door_open`.

## Ledger

Look at `agent_design/tests/run_ledger.csv` for label prefix T008 (sw-after-death rows).

## Gap table

Not updated (no `gaps.json` in this job; the brief names the report, not the gap table).

FACT-FINDERS: CTP - Please look once at the after-death mend and the menu route. Two things: (a) New Game and Load menu buttons are only STATIC-checked (the test calls start_hero/load_game, which call apply_active, so the menu hooks in DDMenu.cpp are not run); (b) Back from creation after a death closes the page without clearing the held state, and the developer has not said whether it should return to the death page. Also ask whether the town pictures count as daylight (they show a door, no sky).

STATUS: built
OUTPUTS: work/T008/software_report_sw-after-death.md; Source/DelveDeeperTest/DDDemoGameMode.cpp (ApplyActiveCharacter); Source/DelveDeeperTest/DDMenu.cpp (StartNewGame, RouteAfterLoad); Tests/t008_after_death_test.py; Saved/Screenshots/T008/t008_after_death_test_results.txt; work/unreal_logs/build_20261226T115718Z.log
ISSUES: (1) Back from creation after death: design question for the developer (return to death page or close it); owner Producer and developer. (2) Menu New Game, Load and death-page buttons not exercised by the test; owner software engineer on the next brief. (3) Town daylight not confirmed by the picture (no sky in frame); owner Producer or lead to look. (4) `Tests/t008_whole_game.py` `_start_hero` and `_dead_probe` defects; owner its author. (5) No before-fix run; owner software engineer if the Producer wants proof the test fails on the old code. (6) `DyingCharacterId` not cleared; owner software engineer, low risk.
