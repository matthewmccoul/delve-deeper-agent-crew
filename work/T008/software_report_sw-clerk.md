version: 1
task: T008
author role: development-software-engineer
piece: whole-game (clerk)
status: needs-revision
inputs read: work/T008/briefs/T008-sw-clerk.md; work/T007/assets/clerk/run_log_clerk4.txt; Tests/t007_import.py; Tests/dd_moves.py; Tests/t008_clerk_shot.py; Source/DelveDeeperTest/DDServiceTown.cpp; DDMenu.h; plugin npc_dialogue.json; Saved/Logs/DelveDeeperTest.log (13:10 town run, 131023Z)
evidence label: STATIC (code, import log) and EXECUTED (editor log, one run); picture check partly EXECUTED

## What was done
1. Clerk model: the newest file is work/T007/assets/clerk/clerk.glb (clerk_4 build, 66,342 triangles, 21 bones). clerk_v2 and clerk_v3 are older tries and were not imported.
2. Import path: DDSceneLayout looks for town models at /Game/T006/<model>, but the importer put the clerk at /Game/T007/clerk. Fixed with a TOWN mapping in Tests/t007_import.py (two small edits). Import EXECUTED: work/unreal_logs/test_t007_import_20261225T120443Z.log, EXIT=0, "MODEL clerk | new | imported to /Game/T006/clerk", "RESULT: ALL IN".
3. Test: Tests/t008_clerk_shot.py (new). It runs on /Game/Maps/TownLevel (dd_moves.run gained a level parameter, a small backward-compatible edit), starts a thief "Pip", places the pawn at x=-2950 facing 180 (clerk at x=-3300), takes one picture, then talks to the hall line. Editor log, run 131023Z: start_hero PASS, place_view PASS, PIC-hall_clerk_desk PASS, talk hall PASS (clicked=True, said 0->1), PIC-after_talk_hall_clerk PASS.
4. A manual screenshot from an earlier run (manual_hall_clerk_check_08-02-51.png) is an extra shot beyond the brief's one picture.

## Answers to the brief's questions
- Does the clerk appear at the desk? NOT CONFIRMED. hall_clerk_desk.png shows a grey wall with the held knife and no clerk. The view placement is probably wrong. Fix to try: move the pawn closer or change VIEW_X or the yaw, then take one more picture.
- Does talking to him open the new-hero page? NOT CONFIRMED in play. By code (STATIC): the hall_desk line's action hall_create calls DDServiceTown::OpenHall, which opens menu "creation". In play: the line was said (said 0->1), but after_talk_hall_clerk.png shows only the dialogue box "Adventurers' Hall: Name, race, alignment, then your points..." and no creation page. The log has no "page open" entry after the talk. The first click logged "dd.click: no button 'Make a new character'" before the talk row passed, so the click may not have hit the subject button. Unresolved.

## Other findings
- Pre-existing T007 body parts (body_m, body_f) show SKELETON mismatch lines in Tests/t007_import_result.txt (lines 150-171). Not the clerk; not mine; not fixed.
- The shared editor and Saved/Screenshots/T008/dd_moves_results.txt were overwritten by another run (t008_moves_try) at one point. My talk row is in the editor log, not in the results file.

## NOT RUN
- A clean picture of the clerk at the desk.
- Play check that the creation page opens from the hall talk (needs a rerun with the click on the subject button, and a page-open check after it).
- No game source was edited by me.

## Open ISSUES
- Owner: next development-software-engineer run on this piece: fix the clerk view placement in Tests/t008_clerk_shot.py, rerun once the editor is free, and check the creation page after the talk (log "page open" and the picture).
- Owner: Producer: the hall talk may need the click to hit the subject "Make a new character" button; the dd.click miss at 13:10:52 should be checked against the dialogue data.
- FACT-FINDERS: none requested in this stretch; the token budget was nearly spent at the end of the run.

STATUS: needs-revision
OUTPUTS: work/T008/software_report.md; Tests/t007_import.py (TOWN mapping); Tests/t008_clerk_shot.py; Tests/dd_moves.py (run() level parameter); work/unreal_logs/test_t007_import_20261225T120443Z.log; Saved/Screenshots/T008/hall_clerk_desk.png; Saved/Screenshots/T008/after_talk_hall_clerk.png
ISSUES: see Open ISSUES above (view placement; creation page not confirmed; pre-existing T007 body SKELETON mismatch, not mine).
