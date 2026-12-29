version: 0.2 (updated after editor run 5; supersedes 0.1, which said no build or run had happened)
task: T008
piece: fights
job: sw-fight-talk (run T008-sw-fight-talk-2)
author role: development-software-engineer
status: built (C++ compiled in builds 100152Z and 101852Z); editor test run once more (run 5) and every check passed. QA tests; this is not a QA sign-off.
inputs read: work/T008/briefs/T008-sw-fight-talk-2.md; work/T008/briefs/T008-sw-fight-talk.md; work/T008/fact_finding/sw-hold.1-analyst.md; work/T008/fact_finding/sw-hold.2-analyst.md; work/T008/packets/crew-decisions.md (Dec 27 "talking during a fight"); work/T008/design/flee-rules.md; work/T008/design/talk-rules.md (grep); work/T008/design/hobb_god_lines.json (grep of use only); live project DDTalker.h/.cpp, DDDemoInteractable.cpp, DDSceneLayout.cpp, DDSceneCreature.cpp, DDWatchers.cpp, DDDemoCharacter.cpp; Tests/t008_sw_fight_talk_test.py, Tests/dd_moves.py (grep); temp notes for T008 (lead-team-decides, gdd-first, t008-debug-readout, t008-walls).
evidence label: EXECUTED for run 5 (log and results below), EXECUTED for the builds listed; STATIC for the brief checklist. Nothing is labelled SIMULATED.

## Brief checklist (STATIC, reading the live code)

| Item in the brief | Where | Found | Note |
|---|---|---|---|
| Talk gate open during a fight (no IsHunting refusal) | DDTalker.cpp GetPrompt and MonsterTalk | yes | A hunting creature can be talked to. |
| Gift refused after the hero's own blow | DDTalker.cpp MonsterTalk (WasStruck, ~726) | yes | Uses bHeroStruck, set only in TakeBlow. Ambushers and AlertNearby bystanders are not blocked. |
| Liked gift at hostile sends only that creature home | DDTalker.cpp liked-gift branch (~761-765): StopForTalk(); SendHome() if hunting | yes | Existing SendHome() = StartReturn(). |
| Successful peace sends that creature and its group home | DDTalker.cpp AskForPeace success: SendHome() on Me, then each hunting ADDSceneCreature with the same DDTalk::GroupOf | yes | Same SendHome(). |
| First blow = the hero's own blow; TakeBlow clears bTalkStopped | DDSceneCreature.cpp TakeBlow: bHeroStruck = true (137), bTalkStopped = false (138) | yes | A blow ends the calm. |
| Calmed creature goes home and stands | DDSceneCreature.cpp Return case (759-788) clears bAlerted and bHeroStruck; bTalkStopped cleared only when hero out of sight (~582) | yes (read) | Whether a calmed creature re-hunts on the way home while the hero is in sight was NOT verified; run 5 shows hunting False after the calm and no re-hunt during the 2 s walk. Not a proof. |
| Hobb's lines from hobb_god_lines.json | DDWatchers.cpp AddStandingRumours (~1256-1289) reads hobb_god_lines.json; HobbRumour (~1382-1386) calls it for non-hostile bands | yes (read) | Wired per the earlier STATIC read; the content of the file was only grepped for use, not checked line by line. |
| Hit / miss lines and floats | DDGameStore_Play.cpp LogEvent("hit"/"miss") | yes | Log text "<name> hits ..." and "<name> swings at ...". |
| Flee: X, one free attack, "1 free attack" line | DDDemoCharacter.cpp (~697) "You flee! %d free attack%s" | yes | Run 5 shows the line. |

## What changed in this run (C++ and Python)

C++ (project, live path under `DelveDeeperTest/Source/DelveDeeperTest/`):

1. `DDDemoInteractable.cpp`: `#include "DDSceneCreature.h"`; in `DDTargetInSight`, the talker's own creature body is added to the ignored actors (lines ~101-106). Only the talker's own creature is ignored; every other body still blocks the sight. Reason: a talker sits on its creature's figure, so the creature's body hid its own talker from the focus test.
2. `DDTalker.h` and `DDTalker.cpp`: new `virtual bool GetOwnAimPoint(FVector& OutAim) const override;` and its body. A monster talker is aimed at the centre of its creature's bounding box, not at the floor under it (the talker has no mesh, so the old aim was the floor, outside the 11 degree focus window from eye height). This is an interpretation I made to fix a focus failure, recorded here as a PROPOSAL aim choice, not an approved rule. See ISSUES (FACT-FINDERS).

Compile status (EXECUTED, from `work/unreal_logs/`):
- build_20261227T094151Z.log: "Target is up to date", 0 actions. My edits not compiled.
- build_20261227T095057Z.log: same. Not compiled.
- build_20261227T100152Z.log: compiled DDDemoInteractable.cpp ([2/8]). Succeeded.
- build_20261227T101216Z.log: "Target is up to date". Not compiled.
- build_20261227T101852Z.log: Result: Succeeded, 41 actions, compiled DDTalker.cpp ([32/41]) and dependents; no error lines.
- build_20261227T093727Z.log (not my edit): FAILED, `DDGameStore.cpp(951,29): error C2039: 'MorningSnapshot': is not a member of 'DDWatchers'`. Not seen in later builds. Build team item.

Python (project, `Tests/t008_sw_fight_talk_test.py`, test-side only):
- `_talk_pick(tk, n, phrase, item_word)`: after E on "Give a gift" it cycles R until the pick list shows the item word ("potion"), then presses E on that row. Heals before the talk.
- `_calmed_kept(c, limit)`: waits for the calm and tops the hero up by script each half second. Setup only, not a game check.
- `_heal()` before the talk pick and in the calm wait; step 3 keeps the existing heal before the aim.
- Syntax check: `python3 -I -m py_compile` on the live path, no output (OK). This is not a run.

## Editor runs (EXECUTED; Unreal editor window visible, one run at a time)

| Run | Time (log stamp) | Log | Results | Outcome |
|---|---|---|---|---|
| 1 | 092443Z | work/unreal_logs/test_t008_sw_fight_talk_test_20261227T092443Z.log | shots/test_t008_sw_fight_talk_test_20261227T092443Z/t008_sw_fight_talk_results.txt | Hero died after 19 damage; heal calls added. Talk prompt never showed "give a gift". |
| 2 | 093009Z | work/unreal_logs/test_t008_sw_fight_talk_test_20261227T093009Z.log | shots/test_t008_sw_fight_talk_test_20261227T093009Z/t008_sw_fight_talk_results.txt | Mess walk PASS; aim at talker FAIL (focus was a DDDemoInteractable, not the talker). |
| 3 | 100646Z | work/unreal_logs/test_t008_sw_fight_talk_test_20261227T100646Z.log | shots/test_t008_sw_fight_talk_test_20261227T100646Z/t008_sw_fight_talk_results.txt | Focus none; talk FAIL. Build 100646Z (aim fix) not yet compiled. |
| 4 | 102406Z | work/unreal_logs/test_t008_sw_fight_talk_test_20261227T102406Z.log | shots/test_t008_sw_fight_talk_test_20261227T102406Z/t008_sw_fight_talk_results.txt | Aim at talker PASS (focus DDTalker_0, prompt "Ask for peace / Something else"). Talk FAIL: E pressed once on "Give a gift" opened the pick list only. HP fell to 3 with no heal in the fight. Walk, swing, flee did not run. |
| 5 | 103107Z | work/unreal_logs/test_t008_sw_fight_talk_test_20261227T103107Z.log | shots/test_t008_sw_fight_talk_test_20261227T103107Z/t008_sw_fight_talk_results.txt (and the Saved folder, below) | ALL CHECKS PASS (23 rows; see table). |

Run 5 results (copied from `work/unreal_logs/shots/test_t008_sw_fight_talk_test_20261227T103107Z/t008_sw_fight_talk_results.txt`):

- start fight PASS: warrior Kel, hp 13 (expected 16 in the brief; the game gave 13 at start).
- read_hero PASS; knife PASS (already worn from start kit); go_down PASS (dungeon); door e02 PASS; door e03 PASS.
- mess crawler on foot PASS (182 cm).
- 1 crawler hunts PASS: hunting True, hostile True, no blow struck by the hero.
- 2 held while hunting PASS: W taps for 1.5 s moved the hero 0 cm; hp 8; crawler clip mon_1Attack.
- 3 talker PASS: DDTalker_0, -1 cm from the crawler.
- 3 aim at talker PASS: focus DDTalker_0, prompt "E  Ask for peace      R  Something else (1 of 6)". Pitch -31.6, eye from pawn z + 110 (fallback). The script teleports the hero beside the talker: setup only, not a game check.
- talk try 1 PASS: E on "Give a gift" (prompt "E  Give a gift      R  Something else (2 of 6)"); pick list "E  Healing potion      R  Something else (1 of 3)"; talk line: `DDEVENT talk mon_1 gift: yes roll 0 of 0, score 10 -> 25, xp 10, gold 0, item con_potion, gift_liked`.
- 3 gift calms the crawler PASS: gift line written; hunting False; talk_stopped True; hostile True; hp 11. Editor message log: "mon_1: The mon_1 seizes the Healing potion and clicks fast and happy. Its legs relax." and "Info: The fight is over."
- 4 walk after calm PASS: W taps for 2 s moved the hero 642 cm (hunting False).
- back to crawler on foot PASS (123 cm).
- 5 swings show hit and miss PASS: 3 swings; hero hit lines 1 ("Kel hits mon_1 for 3"); hero miss lines 2 ("Kel swings at mon_1"). The on-screen "miss" float is in `Saved/Screenshots/T008/sw_fight_swing.png` (top of screen). The "hit" float is NOT in any screenshot; only the log line is evidence for "hit" (see ISSUES).
- 6 flee with X PASS: hp 13 -> 10; log "You flee! 1 free attack: 1 hit, 3 damage."; crawler not hunting after the flee.
- 7 walk after flee PASS: W taps for 2 s moved the hero 701 cm; hp 10.
- END PASS, 23 rows.

Run 5 screenshots: the run's own folder holds two PNGs (shot_05-31-33.png is the town before the fight; shot_05-32-04.png is the calm, showing the gift line). The step screenshots (sw_fight_held, sw_fight_talker_focus, sw_fight_calm, sw_fight_swing, sw_fight_flee) are in `Saved/Screenshots/T008/`.

Run 5 editor log (`python3 -I orchestration/editor_log.py` or the editor.log in the run's shots folder): no new DDEVENT error. Three warnings, all already seen in runs 1-3:
- LogD3D12RHI: TSR 16-bit VALU disabled on NVIDIA (driver version; not ours).
- LogTemp: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site).
- LogTemp: DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site).

## Findings and fixes (review)

- Talker focus (runs 2-4): the talker has no mesh, so the aim fell back to the floor under the crawler, outside the focus window. Fixed by C++ (GetOwnAimPoint and the own-body ignore). Run 4 and 5 show the focus on the talker.
- Gift path (run 4): "Give a gift" opens a pick list; the test pressed E only once. Fixed in the test (item word "potion").
- HP during the fight (run 4): the crawler hit during the gift and the calm wait; no heal between steps. Fixed in the test (setup heal; the test heals the hero by script, not a game rule).
- Build "Target is up to date" (builds 094151Z, 095057Z, 101216Z): UBT did not compile edited sources until the comment was reworded. Cause unconfirmed; build team item.

## Still open or NOT RUN

- The "hit" float on screen: not captured in a screenshot (the log line is seen). A QA item.
- Hit and miss counts are small (1 hit, 2 misses, 3 swings).
- Not checked: the exact potion item id from start kit data (the log says con_potion; a live match, not a data-file check).
- Walk: the walk legs were run (642 cm after calm; 701 cm after flee). The stall seen in run 1 (311 cm) did not recur.
- NOT RUN: "mess crawler by teleport" (not needed: walking worked).
- NOT RUN: any build after run 5; no C++ was changed after build 101852Z.
- Not tested for the player's own gameplay feel: this run is scripted and sets the hero's focus and HP by script (setup only).

## Brief pass criteria (status)

- Hero held in the fight: PASS (run 5, "2 held while hunting", 0 cm).
- Hero talks, calms the crawler, can walk: PASS (run 5, talk try 1, gift calms, walk 642 cm).
- Swings show "hit" and "miss": PASS in the log; "miss" seen on screen; "hit" in the log only.
- Flees with X and takes one free attack: PASS (run 5, "1 free attack", hp 13 -> 10).

## ISSUES

- FACT-FINDERS: a monster talker's aim point and the own-body ignore in the talk sight are my PROPOSAL (a monster talker is aimed at its creature's body centre; the talker's own creature body does not block its talk sight). The team decides under lead-team-decides.md and records it as the team's decision, not the lead's words. Ask the research team whether this matches the focus rules in the GDD (Player Feedback: selection and targeting) and the flee-rules/talk-rules design notes.
- FACT-FINDERS (build): why UBT reports "Target is up to date" with 0 actions after a source edit, so that edited C++ is not compiled until a comment is reworded (builds 094151Z, 095057Z, 101216Z).
- Producer: minimap footprint overlap warnings (foreman_office/puzzle_clue_site at 5,2; smelter_hall/puzzle_controls_site at 6,4); not from this piece; route to the World Designer.
- Producer: build 093727Z failed on `DDGameStore.cpp(951,29)` (`MorningSnapshot` not in DDWatchers). Not from this piece; route to whoever owns DDWatchers/DDGameStore.
- QA: capture the "hit" float on screen; run the test again as QA sees fit.
- Ledger rows for this job: `agent_design/tests/run_ledger.csv`, label prefix T008-sw-fight-talk-2 (not read in this run).
