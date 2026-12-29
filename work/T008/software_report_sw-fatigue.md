version: 1
task: T008
piece: sw-fatigue (done-list item 7, "Fatigue | it builds up in the dungeon, has one effect, and a good rest clears it")
author role: development-software-engineer (Haiku 5.5 run, label T008-sw-fatigue)
status: built (compile and link EXECUTED); editor run EXECUTED in part; rest and Weary paths NOT RUN in play
inputs read: work/T008/briefs/T008-sw-fatigue.md; demo_done_list.md; work/T008/design/fatigue-rules.md (v1, team PROPOSAL, not edited by me); DelveDeeper C++ sources named in the brief; Tests/dd_moves.py; Tests/t008_rest_test.py; work/T007/packets/unfinished.md
evidence label: see section 4 per item (STATIC / SIMULATED / EXECUTED)

## 1. What was built

Fatigue is a saved number on each character, 0 to 100, following fatigue-rules.md v1 (team PROPOSAL; the GDD gives no fatigue buildup or effect, see ISSUES).

- Buildup: +1 per 30 s of real play in the dungeon while alive; the clock is in the character Tick and pauses when a page is open (NoPageOpen()); it never runs in town. +3 when a fight ends with the hero alive (won or fled); no gain on death.
- One effect, "Weary", at Fatigue >= 60: sword swing time and spell cooldown x1.25; no damage change. Cast time is unchanged (per design). Log line once on crossing 60: "You are growing weary. Your blows come slower."
- HUD: header reads "Name Lv N Class Fatigue N"; "Weary" shows beside HP when weary.
- Cleared to 0: successful inn rest, successful dungeon rest, revival of a body. Ambushed rest leaves it unchanged; the day still passes. The paid healer does not touch it.
- Save: `fatigue` key in the character JSON (DDGameStore.cpp), clamped 0 to 100 on load.
- Tuning: rules.json top-level `fatigue` block (max, per_seconds_in_dungeon, per_fight_end, weary_at, weary_timer_mult, cleared_by), read by DDRules.cpp into DDRules.h fields; `dungeon_rest.fatigue_restored` changed from "TBD" to "all".

## 2. Files changed (non-[old] fork and DelveDeeperTest only)

Game (DelveDeeperTest/Source/DelveDeeperTest/): DDGameTypes.h (Fatigue UPROPERTY, small edit); DDGameStore.cpp (JSON save and load); DDGameStore.h (declarations; FatigueClockSec, C++ only, not saved); DDGameStore_World.cpp (AddFatigue, AddActiveFatigue, IsWeary, TickDungeonFatigue, WearyTimerMult; clears in InnRest, DungeonRest (Rested path only) and ReviveCharacter); DDRules.h and DDRules.cpp (fatigue block); DDDemoCharacter.cpp (Tick clock; fight-end +3 and the weary line); DDCombat.cpp (swing and spell cooldown x WearyTimerMult); DDViewArms.cpp (swing arm animation clip x WearyTimerMult, so the arm stays in step with the swing; a choice of mine, check on screen); DDDemoHUD.cpp (header and Weary tag); Plugins/DelveDeeperContent/Content/Data/rules.json.

Test (DelveDeeperTest/Tests/): t008_fatigue_test.py (new, mine).

Shared files (DDGameTypes.h, DDGameStore.cpp/.h, DDDemoDirector.cpp, DDTalker.cpp, words.json) were changed only with small Edits; no other lines were touched.

Fix made during the work: the first build failed (DDDemoCharacter.cpp called the private ActiveCharacter()); fixed by the public AddActiveFatigue wrapper. Build log build_20261227T075525Z.log (FAILED) and build_20261227T075901Z.log (Succeeded).

## 3. Review findings and fixes

- Self-review of the test script: removed a dead block; the fight check now needs the fatigue gain >= 3 and a fight that ran; the wait uses DUNGEON_WAIT; the summary row is INFO.
- Editor run (one run, log test_t008_fatigue_test_20261227T082537Z.log) did not reach the rest steps. The HUD picture's Location line reads "Mine mouth from town", so the hero was outside a room when the rest loop ran. The working rest test (Tests/t008_rest_test.py) moves the hero into the entry hall first (cell 7,2, +1600 cm in Y). My script did not. The fix is now in the script: `_to_room()` runs before the rest loop, and the NOT RUN text reports the place and day it saw. The fixed script has NOT been run (the brief says run once; see ISSUES).
- The earlier NOT RUN text said each rest "was ambushed or did not advance the day". That was not observed. It is replaced by the plain observation above.

## 4. Evidence

STATIC (code reading, no run):
- Weary threshold 60, the x1.25 timer multiplier in DDCombat.cpp (swing and spell cooldown) and DDViewArms.cpp, and the once-only log line.
- Inn rest and dungeon rest (Rested path) and revival clear Fatigue to 0; ambushed rest does not; healer does not.
- Save and load JSON key; clamp on load.
- Death adds no fight-end gain (HeroDown() guard).

EXECUTED (compile and link only):
- build_20261227T075901Z.log: Result Succeeded. Compile and link only; no game run from it.

EXECUTED (editor run once, results Saved/Screenshots/T008/t008_fatigue_test_results.txt, log work/unreal_logs/test_t008_fatigue_test_20261227T082537Z.log):
- start hero: PASS (Ada, warrior, id c1).
- town clock: PASS, fatigue 0 to 0 over 65 s in town.
- go down: PASS (place Dungeon).
- dungeon clock: PASS, fatigue 0 to 2 over 65 s.
- HUD picture fatigue_readout.png: PASS; header reads "Ada Lv 1 Warrior Fatigue 2" (checked by eye on the picture, Read tool, this session).
- fight mon_1: PASS (creature fell after 4.4 s).
- fight end +3: PASS, fatigue 2 to 5.
- save game 1 and load game 1: PASS; save and load keeps fatigue: PASS (saved 5, later 6, after load 5).
- dungeon rest clears fatigue: NOT RUN (no room, no rest page, no ambush; see section 3).
- END: PASS, 12 rows.
- Editor log (python3 -I orchestration/editor_log.py, read after the run): 3 warnings, none from fatigue. LogD3D12RHI TSR 16-bit VALU (driver); two "DDEVENT minimap footprints overlap" warnings (5,2 foreman_office / puzzle_clue_site; 6,4 smelter_hall / puzzle_controls_site), from other pieces' minimap and puzzle content, not from this piece.

Shots: work/unreal_logs/shots/test_t008_fatigue_test_20261227T082537Z/ (11 files) and Saved/Screenshots/T008/fatigue_readout.png.

## 5. NOT RUN (in play)

- Dungeon rest clears fatigue; ambushed rest keeps it. The rest loop never reached a room. Test script fixed, NOT run again.
- Inn rest clears fatigue (step 6 of the script, after the dungeon rest step; not reached).
- Weary at 60: its log line, the x1.25 timing in play, and the "Weary" tag beside HP. Reaching 60 needs about 30 minutes of dungeon play or about 20 fights; no setter exists (fatigue is C++ only, not a UFUNCTION). STATIC only.
- Revival clears fatigue (STATIC only).
- Pausing: that NoPageOpen() stops the clock while a menu or pause is open (SIMULATED only).
- Arm animation speed with x1.25 (check on screen).
- Syntax check of the edited test script (not run; no Python run was done on it).

## 6. Ledger rows to look at

agent_design/tests/run_ledger.csv, label prefix T008-sw-fatigue (build and editor run).

## 7. Open ISSUES

- Team PROPOSAL values: +1 per 30 s of dungeon play, +3 per fight end, Weary at 60, x1.25, cleared by inn rest, dungeon rest and revival. The GDD gives no fatigue buildup or effect (TBD). Owner: Producer, Systems Designer. These are not approved rules.
- Rerun needed: the editor test has to run again (rest steps). The brief says run once; I did not run it again. Owner: Producer decides.
- Weary (60) cannot be reached in a short test; no test setter. Owner: QA or Systems Designer decides whether a test-only setter is wanted.
- Healer leaves fatigue as is (design). Owner: Systems Designer confirms.
- "You wake rested." rest log line is not implemented in this piece.
- The rest loop in the first editor run recorded no ambush and no day advance; cause is the missing room step, fixed in the script, not verified in the editor.

## 8. Packets

Row appended to work/T007/packets/unfinished.md (after the gods act row).

FACT-FINDERS: systems-design - the GDD gives no fatigue buildup or effect (TBD); fatigue-rules.md v1 values (+1 per 30 s in dungeon, +3 per fight, Weary at 60 with x1.25 timers, cleared by inn rest, dungeon rest and revival) are a team PROPOSAL; need a ruling on whether these stay as written for the demo.
