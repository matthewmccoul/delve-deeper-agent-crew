# QA report: qa-run-a2 (piece: fights)

- version: 1
- task ID: T008-qa-run-a2
- author role: development-qa-tester
- status: built
- inputs read: work/T008/briefs/T008-qa-run-a2.md; work/T008/software_report_sw-talk-box-3.md, sw-fight-talk.md, sw-flee-3.md, sw-monster-talk-3.md; demo_done_list.md; GDD (02 Encounter Choices and Outcomes, Player Feedback; 03 AI Architecture; 04 Saving / Constraints); DDTalker.cpp, DDSceneLayout.cpp, DDSceneCreature.cpp, DDCombat.cpp, DDRules.cpp (read only); monster_lines.json
- evidence label: EXECUTED (two editor runs, with logs below). The screenshot findings are STATIC (I looked at the PNGs). The setup moves are labelled NOT RUN.

## Runs

| run | when (UTC) | exit | result | log / shots |
|---|---|---|---|---|
| 1 | 2026-12-27 11:13:14 | 0 | stopped at A1 (a test-position fault, see below) | work/unreal_logs/test_t008_qa_run_a2_test_20261227T111314Z.log; work/unreal_logs/shots/test_t008_qa_run_a2_test_20261227T111314Z/ |
| 2 | 2026-12-27 11:21:36 | 0 | 41 of 41 rule rows PASS | work/unreal_logs/test_t008_qa_run_a2_test_20261227T112136Z.log; results: work/unreal_logs/shots/test_t008_qa_run_a2_test_20261227T112136Z/t008_qa_run_a2_results.txt; editor log: same folder/editor.log; timed shots: same folder |

- Named screenshots: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/qa_a2_*.png`. I read float_hit, float_miss, golem_trade and flee_two.
- Script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_run_a2_test.py` (mine; temp note t008-test-scripts).
- Hero: one new character, "Bryn" (warrior, neutral), seed 7202. Build: the editor build from the project as it stood at run 2. Nothing was changed between the SE's talk-box-3 build and this run.
- **Run 1 cause:** the hero stopped in the door frame at (5286,1470). Every sight line read `sees=0 blocker=StaticMeshActor_1036 / DDFloorDoor_2`: the wall was in the way, which is right behind a full-height wall. This was a fault in my test, not in the game. Run 2 steps 160 cm into the room first, and then the crawler sees the hero.

## Win-blocking faults

**None found.** Every rule the brief names worked in run 2, for one new hero who stayed alive (hp 6 at the end).

## Other faults (not win-blocking), most serious first

### D-A2-1: the talk box and the log show the creature's group id ("mon_1") instead of its name
- class: bug
- repro: run 2, C1/E1/E2. Talk to any ordinary creature (E).
- expected: GDD Player Feedback, "creature names/portraits"; the SE's own comment at DDSceneLayout.cpp:425 says "The player reads the display name ("Cave crawler"), never the id (mon_1)." The lines in monster_lines.json fill `{creature}` with that name.
- actual: editor.log:7225 `[Demo] mon_1: The mon_1's feelers stiffen. It is not ready to trust you with that.` and editor.log:7630 `[Demo] mon_1: The mon_1 seizes the Healing potion...`. The same happens for mon_2 (golem) and mon_3 (wraiths). Each type's own words are still there, so the talk rule itself passes.
- note (STATIC): the speaker and `{creature}` both come from `NpcName`, which `ConfigureMonster(Group, Word("monsters.<Model>.name"))` sets. When Word() misses, it falls back to "Mon 1.name" style text, not "mon_1". So something else is setting NpcName to the group id. I have not confirmed the cause.
- log: work/unreal_logs/shots/test_t008_qa_run_a2_test_20261227T112136Z/editor.log
- routed owner: Software Engineer (talk box), through the Producer

### D-A2-2: the "hit" float is not seen on screen, and the "miss" float sits off the top of the view at melee range
- class: bug
- repro: run 2, B. Two swings at the crawler at 69 cm. dd.shot was taken right after each swing.
- expected: GDD Player Feedback: "floating text such as "hit" and "miss" communicates immediate results over targets."
- actual:
  - The log has both results: `DDEVENT hit Bryn hits mon_1 for 5` and `DDEVENT miss Bryn swings at mon_1`.
  - In qa_a2_float_miss.png, large white letters are cut off at the top edge of the view. The float is drawn above the creature's head, too big, and off screen at fighting range.
  - In qa_a2_float_hit.png, no float shows. The crawler is not in view (the camera faces the door frame), and the target box reads "Cave crawler Bruised".
  - So the hit float is unproven on screen, and the miss float cannot be read. Done-list row 15 ("too large") stays part done.
- log: same editor.log; the PNGs in Saved/Screenshots/T008/
- routed owner: Software Engineer, through the Producer (the float's place and size). The QA re-shot comes after that fix.

### D-A2-3: the HUD target box goes stale
- class: bug
- repro: run 2. Fight the crawler, then talk to the golem and trade with it (E1), then flee the wraiths (F2).
- expected: GDD Player Feedback: "The controlled adventurer and their selected creature or object are clearly identified."
- actual: the target box still reads "Cave crawler Bruised" in qa_a2_golem_trade.png and qa_a2_flee_two.png.
- routed owner: Software Engineer / UI/UX Designer, through the Producer

### Older notes still open (not re-tested here)
- trade_short leaves `{gold_need}` unfilled (from earlier notes). Owner: SE.
- The 20% sight roll per second makes "hunts on sight" start at a random time (12 s in run 2). It works, so this is a design note only. Owner: Systems Designer.

## Cases

| case_id | spec_ref | preconditions | steps | expected | method |
|---|---|---|---|---|---|
| A1 | GDD Systems: "adventurer occupies a fixed position in the room until it ends" | a new hero in the mess room, the crawler near | step in; wait for the crawler to hunt; hold W 1.5 s | a fight starts; the hero moves 0 cm | EXECUTED |
| A2 | same ("free movement then resumes") | the fight ended by a calm | hold W | the hero moves | EXECUTED |
| B1 | GDD Player Feedback: floating "hit"/"miss" | in a fight with the crawler | swing until both a hit and a miss come | DDEVENT hit and miss; both floats readable over the target | EXECUTED (log); the screen check is STATIC |
| C1 | GDD Negotiate; Narrative Designer's monster lines | talking to the crawler | ask for peace; gift a potion | a refusal in the crawler's own words; gift_liked; stage up; the fight ends | EXECUTED |
| E1 | GDD Negotiate / Negotiated loot ("Trading or buying... does not lower favor") | talking to the golem | gift gold; ask for an offer; trade a potion | the golem's own words; an offer; the trade swaps items and gold, with xp | EXECUTED |
| E2 | GDD Negotiate; monster lines | talking to the wraiths | ask for peace | a refusal in the wraiths' own words | EXECUTED |
| F1 | GDD Flee: "Each enemy gets one free attack" | a fight with 1 enemy | flee | 1 free attack; the hero escapes | EXECUTED |
| F2 | same | a fight with 2 enemies | flee | 2 free attacks; 0 hunters after | EXECUTED |
| Z | brief: "Keep the hero alive" | the end of the run | read hp | hp > 0 | EXECUTED |

## Results (run 2; build = editor build at 20261227T112136Z; log = work/unreal_logs/shots/test_t008_qa_run_a2_test_20261227T112136Z/)

| case_id | build | result | label | log path | defect_id |
|---|---|---|---|---|---|
| A1 hunts on sight | 20261227T112136Z | pass (after 12 s; sees=1, dist 100) | EXECUTED | results.txt / editor.log | - |
| A1 hold | 20261227T112136Z | pass (W 1.5 s, moved 0 cm; hp 13→11) | EXECUTED | results.txt | - |
| A2 move after calm | 20261227T112136Z | pass (moved 589 cm) | EXECUTED | results.txt | - |
| B1 hit and miss in the log | 20261227T112136Z | pass | EXECUTED | editor.log | - |
| B2 floats on screen | 20261227T112136Z | fail (hit not seen; miss cut off at the top) | STATIC | Saved/Screenshots/T008/qa_a2_float_*.png | D-A2-2 |
| C1a crawler refuses peace, own words | 20261227T112136Z | pass (refuse.not_in_stage) | EXECUTED | editor.log:7225 | D-A2-1 (name only) |
| C1b gift potion | 20261227T112136Z | pass (score 10→25, stage 1, potions 2→1, "The fight is over.") | EXECUTED | editor.log:7630 | D-A2-1 (name only) |
| E1a golem gold gift | 20261227T112136Z | pass (gold 17→12; stage 0→1, score 10→25) | EXECUTED | results.txt | D-A2-1 (name only) |
| E1 offer | 20261227T112136Z | pass (arm_leather, price 7) | EXECUTED | results.txt | - |
| E1b trade | 20261227T112136Z | pass (gave con_potion for arm_leather, paid 6, xp 5; result.trade_plus_gold) | EXECUTED | results.txt | D-A2-3 (box) |
| E2 wraiths refuse peace, own words | 20261227T112136Z | pass | EXECUTED | results.txt | D-A2-1 (name only) |
| F1 flee one | 20261227T112136Z | pass ("1 free attack: 1 hit, 5 damage"; hp 13→8) | EXECUTED | results.txt | - |
| F2 flee two | 20261227T112136Z | pass ("2 free attacks: 2 hits, 7 damage"; 0 hunters; hp 13→6) | EXECUTED | results.txt | D-A2-3 (box) |
| Z alive | 20261227T112136Z | pass (hp 6, gold 6) | EXECUTED | results.txt | - |
| setup: shop buy, the teleports to the crawler/golem/ore lift, _heal between steps | 20261227T112136Z | not-run (script moves, not player play) | NOT RUN | results.txt | - |

## Method notes
- The script teleports the hero beside each talker and heals between steps. These are moves I made as the tester, not player actions, and I mark them NOT RUN. So hp 6 at the end is not a natural survival line.
- After each teleport beside the golem and the wraiths, "A fight! You stand your ground." appeared before the talk. That is right for groups that are not friendly, and the talk still opened.
- Editor warnings: only the 3 known ones (TSR 16-bit VALU on NVIDIA; two DDEVENT minimap footprint overlaps at 5,2 and 6,4). None are new. No popups showed in the timed shots.
- Done-list rows touched: hold (seen working), flee with free attacks (seen working), each type's talk (works, but the name shows as mon_N), trade (seen working), row 15 floats (still part done).

STATUS: built
OUTPUTS: work/T008/qa_report_qa-run-a2.md (support: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_run_a2_test.py)
ISSUES:
- D-A2-1 mon_N shown in place of the creature name: Software Engineer.
- D-A2-2 the hit float is unproven on screen, and the miss float is off the top of the view at melee range: Software Engineer. QA re-shoots after the fix.
- D-A2-3 the target box goes stale: Software Engineer / UI/UX Designer.
- `{gold_need}` is unfilled in trade_short: SE. The sight-roll timing: Systems Designer (note only).
- FACT-FINDERS: reader squad - trace where a monster talker's NpcName becomes the group id "mon_1" when DDSceneLayout.cpp:426 passes the display name, so that the SE's fix for D-A2-1 hits the real cause the first time.
