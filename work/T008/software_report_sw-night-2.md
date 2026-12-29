version: 1
task: T008
run label: T008-sw-night-2
piece: watchers
author role: development-software-engineer (Software Engineer, Process B), standard build work
status: built
inputs read: work/T008/briefs/T008-sw-night-2.md; work/T008/design/screens.md (lines 129, 424; not edited); work/T008/design/watchers.json; work/T008/fact_finding/sw-night.1-analyst.md; work/T008/software_report_sw-night.md (prior report); Plugins/DelveDeeperContent/Content/Data/watcher_lines.json; Source/DelveDeeperTest/DDSceneCreature.cpp (TakeBlow, lines 106-121) and DDSceneCreature.h (bAttackNoted, line 187); Source/DelveDeeperTest/DDWatchers.cpp (read earlier, not edited this run); Tests/t008_town_talks_test.py (the only file I edited this run); Tests/dd_moves.py (read, not edited); temp notes for T008; the test results and editor log of run 022107Z.
evidence label: EXECUTED for the bandit night and the page (log `work/unreal_logs/test_t008_town_talks_test_20261227T022107Z.log`, results `work/unreal_logs/shots/test_t008_town_talks_test_20261227T022107Z/t008_town_talks_test_results.txt`, run folder `work/unreal_logs/shots/test_t008_town_talks_test_20261227T022107Z/`). STATIC for the same-bandit-once rule. NOT RUN for the items listed below.

## 1. Result against the brief

Goal: "see the town talk about something". Met in run 022107Z.

- Step 1, two different bandits struck once each on day 2, then rest at the inn: PASS. Both blows landed (DDSceneCreature_6 and DDSceneCreature_7; log `DDEVENT hit Ada hits bandit for 2` at 02.22.32 and 02.22.35 UTC). The watcher log then reads `DDEVENT watcher bandits 30 -> 18 (STAND-IN: attacked:bandit x2 -12; move -12.)`. The bandits crossed into hostile (0-19), as the numbers predicted.
- The page shows the bandits' hostile line, naming the deed: PASS. Picture (editor window, the run's own 30-second screen): `work/unreal_logs/shots/test_t008_town_talks_test_20261227T022107Z/shot_21-23-04.png`. It reads "Day 3 - The town talks" and "A bandit spits in the dirt. "Remember the bandit you attacked. The boss says you pay for it."" The deed phrase is "the bandit you attacked" from `deed_phrases` in watcher_lines.json, and the line is from `bandits.morning_after.down`.
- Step 2, close the page with Enter and with Escape: PASS. The coin page (night 1, no bandit change) closed on Enter. The bandit page closed on E. The plain page (night 3, fallback) closed on Escape. So Enter and Escape have both been tried, and E as well.
- Plain night, fallback: the page reads "Nothing you did was noticed." (shot_21-24-04.png). The bandits did not move (18 -> 18), so no line is expected, and the fallback shows.
- Step 3, mend DDWatchers.cpp (NoteMorning): not needed. The line showed, so no C++ was changed in this run.
- Step 4, picture of the editor window with the line on the page: PASS. See shot_21-23-04.png above. The game's own capture (`C:/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/town_talks_bandit.png`) does not draw menus; it shows the innkeeper's prompt and the innkeeper's reply, not the page. It is not the picture for this check.

## 2. Why the line did not show before (the test, not the watchers)

Runs 012548Z to 020536Z never reached the bandit night's page. In 020536Z the bandits counter-hit the warrior (`DDEVENT hit bandit hits Ada for 5`, 5, 4), and the warrior died in the dungeon (`DDEVENT death c1 day=2 spot=adventurers_hall`) before the walk back up. A dead hero has no focus (DDDemoCharacter.cpp, `bHeroDead = HeroDown()`), so every innkeeper stand failed after that. The watchers never got a chance to talk.

Fix, in `Tests/t008_town_talks_test.py` only (my file; no game code):
- `keep_alive(label)`: when the hero is at 8 HP or less, call `HealCharacter` (store function `heal_character`, amount 99), log an INFO row "<label> setup heal" and say "TEST SETUP (not a game rule)". This is a test setup, not a game rule. It does not change the HealCharacter code, the death rule or the healer.
- `hold(label, secs)`: runs keep_alive every 0.25 s during the waits between bandits and before the walk up.
- `died_in_dungeon(label)`: if a `DDEVENT death` appears after the walk down began, log a FAIL row "hero died in the dungeon". The run then stops instead of failing silently.
- Blow detection now counts only the hero's own blows (`DDEVENT hit <hero> hits`), not the bandits' counter-hits.

In run 022107Z the two "setup heal" rows fired (HP 8 restored 5 each time) and the hero did not die. The HP shown before walking up was 13.

## 3. Test results, run 022107Z (EXIT=0, 43 rows, END PASS)

| row | result |
|---|---|
| start_hero (warrior Ada, id c1) | PASS |
| read_hero (gold 20, hp 13, day 1, town) | PASS |
| talk hobb, give a coin (gold 20 -> 19) | PASS |
| coin night: focus, inn talk, rest day 1 -> 2 | PASS |
| coin night: page still open at 35 s | PASS |
| coin night: bandits 30 -> 30 (no change, no line) | PASS (judge lines INFO) |
| PIC-town_talks_coin | PASS (C:/src/.../Saved/Screenshots/T008/town_talks_coin.png) |
| coin night closes on Enter | PASS |
| robbery | INFO: NOT RUN (no robbed:bandit hook in code) |
| go_down; first bandit DDSceneCreature_6; blow 1 (hp 13) | PASS |
| second bandit DDSceneCreature_7; blow 2 (hp 13) | PASS |
| go_up; back in town | PASS |
| bandit night: focus, inn talk, rest day 2 -> 3 | PASS |
| bandit night: `bandits 30 -> 18 (attacked:bandit x2 -12)` | PASS |
| PIC-town_talks_bandit | PASS |
| bandit night closes on E | PASS |
| plain night: inn talk, rest day 3 -> 4 | PASS |
| plain night: bandits 18 -> 18 (no change) | PASS |
| PIC-town_talks_plain | PASS |
| plain night closes on Escape | PASS |
| END | PASS |

The "setup heal" rows are INFO and are test setup only.

## 4. Same-bandit-once rule

STATIC only, NOT RUN. The guard is `bAttackNoted` on the creature (DDSceneCreature.h line 187): the deed is noted at the first blow on a bandit (DDSceneCreature.cpp lines 114-118, `NoteDeed("attacked:bandit")`), so later blows on the same bandit note nothing. This is per creature instance, so it resets if the actor is re-created. No run hit one bandit twice. The score cannot show the difference anyway, because `max_per_night` is 2 for attacked:bandit: two blows on one bandit and two blows on two bandits both give Delta 2 unless the guard works. Only a run with two blows on one bandit can show it. Not built into this test (the brief asks for two different bandits).

## 5. Editor log warnings in run 022107Z

Four, all already known from earlier runs. Read from `work/unreal_logs/shots/test_t008_town_talks_test_20261227T022107Z/editor.log` (the summary block of the output file):
- `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` Driver note, no action for us.
- `LogTemp: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` and `at 6,4 (smelter_hall, puzzle_controls_site)`. Two overlapping minimap footprints. Owner: World Designer / UI. Not assigned to me.
- `LogCharacterMovement: GetSimulationTimeStep() - Max iterations 8 hit ... for 'DDDemoCharacter_0', movement 'Walking'`. The movement step ran over its iteration cap for a frame. I have not traced it; low priority, owner Software Engineer (me) for a later look.

## 6. NOT RUN and not built

- Same bandit struck twice counts once: STATIC only (section 4).
- Robbing a bandit: no `robbed:bandit` hook in code (the test says so). Separate job.
- Ambush page and Wait page: not built (carried from the prior report).
- The game's own capture does not show menus: a known limit of the capture, not a defect. The editor-window screens are used for pages.
- The band gate: unchanged. A band-crossing deed shows its band's line; one blow on one bandit (30 -> 24, still threatening) crosses no band and shows only the fallback. This matches analyst option (a). I changed nothing in screens.md, the GDD rule, or the gate.
- The ledger (`agent_design/tests/run_ledger.csv`): not read by me in this run. Rows to look at: label prefix T008-sw-night-2, and run stamps 022107Z, 020536Z.

## 7. Files changed this run

- `Tests/t008_town_talks_test.py` (mine; in the Unreal project folder, outside the crew folder). Changes in section 2.
- No C++ and no data files changed in this run. No edits to screens.md, the GDD, watchers.json or watcher_lines.json.
- Build: none run in this run. The last build log I rely on is `work/unreal_logs/build_20261227T011759Z.log` (EXIT=0, target up to date) from earlier in the task.

## 8. Issues and owners

- Band gate: one blow on one bandit shows only the fallback line; the line shows when a band edge is crossed. Options from the Systems Analyst (sw-night.1-analyst.md): (a) keep the gate, with the test crossing the band with two blows (done); (b) show a line on any score move (changes screens.md 129/424 and the GDD demeanor rule PP-F1); (c) balance change. Owner: Producer, then Systems Designer or the user. The choice is theirs.
- The warrior starts with 13 HP, and two bandit counter-hits of 4 to 5 each can kill him in the dungeon, with no automatic use of the healing potion in the test. Balance and in-dungeon healing rules are the Systems Designer's call. Owner: Systems Designer.
- The HealCharacter top-up in the test is TEST SETUP only, not a game rule. Owner: QA Tester, to know it is there when they read the test's rows.
- Minimap footprint overlaps at 5,2 and 6,4. Owner: World Designer / UI.
- Movement iteration-cap warning (section 5). Owner: Software Engineer, later.

FACT-FINDERS: Systems Analyst - confirm whether the same-bandit-once rule needs a live run before QA, since the score cannot show it while max_per_night is 2; and whether the Producer should take the band-gate option to the user now that the bandit night shows a line on a band crossing.

STATUS: built
OUTPUTS: work/T008/software_report_sw-night-2.md; Tests/t008_town_talks_test.py (Unreal project, test only); work/unreal_logs/test_t008_town_talks_test_20261227T022107Z.log; work/unreal_logs/shots/test_t008_town_talks_test_20261227T022107Z/t008_town_talks_test_results.txt; work/unreal_logs/shots/test_t008_town_talks_test_20261227T022107Z/shot_21-23-04.png (hostile line on the page, editor window)
ISSUES: see section 8 (band gate: Producer / Systems Designer / user; warrior HP and in-dungeon heal: Systems Designer; test-only heal: QA Tester; minimap overlaps: World Designer / UI; movement warning: Software Engineer; same-bandit-once: NOT RUN, STATIC only).
