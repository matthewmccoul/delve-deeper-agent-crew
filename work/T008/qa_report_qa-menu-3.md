# QA report: qa-menu-3 (piece: rest), the long way to a restore, and startup

- version: 1
- task: T008-qa-menu-3
- author role: development-qa-tester
- status: built (all cases run; no failures)
- inputs read: `work/T008/briefs/T008-qa-menu-3.md`; `work/T008/fact_finding/qa-menu-1.1-analyst.md`; `packets/crew-decisions.md` (lines 3, 28, 43); `work/T008/qa_report_qa-menu-1.md`, `qa_report_qa-menu-2.md`; `Source/DelveDeeperTest/DDDemoGameMode.cpp` (startup, 200-211), `DDGameStore.cpp`, `DDMenu*.cpp`; `Tests/dd_moves.py`; GDD (02 Death and Persistent World State; 04 Saving and loading)
- evidence: EXECUTED for every case below (one editor launch, log and pictures named in Run). STATIC for the code notes, which come from reading the source.

## Run

- command: `orchestration/unreal_test.sh t008_qa_menu_3_test.py`, run in the background. EXIT=0. The run took about 3 minutes (11:06:03 to 11:09:08 UTC). 100 result rows, END PASS.
- script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_menu_3_test.py`. It is a test script only and changes nothing in the game. The brief named no path for it.
- results: `work/unreal_logs/shots/test_t008_qa_menu_3_test_20261227T110603Z/t008_qa_menu_3_results.txt`
- editor log: the run folder's `editor.log`; wrapper log `work/unreal_logs/test_t008_qa_menu_3_test_20261227T110603Z.log`
- timed pictures: `work/unreal_logs/shots/test_t008_qa_menu_3_test_20261227T110603Z/` (6 shots). The last one shows the editor after play ended. There was no popup.
- page pictures: `C:/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/` (the names are in the tables). I looked at s0_start, s4_load_question, n2_switch_list, n5_restore_question_2 and w4_world_after_restore.
- new editor warnings or errors: none. Three old warnings showed: the TSR 16-bit VALU NVIDIA driver warning, and the minimap footprints overlapping at 5,2 and at 6,4.
- buttons pressed with `dd.click "<label>"`, with no walking. Stand-ins:
  - **Esc:** `open_pause()` stands in for Esc, because Esc ends the editor's play session.
  - **Setup:** hero B ("Qaliving") was made by a store call. Hero A was made by `start_hero`. The backup itself was made by the buttons.
  - **Death:** the death itself was set by the test hook, not by a fight.

## Startup question (S): with a saved game on disk, what does a fresh start show?

| case | steps | expected | result | picture |
|---|---|---|---|---|
| S0 | fresh launch, 416 games on disk | (question) | menu open, page **save** (Save & Load), has_game=False | s0_start |
| S2 | open the pause menu | page stays open | PASS | s2_pause |
| S3-S4 | "Save & Load", then "Load autosave" on the first game row | a question | "Load this save? Your current progress since the last save will be lost." Yes / No | s3_save_page, s4_load_question |
| S5 | Yes | game loaded, menu closes | PASS: has_game=True, game 20261227-060406-EFD404, active c1, menu closed | s5_after_load |

**Answer:** the saved game does **not** come back by itself. With saved games on disk, the game opens on the Save & Load page. That page lists every game ("T008 warrior, day 8 / Ada / Autosave: day 8, 06:05", with the buttons "Load autosave" and "Load debug save"), and it also has New Game and New Character. To get back to their save, the player presses **Load autosave** on their game's row, then **Yes**. With no saves on disk, the game opens the creation page.
STATIC: `DDDemoGameMode.cpp` 200-211, `StartPage = Store->ListGames().Num() > 0 ? "save" : "creation"`, is marked "T008 (Producer decision)". qa-menu-2 found the creation page, so this changed after that run. The human coordinator should see it (see ISSUES).

## Setup

| case | steps | result |
|---|---|---|
| SETUP | hero A c1 "Qadead" (warrior, gold 20, hp 13, day 1) and hero B c2 "Qaliving", game 20261227-060652-178298. Backup made by the buttons (Save & Load, Backup) | PASS: has_backup=True, log "backup: Backup made at day 1" |
| 2 | inn rest and 50 gold, so the world moves away from the backup | PASS: day 1 to 2, gold 20 to 70 |

## Route N: death, then New Character, Begin, Esc, Save & Load, Restore backup, Yes

| case | spec | steps | expected | result | picture |
|---|---|---|---|---|---|
| N1 | crew-decisions 43 | A dies | death page, with no restore button | PASS: dead=True, page=death. The page shows "You have died. / Qadead / ... / Wait / Switch" and no restore button | n1_death_page |
| N1b | analyst's ask | wait about 45 s on the death page, then read the save folder | (info) | still on the death page, PASS. `autosave`: hp 0, dead True. `autosave_previous`: hp 13, dead False. `backup`: present | n/a |
| N2 | | press Switch | list of living heroes plus New character | "Pick a character to go and fetch the body." with "Qaliving" and "New character" | n2_switch_list |
| N3 | | press "New character" | creation page | PASS | n3_creation_from_death |
| N4 | | type a name; press Human, Male, Neutral, Warrior; press STR + 6 times; press Begin | new hero is active, menu closes | PASS: active c1 to c3 "Qanewhero" (day 2, gold 20), menu closed. Before the STR presses, Begin was blocked: "Not open to this character yet" (warrior stat minimum), as designed | n4_creation_filled, n4_new_hero_world |
| N5 | crew-decisions 28 | pause menu (stand-in for Esc), "Save & Load", "Restore backup", Yes, Yes | dead hero alive, with the backup's day and gold | PASS: log "restore backup: Restored the backup from day 1". Qadead dead=False, hp 13, day 1 (backup 1), gold 20 (backup 20). Active c1, menu closed | n5_pause_menu, n5_save_page, n5_restore_question_1, n5_restore_question_2, n5_after_restore, n5_world_after_restore |
| N6 | crew-decisions 28 (the whole world) | read the hero list | Qanewhero gone, since it did not exist at the backup | PASS | n/a |

The restore asks twice. The second question reads "Are you sure? This is for catastrophic glitches. Restore the backup now?" That fits the GDD's "deliberately clunky".

## Route W: death, then Switch to a living hero, Esc, Save & Load, Restore backup, Yes

| case | steps | expected | result | picture |
|---|---|---|---|---|
| W1 | A dies | death page | PASS | w1_death_page |
| W2-W3 | Switch, then "Qaliving" | B is active, menu closes | PASS: active c2, menu closed | w2_switch_list, w3_switched_world |
| W4 | pause menu (stand-in), "Save & Load", "Restore backup", Yes, Yes | A alive, with the backup's day and gold | PASS: day 1, gold 20, dead=False, active c1, menu closed. The HUD shows "Qadead Lv 1 Warrior, HP 13/13, Day 1, 20 gold" | w4_pause_menu, w4_save_page, w4_restore_question_1, w4_restore_question_2, w4_after_restore, w4_world_after_restore |

## Findings

1. **No failures.** Both long ways round work with the menus' own buttons. After the restore, the dead hero is alive again with the backup's day and gold.
2. **Startup opens Save & Load, not the saved game (info; the human coordinator should review).** With saved games on disk, the start page is Save & Load. Getting back takes one press of "Load autosave" on the game's row, then Yes. This is a Producer decision in the code, and it changed since qa-menu-2.
3. **autosave_previous still held the living hero 45 s after the death (info, for the analyst).** The analyst guessed that both autosave files would hold the dead state by then. They did not: the autosave writes only when something changes, so the files did not rotate a second time. So, for now, one older autosave of the living hero still exists after a death. The backup is the only recovery the menus offer for it.
4. **Stale message-log lines after a restore (minor UX; owner UI/UX Designer or Software Engineer, through the Producer).** In w4_world_after_restore, the message log still shows lines from after the backup: "The dark takes you..." twice, and "Qadead's body lies at the healer's in town, waiting for the fee." The hero is alive at day 1. A player could be misled. A log line such as "The world returns to day 1" or clearing the log would fix it. That is a proposal, not a rule.
5. **The save page with no game loaded (note, untested).** At startup, before any game is loaded, the page shows Backup ("No backup yet."), debugSAVE/debugLOAD and New Character, and the HUD reads "Day 1 0 gold". I did not test what these buttons do with no game loaded.
6. **Clipped nav tab labels (cosmetic).** "k & Equipm" and "uit to desktc" are cut off on the save page. Under gdd-first this is polish for later.

## Done-list

- [x] Backup, death, New Character, Begin, pause, Save & Load, Restore backup, Yes (twice): PASS
- [x] the same route with Switch to a living hero: PASS
- [x] the startup question answered, from a run and from the code
- [x] one launch, short (about 3 min), a picture of each page
- [x] the analyst's autosave check (N1b)
- [x] nothing mended in the game

STATUS: built
