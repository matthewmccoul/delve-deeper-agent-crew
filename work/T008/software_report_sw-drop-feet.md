v1 | T008 | development-software-engineer | piece: sw-drop-feet | needs-revision | inputs: briefs/T008-sw-drop-feet.md, software_report_sw-map-marks.md, design/decisions-rules.md s1, DDLoot.cpp | evidence: EXECUTED (build + 1 test run)
1. Change: UDDGameStore::DropItem (DDGameStore_Play.cpp) reads the live pawn for the active hero, Z minus 100; other heroes keep Position. Signature unchanged. Two include lines were added at the top of that file, outside DropItem (GameFramework/Pawn.h, Kismet/GameplayStatics.h), because the function needs them to compile.
2. Build: EXECUTED. work/unreal_logs/build_20261227T163538Z.log: Compile DDGameStore_Play.cpp, Result Succeeded, EXIT=0; no C4458, no error C lines.
3. Test: EXECUTED, one run of t008_sw_mapmarks_test.py. Log work/unreal_logs/test_t008_sw_mapmarks_test_20261227T163618Z.log is 0 bytes; the editor log is in the shots folder (editor.log); rows work/unreal_logs/shots/test_t008_sw_mapmarks_test_20261227T163618Z/t008_sw_mapmarks_test_results.txt.
   - drop torch PASS: one pile appears at Passage 8,1, where the hero stands. Pile actor z 10.0, pawn z 100.15 (store foot value 0.15). The 10 cm pile origin is not explained here.
   - TRAP ROUTE: SPRUNG (failed disarm). After E: IsArmed False, IsTrapSprung True, IsTrapDisarmed False. The trap mark goes away in both pictures.
   - Pictures (looked at, EXECUTED): Saved/Screenshots/T008/t008_sw_mapmarks_test_001_small_marks_on.png, _002_large_marks_on.png (loot icon beside the hero arrow, trap + in the room), _003_small_marks_off.png, _004_large_marks_off.png (trap + gone; loot icon still there because the torch was not taken).
4. NOT DONE: pick_up FAIL (pack and gold unchanged; prompt text empty, so the pile was not the focused interactable; stand_in_front left the hero 120 cm from it). take torch FAIL. So "both marks gone" FAIL. No second run was made: the notes allow one run per change, and the fault is not yet shown to be the test's own.
5. NOT RUN: reload check; creation-page route (start_hero uses the store API).
6. Observed, not judged: after the sprung trap the hero's passage went from 8,1 (marks on) to 0,0 (marks off; "climb out at the pit's edge"). The pile stayed at 8,1.
ISSUES:
- Store owner (DDGameStore_World.cpp, dungeon rest about line 546): sets Position to the raw pawn location, without the -100 foot offset. Not my file; not changed.
- Development Software Engineer (next piece): the pick_up step must aim at the pile (test fault suspected); then one rerun for both-marks-gone.
- Systems Designer, via Producer: where a sprung pit trap leaves the hero (8,1 to 0,0).
FACT-FINDERS: CTP - Should a hero who springs a pit trap be moved to the pit's edge, and does that move count as leaving the pile behind? Needed to know whether the marks-off picture is valid.
STATUS: needs-revision
