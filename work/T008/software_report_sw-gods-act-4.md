version: 1 | task: T008 | piece: sw-gods-act-4 (watchers) | author: development-software-engineer
status: needs-revision (four fixes built; the test passed the removal check but did not show a downward shift)
inputs read: work/T008/briefs/T008-sw-gods-act-4.md; work/T008/software_report_sw-gods-act-3.md; work/T008/design/decisions-gods-act-2.md; work/T008/design/gods-act-rules.md; work/T008/design/gods_act.json; work/T008/fact_finding/sw-gods-act-2.2-squad.md
evidence: EXECUTED (build and one editor run) and STATIC (code read, floor map grep)

1. Fixes (code in the game project `Source/DelveDeeperTest/`)
- O-5 (DDWatchers.cpp, ApplyAct check fallback): `checks[(Day / 4 + god_index) % 3]`, god_good 0, god_neutral 1, god_evil 2. STATIC.
- O-3 (DDGameStore_World.cpp, AdvanceDay): every hero's placed creatures are cleared at the day advance, not only the active hero's. STATIC; in-game only partly shown (see 3).
- O-4 (DDGameStore_World.cpp, DungeonRest): the active hero's position is refreshed from the live pawn before the rest is recorded. STATIC.
- O-6 (DDGameStore_World.cpp, BuildSpotAreas): `placed_<god>_<node>` ids get the room's area, so a kill counts toward local encounter rates. STATIC: all six nodes have an area in floor1_map_16.json (grep).

2. Build: EXECUTED. `work/unreal_logs/build_20261227T112344Z.log` (Compile DDGameStore_World.cpp, DDWatchers.cpp; Result: Succeeded; no C4458 or warnings). Rebuild `build_20261227T112408Z.log`: Target is up to date, Succeeded.

3. Test: EXECUTED, `Tests/t008_gods_act_4_test.py`, one run. Results: `Saved/Screenshots/T008/t008_gods_act_4_test_results.txt`; test log `work/unreal_logs/test_t008_gods_act_4_test_20261227T112925Z.log`; screenshots `work/unreal_logs/shots/test_t008_gods_act_4_test_20261227T112925Z/`.
- Removal of a living creature: PASS. Quill at 10 placed `placed_god_neutral_ore_lift` (rest 1, log `DDEVENT god_act god_neutral place_enemy: place_enemy at ore_lift`); it was not attacked; after the next rest the spot was gone.
- Shift: NOT FULLY SHOWN. The row reads "score 10: loot +0 check None +0 stat None +0 | score 90: loot +0 check searching +1 stat None +0". The test's own rule (values differ) passed it, but that overstates it: the score-10 act was place_enemy, not the same kind of act, loot did not move, and no downward shift was seen. The row should not be read as a pass for "down and up".
- Not shown in the game numbers: haggle/negotiation chance and drop chance (computed in code, not printed).

4. NOT RUN: drop/loot bias rolls in game; hero resting inside a placed creature's room; take-next in game; placed spot area in play (STATIC only); byte equality of the gods_act.json copies (cmp/wc blocked by the sandbox); a same-act comparison at scores 10 and 90.

5. Editor log (`python3 -I orchestration/editor_log.py` output, this run): new warnings are "DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)" and "6,4 (smelter_hall, puzzle_controls_site)" (minimap, not touched by these fixes; not checked further), plus a CharacterMovement max-iterations warning (x2). The D3D12 TSR warning is environmental.

6. Screenshot note: `unreal_shot.sh gods4_running` ran while another run's editor window was up; its PNG went into `shots/test_t008_qa_ambush_1_test_20261227T112621Z/`. It is not evidence for this run and was not used.

ISSUES:
- Producer / Systems Designer: O-5 spec conflict. `gods-act-rules.md` line 78 still says `(Day / 3) % 3`; line 33 and `gods_act.json` say Day/4. Code follows Day/4 (Producer confirmed). Owner: Systems Designer to correct line 78.
- Software Engineer: stand-in target in DDWatchersAll.cpp (~184) and stand-in judge (~430–443) still use Day/N, not the spec's Day/4. Not in this brief's scope; flag for the next job.
- Numbering collision: D-5 and D-6 in decisions-gods-act-2 vs the brief's "D-6" for the hero-node skip. Owner: Producer.
- Test design (this piece): the shift check needs two acts of the same kind at 10 and 90 (or a score where the act at 10 is a bias act). Owner: Software Engineer, next brief.
- Ledger: no rows with label prefix `T008-sw-gods-act-4` in `agent_design/tests/run_ledger.csv` at the time of writing. Owner: Producer / launcher.
- Byte equality of gods_act.json copies: unconfirmed (cmp/wc blocked). Owner: Software Engineer.
- FACT-FINDERS: Systems Designer - how a god at a low score should show a downward change in game (loot bias, check bonus, or stat penalty), so the test can show "down" as well as "up" when the first act at 10 is place_enemy; and whether the sign of a negative check bonus should show in the log. Why: the brief's verification needs both directions.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-gods-act-4.md; Tests/t008_gods_act_4_test.py; Source/DelveDeeperTest/DDWatchers.cpp (O-5); Source/DelveDeeperTest/DDGameStore_World.cpp (O-3, O-4, O-6); Saved/Screenshots/T008/t008_gods_act_4_test_results.txt; work/unreal_logs/build_20261227T112344Z.log; work/unreal_logs/test_t008_gods_act_4_test_20261227T112925Z.log
ISSUES: see the list above (Producer, Systems Designer, Software Engineer)
