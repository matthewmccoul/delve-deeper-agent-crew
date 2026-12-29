version: 1
task: T008-qa-menu-4 (piece: rest)
author: development-qa-tester
status: built (tests ran; 4 findings, no blocker)
inputs read: work/T008/briefs/T008-qa-menu-4.md, briefs/T008-qa-menu-2.md, work/T008/software_report_sw-first-start.md, qa_report_qa-menu-2.md, qa_report_qa-menu-3.md, rules.json, talk_rules.json (line 69), DDMenu.cpp, DDMenuCreate.cpp, DDGameStore.cpp, DDDemoGameMode.cpp, DDTestInput.cpp, dd_moves.py; GDD parts named in my role file
evidence: EXECUTED (run 3 below) unless a row says STATIC

# QA report: menus, part 4 (rest of qa-menu-2, two new heroes, a gold gift that counts)

## The run
- Test: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_menu_4_test.py`. It replaces the crashing `get_map_name` with `world().get_path_name()`.
- Build: `orchestration/unreal_build.sh`, exit 0.
- **Run 3, the one that counts:** `orchestration/unreal_test.sh t008_qa_menu_4_test.py`, exit 0, 177 rows, one launch.
  - Log: `work/unreal_logs/test_t008_qa_menu_4_test_20261227T134933Z.log`
  - Results and editor.log: `work/unreal_logs/shots/test_t008_qa_menu_4_test_20261227T134933Z/` (`t008_qa_menu_4_results.txt`)
  - Pictures of each page: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/<label>.png`, plus the timed shots in the run folder. I looked at them with Read.
- **Runs 1 and 2 were partly void because of my script's mistakes, not the game's:**
  - Run 1 (`..._20261227T132807Z.log`): the read texts were cut short, I left the Backup question open, and the place check was wrong.
  - Run 2 (`..._20261227T134002Z.log`): my "No" click with no question open matched the editor's own **Diagnostics** button (the click matches a substring). Its popup ate the next presses, so New Character looked dead in run 2. **It is not dead:** in run 3 it opens the creation page.
  - All of these are mended in the script. That made three launches in place of one.

## Results (run 3)
| case | what | result | picture(s) |
|---|---|---|---|
| E0 | Very start, no game loaded (has_game=False, page=save): Backup, debugSAVE, debugLOAD, New Character are shown (also New Game; Restore hidden, "No backup yet.") | PASS | e0_save_load_no_game |
| E1 | Backup with no game | **FAIL** (F1) | e1_backup_question, e1_backup_after |
| E2 | debugSAVE with no game | **FAIL** (F2) | e2_debugsave_no_game |
| E3 | debugLOAD with no game | **FAIL** (F3) | e3_debugload_no_game |
| E4 | New Character with no game opens the creation page | PASS | e4_creation_page |
| T | Dwarf Neutral Thief "Qathief" made by the page (see below) | PASS | t_creation_refused, t_creation_ready, t_hero_in_town |
| M | Elf Neutral Mage "Qamage" made by the page (see below) | PASS | m_creation_refused, m_creation_ready, m_hero_in_town |
| b | Load a saved game: debugSAVE, then day 1→2 and gold 20→70, then Load debug save + Yes. Back: Qamage c2, day 1, gold 20 | PASS | b1_after_debugsave, b3_save_page_before_load, b3_load_question, b4_after_load |
| c town | Switched to Qathief, gave him Warrior by Take Warrior, opened the inn (stand-in open('inn')). "XP to Warrior" moves "[now]" to Warrior (store agrees); "XP to Thief" moves it back | PASS | c0_save_load_switch_list, c1_character_two_classes, c2_inn_page, c3_inn_after_pick |
| d | DEV XP button (thief 0→499), then inn Yes, then morning, then the Character page: "Level 2", "Thief, level 2, 499 XP", "Skill points: 1", "XP 499 / 500 for next level this class"; HP went 8→12 | PASS for level and skill point; **HP: FAIL on the page** (F4) | d1_character_before_level, d2_inn_morning, d4_character_after_level |
| c dungeon | go_down into the dungeon, rest page (stand-in open('rest')) "Rest here? Something may find you while you sleep.": "XP to Warrior" moves "[now]" to Warrior | PASS | c5_rest_page, c6_rest_after_pick |
| G | Gold gift that counts. Crawlers (mon_1) score 10, stage hostile; game bar 5 = talk_rules.json line 69 hostile 5. Pick list row "E Gold (5)". Gift: score 10→15, gold 70→65, "Cave crawler likes you better now." | PASS | g2_gift_pick_gold, g3_after_gold_gift, g3_after_gold_gift_ui |

### The two new heroes (brief addition of 7:32)
- **Thief: Dwarf, Neutral, Qathief.**
  - Before DEX was raised, the Begin button read "You cannot begin yet: Not open to this character yet."
  - Under the class, the page read "Needs: DEX 12  Not open to thi…" (picture t_creation_refused).
  - My script marked "page says why" FAIL. That was my matching, not the page: the words are on screen, but the line is cut off at the panel edge (F5, cosmetic).
  - STR +5, then DEX 7→12 by its own + (the + is found by its place on the page). Begin then read "Begin", and the refusal words were gone.
  - Begin with no game made "Game 447" and c1 Qathief, thief 1.
- **Mage: Elf, Neutral, Qamage.**
  - The same refusal before INT 12 ("Needs: INT 12 …" on the page).
  - INT 6→12 by its own +. Begin read "Begin".
  - Begin made c2 Qamage, mage 1, in the same Game 447.
- With the earlier Human Warrior, three race/class pairs have now been made through the page.

## What each Save & Load button does with no game loaded (brief item e)
| button | what it does | says so on screen? |
|---|---|---|
| Backup (glitches only) | Asks "Make a backup of this Game now? Backups are for recovering from glitches." On Yes, the log only says `backup: No Game is loaded; nothing to back up.` (editor.log 2310) | No. The page is unchanged and still says "No backup yet." **F1** |
| debugSAVE | No question. The log says `debugSAVE of game '': failed.` (editor.log 2388) | No. The page is unchanged. **F2** |
| debugLOAD | Redraws the page; nothing else. STATIC: DDMenu.cpp:600-604; the code comment says the Games list below already serves as the load list | No. **F3** |
| New Character | Opens the creation page. Begin there makes "Game <n>" and the hero (sw-first-start) | Yes, it works |
| New Game (also shown) | Not pressed: it was not in the brief. STATIC: it asks first, then opens creation | n/a |

## Findings, each routed through the Producer
- **F1 (bug/UI), to the Software Engineer and the UI/UX Designer:**
  - With no game, Backup asks about "this Game" and then does nothing visible.
  - The brief's rule: "must say so or not be shown". Hide it, or put the "No Game is loaded" words on screen.
- **F2 (bug/UI), to the Software Engineer:**
  - debugSAVE with no game fails silently (log only).
  - Hide it, or say so on screen.
- **F3 (UI), to the Software Engineer and the UI/UX Designer:**
  - debugLOAD does nothing a player can see. It only redraws the page.
  - Hide it with no game, or make it scroll to or point at the list's "Load debug save" buttons.
- **F4 (UI), to the UI/UX Designer:**
  - The Character page shows no HP line.
  - After the level, HP 12 / 12 shows only on the HUD bar behind the menu (d4_character_after_level, top left).
  - The brief asks for HP on the Character page.
- **F5 (cosmetic), to the UI/UX Designer:**
  - On the creation page, "Needs: DEX 12  Not open to this character yet." and the Begin refusal are cut off at their panel edges.
- **Observation, not a defect, to the Systems Designer:**
  - The earning class picked on the rest or inn page stays picked after pressing **No**. The HUD shows "Lv 1 Warrior" after the dungeon rest page was declined.
  - The GDD says only that the class is chosen "when resting". Decide whether a declined rest should keep the pick.
- **Note from run 1, not re-checked in run 3:**
  - An Elf Mage's Character page showed "Take Warrior", and pressing it did nothing, with no words on screen.
  - In run 3, the Dwarf Thief's page greys out "Take Mage" with "Race, stats or alignment do not meet this class's requirements.", which is correct. So the Elf case may differ only by stats. Not re-run.

## Stand-ins and setup (not by the player's own buttons)
- `answer_question(False)` closes a leftover question box between rows.
- `open('inn')` and `open('rest')` open the pages: walking to the inn door or pressing the rest key is not driven.
- add_gold / heal_character as setup for (b) and the gift.
- The DEV XP button on the Character page.

## Saved games
- No saves were moved aside, so nothing needed putting back.
- Left on disk:
  - "Game 446" (run 1: Qamage);
  - "Game 447" (run 3: Qathief c1, Qamage c2, plus one debug save).
- At the end of the gift row, Qathief was at 0 HP: the crawler fight went on in real time after the gift (G4 row). Day 2, autosaved.

## Editor log (`python3 -I orchestration/editor_log.py`)
- Three warnings, the same as earlier runs and not this piece's:
  - TSR 16-bit VALU disabled on NVIDIA;
  - minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site);
  - minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site).
- No popups in the pictures.

STATUS: built
OUTPUTS: work/T008/qa_report_qa-menu-4.md, /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_menu_4_test.py
ISSUES: F1-F3 Software Engineer / UI-UX Designer; F4-F5 UI-UX Designer; declined-rest class pick: Systems Designer; dd.click substring match can hit editor buttons ("No" → "Diagnostics"): test-tools owner (dd_moves/DDTestInput), suggest exact or whole-word match.
