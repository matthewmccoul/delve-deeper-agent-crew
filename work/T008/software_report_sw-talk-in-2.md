version: 2
task: T008
piece: sw-talk-in (second run, brief work/T008/briefs/T008-sw-talk-in-2.md)
author role: development-software-engineer
status: needs-revision (monster talk box now opens at hostile; the liked-gift stop rule is NOT built)
inputs read: work/T008/briefs/T008-sw-talk-in-2.md; work/T008/software_report_sw-talk-in.md; work/T008/design/talk-rules.md (sec 3, 4, 12); work/T008/design/screens.md (lines 84-85, read only); work/T008/packets/crew-decisions.md (line 15); DDTalker.cpp; DDTalk.cpp (talk rules, lines ~390-521); DDSceneCreature.cpp (grep only); Tests/t008_sw_talk_in_test.py; Saved/Screenshots/T008/t008_sw_talk_in_results.txt; Saved/Screenshots/T008/t008_sw_talk_in.png; the temp notes for T008.
evidence label: EXECUTED for the box and the gift press (one build, one run, log paths below). STATIC for the stop-rule finding. Nothing here is tested: QA tests.

# 1. The directive

Brief: "No monster in a fresh game can be talked to: monsters start hostile and the talk box only shows at stage 1 or more. ... Open the box at hostile too, with the same rolls and costs as the written talk rules. ... Build once, run once, and talk to a monster, not a bandit. The bar is in and working, sloppy if you have to, without leaving out any game rule."

Result against the directive:
- Box at hostile: DONE (EXECUTED, row talk_box PASS).
- Same rolls and costs as the written rules: PARTLY. Costs and rolls run through the existing `UDDGameStore::TalkCan` / `TalkDo` (unchanged), so the written costs and rolls apply. The stop rule for a liked gift at hostile (talk-rules sec 3, line 43) is NOT built (see section 4).
- One build, one run: DONE (one build command, one test run; see section 3). The build is an anomaly (section 3.1).
- Talk to a monster, not a bandit: DONE. The test targeted `mon_1` (a monster talker, stage 0) and pressed E on a gift.

# 2. What changed (this run)

2.1 `Source/DelveDeeperTest/DDTalker.cpp`, `ADDTalker::GetPrompt()` (~lines 181-200). One small Edit.
- Removed the gate that returned an empty prompt for a monster whose `TalkStage(...) < 1`.
- The function now returns an empty prompt only when the store is missing, the monster is dead, or the monster is hunting. Otherwise it returns `BuildActionPrompt()`.
- The old comment "Hostile creatures attack on sight: no box" was replaced with a comment saying the box opens at every stage, the GDD lets the player negotiate with creatures, and TalkCan still enforces each choice's stage need and roll.
- Root cause fixed: monsters start at score 10 (stage 0 under `DDWatchers::BandOf`), so every monster had been hidden. The gate no longer applies to monsters.

2.2 `Tests/t008_sw_talk_in_test.py`. Rewritten (test-side only, not game code).
- Lists talkers, skips named NPCs and bandits (`NOT_MONSTER` list plus any id starting "bandit"), walks to a monster until its prompt shows, presses R until "Give a gift" shows, presses E, and checks the `DDEVENT talk` log line and the score.

2.3 Not changed (on purpose):
- `DDSceneCreature.cpp` (~576-596): a hostile creature still attacks on sight. Only the box changed. So talking is possible only before a monster notices the hero.
- `DDTalk.cpp`: no change in this run. `TalkCan` and `TalkDo` run the written rolls and costs as before.
- `screens.md` lines 84-85 still say a hostile creature group has no talk box (`talk.no.hostile`). Not changed; see ISSUES 1.

# 3. Build and run

3.1 BUILD (one command). `orchestration/unreal_build.sh`
- Log: `work/unreal_logs/build_20261227T053015Z.log`. EXIT=0. Output: "Target is up to date", 0 actions, Result: Succeeded.
- ANOMALY: DDTalker.cpp was edited before this build, but UBT reported no actions. I could not confirm from the log that the compile picked up the edit. The Glob ordering I checked also did not reconcile with the file times. I did not rebuild, because the brief says build once.
- Consequence: the compiled code is not proven from the build log. The test result below is the only evidence that the running binary has the new behaviour (monster box shown at hostile). It is EXECUTED evidence of behaviour, not of the compile step.

3.2 RUN (one command). `orchestration/unreal_test.sh t008_sw_talk_in_test.py`
- Log: `work/unreal_logs/test_t008_sw_talk_in_test_20261227T053619Z.log`. EXIT=0.
- Screenshots: `work/unreal_logs/shots/test_t008_sw_talk_in_test_20261227T053619Z/` (4 files).
- Results file: `Saved/Screenshots/T008/t008_sw_talk_in_results.txt`.
- Picture: `Saved/Screenshots/T008/t008_sw_talk_in.png` (PIC-t008_sw_talk_in PASS).

Rows (EXECUTED):
| row | result | detail |
|---|---|---|
| start_hero | PASS | hero Pip, Thief, id c1, seed-game 20261227-003701-3D5C49 |
| go_down | PASS | place DUNGEON |
| talk_list | PASS | mon_1, mon_2, mon_3 each stage 0 with prompt "E Ask for peace  R Something else (1 of 5)"; bandit and bandits talkers at stage 1 |
| talk_box | PASS | mon_1 shows its box at hostile |
| gift_subject | PASS | prompt "E Give a gift  R Something else (2 of 5)" after R |
| talk_press_e | PASS | group mon_1 score 10 -> 25; log: `DDEVENT talk mon_1 gift: yes roll 0 of 0, score 10 -> 25, xp 10, gold 0, item con_potion, gift_liked` |
| PIC-t008_sw_talk_in | PASS | picture saved (see 3.3) |
| END | PASS | 7 rows |

3.3 Picture check (STATIC, read of the PNG). The box shows "E Give a gift  R Something else (2 of 5)". The on-screen line reads "mon_1: They like the gift. Standing 10 to 25. XP 10. Item: con_potion." The orange highlight frame sits on a wooden door face. A creature is NOT clearly visible in the frame, so this picture does not confirm the monster's size or place. The temp note asks that a picture be checked for the thing built at the right size. This check is not met by this picture, and it needs a new picture with the monster in view (not done; brief says run once).

3.4 Editor log (EXECUTED, from the test run). Warnings:
- `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` (old, driver notice)
- `LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` (new in this run; not my code)
- `LogTemp: Warning: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)` (new in this run; not my code)
Owner: World Designer / minimap owner.

# 4. Rule check against talk-rules.md (STATIC)

4.1 Rolls and costs (sec 3, 4, 5):
- Gift subject at hostile: allowed (Needs 0). Gift value rule: a thing they like always counts, whatever it costs (sec 3). The potion is liked by the crawler, so the score moved +15 (10 -> 25). The test result matches the written liked-gift amount.
- No roll for a gift (`roll 0 of 0`), consistent with the written rules (gifts take no roll).
- XP 10 on the stage change hostile -> threatening (sec 7, as written). Matches the log.

4.2 NOT BUILT: the liked-gift stop rule. talk-rules.md sec 3 line 43: "Hostile gift: only before the first blow... A liked gift at or above the bar stops that creature for this encounter." Searched DDTalk.cpp, DDTalker.cpp and DDSceneCreature.cpp for any encounter-stop flag or behaviour (grep "stop", "calm", "pacif", "halt"): nothing ties a liked gift to holding a creature still. The test's log shows no stop, and the code path has none. So after a liked gift at hostile, the creature still attacks on sight, which breaks the written rule. The brief says "without leaving out any game rule", so this is a gap, not a sloppy shortcut.
- Proposed fix (not built; needs a build and a run, which this brief excluded): in `UDDGameStore::TalkDo` (DDTalk.cpp ~430-490), when the gift is liked, the score is at hostile, and the gift is at or above the bar, set a per-encounter flag on the group (e.g. `TalkCalmed` keyed by group and encounter). In `DDSceneCreature.cpp` (~589-596), the sight-and-attack check must honour that flag for the rest of the encounter. The encounter ends when the hero leaves the room or the creature is no longer hunting. This touches a shared file (DDSceneCreature.cpp) and DDTalk.cpp, so it goes to the Producer as a new brief.

4.3 Hostile-stage choices (sec 5): the box lists "Ask for peace" first at hostile. Under `TalkCan` (Needs = 1), peace at hostile is refused as "not_in_stage". The prompt itself does not grey the choice, so the player sees a choice that is refused when pressed. This was not tested (the test only pressed R to reach Give a gift). It is a UI detail for the UI/UX owner (ISSUES 6).

4.4 Not checked in this run: the dungeon/loot/buy choices at hostile (refused by stage, plain reasons not confirmed on screen); a second monster; the monster attacking on sight.

# 5. NOT RUN

- No check that the box behaves for mon_2 or mon_3 (only mon_1 pressed).
- No check of "Ask for peace" pressed at hostile (expected refusal, not confirmed).
- No check of the liked-gift stop (not built, section 4.2).
- No check of a monster attacking the hero on sight after a talk (the sight rule was not changed).
- No check of a gold gift at hostile against the 5-gold bar (only the potion was used).
- No check of the item source (the gift came from the sloppy `FirstPackItem` stand-in).
- No visual check of the monster in the picture (section 3.3).
- The build anomaly (section 3.1) means the compile step is not confirmed by log.
- QA tests. Nothing here is marked tested.

# 6. Open ISSUES

1. Screen spec conflict: `work/T008/design/screens.md` lines 84-85 say a hostile creature group has no talk box (`talk.no.hostile`, `talk.log.attacks`). The brief and the crew decision (`work/T008/packets/crew-decisions.md` line 15, Dec 27 ~12:30 AM) say open the box at hostile. The screen spec is NOT changed. Owner: Systems Designer and UI/UX Designer (Producer to route).
2. Liked-gift stop rule not built (section 4.2): talk-rules sec 3 line 43 requires a liked gift at or above the bar to stop the creature for the encounter. Owner: Software Engineer, through a new brief, after the Producer approves a second build and run. Needs a shared-file change (DDTalk.cpp, DDSceneCreature.cpp).
3. Build anomaly (section 3.1): "Target is up to date", 0 actions, after a DDTalker.cpp edit. Compile not confirmed from the log. Owner: Producer (decide whether to re-run the build; the test PASS is behaviour evidence only).
4. Hostile creatures still attack on sight (DDSceneCreature.cpp ~589-596). Talking works only before a monster notices the hero. Rule decision: Systems Designer (is this intended, or should the box close only after a blow?).
5. Picture does not show the creature (section 3.3). Owner: QA or Producer (a new picture with the monster in view).
6. Refused choices look available: at hostile, the box lists "Ask for peace" with no greyed state. Owner: UI/UX Designer (reason text and greyed state; the prior report's ISSUE on plain-English reasons still stands).
7. Carried from the prior report (work/T008/software_report_sw-talk-in.md), still open: gift category and item source are a sloppy `FirstPackItem` stand-in; buy item source from weighted drop table; hint source uses DDSeer; peace failure at hostile is a PROPOSAL; key mapping R vs E and Q vs R; mood words default; leave by E/Esc not built; monster display name is the model id; ambush creatures covered by AddFigure talker; talker hidden while hunting; talkers listed twice per id unchecked.
8. Minimap footprint overlap warnings (section 3.4). Owner: World Designer / minimap owner.

FACT-FINDERS: Systems Analyst - Does the written hostile talk rule (talk-rules.md sec 3 line 43) need the stop-for-encounter in this build, and should hostile creatures still attack on sight once the box is open? Both decide what the monster does after a liked gift, and the screen spec (screens.md 84-85) says no box at hostile while the crew decision says open it.

# 7. Summary for the Producer

Done: the monster talk box opens at hostile (EXECUTED: test PASS, one build, one run). A liked gift from the box moves the score 10 -> 25 with the written +15 and the XP 10 stage change (EXECUTED log line).

Not done: the liked-gift stop rule (talk-rules sec 3 line 43) is not built, so the box as built does not meet "without leaving out any game rule" in that one point. It needs a second brief (shared files, one build, one run). The build step did not confirm the compile from its log. The picture does not show the creature.

OUTPUTS: work/T008/software_report_sw-talk-in-2.md; Source/DelveDeeperTest/DDTalker.cpp (GetPrompt gate removed); Tests/t008_sw_talk_in_test.py (rewritten); work/unreal_logs/build_20261227T053015Z.log; work/unreal_logs/test_t008_sw_talk_in_test_20261227T053619Z.log; work/unreal_logs/shots/test_t008_sw_talk_in_test_20261227T053619Z/; Saved/Screenshots/T008/t008_sw_talk_in_results.txt; Saved/Screenshots/T008/t008_sw_talk_in.png

STATUS: needs-revision
ISSUES: see section 6 (items 1-8 and the FACT-FINDERS line). Main open items: the liked-gift stop rule not built (Software Engineer, new brief); the screen spec conflict (Systems Designer / UI/UX); the build anomaly (Producer).
