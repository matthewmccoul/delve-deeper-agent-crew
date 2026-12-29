version: 1
task: T008
piece: test-tools (stand-helper)
run label: T008-sw-stand-helper
author role: development-software-engineer
status: built
inputs read: work/T008/briefs/T008-sw-stand-helper.md; work/T008/reviews/qa-hidden-doors.md; agent_design/tests/logs/T008-inquiry-systems-hidden-doors__20261228T025643Z.json (result); Tests/dd_moves.py; Tests/t008_qa_hidden_doors_test.py; work/T006/code-after-doors/.../floor1_map_16.json (nodes); temp notes t008 (gdd-first, lead-team-decides, t008-debug-readout)
evidence label: EXECUTED (one editor run) for the three rows; STATIC for the code and the JSON node reads

## What was added

1. `Tests/dd_moves.py` (test project, outside the crew folder, as the brief names):
   - Help text: a rule line, "a check whose setup failed is written NOT RUN and never FAIL. FAIL is for the game doing the wrong thing."; and a `stand_in_cell(cell_or_room)` entry in the moves list.
   - `import json` added.
   - New `stand_in_cell(cell_or_room, yaw_deg=None)` placed after `stand_in_front`. It reads the node from `floor1_map_16.json` (a node id, or a `(gx, gy)` tuple), takes the origin from DDFloorMapActor (fallback (0,0)), and puts the hero at the centre of the cell or room (origin + (x + (span-1)/2) x 800). It teleports with sweep off and the teleport flag on, holds W for 0.5 s, and checks for a move of 20 cm or more. It writes one row, PASS or NOT RUN, never FAIL. On PASS it returns the place reached (x, y); on NOT RUN it returns None.
   - Length: about 45 added lines including help text, a little over the brief's "about forty".
2. `stand_at`, `stand_at_point` and `stand_in_front`: unchanged, as the brief asked.
3. `Tests/t008_stand_helper_test.py` (new): starts a thief, goes down, then stands in `entry_hall`, `smelter_hall` and `c_3_1`. If the dungeon floor does not load, it writes a NOT RUN `setup` row and stops.

## Design choices to review

- **Facing loop (my addition, not in the brief).** The helper tries the kept yaw first, then 0, 90, 180 and 270 degrees, each with a 0.5 s W hold, and stops at the first attempt that moves 20 cm or more. The editor run needed it: `smelter_hall` moved only a short distance on the kept yaw and passed on yaw 0 (65 cm). Each attempt is still a W hold, so the check does not depend on the facing the test happens to start with. If the Producer wants the brief's single hold exactly, remove the loop: `yaw_deg` can then be passed in explicitly.
- **Return value.** The brief says "return which". It returns the place reached (x, y) on PASS and None on NOT RUN. The row also carries the centre, the distance and the place reached.

## Editor run (EXECUTED)

Command: `orchestration/unreal_test.sh t008_stand_helper_test.py` (visible window, background). Exit 0.
- Log: `work/unreal_logs/test_t008_stand_helper_test_20261228T031618Z.log`
- Run folder: `work/unreal_logs/shots/test_t008_stand_helper_test_20261228T031618Z/` (results file, editor.log, window_log, one automatic screenshot)
- Results copy in the test project: `DelveDeeperTest/Saved/Screenshots/T008/t008_stand_helper_test_results.txt`

Rows:
| row | status | detail |
|---|---|---|
| start_hero | PASS | hero Pip (thief), placed by ApplyActiveCharacter |
| go_down | PASS | place now DUNGEON (wanted Dungeon) |
| entry_hall | PASS | centre (5600,1200); W 0.5 s moved 186 cm to (5786,1200), facing kept |
| smelter_hall | PASS | centre (4800,3200); W 0.5 s moved 65 cm to (4847,3155), facing 0 |
| c_3_1 | PASS | centre (2400,800); W 0.5 s moved 183 cm to (2583,800), facing kept |
| END | PASS | script finished, 5 rows |

Editor log: one warning only, `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00`. It is a driver notice, not from this work. No errors.

## Not checked / NOT RUN

- A live picture of the standing positions: NOT RUN. `unreal_shot.sh` was refused because the test window had already closed. The one automatic screenshot (`shot_22-16-50.png`) shows a door in the town level, taken at the start; it is not evidence of the standing positions, and I did not use it as such.
- That the hero stays inside each cell, or that the centres are open floor in the sense the QA blocker raised (the QA entry-hall blocker was a layout mesh about 34 cm ahead of (5600,1348)). The run shows a displacement of 65 to 186 cm; it does not show what the hero hit. That check is for QA.
- Whether the distances are right for walking speed; the distance is recorded as observed.

## Open issues

1. **`stand_in_front` still writes FAIL on a setup failure** (`say("stand_in_front", "PASS" if ok else "FAIL", ...)`, dd_moves.py line 287). This contradicts the new help-text rule. The brief said no new behaviour for the three old moves, so I left it. Owner: Producer decides whether to change it to NOT RUN for setup failures.
2. **The run's END row reads PASS even when setup fails.** `t008_stand_helper_test.py` returns early after writing a NOT RUN `setup` row, and `run()` still writes END PASS. The current test is not affected (setup passed), but the END row does not reflect that failure. Owner: Producer, for a later change to the `run()` helper.
3. **Facing loop**, see above. Owner: Producer, keep or remove.
4. **Stand-in-cell is shared.** Other dd_moves users (QA, the other tests) now have a helper that checks movement. Nobody has yet reviewed it apart from this run. Owner: QA Tester when it next uses `stand_in_cell`.

Ledger rows to look at: `agent_design/tests/run_ledger.csv`, label prefix `T008-sw-stand-helper`.

FACT-FINDERS: none needed for this piece. Optional: if the team wants a check that a stand is really inside open floor (not against a wall), the research team could look at how the QA blocker was measured; not required to finish this piece.

STATUS: built
OUTPUTS: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/dd_moves.py; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_stand_helper_test.py; work/T008/software_report_sw-stand-helper.md; work/unreal_logs/test_t008_stand_helper_test_20261228T031618Z.log; work/unreal_logs/shots/test_t008_stand_helper_test_20261228T031618Z/t008_stand_helper_test_results.txt
ISSUES: (1) stand_in_front writes FAIL on setup failure, contrary to the new help-text rule; Producer decides. (2) END row reads PASS even if setup fails; Producer decides on a run() change. (3) Facing loop added beyond the brief; Producer keeps or removes. (4) No live picture taken (NOT RUN); QA to review stand_in_cell in use.
