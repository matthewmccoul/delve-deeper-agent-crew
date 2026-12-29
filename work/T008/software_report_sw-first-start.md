version: 1
task: T008
job: sw-first-start (piece: first start)
author role: development-software-engineer (Process B)
status: built (not tested: QA tests; see NOT RUN)
inputs read: work/T008/briefs/T008-sw-first-start.md; work/T008/qa_report_qa-menu-2.md; temp notes for T008 (gdd-first, lead-team-decides, t008-debug-readout, t008-walls and the others); CLAUDE.md (GDD summary, sections 03 and 04, 02 Death and Save, Save & Load); project source (DDGameStore_Play.cpp, DDMenuCreate.cpp, DDDemoGameMode.cpp, DDMenu.cpp, DDGameStore.h, DDRules.cpp, DDTestInput.cpp, words.json); test helper Tests/dd_moves.py (read only, not edited).
evidence labels used below: STATIC (read or grep), EXECUTED (ran in the editor, log path given), SIMULATED (not used in this report).
Paths: game project files are under DelveDeeperTest (the Unreal project at /mnt/c/src/a8_freeform_unreal/DelveDeeperTest); crew files are under work/ in this crew folder.

# 1. Result in short

The first-start problem is fixed in the code and the build compiles. In the editor, with no saved game on disk:

- Begin on a valid creation form makes the game first (the same way New Game does), then the hero, and the hero stands in town. EXECUTED (run 1).
- A refused Begin makes no game and leaves no empty game behind. EXECUTED (run 1, has_game=False, no save on disk).
- The creation page says a refused Begin in words (the words are on the Begin button and on a line under the form). EXECUTED for the alignment refusal, by screenshot; the other refusal reasons are STATIC only.
- With at least one saved game, the game opens on Save & Load, where New Game and Load are both shown. EXECUTED (run 2).
- Load on Save & Load brings the hero back, in town, with the same name, class, gold and game. EXECUTED (run 2).

Saved games on disk were moved aside for the test and put back after it. Nothing was deleted. Final save state: 437 autosave folders in DelveDeeperTest/Saved/SaveGames/DD (the manifest's 429 names are all back in place, plus 8 entries left in place that were not in the manifest; see section 4). The aside folder holds no files.

# 2. Changes, per file

All edits are small and in files the brief names or that the first-start path needs. Other engineers have files open in the same tree; none of the files below were changed by anyone else in this stretch, as far as I know.

1. DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Play.cpp, UDDGameStore::NewCharacter (~line 147)
   - Removed the early `if (!bHasGame) return false;`. Replaced with a comment (no game yet is fine; the game is made after the form is accepted).
   - Validation runs first and is unchanged (name, gender, class, looks, PointBuyLegal, RaceTakesClass, CanTakeClass).
   - Just before the hero is built (~line 188): if no game is loaded, `NewGame("Game <n>")` is called, where n is ListGames().Num() + 1. If NewGame fails, return false. So a refused form never reaches NewGame.

2. DelveDeeperTest/Source/DelveDeeperTest/DDMenuCreate.cpp
   - FCreateForm gained `FText Notice` (the words of the last refused Begin; empty when none).
   - New helper `Refuse(F, ReasonKey)` in the anonymous namespace: sets Notice to "You cannot begin yet:" + the reason word.
   - DoBegin (~line 664): world check (log, return); no alignment → Refuse(ui.create.need_alignment); FirstProblem non-empty → Refuse(that word); no store, or NewCharacter false → Notice = ui.create.refused. On success Notice is cleared, then the hero is applied, autosave, creation closes.
   - Creation page (DDMenuPages::Creation, ~lines 818–828): a Live text slot above the buttons, showing Notice in torch amber.
   - Observed: the Begin button's own text also changes to "You cannot begin yet: Choose an alignment first." while the form is incomplete.

3. DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/words.json (data, not compiled)
   - Added `"ui.create.refused": "Begin was refused. Nothing was made or saved. Check the form and try again."` after `ui.create.cannot` (line 128).
   - Existing keys used: ui.create.cannot, ui.create.need_alignment ("Choose an alignment first."), ui.create.class_no ("Not open to this character yet.").

4. DelveDeeperTest/Source/DelveDeeperTest/DDDemoGameMode.cpp, TryArrival town block (~lines 197–207)
   - Inside the existing once-only guard (`!bCreationOpened && Store && !Store->HasGame()`): opens "save" when `Store->ListGames().Num() > 0`, else "creation". Previously always "creation".

5. DelveDeeperTest/Source/DelveDeeperTest/DDMenu.cpp, UDDMenu::PressResume (~line 545)
   - Guard: on the save page with no active hero, Resume/Esc does nothing. Without it, Resume could close onto an empty town. STATIC only; not exercised by the tests.

6. Tests (DelveDeeperTest/Tests/, mine; the shared helper dd_moves.py was not edited)
   - dd_t008_saves.py: set_aside() moves each save folder in DD into DD_T008_sw_first_start_aside, one rename per entry, after writing a manifest (Saved/Screenshots/T008/t008_sw_first_start_manifest.json). restore() moves them back and checks the manifest names are present. It refuses to run over a non-empty aside folder or over a name that already exists in DD. Nothing is deleted and no folder is renamed.
   - t008_sw_first_start_restore.py: calls restore() only.
   - t008_sw_first_start_1_make_test.py: run 1 (no save on disk; make a hero; Begin; stand in town; save on disk). Also sets the saves aside at import.
   - t008_sw_first_start_2_reload_test.py: run 2 (one save on disk; open on Save & Load; Load; hero back in town; put every save back). Its own `_full_since` reader reads whole editor-log lines (dd_moves._log_since cuts lines at 160 characters; see ISSUES).

Not changed: DDDemoGameMode other paths, PressNewCharacter, BuildSavePage, PressNewGame, DDTestInput.cpp (the brief's dd.click/dd.type wording was left as is; no DEX or INT "+" helper and no name-replacing dd.type helper were needed, so none was added).

# 3. Checks, with exit codes and logs

| check | label | result | exit | log / output |
|---|---|---|---|---|
| Build (unreal_build.sh) | EXECUTED | Result: Succeeded; compiled DDDemoGameMode.cpp, DDGameStore_Play.cpp, DDMenu.cpp, DDMenuCreate.cpp; linked UnrealEditor-DelveDeeperTest.dll | 0 | work/unreal_logs/build_20261227T110532Z.log |
| DLL newer than the four edited sources | STATIC | Glob mtime order: the four sources are older than the DLL; words.json is data | n/a | Glob of Binaries/Win64 and Source/DelveDeeperTest |
| Restore (first attempt, before the test was fixed) | EXECUTED | FAIL: "[WinError 5] Access is denied" renaming the aside folder back; fixed (per-entry moves) | 1 | work/unreal_logs/test_t008_sw_first_start_restore_20261227T112023Z.log (folder kept: Saved/SaveGames/DD_T008_sw_first_start_test_saves_20261227T062052) |
| Restore (second attempt) | EXECUTED | PASS: moved 421 entries back into DD; manifest has 421; missing 0 | 0 | work/unreal_logs/test_t008_sw_first_start_restore_20261227T115118Z.log |
| Run 1 make test, first attempt | EXECUTED | Script error "'World' object has no attribute 'get_map_name'" (fixed: get_path_name); "+" presses for stats were not counted (shorter-match rule); a false PASS on "hero stands in town" with no hero (Warrior refused at STR 6). Fixed and re-written. | 0 (script) | work/unreal_logs/test_t008_sw_first_start_1_make_test_20261227T111051Z.log; work/unreal_logs/test_t008_sw_first_start_1_make_test_20261227T112735Z.log |
| Run 1 make test, final | EXECUTED | PASS, 27 rows (see section 3a) | 0 | work/unreal_logs/test_t008_sw_first_start_1_make_test_20261227T115845Z.log; shots in work/unreal_logs/shots/test_t008_sw_first_start_1_make_test_20261227T115845Z/; results Saved/Screenshots/T008/t008_sw_first_start_results.txt |
| Run 2 reload test, attempt 1 | EXECUTED | 14 of 15 rows PASS. Row "1 New Game and Load are there" FAIL: a test-helper fault (dd_moves._log_since cut each log line at 160 characters, so the button names were lost). The editor log showed the buttons were there. Fixed locally in the test (_full_since). | 0 (script) | work/unreal_logs/test_t008_sw_first_start_2_reload_test_20261227T121042Z.log; shots in work/unreal_logs/shots/test_t008_sw_first_start_2_reload_test_20261227T121042Z/ |
| Run 2 reload test, attempt 2 (final) | EXECUTED | PASS, 15 rows, all PASS or INFO | 0 | work/unreal_logs/test_t008_sw_first_start_2_reload_test_20261227T121418Z.log; shots in work/unreal_logs/shots/test_t008_sw_first_start_2_reload_test_20261227T121418Z/; results Saved/Screenshots/T008/t008_sw_first_start_reload_results.txt |
| Editor log, run 1 and run 2 (final) | EXECUTED | Only new line: "LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00." Not ours; it appears in every run. No errors. | n/a | work/unreal_logs/shots/test_t008_sw_first_start_2_reload_test_20261227T121418Z/editor.log and the run 1 folder |

3a. Run 1 rows that matter (EXECUTED)
- 0 saves set aside: PASS, 429 save entries moved aside.
- 0 no game in memory, no save on disk: PASS, has_game=False, disk games=[]; page = creation (opened because there was no save).
- 1 Begin with no alignment: clicked "You cannot begin yet: Choose an alignment first." for "Begin".
- 1 refused Begin made no game: PASS, has_game=False, disk games=[].
- 2 class route for these stats: PASS, route=Warrior (STR 12 after six "+" presses; see section 5).
- 2 Begin accepted: game and hero made: PASS, active '' -> 'c1': name Swfirst, race human, gold 20, class warrior, day 1, game 20261227-065928-4A35DE; has_game=True; open=False.
- 2 hero stands in town: PASS, map /Game/Maps/UEDPIE_0_TownLevel.TownLevel, pawn z 110.15.
- 3 save on disk: PASS, disk games with an autosave: 20261227-065928-4A35DE.

3b. Run 2 rows that matter (EXECUTED, attempt 2)
- 0 no game in memory, run 1 game on disk: PASS, has_game=False; run 1 game on disk=True.
- 1 opens on Save & Load page: PASS, open=True page=save (a save exists on disk).
- 1 New Game and Load are there: PASS, "New Game" and "Load autosave" in the page's buttons.
- 2 Load autosave pressed for run 1's game: PASS, press_load_autosave(20261227-065928-4A35DE) ok=True. The button's own function ran; the button is picked by function, since its label is the same for every game (see ISSUES).
- 2 Yes on the load question: PASS, clicked "Yes"; open=False.
- 2 Load brings the hero back: PASS, active c1: name Swfirst, race human, gold 20, class warrior, day 1, game 20261227-065928-4A35DE; has_game=True.
- 2 hero is in town: PASS, map /Game/Maps/UEDPIE_0_TownLevel.TownLevel, pawn z 110.15.
- 3 put every saved game back: PASS, moved 0 back (run 1 and the first attempt had already put them back); manifest 429; missing from DD 0.

Screenshots (EXECUTED, saved by the test): Saved/Screenshots/T008/1_refused_begin.png (refusal words on the page), 0_start_no_save.png, 2_creation_filled.png, 2_hero_in_town.png (run 1); 0_start_with_save.png, 1_save_page.png, 2_load_question.png, 2_hero_back_in_town.png, 2_hero_back_in_town_world.png (run 2).

# 4. Save folder accounting

- Before the test: 429 save folders in DelveDeeperTest/Saved/SaveGames/DD (the manifest names).
- Set aside by run 1 into DD_T008_sw_first_start_aside; restored after it (run 1 restore, and the second restore attempt moved 421 back, both verified).
- Save folders that were in DD but were not in the manifest (created by editor autosave or by other agents' tests during the work; never moved or deleted by this job): 20261227-062949-770EDC, 20261227-063052-A68BAA, 20261227-063403-FCA7F9, 20261227-064900-94BC4A, 20261227-065034-0C4AFE (earlier restore) and 20261227-070019-C552EF, 20261227-070040-12DB0C, 20261227-070103-757F42, 20261227-070307-D3566C, 20261227-070732-1A9734, 20261227-070945-260506, 20261227-071202-573E24 (listed by run 2). 20261227-065928-4A35DE is run 1's own game. It was made after the saves were set aside, so it is NOT in the manifest; it stayed in DD and is the only save this test made.
- Count check: the names listed above (12) do not match the arithmetic (437 in DD minus 429 manifest names = 8). The difference is not resolved in this report; the names above come from earlier restore and run 2 listings, and the Glob count is the number to trust.
- Final Glob: DD holds 437 autosave folders; DD_T008_sw_first_start_aside holds no files. Every manifest name is in DD (missing 0).
- An earlier summary of this job said the saves were back before they were; that was wrong and was fixed by the second restore (recorded here so the record is right).
- One Bash copy out of the crew folder was refused by the tool's working-directory rule and was not retried. Nothing was copied across that boundary.

# 5. Review findings and decisions

- Begin with no game. Confirmed the old path: NewCharacter refused when no game was loaded, and DoBegin never made one. The new order keeps the validation first, so a refused form leaves nothing behind.
- Refusal in words. Begin used to fail silently (log only). The page now shows the reason. Shown and checked for the alignment case; the class_no, PointBuyLegal and race cases use the same Refuse() path (STATIC).
- Start page. A save on disk now opens Save & Load; none opens creation. This is the Producer's decision in the brief; implemented as written.
- Warrior route (test setup, not a rule change). The test raises STR to 12 (six "+" presses, 6 of 27 points) and picks the class from the stat that reached 12. Neutral works for all three classes. This is how the test reaches a valid form; no game rule changed. Whether a real first player is expected to do this is a design question (see ISSUES).
- Shorter-match rule. dd.click "+" presses the first "+" in tree order; the test did not depend on DEX or INT "+" buttons, so no extra dd.click helper was added.
- Resume guard (PressResume). Added so Resume/Esc on the save page with no hero cannot close into an empty town. STATIC only.

# 6. Brief requirements, status

| brief requirement | status | evidence |
|---|---|---|
| 1. Begin makes a new game first when there is none, then the hero | built; EXECUTED | run 1, 2 Begin accepted |
| 1. A refused form leaves no empty game | built; EXECUTED | run 1, 1 refused Begin made no game |
| 2. A refused Begin says so in words | built; EXECUTED for alignment, STATIC for other reasons | 1_refused_begin.png; Refuse() in DDMenuCreate.cpp |
| 3. Save present: game opens on Save & Load | built; EXECUTED | run 2, 1 opens on Save & Load page |
| 3. No save: game opens on creation | built; EXECUTED | run 1, 0 opens on creation page |
| Test: make hero, Begin, stand in town | EXECUTED | run 1 |
| Test: restart, Save & Load, New Game and Load there, Load brings hero back | EXECUTED | run 2 |
| Saved games put back after the test | EXECUTED | section 4 |

# 7. NOT RUN

- The refusal words for reasons other than the alignment case (class not open, point-buy illegal, race cannot take the class, no store) are STATIC only. The words.json key ui.create.refused is loaded by the same mechanism as the other keys, but no run showed its text.
- The "Begin was refused" fallback (store missing or NewCharacter false) was not exercised.
- PressResume guard on the save page with no hero: STATIC only.
- Only one first-start path was run (Human, Male, Neutral, Warrior by the STR 12 route). Other races, classes and alignments were not run.
- Visual check: the screenshots were read by me, not by a human looking at the screen; QA tests the look. The game is not "tested"; QA tests.
- Not run: any walk-through of the whole demo; the 1/8th-height walls were not touched or tested (test rule).
- The words.json format: the edit was checked by reading the lines back only. No JSON parser was run. The run log was checked for warnings, but no check specifically showed the new key loading. Owner: QA or a later JSON check.

# 8. ISSUES

- FACT-FINDERS: CTP - whether a real first player, with no saved game, should be expected to raise a stat to 12 to get a valid form (the demo's first-start rule for stats and classes). The test uses one route (STR 12 then Warrior); a fact-finder check of the design before QA relies on it would help. Owner: Producer and the team (lead-team-decides note; not decided here).
- Creation page with no active hero and not opened from death: Back calls CloseCreation and leaves an empty town. Existing behaviour, not in the brief; not changed. Owner: Software Engineer (next job).
- PressEscape on the save page: guarded only in PressResume (section 2.5). Esc path not separately tested. Owner: Software Engineer.
- DDCreatePreview.cpp and DDCreatePreviewProbe.cpp are not in the build I tested; not touched. Owner: whoever owns the creation preview.
- DDGameStore.cpp, DDSceneCarry.cpp and DDTorchBag.cpp have mtimes newer than the DLL built at 11:05 UTC; not edited by me. The test ran against the DLL from my build. Owner: the engineers who changed them; re-build before QA.
- Save folder: 12 folders in DD that the manifest does not list were left in place (section 4). Owner: Producer, to decide whether they are to be counted in the record.
- Helper dd_moves._log_since cuts each log line at 160 characters; this lost button names in run 2 attempt 1. Fixed locally in my test; the shared helper is not fixed. Owner: whoever owns dd_moves.py.
- dd.click "+" matches the first "+" in tree order (shorter-match rule). The first run's stat presses were lost to this. Owner: test tooling (DDTestInput.cpp).
- The refusal words are checked by screenshot, not by a script: dd.click's diagnostic line lists button text only. Owner: test tooling.
- Shared editor queue: background runs waited for the editor turn (TURN lines); one earlier background attempt never got the editor and was stopped at the 10-minute background limit. No change was made by that.
- No Monitor tool in this session; waits used sleep and task-output reads.
- run_ledger.csv (agent_design/tests/) has no rows with label prefix T008-sw-first-start; the only matches are status-checker inquiry logs. Owner: the Producer, to record the runs if wanted.
- "Harmless" dd.click lines: "rejected 'Female' for 'Male'" from the shorter-match rule; the correct button was clicked.

OUTPUTS (each confirmed by Glob; game-side paths are under DelveDeeperTest/, outside the crew folder):
- work/T008/software_report_sw-first-start.md
- DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Play.cpp (edited)
- DelveDeeperTest/Source/DelveDeeperTest/DDMenuCreate.cpp (edited)
- DelveDeeperTest/Source/DelveDeeperTest/DDDemoGameMode.cpp (edited)
- DelveDeeperTest/Source/DelveDeeperTest/DDMenu.cpp (edited)
- DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/words.json (edited, data)
- DelveDeeperTest/Tests/dd_t008_saves.py (new)
- DelveDeeperTest/Tests/t008_sw_first_start_restore.py (new)
- DelveDeeperTest/Tests/t008_sw_first_start_1_make_test.py (new)
- DelveDeeperTest/Tests/t008_sw_first_start_2_reload_test.py (new)
- DelveDeeperTest/Saved/Screenshots/T008/t008_sw_first_start_results.txt, _reload_results.txt, _restore_results.txt, _manifest.json, _run1.json
- Logs: work/unreal_logs/build_20261227T110532Z.log; test_t008_sw_first_start_1_make_test_20261227T115845Z.log; test_t008_sw_first_start_2_reload_test_20261227T121418Z.log

STATUS: built
(Built and EXECUTED for the make and reload runs. Not "seen-working": QA tests. Not "tested" by this job.)

ISSUES: see section 8. Owners are named there. Open for the Producer: the FACT-FINDERS line (CTP, first-start stat route); the save-count mismatch in section 4; the stale DDGameStore.cpp / DDSceneCarry.cpp / DDTorchBag.cpp builds (rebuild before QA); the run_ledger rows.
