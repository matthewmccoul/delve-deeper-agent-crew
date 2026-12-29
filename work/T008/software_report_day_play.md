version: 1
task: T008
piece: day
label: T008-sw-day-play
author role: development-software-engineer (Process B)
status: needs-revision (coin path not working; not seen-working)
inputs read: work/T008/briefs/T008-sw-day-play.md; Tests/dd_moves.py; Tests/t008_day_play_test.py; Source/DelveDeeperTest/DDTalker.cpp (232-296); DDWatchers.cpp (228, 765, 830-890); DDGameStore_Play.cpp (474-483); DDGameStore_World.cpp; DDWatchers.cpp; watchers.json; npc_dialogue.json; Saved/Screenshots/T008/t008_day_play_test_results.txt; work/unreal_logs/test_t008_day_play_test_20261225T145534Z.log
evidence label: EXECUTED (test run, log below) + STATIC (reads and mends)

## What was built
- Tests/t008_day_play_test.py (new, mine). Steps: start hero Ada (warrior); four days of "Talk to Hobb" then "Give him a coin" then rest at the inn; picture of Hobb talking on day 4; ignored nights; save and load; second hero Bren.
- Mend, Source/DelveDeeperTest/DDTalker.cpp RunTownAction (lines 280-296): branch for actions hobb_greet / hobb_coin calling UDDGameStore::HobbStep. Small Edit, built.
- Data, Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json: "Talk to Hobb" has "action": "hobb_greet" (line 11); "Give him a coin" has "action": "hobb_coin" (line 25). Build EXIT=0: work/unreal_logs/build_20261225T141129Z.log (build 1 failed only in DDChest.cpp and DDTraps.cpp, files not mine; retried after 120 s).

## Run result (EXECUTED)
- Run: `orchestration/unreal_test.sh t008_day_play_test.py`, exit 0. Harness log: work/unreal_logs/test_t008_day_play_test_20261225T145534Z.log. Screenshots: work/unreal_logs/shots/test_t008_day_play_test_20261225T145534Z/ (9 files). Results: Saved/Screenshots/T008/t008_day_play_test_results.txt (42 rows, END PASS).
- PASS: greet path. Hobb greeted each day, score +1 per night (45 -> 46 -> 47 -> 48 -> 49).
- PASS: ignored nights cool the score (49 -> 46).
- PASS: save and load round trip (before score 46, last_day 9, day 9; after the same).
- PASS: second hero Bren has its own record (45 -> 46); Ada unchanged.
- PASS: picture saved, PIC-hobb_talking (Saved/Screenshots/T008/hobb_talking.png). NOT YET LOOKED AT by me in this session (see ISSUES).
- FAIL: coin path. Gold stayed 20 on every "Give him a coin" (days 1-4). The +6 from gave:coin never appeared. So "warmer" failed (band neutral throughout).

## Coin path: what is known
- The talk line posts and the said count rises (the subject's own line). So the hobb_coin branch may or may not have run.
- If it ran and HobbStep returned empty, the UE_LOG Warning "T008 day: hobb_coin counted nothing" should be in the log. It is not in Saved/Logs/DelveDeeperTest.log nor the harness log (0 Warning matches). So either the branch did not run, or the warning is not captured. Not yet decided which.
- AddGold(-1) with 20 gold returns true (DDGameStore_Play.cpp:474-483). So the failure is before AddGold, or in the step's early return: DeedCountedToday("gave:coin") (DDWatchers.cpp:866) returning true, or the branch not reached.
- Not yet checked: whether the coin subject's line is gated in npc_dialogue.json or in the talker's subject choice; whether GetActiveCharacterId() in HobbStep returns the hero (the greet path uses the same Hero and works, which argues against this).
- No mend made: the cause is not yet proven, and my context budget for this run is nearly used. Next step: add one UE_LOG at each return of HobbStep (GiveCoin) and in the hobb_coin branch, rebuild (`orchestration/unreal_build.sh`), rerun the test once, read the new lines in the log.

## NOT RUN
- Looking at hobb_talking.png and the editor log (`python3 -I orchestration/editor_log.py`) by me in this session: NOT RUN in this context. The brief requires both; they are the next step.
- Rerun after any mend: NOT RUN (no mend yet).

## Open ISSUES (owners)
- Coin path (me, Software Engineer): gold and gave:coin not changed; cause narrowed above.
- Narrative Designer / Producer: npc_dialogue.json "Give him a coin" line still says "I can't take it yet ... (Giving coins is not finished yet.)" while the coin is now taken. Text is not mine to change.
- looks.json (around line 156): status text still says "beggar" (temp note t008-hobb). Not changed (not in my piece).
- Dungeon rest and ambush: no dungeon rest or ambush code in Source (only a comment at DDServiceTown.cpp:74); absence source is not owned (owner: Systems Designer / Software Engineer).
- Absence source: dungeon deeds reset the clock via UDDGameStore::AddDeed (DDGameStore_Play.cpp:578-596). Owner decision: Systems Designer.
- Coin cap: points 6 per coin vs one coin per day (Systems Designer).
- Move limit: ±15 is clamped in code but not checked in ValidateAnswer (DDWatchers.cpp). Owner: AI Integration Engineer.
- Choice list (warm, neutral, cool, wary) is not defined in watchers.json. Owner: Systems Designer.
- Hobb's knowledge scope (who sees what) is not specified. Owner: Systems Designer / AI Integration Engineer.
- All-five-models-fail handling is a development-team decision (GDD constraints table). Owner: Producer, to the user.
- Design concern: one night adds at most +7 (gave:coin +6 once, greeted +1). From 45 the score reaches friendly (60) only after about 3 nights of coin plus greet. Owner: Systems Designer.

FACT-FINDERS: research - Is the coin deed path (HobbStep GiveCoin, DDWatchers.cpp:863-876) gated by anything we have not seen? Why would a "Give him a coin" talk click change nothing in the run log? Need: a list of the places an authored talk action can be skipped in DDTalker.cpp (ADDTalker::Talk / RunTownAction), so the cause can be found from the code and the logs.
FACT-FINDERS: CTP - The score design: one night adds at most +7, so Hobb cannot reach friendly in one visit. Is that intended by the GDD (score bands and daily deed caps), and who decides the caps?

STATUS: needs-revision
OUTPUTS: work/T008/software_report_day_play.md; Tests/t008_day_play_test.py (project); Source/DelveDeeperTest/DDTalker.cpp (mend, built); Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json (action fields); Saved/Screenshots/T008/t008_day_play_test_results.txt; Saved/Screenshots/T008/hobb_talking.png
ISSUES: coin path not working (Software Engineer, next step above); picture and editor log not yet reviewed by me (Software Engineer); coin line text conflict (Narrative Designer); looks.json "beggar" text (Asset/Narrative owner); absence, coin cap, move limit, choice list, Hobb knowledge scope, all-five-fail (owners above)
