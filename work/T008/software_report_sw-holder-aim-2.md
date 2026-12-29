version: 1
task: T008
author: development-software-engineer
piece: holder-aim (brief T008-sw-holder-aim-2)
status: needs-revision
inputs read: work/T008/briefs/T008-sw-holder-aim-2.md; work/T008/fact_finding/sw-holder-aim-1-systems-analyst.md; work/T008/design/look-rules.md; Source/DelveDeeperTest/DDTorchHolder.cpp and .h; DDDemoInteractable.cpp; DDDemoDirector.cpp; Tests/dd_moves.py; Tests/t008_look_qa_test.py; temp_notes for T008
evidence: STATIC (code reading), EXECUTED (build log, editor run logs below). Nothing here is tested; QA tests.

## What changed

1. `Source/DelveDeeperTest/DDTorchHolder.cpp`: `ADDTorchHolder::GetOwnAimPoint` now aims at the centre of the visible bracket (the bounds of HolderPart wall_plate, arm and holder_cup, the first `HolderBracketCount` = 3 parts). The torch parts are not used, so the point is the same lit or unlit. If no bracket part has a mesh, it aims at the actor location (safe fallback) and returns true. The old aim was the flame offset (root + (0,10,53.4)), which is empty air when the torch parts are hidden (STATIC, Systems Analyst Proposal 1). `HolderFlameOffset` is still used by `SetLit`.
2. `Source/DelveDeeperTest/DDTorchHolder.h`: comment only, on the `GetOwnAimPoint` declaration.
3. Shared look rule (11 degree window, 13 degree keep band, reach 170): NOT changed. `DDDemoInteractable.cpp` NOT changed.
4. `Tests/dd_moves.py`: `hero_in_dungeon` mended (it read a stale world and waited 1.5 s). Run in the editor: PASS (see below).
5. `Tests/t008_holder_aim_test.py`: new. Uses `hero_in_dungeon()` and `stand_in_cell()`, then stands 90 cm from an empty holder, logs the game's aim point, focus and prompt, and takes a picture.
   - Run 1 fault: the holder lookup used `"ADDTorchHolder"`. The runtime class name has no `A` prefix. Fixed to `"DDTorchHolder"` (the same form the other tests use). The missing-holder row now lists the classes seen.

## Evidence

- Build (EXECUTED): `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261228T040639Z.log`: Compile DDTorchHolder.cpp, Link, `Result: Succeeded`, EXIT=0, no error lines.
- Editor run 1 (EXECUTED, log `work/unreal_logs/test_t008_holder_aim_test_20261228T040951Z.log`): hero_in_dungeon PASS; holder_aim_setup NOT RUN (class-name fault above). The editor log had 1 warning (unrelated D3D12 TSR notice), no errors.
- Editor run 2 (EXECUTED, log `work/unreal_logs/test_t008_holder_aim_test_20261228T041213Z.log`, shots `work/unreal_logs/shots/test_t008_holder_aim_test_20261228T041213Z/`, results copied there as `t008_holder_aim_test_results.txt`). Editor log: the same single D3D12 warning, no errors. Rows:
  - hero_in_dungeon PASS: hero Vell (warrior) id=c1, map DemoLevel.
  - holder_aim_target INFO: holder DDTorchHolder_15 at (0,2250,172); cell (0,3); offset from cell centre (0,-150).
  - (0, 3) PASS: stand_in_cell placed, centre (0,2400), but "W 0.5 s moved 183 cm to (5783,-2050)". The pawn did NOT end at the cell centre.
  - holder_aim_stand FAIL: pawn 112.4 cm from the holder (horizontal), wanted 90.
  - holder_aim_side INFO: pawn on the holder's forward side (dot 0.64).
  - holder_aim_point INFO: game aim point (0,2257,178), 9 cm from the holder origin. The aim lands on the holder.
  - holder_aim_focus INFO: focus is None.
  - holder_aim_prompt PASS: "A torch would fit here" (empty holder prompt).
  - PIC holder_aim_90 PASS: `Saved/Screenshots/T008/t008_holder_aim_test_001_holder_aim_90.png`.
  - END PASS, 9 rows.

## Open (NOT RUN or unexplained)

- The stand check FAILED (112.4 cm, wanted 90). Likely cause (STATIC, not proven): `stand_in_cell` left the pawn moving (W was held), and `stand_at` teleported it while it still had momentum, so it drifted about 22 cm in the 0.4 s before the check. A settle wait before measuring, or a stop of movement, is the likely fix. Not changed: this would need a third editor run, past the brief's stop limit.
- `stand_in_cell` did not leave the pawn at the cell centre: the row shows it at (5783,-2050), far from (0,2400). Its p0 value is not logged, so the cause is open. The Dec 28 numbers suggest the teleport did not hold for the first 0.3 s. Needs one extra INFO row (pawn position right after the teleport) to settle it.
- The game's focus was None at 112 cm, inside the holder reach of 170. The aim point is on the bracket (9 cm off the origin). The focus may be None only because the pawn was still moving, or because the sight trace is blocked; not proven. QA should check this.
- Cup height and eye height in the model are still unknown (Systems Analyst open items). Not measured.
- The brief's 1/8 wall rule: the short walls are a test setting. The sightline and the bracket check assume full-height walls; none of the short-wall results are used as evidence.

## NOT RUN

- The brief's full check (QA). I did not run a 90 cm pass; the stand row failed and the focus is unexplained.
- Any second editor run: not started (stop limit).

## Ledger

`agent_design/tests/run_ledger.csv`, prefix T008: rows for the build and the two editor runs.

## Next

Producer: send the piece back to the Software Engineer with (a) a settle wait before the 90 cm measurement, (b) an INFO row with the pawn position right after the teleport, then one run. QA then checks focus and prompt.

FACT-FINDERS: systems analyst - Why is the game's focus None for an empty holder 112 cm away (inside reach 170) when the aim point lands 9 cm from the holder origin? Is the sight trace blocked, or is focus only set when the pawn has settled? This matters because the holder-aim fix only works if the focus lands. Also: does `stand_in_cell` keep its position after the teleport (a momentum or capsule issue)?

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-holder-aim-2.md; Source/DelveDeeperTest/DDTorchHolder.cpp; Source/DelveDeeperTest/DDTorchHolder.h; Tests/dd_moves.py; Tests/t008_holder_aim_test.py; work/unreal_logs/test_t008_holder_aim_test_20261228T041213Z.log; work/unreal_logs/shots/test_t008_holder_aim_test_20261228T041213Z/ (t008_holder_aim_test_results.txt and PNG); work/unreal_logs/build_20261228T040639Z.log
ISSUES: (1) Stand check FAILED 112.4 cm vs 90 cm, probably momentum after teleport; fix in test/setup, owner Software Engineer, next run. (2) stand_in_cell left the pawn far from the cell centre; unexplained; owner Software Engineer (extra INFO row). (3) Focus None at 112 cm; owner Systems Analyst / QA. (4) Cup and eye heights unknown; owner Systems Analyst / World Designer. FACT-FINDERS: systems analyst - focus None for an empty holder inside reach (see above).
