version: 1
task: T008-qa-menu-1 (piece: rest; done-list rows 8 and 10, through the menus)
author role: development-qa-tester
status: built (one item cannot be pressed through the menus: see F1 and F2)
inputs read: work/T008/briefs/T008-qa-menu-1.md; demo_done_list.md (rows 8, 10); temp notes for T008; GDD sections named in my role file (Loot, Resources, and Town Services: Healer; 04 Saving and loading: backups; Death and Persistent World State); game source DDMenu.cpp (save page, PressMakeBackup, PressRestoreBackup), DDMenuShop.cpp (BuildDeath), DDTalker.cpp (healer_heal), DDGameStore.cpp (RestoreBackup); Tests/dd_moves.py
evidence: EXECUTED, one editor launch (exit 0, 10:25:20 to 10:27:01 UTC, 2026-12-27). Steps marked SETUP or STAND-IN were done through code, not by pressing a button, and are labelled where they happen.

## Run

- Script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_menu_1_test.py` (written by me; the brief named no path for it)
- Command: `orchestration/unreal_test.sh t008_qa_menu_1_test.py`
- Wrapper log: `work/unreal_logs/test_t008_qa_menu_1_test_20261227T102520Z.log`
- Rows (54, plus END PASS; the row numbers below are line numbers in this file. Row 45 "open_pause on the death page | PASS" only records what happened: the page stayed "death"): `work/unreal_logs/shots/test_t008_qa_menu_1_test_20261227T102520Z/t008_qa_menu_1_results.txt`
- Editor log for this run: `work/unreal_logs/shots/test_t008_qa_menu_1_test_20261227T102520Z/editor.log`. Every press below appears there as `dd.click: clicked '<label>'` or `dd.click: no button '<label>'` (editor.log lines 2335-4612). I checked each row against those lines, because the script's own row text also picks up the echo of the row before it.
- Pictures of each page: `C:/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/<name>.png` (names in the table). That folder is shared with other T008 tests, so a later run with the same names would overwrite them. The timed screen captures (3) are in the run folder above. I looked at them and at every picture listed here: no editor popups.
- Editor log check (`python3 -I orchestration/editor_log.py`): one warning, `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA...`. It is a graphics driver notice, not from the game. No errors.
- Hero: Tamsin, warrior, level 1, HP 13, in TownLevel. No walking. The script stood her beside the healer with a teleport.

## (a) Healing (row 8)

| case | spec | steps | expected | result | rows | picture |
|---|---|---|---|---|---|---|
| A1 | setup | SETUP: hurt 3, give 30 gold | HP 10/13, 50 gold, day 1 | done | 3 | - |
| A2 | brief: "open the healer's page, pay with its button" | `dd.click "Ask for healing"` with no talk open | button pressed | **FAIL**: `no button 'Ask for healing'` | 4 | - |
| A3 | same | stand at the healer, `dd.click "Ask for healing"` again | button pressed | **FAIL**: `no button 'Ask for healing'` | 6 | a_healer_prompt.png (shows the HUD prompt "E Talk to the healer / R Something else (1 of 3)") |
| A4 | GDD Healer: heals for gold, rate TBD; done-list 8: "no day lost" | the player's own route: R to "Ask for healing", E (dd_moves `talk`) | HP full, gold paid, day the same | **PASS**: HP 10 -> 13 (full), gold 50 -> 42 (price 8), day 1 -> 1; `DDEVENT healer result=healed hp=10->13 price=8` | 7-11 | a_healed.png (HUD: HP 13/13, Day 1, 42 gold; log: "The healer sets you right: 10 -> 13 HP, for 8 gold.") |
| A5 | same, not enough gold | SETUP: hurt 3, gold set to 3; ask again | a plain refusal, nothing taken | **PASS**: HP 10, gold 3, day 1 unchanged; `result=short gold=3 price=8`; the log reads "The healer wants 8 gold; you have 3. Nothing is done." | 13-15 | a_short_of_gold.png |

Paid healing works and the day does not move. It cannot be done through a menu page, because there is none (F1).

## (b) Backups (row 10)

| case | spec | steps | expected | result | rows | picture |
|---|---|---|---|---|---|---|
| B1 | GDD 04 Saving: backups made and restored | SETUP: Hobb set to 33. Pause menu (STAND-IN `open_pause`, because Escape is never pressed in tests), then press "Save & Load" | Save & Load page | **PASS** | 17 | b_save_page.png |
| B2 | same | press "Backup (glitches only)", then "Yes" | asked once, backup made | **PASS**: question shown; `backup: Backup made at day 1`; has_backup=True | 19-22 | b_backup_question.png, b_after_backup.png |
| B3 | - | note the values; press "Resume" | menu closes | **PASS**: day 1, gold 3, Hobb 33; menu closed | 24-25 | - |
| B4 | setup | SETUP: rest at the inn through the helper (the night closes), gold +50, Hobb set to 77 | all three changed | done: day 2, gold 53, Hobb 77 | 26-27 | - |
| B5 | same | pause, press "Save & Load", "Restore backup", "Yes", "Yes" | "Restore backup" shown; asked twice | **PASS**: button present only now; two questions ("Are you sure? This is for catastrophic glitches..."); every press is in editor.log | 28-34 | b_save_page_with_restore.png, b_restore_question_1.png, b_restore_question_2.png |
| B6 | done-list 10: "day, gold and relationships come back" | read again | day 1, gold 3, Hobb 33 | **PASS**: `restore backup: Restored the backup from day 1`; day 2 -> 1, gold 53 -> 3, Hobb 77 -> 33; the menu closed for the living hero | 35-39 | b_after_restore.png |
| B7 | setup | SETUP: 9999 damage | dead; the death page opens | done: hp 0, dead; page "death" | 41 | b_death_page.png (only "Wait" and "Switch") |
| B8 | brief: "let the hero die, restore" | press "Save & Load" on the death page; press "Restore backup"; try to open the pause menu | a way to the restore button | **FAIL**: `no button 'Save & Load'`, `no button 'Restore backup'`; the pause menu does not open over the death page (page stays "death") | 43-45 | b_death_page.png |
| B9 | same | STAND-IN: `menu.close()` + `open("save")` (code, not a button); then press "Restore backup", "Yes", "Yes" | restore runs | **PASS** (buttons pressed; the way in was a stand-in) | 46-50 | b_save_page_while_dead.png |
| B10 | same | read the hero | alive | **PASS**: `Restored the backup from day 1`; dead=False, HP 13/13, day 1, gold 3, Hobb 33; the menu closed and play resumed in TownLevel | 51-54 | b_alive_after_restore.png, b_alive_world.png |

Backups work from the Save & Load page: day, gold and a relationship all came back, and a restore brings a dead hero back alive. A dead hero has no way to the page (F2).

## Findings

**F1: There is no healer page, so "Ask for healing" cannot be pressed with dd.click.** Class: design finding (UI). The brief expects "the healer's page ... its button". The game has no such page: no DDMenu*.cpp mentions one (STATIC, grep), and DDTalker opens only the "inn" page. Healing is a talk line on the HUD prompt (E / R), which is not Slate, so dd.click cannot reach it (rows 4 and 6, a_healer_prompt.png). The rule works when reached the player's way (rows 7-15). This is not a bug against an approved rule: the GDD asks for a healer, not a page. If the team wants healing on a page like the inn, that goes to the UI/UX Designer and then the Software Engineer. Routed owner: UI/UX Designer, via the Producer.

**F2: After death there is no way through the menus to "Restore backup".** Class: design finding (UI), close to a bug. The death page (DDMenuShop BuildDeath) offers only Wait and Switch (b_death_page.png). The pause menu will not open over it, and neither "Save & Load" nor "Restore backup" can be pressed (rows 43-45). The GDD says backups exist "mainly ... for recovering from catastrophic glitches" and are "deliberately clunky to access". Being stuck on a death caused by a glitch is exactly the case they are for. The restore itself works on a dead hero once the page is open (rows 48-52), so the gap is only the way in. Not tried (SIMULATED, no run): reaching Save & Load after Switch to another character. That road would be clunky, but it may exist. Routed owner: UI/UX Designer (should the death page offer a way to Save & Load?), then the Software Engineer, via the Producer.

No other label failed. Pressed and working: "Save & Load", "Backup (glitches only)", "Yes" (5 times), "Resume", "Restore backup" (twice).

## Done-list (for the Producer)

- Row 8: the rule passes in this run (healed, paid 8, no day lost, plain refusal). The menu-button part does not apply, because there is no healer page (F1).
- Row 10: passes through the Save & Load page's own buttons. The restore after death passes only through a stand-in, because the death page has no way in (F2).

Not done: no defects mended, no game files edited. I did not play the game.

STATUS: built
OUTPUTS: work/T008/qa_report_qa-menu-1.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_menu_1_test.py (my test script; the brief named no path for it)
ISSUES: F1, no healer page (UI/UX Designer, via the Producer). F2, no restore route from the death page (UI/UX Designer, then Software Engineer, via the Producer). The test script's path was not named in the brief; I put it in Tests/ beside the others (Producer). The pictures are in the shared Saved/Screenshots/T008 folder and can be overwritten by later runs (Producer: copy them into the run folder if they are to be kept).
