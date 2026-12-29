piece: fights | T008 sw-fight-view-4 | development-software-engineer | built (not tested; QA tests) | EXECUTED
Edits: DDDemoHUD.cpp ~810 (Outlined = the creature when the focus's attach parent is an ADDSceneCreature); DDTalker.cpp GetOwnAimPoint aims at PosedBodyBox().GetCenter(). Look angles, tilt, words untouched.
Build: orchestration/unreal_build.sh, Succeeded, EXIT=0, work/unreal_logs/build_20261227T144525Z.log (3021 bytes).
Run: Tests/t008_fight_view4_test.py, EXIT=0 (per run); logs work/unreal_logs/shots/test_t008_fight_view4_test_20261227T144652Z/ (editor.log, window_log.txt, results); results Saved/Screenshots/T008/t008_fight_view4_results.txt (16 rows).
Crawler (83 cm, on foot): focus held at tilt (DDSceneCreature_0); frame round the crawler with prompts (..._001_fv4_crawler.png); fell after 1 swing with no focus.
Ore golem (mon_2): walk FAILED, labelled TELEPORT to 110 cm; focus held at tilt (DDSceneCreature_2); frame runs full screen width, golem fills view (..._002_fv4_golem.png); fell after 6 swings with no focus (not diagnosed).
Editor log: no errors; new warnings not from these edits (TSR driver note; minimap footprint overlaps 5,2 and 6,4), unverified as new.
NOT RUN: QA verification; keep-limit effect beyond these fights; town-people, door, plate, chest frames (unchanged, not pictured).
ISSUES: golem focus lost on swings (Systems Analyst, fights); golem fills view at 110 cm (lead / World Designer).
FACT-FINDERS: Systems Analyst - why focus drops on the ore golem fight (6 swings) but once on the crawler; aim or frame cut the cause; does the 11/13 degree keep-limit need the posed centre for big creatures.
