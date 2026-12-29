version 1 | task T008 | piece: whole-game (sw-menu-tidy-1) | author development-software-engineer | status built | inputs: work/T008/briefs/T008-sw-menu-tidy-1.md, the temp notes, DDMenu.cpp, DDMenuCreate.cpp | evidence: EXECUTED (build and editor test logs below)

1. Creation Back: with no hero and saves on disk, Back now opens Save & Load (was an empty town). With an active hero it closes the creation page. With neither, Back is hidden (design question, see ISSUES). Edit: DDMenuCreate.cpp, Buttons row, plus helpers HasActiveHero / HasSavedGame.
2. Tab column: Nav slot changed from FillWidth(17) to AutoWidth in DDMenu.cpp BuildTabPage, so "Pack & Equipment", "Save & Load" and "Quit to desktop" are no longer cut off at the editor window size (s2_pause_tabs.png). The 1280 x 720 check is NOT RUN.
3. Race line: Live() text replaced by a wrapping STextBlock (DDMenuCreate.cpp RaceSection); it reads "No special gift. Warrior, Thief / or Mage." inside its column (s5_creation_race_line.png).
4. Build: EXECUTED, exit 0, "Result: Succeeded", log work/unreal_logs/build_20261227T124527Z.log; no C4458 or C-error lines.
5. Editor test run 2 (EXECUTED, exit 0): editor log work/unreal_logs/shots/test_t008_sw_menu_tidy_test_20261227T125847Z/editor.log (the work/unreal_logs/test_..._125847Z.log file is empty); rows in work/unreal_logs/shots/test_t008_sw_menu_tidy_test_20261227T125847Z/t008_sw_menu_tidy_test_results.txt. PASS: S0 start (save page, 445 saves), S2 pause tabs, S4 Pack & Equipment, S5 creation, S5b Back on creation goes to save. Pictures read: s0_start, s2_pause_tabs, s3_save_page, s4_pack_page, s5_creation_race_line, s5b_after_back_to_save (all in Saved/Screenshots/T008/). The Saved/.../t008_sw_menu_tidy_test_results.txt copy is from run 1; use the shots-folder copy.
6. Save & Load click: harness rejected it (shorter match); the page was already Save & Load, so the picture is from the start state. INFO, not a failure.
7. Editor log: one warning, "TSR 16-bit VALU is disabled on NVIDIA... drivers older than 610.00" (driver note, not from this change). No new errors.
8. NOT RUN: 1280 x 720 window check; Back with no saves and no hero (hidden; needs a disk without saves, which must not be deleted); Back with an active hero (start_hero writes saves); Escape on creation; Resume guard and sw-preview-5 left untouched.
9. Test script: Tests/t008_sw_menu_tidy_test.py (mine). No "tested" claim: QA tests.
10. Ledger: agent_design/tests/run_ledger.csv, label prefix T008.

OUTPUTS: work/T008/software_report_sw-menu-tidy-1.md; Source/DelveDeeperTest/DDMenuCreate.cpp and DDMenu.cpp (game Source, shared); Tests/t008_sw_menu_tidy_test.py; work/unreal_logs/build_20261227T124527Z.log; work/unreal_logs/test_t008_sw_menu_tidy_test_20261227T125847Z.log; work/unreal_logs/shots/test_t008_sw_menu_tidy_test_20261227T125847Z/ (results and pictures).

ISSUES:
- Design question (team decides, see FACT-FINDERS line in the final reply): with no game and no hero, Back is hidden. Leave it out, or ask "quit to desktop?"
- Escape on the creation page: not checked.
