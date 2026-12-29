version: 1
task: T008-qa-menu-2 (piece: rest; start menu, creation, load, rest page XP choice, Character page, through the menus' own buttons)
author role: development-qa-tester
status: needs-revision. (a) FAILS: a hero made on the new-game creation page is refused at Begin. (b), (c) and (d) NOT RUN, because (a) failed and my script stopped on its own error (F5).
inputs read: work/T008/briefs/T008-qa-menu-2.md; demo_done_list.md; temp notes for T008; work/T008/qa_report_qa-menu-1.md (format); GDD sections named in my role file (02 Character Creation and Advancement, Earning XP, Leveling; Systems: Recovery and Time; 04 Saving and loading); game source DDDemoGameMode.cpp (197-208), DDMenuCreate.cpp (DoBegin 654-679), DDGameStore_Play.cpp (NewCharacter 147-207), DDRules.cpp (PointBuyLegal 1297-1312), DDMenuShop.cpp (rest page 947-1025), DDMenuPack.cpp (Character page 156-293), DDMenu.cpp (save page), DDTestInput.cpp (dd.click / dd.type / dd.form); Tests/dd_moves.py
evidence: EXECUTED for (a), one editor launch (exit 0, started 10:49:50 UTC, 2026-12-27). The cause given in F1 is STATIC (code reading) on top of the EXECUTED rows. (b), (c), (d): NOT RUN.

## Run

- Script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_menu_2_test.py` (written by me; the brief named no path for it)
- Command: `orchestration/unreal_test.sh t008_qa_menu_2_test.py`
- Wrapper log: `work/unreal_logs/test_t008_qa_menu_2_test_20261227T104950Z.log`
- Rows (44, plus END): `work/unreal_logs/shots/test_t008_qa_menu_2_test_20261227T104950Z/t008_qa_menu_2_results.txt` (row numbers below are line numbers in that file)
- Editor log for this run: `work/unreal_logs/shots/test_t008_qa_menu_2_test_20261227T104950Z/editor.log`
- Pictures: `C:/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/<name>.png` (shared folder; a later run with the same names overwrites them). I looked at 0_start.png and a_creation_filled.png: there are no editor popups. The other pictures were all taken while the creation page was still on screen (rows 24-33), so they show that same page.
- Editor log warnings and errors that are new in this run:
  - `LogDDCreate: Error: Begin: NewCharacter refused the form`, twice (editor.log line 3069 at 10.50.32, line 3468 at 10.50.51). This is F1.
  - `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA...`: a graphics driver notice, not from the game.
- No walking. No SETUP: the store started empty (row 1: `store=True has_game=False`), so the game opened the creation page by itself.

## (a) New Game -> creation -> hero stands in town

| case | spec | steps | expected | result | rows | picture |
|---|---|---|---|---|---|---|
| A0 | GDD Create a character; DDDemoGameMode 197-208 | start TownLevel with no saved game | creation page opens | **PASS**: page=creation | 1 | 0_start.png (empty name; Begin reads "You cannot begin yet: Give your character a name") |
| A1 | GDD: choose race, alignment, buy stats, eligible class | `dd.type "Qafirst"`; `dd.click` Human, Male, Neutral, Warrior | each pressed | **PASS** (each logged `clicked`) | 2-7 | - |
| A2 | GDD: class needs minimum stats | read the form before spending points | Warrior refused until STR 12 | **PASS**: Begin reads "You cannot begin yet: Not open to this character yet." `ui.create.class_no`, 27 points left | 8 | - |
| A3 | point-buy | `dd.click "+"` six times (STR) | STR 6 -> 12, 21 points left, Begin ready | **PASS**: STR 12, 21 left, Begin label "Begin", no problem left | 9-21 | a_creation_filled.png (Warrior chosen, "Points left: 21", STR 12, Begin button reads "Begin") |
| A4 | brief: "a hero made there ... stands in town" | `dd.click "Begin"` | page closes, an active hero named Qafirst in town | **FAIL**: Begin was pressed (row 23) but no hero was made: `active -> : {}`, the page stayed on creation. Editor log: `Begin: NewCharacter refused the form` | 23-24 | a_creation_filled.png (taken right before the press), editor.log 3069 |
| A5 | brief: New Game from the start menu | open_pause; `dd.click "Save & Load"`, "New Game", "Yes" | save page, then the question, then the creation page | **BLOCKED**: `no button` for each of them, because the creation page from A4 never closed (open_pause did not replace it) | 25-31 | a_pause_character.png, a_save_load_page.png, a_new_game_question.png (all show the creation page) |
| A6 | same as A3-A4, second try | type "Qamen", same choices, Begin | hero made | **FAIL**: the same refusal (editor.log 3468). Note: `dd.type` added to the field instead of replacing it, so the name was "QafirstQamen". That is still a valid name, so it is not the cause. | 34-43 | a_creation_filled.png (overwritten by this try; it shows "QafirstQamen") |

## (b) Load, (c) rest page XP choice, (d) Character page after a level

| case | spec | result | why |
|---|---|---|---|
| B1 Load brings back the same hero, day and gold | GDD 04 Saving and loading | **NOT RUN** | there was no hero to save (A4), and the script stopped at row 44 (F5) |
| C1 two-class hero picks the class that earns XP; the next XP goes there | GDD Earning XP: "When resting, the player may select which of the character's classes earns XP until the next rest" | **NOT RUN** | same |
| D1 Character page closed and reopened after a level: the numbers are right | GDD Leveling; Multiple classes (the highest value wins) | **NOT RUN** | same |

## Findings (each one goes through the Producer)

- **F1, bug, owner: Software Engineer.** On a new game, Begin on the creation page makes no hero.
  - Steps: start TownLevel with no saved game. The creation page opens by itself. Type a name, choose Human, Male, Neutral and Warrior, and press STR + six times. Begin reads "Begin". Press it.
  - Expected: the hero is made and stands in town (GDD, Create a character: "A new playable adventurer is created and can be selected as the active character").
  - Actual: nothing happens. The page stays open and the log says `LogDDCreate: Error: Begin: NewCharacter refused the form`.
  - Evidence: rows 21-24 and 40-43, editor.log lines 3069 and 3468, picture a_creation_filled.png.
  - Likely cause, STATIC: `UDDGameStore::NewCharacter` returns false first of all when `!bHasGame` (DDGameStore_Play.cpp, at the top of NewCharacter). The creation page that DDDemoGameMode opens when `!Store->HasGame()` calls NewCharacter through `DoBegin` (DDMenuCreate.cpp 654-679), and nothing creates a game first. Row 1 shows `has_game=False`.
  - Less likely: one of the looks parts (DDMenuCreate.cpp:131 says the part name was changed from "clothes" to "cloth") is not in the build that ran.
  - The refusal names no reason. The Engineer can confirm either cause with one log line.
  - Effect: a first-time player cannot start the game. That blocks the whole demo for a new player, and it blocks (b), (c) and (d) here.
- **F2, design finding, owner: UI/UX Designer, for the record only.** There is no title or start menu. With no saved game, creation opens by itself. With a saved game, the Save & Load tab of the pause menu plays the start menu ("New Game", "Load autosave"). This is STATIC, from DDDemoGameMode 197-208 and DDMenu.cpp. The brief's "start menu" is that tab.
- **F3, bug, owner: Software Engineer.** The pause menu does not open over the creation page. After the failed Begin, open_pause left the page on "creation" (row 25), so the Save & Load and New Game buttons could not be reached (rows 27-31). A player who is stuck as in F1 has no way back to the menu. The creation page's "Back" button was not pressed in this run.
- **F4, process (test tool), owner: Software Engineer, via the Producer.**
  - `dd.click "+"` always presses the first "+" (STR), because the shortest match wins and the first one wins a tie. So DEX and INT can't be raised through the menu with dd.click. A Thief or Mage, or a second class made through creation, needs a SETUP step or a needle that can tell the rows apart.
  - `dd.type` adds to what is already in the name field (A6).
- **F5, process (mine).** My script called `unreal.World.get_map_name`, which doesn't exist. It stopped at row 44 ("SCRIPT | unexpected error"), so (b)-(d) never ran, even as far as they could go without a hero. The brief allows one launch, so I did not run it again. The script needs that line fixed before the next run.
- **F6, possible UI bug, STATIC, untested, owner: Software Engineer.** The rest page's XP buttons are "[now] XP to <Class>" and "XP to <Class>" (DDMenuShop.cpp 947-1025). Pressing one calls SetSelectedClass but does not rebuild the page, so the "[now]" mark may stay on the old class until the page is opened again. Case C1 should check this.
- **F7, note, owner: Software Engineer.** In town, Yes on the rest page calls DungeonRest, which refuses in town. The rest in town goes through the inn page (RestAtInn). This is STATIC. C1 should press the XP buttons on the page that a town rest really uses.
- **Seen, not judged:** the hero preview on the creation page is magenta. That is a missing material (pictures 0_start and a_creation_filled). It is a look, not a rule (temp note gdd-first). I am passing it on for the Asset Curator, through the Producer.

## Done-list

- demo_done_list.md: creation (row 10), rest choosing the class that earns XP (row 19), and the Character page after a level (row 20). None of them can be marked from this run. Row 10, creation through its own buttons, FAILS on a new game (F1). There is no start-menu row.

## What works

- The creation page opens by itself on an empty store.
- Name typing, race, gender, alignment and class buttons all press and show.
- The class gate (Warrior needs STR 12) and the point-buy count (27, then 21 left) are right.
- The Begin label tells the player what is missing.

STATUS: needs-revision
OUTPUTS: work/T008/qa_report_qa-menu-2.md (test script, not a brief path: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_menu_2_test.py)
ISSUES:
- F1 (Software Engineer): Begin on a new game makes no hero. It blocks a first-time player and (b)-(d).
- F3 (Software Engineer): the pause menu doesn't open over the creation page.
- F4 (Software Engineer): dd.click can't reach the DEX/INT "+", and dd.type adds to the name field.
- F5 (QA): fix get_map_name in my script. A second launch for (b)-(d) needs a new brief, after F1 is fixed.
- F2 (UI/UX): there is no title screen. On record only.
- F6/F7: check them in the next run.
- The brief named no path for the test script.
- FACT-FINDERS: Development Systems Analyst - confirm whether the creation page's Begin is refused because there is no Game yet (NewCharacter returns false on !bHasGame, and DoBegin never creates one), or because of a looks part ("cloth"). The fix and the rerun of the start menu, load, rest and Character page cases depend on which one it is.
