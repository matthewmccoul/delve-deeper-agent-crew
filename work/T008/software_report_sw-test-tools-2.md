piece: test-tools | task T008 | label T008-sw-test-tools-2 | author development-software-engineer | STATUS: built
1. Mends (STATIC, code): (1) dd.click no-match diagnostic walks only widgets under the game viewport (DDTestInput.cpp); (2) dd_moves.py on_page / new_on_page: sentence on the page now and not before the press; (3) part match with 2+ buttons clicks the first and logs a Warning naming all; refuses only when the dd.click text contains the word `strict`; (4) DDGameStore_Play.cpp HealCharacter and UseItem refuse bDead characters; ReviveCharacter unchanged.
2. EXECUTED build: Succeeded, EXIT=0, log work/unreal_logs/build_20261227T152459Z.log.
3. EXECUTED run t008_qa_menu_4_test: log work/unreal_logs/test_t008_qa_menu_4_test_20261227T152718Z.log; results work/unreal_logs/shots/test_t008_qa_menu_4_test_20261227T152718Z/t008_qa_menu_4_results.txt. 122 PASS, 1 FAIL (before: 117 PASS, 3 FAIL).
4. E1 PASS: "No Game is loaded; nothing to back up." is new on the page after Yes. E2 FAIL, as expected: its test-target sentence "debugSAVE failed: no game is loaded." does not appear; the game shows no on-screen debugSAVE message. Left as is.
5. New rows X1-X3 PASS: apply_death gives hp 0, dead; heal_character(10) returns 0, still dead; bring_body_home then revive_character gives hp 12, alive. Revival used the game's ReviveCharacter call; the healer's paid revival screen is NOT RUN.
6. D5 hp now PASS (failed before); T and M "page says why" PASS. Not attributed to these mends.
7. Editor log (this run's tail): 3 warnings: D3D12 TSR 16-bit VALU (driver, environment); DDEVENT minimap footprint overlaps at 5,2 and 6,4 (map data). No errors from this run.
8. NOT RUN: strict refusal and the loud part-match line (no row asks for them; log not checked for them); healer revival UI; anything visual (walls at testing height, not judged).
9. Shared Saved/Logs/DelveDeeperTest.log holds lines after this run ended (15.33.22-15.33.45, another session), including engine self-test "Error test:" lines; not game errors, not read as this run's.
10. ISSUES: E2 is a test target the game does not show; owner Producer/QA to decide whether to keep it. Rest: none.
