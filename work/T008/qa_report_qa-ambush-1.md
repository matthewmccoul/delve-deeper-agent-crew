version: 1
task: T008-qa-ambush-1 (piece: fights)
author: development-qa-tester
status: built (fight and good rest pass; the picture does not clearly show the creature)
inputs read: work/T008/briefs/T008-qa-ambush-1.md; work/T008/software_report_sw-ambush.md; Tests/t008_sw_ambush_test.py; Tests/t008_rest_test.py; Tests/dd_moves.py; Source/DelveDeeperTest/DDGameStore_World.cpp, DDMenuShop.cpp, DDGameTypes.h, DDRules.h (read only); temp notes for T008; GDD "02 Game Mechanics" (Recovery and death, Time, Encounter Choices), "Runtime AI: Daily Relationships", "04 Technical Strategy"
evidence: EXECUTED. One launch: `orchestration/unreal_test.sh t008_qa_ambush_1_test.py`, exit 0.
  wrapper log: work/unreal_logs/test_t008_qa_ambush_1_test_20261227T112621Z.log
  run folder: work/unreal_logs/shots/test_t008_qa_ambush_1_test_20261227T112621Z/ (editor.log, t008_qa_ambush_1_test_results.txt, timed shots)
  pictures: Saved/Screenshots/T008/ambush_at_hero.png and Saved/Screenshots/T008/rested_page.png, in the game folder

# QA: the fight after an ambush, and the good rest after it

## What was run
- I started a level-1 warrior, "Ada", with seed 7004, took the stairs down, and set the hero down in entry_hall at cell (0,2), the same way `t008_sw_ambush_test.py` does it.
- **Phase 1:** the hero rested (Z, Yes) until a night was ambushed. The script healed the hero only *before* each rest, so the first two blows of the fight were not touched.
- **Phase 2:** before each rest the hero was set down again and damaged to half HP, then rested until a night was not ambushed. The checks were the wake line, HP, fatigue and day.
- The whole test is in one file: `Tests/t008_qa_ambush_1_test.py`. Nothing in the game was changed.

## Results (build: editor build as of the run, 2026-12-27 11:26Z)

| case | check | result | evidence (results file / editor.log) |
|---|---|---|---|
| P1 | the hero rests until an ambush | pass | Rest 1 was a good night. Rest 2 was ambushed: `[T008 ambush] 1: 1 x mon_1 from area_upper (source mess_hall) into hero room entry_hall`, placed at (5314,1216) |
| A1 | a creature is placed near the hero | pass | `amb_mon_1_1_1` at (5333,1242). Hero at (5600,1600), HP 13. Start distance 479 cm by the T007 sight log |
| A2 | the creature hunts | pass | `is_hunting` was true at 0.0 s. Sight log: state 0 → 4 → 5, `sees=1`, no blocker |
| A3 | it reaches the hero | pass | Within 250 cm after 1.0 s, nearest 126 cm. Trail: 447 cm then 162 cm, walking (mon_1Walk) |
| A4 | it strikes | pass | First strike at 4.5 s: `T007 creature amb_mon_1_1_1 strikes c1: hit=1 damage=4`, then `hit=1 damage=3`. HP 13 → 6. The script did not heal during these two blows |
| PIC | one picture of the creature at the hero | **partial** | `ambush_at_hero.png` was taken at 11:27:06.24, between the sight readings at 238 cm and at 126 cm, just before the first strike. The HUD reads HP 13/13 and Day 3, and the log shows "Something finds you in your sleep!", "A fight! You stand your ground." and "X: Flee". **The creature itself cannot be clearly seen in the frame.** The view shows a wall, a wooden frame and the hero's hands. See note 1 |
| A5 | the hero strikes back and kills it | pass | `fight_until_done` ended after 6.6 s and 6 swings: `T007 creature amb_mon_1_1_1 dies to c1`. HP 13 → 6 during the fight. Fleeing was not needed |
| R1 | "You wake rested." is said | pass | Phase 2, rest 1 was quiet: `DDEVENT chest_message Info You wake rested.` |
| R2 | HP comes back by 10 + Con, up to max | pass | HP 7 → 13 of max 13, Con 9. Expected +min(19, 6) = +6. This is the capped branch only (note 3) |
| R3 | fatigue comes back | pass | Fatigue 3 → 0. The 3 came from the end of the fight (FatiguePerFightEnd = 3) |
| R4 | the day advances | pass | Day 3 → 4. Before that: day 1 → 2 on the good rest and 2 → 3 on the ambushed rest (`DDEVENT day day=3 +1 reason=ambushed rest`). Both kinds of rest advanced the day, as the GDD's "Time" rule requires |
| UI | the morning page after the good rest | seen | `rested_page.png` and timed shot `shot_06-27-19.png` show "Day 4 - The town talks … Continue" |

The script also wrote one test-setting INFO row: after the two blows, at HP 6 of 13, it healed the hero to keep it alive. This is a test setting, not a game event.

## Notes
1. **The picture is a weakness of my test, not a game defect as far as I can tell.** The log puts the creature 126 to 238 cm from the hero, with `sees=1` and no blocker, when the picture was taken. My script turned the camera from the pawn toward the creature with pitch 0. The creature may sit below or beside the frame at that range, or be hidden behind the hero's hands. I cannot say from this run whether its mesh shows at all. A second look, with a picture taken from a step back or with the camera pitched down, would settle it (ISSUES).
2. The creature did not stand still, so the brief's "if it stands still" case did not come up.
3. R2 shows only the capped branch: a level-1 warrior's max HP (13) is less than 10 + Con (19). The uncapped +19 branch needs a hero with max HP above HP + 19. It is untested here.
4. Fleeing was not tried, because the hero killed the creature. The brief allowed either outcome.
5. Only one ambush was seen, in entry_hall. foreman_office was not exercised in this run.

## Editor log
I read the warnings and errors in `editor.log`. There are 3 warnings and none are new to this piece: the TSR 16-bit VALU NVIDIA warning, and the DDEVENT minimap footprint overlaps at 5,2 (foreman_office / puzzle_clue_site) and 6,4 (smelter_hall / puzzle_controls_site). There were no errors. The screenshots I looked at were the timed shots `shot_06-26-48.png` (town, start of the run) and `shot_06-27-19.png` (morning page), plus `ambush_at_hero.png` and `rested_page.png`. None of them shows an editor popup.

## Defects
None found in the game. The fight after an ambush works end to end: the creature is placed, hunts, reaches the hero, strikes and dies. The good rest after it works too: the wake line, HP, fatigue and the day all behave as the rules say.

STATUS: built
OUTPUTS: Tests/t008_qa_ambush_1_test.py, work/T008/qa_report_qa-ambush-1.md
ISSUES:
- The picture of the creature at the hero does not clearly show the creature (note 1). Owner: QA, in a follow-up run with a reframed picture. If the reframed picture still shows no creature at about 150 cm, it goes to the Software Engineer (creature mesh, or its visibility close up).
- R2's uncapped branch (+10+Con with room to spare) is untested. Owner: QA, when a higher-level hero is available.
- The minimap footprint overlap warnings (5,2 and 6,4) are old. Owner: World Designer.
- An ambush in foreman_office has not been seen fought. Owner: Producer, to decide whether it needs a run.
