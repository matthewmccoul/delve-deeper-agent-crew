# Software report: trap looks, words, torch, new-game reset, pit dip (piece sw-trap-looks)

Version: 1.0
Task: T008
Author role: development-software-engineer (Software Engineer, Process B; piece `search-and-traps`, short name sw-trap-looks)
Status: built (STATIC and one EXECUTED build and one EXECUTED test run). NOT tested here: QA tests.
Brief: `work/T008/briefs/T008-sw-trap-looks.md`
Project: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`

Inputs read:
- `work/T008/briefs/T008-sw-trap-looks.md`
- `work/T008/design/trap-finding.md`, `work/T008/design/trap_lines.json`
- `Source/DelveDeeperTest/DDTraps.h`, `DDTraps.cpp` (Version 3 after my header edit)
- `Plugins/DelveDeeperContent/Content/Data/traps.json`, `words.json` (the four trap lines are present)
- `Source/DelveDeeperTest/DDGameStore.cpp` (NewGame, LoadGame, debug load: `++GameSerial`), `DDGameStore.h` (`GetGameSerial`), `DDGameStore_World.cpp` (SpringTrap, TryDisarmTrap, RollTrapSearch)
- `Tests/t008_trap_import_result.txt`, `Tests/t008_disarm_test.py` (lines 94–143)
- Run folder `work/unreal_logs/shots/test_t008_disarm_test_20261227T001103Z/` (results, window log, editor log, 6 PNGs)
- `Saved/Screenshots/T008/sprung_trap_pit_01.png`, `sprung_trap_dart_01.png`
- Temp notes in force for T008: `t008-debug-readout.md`, `t008-giant-chests.md`, `t008-hobb.md`, `t008-walls.md`, `t008-side-by-side.md`, `t008-write-once.md`, `t008-small-jobs.md`

Evidence labels used below: STATIC (read in code or file), SIMULATED (reasoned, none here), EXECUTED (run, log path given). Nothing is labelled tested.

---

## 1. Goal and what was asked

The brief asked for five changes and one test run:

1. Found traps show their own model: pit (`trap_pit_closed`, and `trap_pit_open` once sprung), darts (`trap_darts_plate` + `trap_darts_wall`), gust (`trap_gust_plate` + `trap_gust_wall`). The wall piece sits on the wall nearest the plate, facing it, at about 120 cm.
2. Trap lines from `work/T008/design/trap_lines.json` go into `words.json`.
3. Only the gust puts out the torch.
4. `bNoticed` is cleared on a new game or a load in the same level; a new game starts with every trap set.
5. Pit behaviour: a resisting hero catches the edge (no fall, no harm); a non-resisting hero is hurt and the camera drops 60 cm and returns over about one second. The body does not move. Do not cut the floor.
Then run `Tests/t008_disarm_test.py` once and look at the pictures.

---

## 2. What each item did and how it was checked

### Item 1: models (STATIC, partly EXECUTED)

- `DDAssets::Mesh` (DDAssets.cpp 159–185) resolves `/Game/T007/<Name>/<Name>/StaticMeshes/<Name>`. The six trap models exist there (Glob, STATIC). `Tests/t008_trap_import_result.txt` says "RESULT: ALL IN" and gives the bounds (pit_closed 90x90x6 cm; pit_open 90x90x71; darts_plate 90x90x4; darts_wall 31x11x30; gust_plate 90x90x4; gust_wall 30x10x30).
- `PlateModelFor` (DDTraps.cpp ~75–77): pit → `trap_pit_closed`, dart_volley → `trap_darts_plate`, else → `trap_gust_plate`.
- `WallModelFor` (~82): dart_volley → `trap_darts_wall`, else → `trap_gust_wall`.
- Broken pit (~190): `trap_pit_open` on `BrokenMesh`.
- `PlaceWall` (~267–299): the thin axis is the smallest extent; `WallFrontLocal` is that axis; the piece is anchored so its back is at the bounding-box minimum on the thin axis; scale is `WallFaceCm / Face`; rotation is `FQuat::FindBetweenNormals(WallFrontLocal, NormalLocal)`, so the front faces the plate; `MouthWorldPosition` is the plate point pushed out along the normal by `GustMouthOutCm`.
- `FindWallSpot` (~230) picks the wall nearest the plate within `WallRangeCm` 500; mount height `MountHeightCm` 120.
- Evidence for the pictures: the warrior run did spring both traps (see section 3), and the pictures show an orange slab at lower left in both. I cannot say from the picture whether that is the plate, the broken pit model or the hand. The darts wall piece is not clearly visible in either picture.

**Wall orientation: NOT SEEN.** The assumption that the back sits at the box minimum on the thin axis is still unconfirmed. The glTF (Y up, front +Z) to UE axis conversion could flip it. No picture this run shows the wall piece clearly. See ISSUES.

### Item 2: trap words (STATIC)

- `words.json` already holds `trap_sprung_pit`, `trap_sprung_dart_volley`, `disarm_failed_pit`, `disarm_failed_dart_volley` (about lines 73, 74, 95, 96). The generic `trap_sprung` (~94) and `disarm_failed` (~72) remain for the gust.
- `SpringTrap` and `TryDisarmTrap` build their key with `TrapLineKey` (`trap_sprung_<type>` / `disarm_failed_<type>`). The gust keeps the generic keys.
- The words were not in a file I wrote this run; they were checked by reading. I did not edit `words.json` this run.

### Item 3: torch (STATIC)

`ADDTrapPlate::PlayTriggerEffects` (DDTraps.cpp 495–523):
- Pit: returns after the dip logic. It never touches the torch.
- Dart volley: not gust, so it never touches the torch.
- Gust: if not resisted and `Bag->HasLitHand()`, calls `Bag->ToggleHand()`. Then plays `fx_gust` and shakes the view.

`SpringTrap` in DDGameStore_World.cpp (~1323–1372) does not touch the torch (checked by reading). So only the gust can put out the torch, and only when the hero does not resist.

Question for the Producer (not decided here): the brief says "only the gust puts out the torch" and does not say what happens when the hero resists the gust. The code currently keeps the torch lit on a resisted gust. This is a judgment call; see ISSUES.

Picture: NOT VERIFIED. Neither sprung picture shows the hand torch state clearly.

### Item 4: `bNoticed` reset on a new game or load (STATIC; not exercised by the run)

- `DDGameStore.cpp` line 977 (NewGame, after `BuildNewGame` and `Game = Fresh`): `++GameSerial;`. A new game starts with empty `TrapsSprung` / `TrapsDisarmed`, so no plate is pre-sprung.
- `DDGameStore.cpp` line 1028 (LoadGame): `++GameSerial;`.
- `DDGameStore.cpp` line 1117 (debug save load): `++GameSerial;`. This one was not in the brief; it is the same reset for the same reason. Flagged for the Producer.
- `DDTraps.cpp` `TickState` (~382–386): compares `Store->GetGameSerial()` with `SeenGameSerial`; on a change calls `ResetForNewGame()` (~360–370), which clears `bNoticed` and related state, then records the new serial.
- `DDTraps.h` line 126: `SeenGameSerial` = -1 initially.

This is correct by reading. It was NOT exercised: the thief steps that would test a second game (new game serial) did not run (section 3).

### Item 5: pit behaviour (STATIC code; warrior resisted case EXECUTED)

- `SpringTrap` (DDGameStore_World.cpp): one resist roll as before (`TryResistTrap`). Resisted pit → damage 0.
- `PlayTriggerEffects` (DDTraps.cpp 501–508): pit and not resisted → `StartDip`; pit and resisted → nothing (no dip, no fall).
- `StartDip` / `TickDip`: the camera (not the body) drops by `DropCm * sin(PI * T)` over `PitDipSeconds` = 1.0 s. `DropCm` comes from `traps.json` `drop_cm` 60. The body is not moved. No floor is cut.
- `PitCoverSizeCm` 80 and `PitCoverLiftCm` 0.1: the broken-pit cover is a black square just above the floor inside the rim, used when the floor hides the shaft.

EXECUTED evidence (warrior, resisted): the pit picture `Saved/Screenshots/T008/sprung_trap_pit_01.png` shows HP 13/13 (no damage) and the message "The trap goes off. The floor drops out from under you, a little way, and you climb out at the pit's edge." That is the resisted outcome. The non-resisted dip (camera drop) was NOT seen in any run. The broken-pit cover was NOT confirmed visible.

---

## 3. The test run (`Tests/t008_disarm_test.py`, run once)

Command: `orchestration/unreal_test.sh t008_disarm_test.py` (background, visible window, exit EXIT=0).
Log: `work/unreal_logs/test_t008_disarm_test_20261227T001103Z.log`
Run folder: `work/unreal_logs/shots/test_t008_disarm_test_20261227T001103Z/` (6 whole-screen PNGs `shot_19-11-28` to `shot_19-14-01`, `t008_disarm_test_results.txt`, `editor.log`, `window_log.txt`).

Results (EXECUTED):

| Row | Step | Result |
|---|---|---|
| 1 | start_hero warrior | PASS (game 20261226-191126-697F4C) |
| 2 | go_down | PASS (into the dungeon) |
| 3 | plates | INFO: DDTrapPlate actors found = 3 |
| 4 | set off trap_pit_01 | PASS; IsTrapSprung = True |
| 5 | picture sprung_trap_pit_01.png | PASS (see item 5 above) |
| 6 | set off trap_dart_01 | PASS; IsTrapSprung = True |
| 7 | picture sprung_trap_dart_01.png | PASS; HP 9/13 (darts hit, 4 damage) |
| 8–31 | thief, 8 games: plates, find, disarm | every plates row = "DDTrapPlate actors found=0"; every find row NOT RUN ("plate not found in the level") |
| 32 | disarmed both | FAIL (trap_dart_01 and trap_pit_01 not disarmed) |
| 33 | END | PASS |

What this means:

- The warrior part did what it was meant to: both traps spring, with pictures. Sprung pit: no harm (resisted). Sprung darts: 4 damage.
- The thief part did NOT test anything. `part_thief()` in `Tests/t008_disarm_test.py` calls `start_hero("thief")`, sets the seed, and waits for plates, but never calls `m.go_down()`. The thief starts in town, where no DDTrapPlate actors exist, so every find and disarm step was skipped. This is a defect in the test script, not in the trap code (the code path was not reached).
- Row 32 "disarmed both" FAIL is a consequence of that: nothing was disarmed because the thief never reached a trap. It is not evidence about the disarm rule.
- So NOT RUN in this run: thief search (`RollTrapSearch`), thief disarm, new-game serial reset with a live `bNoticed`, load reset, and the dart and pit find rolls.

Prior evidence, NOT this run (`Saved/Screenshots/T008/dd_traps_test_results.txt`, written by an earlier Dec 25 run, game IDs 20261225-115932 etc.): disarm trap_pit_01 FAIL (IsTrapDisarmed = False; the test comment says a failed disarm is a roll of about 35%, so this may be a fair roll); find trap_dart_01 FAIL (IsNoticed = False after 45 presses); find trap_pit_01 PASS (IsNoticed = True after 1 press); lock steps NOT RUN. Recorded here only as earlier evidence. The 45-press dart find failure is worth checking against the new search formula (see FACT-FINDERS).

---

## 4. Review findings and what changed

1. **Header of `DDTraps.cpp` (my edit):** the header said "Version 2 ... STATUS STATIC (not built, not tested)". Changed to "Version 3 | Task T008 | Author: development-software-engineer | Status: STATIC (build and picture run pending; see software_report_sw-trap-looks.md)". Comment only; no code change.
2. **Words:** the four trap lines were already present. Nothing to add. Confirmed by reading.
3. **Torch:** only the gust branch toggles the torch, and only if not resisted. Nothing in the pit or dart path. Matches the brief's "only the gust".
4. **Serial reset:** present in NewGame, LoadGame and the debug load. The debug load (`DDGameStore.cpp` 1117) is an addition beyond the brief, kept because the same reset is needed there.
5. **Pit:** behaviour matches the Producer's proposal on reading. The non-resisted camera dip is untested.
6. **Test script (`Tests/t008_disarm_test.py`):** thief path missing `go_down()`. Not mine to rewrite without the Producer's go-ahead. Reported as ISSUE.

Shared files: this run edited only the `DDTraps.cpp` header comment (my own file). It did not edit `DDGameTypes.h`, `DDGameStore.cpp/.h`, `DDDemoDirector.cpp`, `DDTalker.cpp` or `words.json` in this run. The `DDGameStore.cpp` serial lines and `words.json` entries were already present from earlier runs (STATIC).

---

## 5. Final gap table (this piece only)

| Brief item | Status | Evidence |
|---|---|---|
| 1. Trap models on found traps | Implemented in code; partly seen | STATIC (DDTraps.cpp, DDAssets.cpp, Glob); pit and dart pictures show a slab, not clearly the model |
| 1a. Wall piece on nearest wall, facing plate, 120 cm | Implemented in code; NOT SEEN | STATIC; orientation unconfirmed |
| 2. Trap words in words.json | Implemented | STATIC (words.json lines ~73, 74, 94–96) |
| 3. Only the gust puts out the torch | Implemented in code; NOT VERIFIED | STATIC (DDTraps.cpp 510–519) |
| 4. bNoticed cleared on new game / load; traps set on new game | Implemented in code; NOT EXERCISED | STATIC (DDGameStore.cpp 977, 1028, 1117; DDTraps.cpp 360–386) |
| 5. Pit resisted: catch edge, no harm | Verified for the resisted case | EXECUTED (warrior, sprung_trap_pit_01.png, HP 13/13) |
| 5a. Pit not resisted: 60 cm camera dip, 1 s | Implemented in code; NOT EXERCISED | STATIC (StartDip / TickDip) |
| 5b. Broken pit cover above floor | Implemented in code; NOT SEEN | STATIC (PitCoverSizeCm, PitCoverLiftCm) |
| Trap finding via RollTrapSearch (notice_base 15; pit 1, darts 2, gust 3) | Implemented in code; NOT EXERCISED this run | STATIC (DDGameStore_World ~1207); earlier Dec 25 evidence only |

---

## 6. NOT RUN items

- Thief find, disarm and search steps (test script never enters the dungeon for the thief).
- Non-resisted pit dip (camera drop 60 cm, one second); no run hit the pit without resisting.
- New-game and load reset of `bNoticed`, observed live.
- Torch state before and after a gust, observed in a picture or by query.
- Wall piece orientation and 120 cm height, observed in a picture.
- Broken pit cover visible inside the rim.
- Ledger rows: not read in this run.

No command was run for the editor beyond the build and the one test run in the table above.

---

## 7. Build, editor log and screenshots

- Build: `orchestration/unreal_build.sh`, "Target is up to date", 0 actions, Succeeded, EXIT=0. Log `work/unreal_logs/build_20261227T000607Z.log`. The DLL `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` is newer than `DDTraps.cpp` (Glob order check). EXECUTED. Note: I did not check whether the build came before or after my header-comment edit. The edit is a comment only, so it cannot change behaviour; the Producer may want one more build to be sure the DLL matches the current source.
- Editor log for the disarm run (`editor.log` in the run folder), 4 warnings or errors, none from the trap code:
  - LogD3D12RHI TSR 16-bit VALU: driver note.
  - `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)`.
  - `LogTemp: Warning: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)`.
  - `LogCharacterMovement: Warning: GetSimulationTimeStep() - Max iterations 8 hit ... 'DDDemoCharacter_0'`.
  The minimap overlaps belong to the World and UI side. Reported to the Producer; not my piece.
- Screenshot caution: `work/unreal_logs/shots/test_t008_day_play_test_20261227T000927Z/manual_t008-trap-looks-a_19-10-04.png` shows the town (Hobb Teague talk), not a trap. It is from another run folder and is not evidence for this piece.
- Temp note `t008-giant-chests.md`: pictures taken before 10:10 AM Eastern on Dec 25 are too dark and blue, and the chests were drawn too large. The sprung pictures this run were taken after that fix, so they are usable for the trap check. Light and colour were not judged from them.
- Temp note `t008-debug-readout.md`: the "Storeroom puzzle" and "Quest (Mysterious Figure)" lines were ignored, as the user asked.

Test exit EXIT=0 for the disarm run.

---

## 8. Open ISSUES

1. **Test script defect (owner: Producer, to decide):** `Tests/t008_disarm_test.py` `part_thief()` lacks `m.go_down()` after `start_hero("thief")`. Without it the thief find, disarm and new-game checks cannot run. Proposed fix: add `m.go_down()` before `wait_plates()` in `part_thief`. Then one re-run would check the thief find, disarm, and the bNoticed reset across games. I did not change or re-run the script; the brief says "run once".
2. **Wall orientation and height (owner: Producer, then Software Engineer):** not seen in any picture. A picture of a found dart or gust plate from the side, with the hero close to the wall, would settle it. Possible fix if wrong: flip the back-face choice in `PlaceWall` (the thin-axis anchor). Do not change code until a picture shows the problem.
3. **Torch on resisted gust (owner: Producer, to decide):** the code keeps the torch lit when the hero resists a gust. The brief does not say. Need a decision: keep (current), or put out on any gust trigger. Not a rule change made here.
4. **Torch not verified (owner: QA Tester):** needs a picture or a live query before and after a non-resisted gust.
5. **Non-resisted pit dip and broken-pit cover not seen (owner: QA Tester):** needs a run that does not resist, plus a picture of the cover.
6. **Extra serial reset in the debug load (`DDGameStore.cpp` 1117):** added beyond the brief for the same reason. Owner: Producer to confirm it is wanted.
7. **Minimap footprint overlaps (owner: World Designer and UI/UX):** from the editor log, not my piece.
8. **Prior dart find failure (owner: Systems Analyst via Producer):** the earlier Dec 25 run had 45 presses on trap_dart_01 with no notice (see FACT-FINDERS).
9. **Ledger:** rows with prefix T008 in `agent_design/tests/run_ledger.csv` were not read in this run. The Producer or QA should check the row for `test_t008_disarm_test_20261227T001103Z`.

---

## 9. For the Producer

- Built and STATIC-checked: items 1, 2, 3, 4, 5 (code). EXECUTED: warrior resisted pit and darts sprung with pictures, and the build.
- Not tested here (QA tests): thief path, wall orientation, non-resisted pit dip, torch state, serial reset live.
- The next step needs a decision on item 1 of ISSUES (test script go_down fix and one re-run). I will not re-run the test unless the Producer or the lead approves the script change.

REVIEW: not requested for this piece.

FACT-FINDERS: development systems analyst - Check whether the trap-finding formula (RollTrapSearch, notice_base 15, darts difficulty 2) fits a dart trap that took 45 search presses without a notice in the earlier Dec 25 run (Saved/Screenshots/T008/dd_traps_test_results.txt), before a re-run tests it again.

STATUS: built
OUTPUTS: work/T008/software_report_sw-trap-looks.md; Source/DelveDeeperTest/DDTraps.cpp (header comment only, this run); evidence: work/unreal_logs/test_t008_disarm_test_20261227T001103Z.log; work/unreal_logs/shots/test_t008_disarm_test_20261227T001103Z/ (t008_disarm_test_results.txt, editor.log, window_log.txt, 6 PNGs); Saved/Screenshots/T008/sprung_trap_pit_01.png, sprung_trap_dart_01.png
ISSUES: (1) Tests/t008_disarm_test.py part_thief lacks m.go_down(); thief path NOT RUN; owner Producer. (2) Wall piece orientation and height NOT SEEN; owner Producer then Software Engineer. (3) Torch on resisted gust is a decision not in the brief; owner Producer. (4) Torch state NOT VERIFIED; owner QA Tester. (5) Non-resisted pit dip and broken-pit cover NOT SEEN; owner QA Tester. (6) Extra GameSerial reset in debug load, DDGameStore.cpp 1117; owner Producer to confirm. (7) Minimap footprint overlap warnings; owner World Designer and UI/UX. (8) Ledger rows for T008 not read; owner Producer or QA.
