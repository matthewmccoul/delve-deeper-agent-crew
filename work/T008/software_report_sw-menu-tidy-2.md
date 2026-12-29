T008 sw-menu-tidy-2 | development-software-engineer | evidence: EXECUTED build and test; pictures judged by inspection
Changes: DDMenuPack.cpp (items 1-3), DDDemoHUD.cpp (item 4: Flee prompt to top centre), DDMenuCreate.cpp (item 5: two-line reserve), DDGameStore_Play.cpp (item 3 log lines; shared with sw-test-tools-2).
Build: build_20261227T154552Z.log and build_20261227T155859Z.log, EXIT=0. Test: run 4, EXIT=0, 27 rows, END PASS; results in work/unreal_logs/shots/test_t008_sw_menu_tidy2_test_20261227T160419Z/.
Pictures: Saved/Screenshots/T008/t008_sw_menu_tidy2_test_001-013 (001-002 item 5; 007 item 1; 009 item 2; 010 item 3; 011 item 4). 1536x960, not 1600x900; no manual page picture taken.
Item 1: clip gone at scroll end; cannot separate the no-overscroll change from the second scroll. Item 4: "hit" word low, no overlap with Flee; it sits over hotbar slot 1 (cosmetic). Hero died later in the fight, so no second flee-and-hit picture.
Test script Tests/t008_sw_menu_tidy2_test.py mended; dd_moves.py untouched.
NOT RUN: packaged build; QA verification; 1600x900 picture.
STATUS: built
OUTPUTS: work/T008/software_report_sw-menu-tidy-2.md; the test folder above; work/unreal_logs/test_t008_sw_menu_tidy2_test_20261227T160419Z.log
ISSUES: world designer: DDEVENT minimap overlaps at 5,2 and 6,4 (world data); UI/UX: hit word over hotbar; sw-test-tools-2: shares DDGameStore_Play.cpp; environment: TSR driver warning. QA to verify.
