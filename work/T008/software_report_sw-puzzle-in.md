v3 | T008 | development-software-engineer | piece: sw-puzzle-in | STATUS: built (puzzle solved in one editor run; not seen working, QA to test)
Inputs read: work/T008/briefs/T008-sw-puzzle-in-3.md; work/T008/software_report_sw-puzzle-in.md (v2, blocked); work/T008/fact_finding/sw-puzzle-in-2.1-research.md; temp notes gdd-first.md, t008-debug-readout.md, t008-giant-chests.md, t008-side-by-side.md, t008-write-once.md, t008-own-report.md; Source/DelveDeeperTest/DDDemoDirector.cpp 405-445; work/unreal_logs/shots/test_storeroom_puzzle_test_20261227T054508Z/ (storeroom_puzzle_results.txt, editor.log, window_log.txt); Saved/Screenshots/T008/carving_read.png and storeroom_open.png (project folder).
Evidence labels: EXECUTED (one editor run, log and results paths below); STATIC (code read for the pick/furnace spawn block); SIMULATED (wall-height reasoning, below).

## What this job was
Run storeroom_puzzle_test.py once more and mend what stops a player solving the puzzle. Bar: in and working, sloppy if needed, no game rule left out.

## What I changed this run
Nothing. I made no source or test edits in this session. The editor target was rebuilt first (`orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T054346Z.log`, Result Succeeded, EXIT=0) so the run used current source. The source changes in place are the earlier runs' (listed in v2): the carving marker tag in DDDemoDirector.cpp ~417-424, the `DDSightPiece:` rule in DDDemoInteractable.cpp ~67-84, and the test mirror in Tests/storeroom_puzzle_test.py.

## Result of the run (EXECUTED: `test_storeroom_puzzle_test_20261227T054508Z`, EXIT=0)
Results: `work/unreal_logs/shots/test_storeroom_puzzle_test_20261227T054508Z/storeroom_puzzle_results.txt`. The wrapper log `work/unreal_logs/test_storeroom_puzzle_test_20261227T054508Z.log` is 0 bytes, so the record is the editor log copy in the shots folder, `editor.log`, plus the results file.

All 36 rows PASS: start_hero, go_down, objects (4 of 4), puzzle_loaded, read_carving, pick_rack_first, furnace_wrong (resets progress to empty), wrong_order_resets, read_carving_again, pick_rack_solve, ore_cart_solve, furnace_solve (state solved, door_open=True), solve_opens_e08, stand_in_front, storeroom_open picture, save_game 1, load_game 1, save_load_holds (progress and door state kept across save and load), END.

go_down is not a false pass this time. The game reports place DUNGEON (not the harness). The editor log agrees:
- 05.45.54.244 "ADDSceneDoorway: leaving to 'dungeon'."
- 05.45.54.847 "LoadMap: /Game/Maps/DemoLevel"
- 05.45.54.969 "Bringing World /Game/Maps/UEDPIE_0_DemoLevel.DemoLevel up for play"
- 05.46.32.586 DemoLevel world torn down at the end, after the puzzle steps.

This is the case the v2 run lacked (its TownLevel was torn down and no DemoLevel came up). The cause of that earlier failure is still not found. See ISSUES.

Pictures (checked by eye, EXECUTED): `carving_read.png` shows the "E  Read the carving" prompt on the carved panel at a readable size. `storeroom_open.png` shows the storeroom door open after the solve, the "Storeroom puzzle: solved, door: open (via puzzle), progress: ctl_pick > ctl_cart > ctl_furnace" line and the XP line "puzzle_solve XP, given once". Debug notes and the Quest line were not judged (temp note t008-debug-readout.md).

## Checks on the sight and focus rules (EXECUTED, mirror in the test; prompts come from the game)
- Carving, bearing 0 and 180: the first sight hit is the tagged layout slab `foreman_office_carving_3` (DDSceneLayout_0 StaticMeshComponent_6), 50 cm in front of the carving marker. So the tag is on the Mesh branch at runtime, which closes the v2 assumption. Nothing else is hit first.
- Focus contest at bearing 0: door e19 is outside the 35-degree cone (angle 145), so it does not win the focus. Closed.
- Pick rack: clear sight; the e07 and e08 doors block the other looks, as they should.

## Walls (SIMULATED)
Rules are judged at full reference wall height (410 cm). The 1/8 wall is a test setting only. The carving slab is the wall face itself, so the tagged-piece pass only lets the player see the carving on that face. I did not judge wall height; a short-wall view is not a pass and I did not rely on one.

## Code review of the pick/furnace swap (STATIC)
DDDemoDirector.cpp 426-442: each control is spawned with its own ID, spot and label key: ctl_pick at (4550, 2950, 40), ctl_cart at (4600, 3200, 40), ctl_furnace at (4800, 3200, 40). The prompts in the run ("Use Pick rack", "Use Ore cart", "Use Furnace") match the IDs. No swap found. The v2 open item is closed.

## Not verified (NOT RUN)
- A human player on keyboard and mouse. The harness sends E presses through the game's console key command, not by hand.
- Full-height wall checks: the editor runs with the 1/8 wall. Only the test setting exists; I did not build or test a substitute.
- Polish, a second run, and the walk-through tests (deferred by the lead's note gdd-first.md).
- Ledger row for this run: not checked by me. Label prefix `test_storeroom_puzzle_test_20261227T054508Z` in `agent_design/tests/run_ledger.csv`.

## Build and log notes
- Build `build_20261227T054346Z.log`: 13 actions, Result Succeeded, EXIT=0.
- Editor log warnings from this run (EXECUTED, `editor.log`):
  - LogTemp: Warning: DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site) and at 6,4 (smelter_hall, puzzle_controls_site), at 05.45.58. These are map-cell overlaps in the minimap data. They do not stop the puzzle; they are a layout issue.
  - LogPython: DeprecationWarning, storeroom_puzzle_test.py:191, TraceTypeQuery.TRACE_TYPE_QUERY1 (use ECC_VISIBILITY). Test-side only.
  - LogTemp: "UE::UnifiedErrorTest" error lines at 05.45.42, before any test step. Not from the puzzle; not traced to an owner.
  - LogWindows "Failed to load" DLL lines (aqProf, VtuneApi, WinPixGpuCapturer, Wintab32): profiler and tablet DLLs, not ours.

## Open ISSUES
- Producer: the report path. The brief's output line says `software_report_sw-puzzle-in.md`; the brief's text elsewhere and the temp note t008-own-report.md name other paths. This report is at the output-line path. Owner: Producer.
- Producer: the cause of the earlier 052243Z run ending at the doorway (TownLevel torn down, no DemoLevel). The focus-overlap hypothesis is not supported: this run had the focus step within the same second as the doorway and reached DemoLevel. Whether a person pressed Stop is still unknown. Owner: Producer, with the research answer in work/T008/fact_finding/sw-puzzle-in-2.1-research.md.
- World Designer: minimap footprint overlaps at (5,2) foreman_office / puzzle_clue_site and (6,4) smelter_hall / puzzle_controls_site. Owner: World Designer.
- Development software engineer (next test piece, low priority): change TRACE_TYPE_QUERY1 to ECC_VISIBILITY at Tests/storeroom_puzzle_test.py:191. Owner: development-software-engineer.
- Startup "UE::UnifiedErrorTest" log lines: owner not found. Owner: Producer, to name.
- DDTalker.cpp LabelText / LineKindText rename (clears C4458): owner still not named; not me. The 054346Z build compiled it. Owner: Producer, to name.

STATUS: built
OUTPUTS: work/T008/software_report_sw-puzzle-in.md; run results work/unreal_logs/shots/test_storeroom_puzzle_test_20261227T054508Z/storeroom_puzzle_results.txt; wrapper log work/unreal_logs/test_storeroom_puzzle_test_20261227T054508Z.log (0 bytes); editor log work/unreal_logs/shots/test_storeroom_puzzle_test_20261227T054508Z/editor.log; window log work/unreal_logs/shots/test_storeroom_puzzle_test_20261227T054508Z/window_log.txt; build log work/unreal_logs/build_20261227T054346Z.log; test pictures in the project at Saved/Screenshots/T008/carving_read.png and storeroom_open.png (project folder, may be overwritten by later runs)
ISSUES: Producer (report path; 052243Z end cause; startup UnifiedErrorTest owner; DDTalker.cpp rename owner); World Designer (minimap footprint overlaps); development-software-engineer (TraceTypeQuery deprecation in the test, low priority). No QA claim: QA tests the puzzle.
