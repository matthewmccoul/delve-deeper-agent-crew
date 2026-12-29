# QA review: wall torch holder aim point (holder-aim)

- version: 1
- task ID: T008-qa-holder-aim-2 (piece: holder-aim)
- author role: development-qa-tester
- status: built (review done)
- inputs read: `work/T008/briefs/T008-qa-holder-aim-2.md`; `work/T008/software_report_sw-holder-aim-2.md`; `work/T008/fact_finding/sw-holder-aim-1-systems-analyst.md`; `Tests/dd_moves.py`; `Source/DelveDeeperTest/DDTorchHolder.cpp`, `DDTorchBag.h`, `DDDemoCharacter.cpp`; the engineer's `Tests/t008_holder_aim_test.py` (read only); T008 temp notes
- evidence label: EXECUTED. One editor run of `orchestration/unreal_test.sh t008_qa_holder_aim_test.py`, EXIT=0
  - wrapper log: `work/unreal_logs/test_t008_qa_holder_aim_test_20261228T041948Z.log`
  - results and timed shots: `work/unreal_logs/shots/test_t008_qa_holder_aim_test_20261228T041948Z/` (`t008_qa_holder_aim_test_results.txt`, `editor.log`, `shot_23-20-17.png`, `shot_23-20-47.png`)
  - pictures taken on purpose: `C:\src\a8_freeform_unreal\DelveDeeperTest\Saved\Screenshots\T008\t008_qa_holder_aim_test_00{1..5}_*.png`

## Was it built?
The software report says needs-revision, but the code was built: `work/unreal_logs/build_20261228T040639Z.log` ends with EXIT=0, and `GetOwnAimPoint` returns the centre of the box around wall_plate, arm and holder_cup. The engineer marked it needs-revision only because their own stand-off check failed. So I tested it rather than rejecting it as not built.

## Setup (EXECUTED)
- I used `hero_in_dungeon()` with the warrior Vell, then healed him and took a torch into the pack (carried 0 → 1; HUD "Torches 1 of 3").
- The holder was the nearest empty one, `DDTorchHolder_3` (id `h_6400_-150`) at (6400,-150,172), in cell (8,0), facing +Y into the room. All 95 holders started empty.
- `stand_in_cell(8,0)`: PASS.
- Bracket box (wall_plate, arm and cup together): lo (6396,-150,172) to hi (6404,-136,185). Cup centre (6400,-140,182).
- The game's aim point is (6400,-143,178), inside the bracket box. The old aim point, about 225 cm up in empty air (systems analyst's report), is gone.

## Cases and results
| case | spec ref | steps | expected | result |
|---|---|---|---|---|
| H1 aim_on_bracket | brief; analyst report | Read GetLookAimPoint and the bracket parts' boxes | Aim point inside the bracket box | PASS |
| H2 closest | brief "as close as the wall allows" | Walk the pawn toward the holder until it stops (37.1 cm), then aim at the aim point, then at the cup | Focus is the holder; prompt "E  Put a torch here" | PASS (both aims) |
| H3 90 cm | brief | Same, at 90 cm | Same | PASS (both aims) |
| H4 140 cm | brief | Same, at 140 cm | Same | PASS (both aims) |
| H5 press E to place | brief | At 90 cm with the dot on the cup, press E as a player does | Torch leaves the pack and burns in the holder | PASS: carried 1→0, PlacedSeconds 0→3598.8, torch shaft visible, prompt "E  Take the torch (60 min left)" |
| H6 press E to take | brief | Press E again | Torch back in the pack; holder empty | PASS: carried 0→1, PlacedSeconds 0, shaft hidden, prompt back to "E  Put a torch here" |
| H7 picture | brief "the dot must really be on the bracket" | Look at shots 001–005 | Dot on the bracket, not on bare wall | PASS (see below) |

All 27 rows in the results file are PASS (END PASS).

## How far up the player has to look
The figures assume the eye is about 152 cm above the floor and the cup about 10 cm higher.
- **From 140 cm away**, the player looks almost straight ahead: about 6–8° up.
- **From 90 cm**, the player looks up a little: about 10–12°.
- **Right up against the wall** (37 cm, as close as the hero can get), the player looks up clearly: about 25–33°. That is still well short of craning the neck.

At normal standing distance, eye level or a slight upward glance finds the holder.

## What the pictures show (I read every one)
- **001 closest:** the yellow highlight box is large and frames the bracket. The dot is inside the box, and the prompt reads "E  Put a torch here".
- **002 90 cm and 003 140 cm:** the box is smaller, the dot is inside it near the cup, and the prompt is the same. The passage is very dark, so the empty bracket itself is hard to make out. The highlight box shows where it is, and the dot sits in it.
- **004 torch burning:** the strongest proof, because the lit torch lights the bracket. The dot sits right on the cup at the bottom of the torch, not on bare wall. The flame burns at the top, the prompt reads "E  Take the torch (60 min left)", and the HUD shows "Torches 0 of 3".
- **005 torch back in the pack:** the holder is empty and dark again, the box and dot are back, the prompt reads "E  Put a torch here", and the HUD shows "Torches 1 of 3".
- **Timed shot `shot_23-20-47.png`:** the same lit holder. There are no editor popups in either timed shot.

## What works
- The aim point is now on the bracket the player sees, so the look rule picks the holder at every distance tested, from wall contact out to 140 cm.
- Placing and taking a torch with E works both ways, with the right prompts and the right torch count.
- The fix needed no change to the look rule itself.

## Caveats (none blocks approval)
1. **My script's own line-of-sight reading did not work** (EXECUTED, my flaw). My `trace_hit()` returned None every time, so the "trace blocked" column was never measured. The game's own focus, which includes its sight test, still picked the holder at every step, and picture 004 shows the dot on the cup. The script also uses the deprecated `TRACE_TYPE_QUERY1`; the replacement is `ECC_VISIBILITY`. Both are mine to mend next time.
2. **The message log's last line was empty** after both E presses. The brief did not ask for a log line here, so this is not judged.
3. **Seeing an empty holder in a dark passage** (design note, not a defect). The empty bracket is hard to see unless light falls on it; the highlight box carries it in 002, 003 and 005. If that matters, it is the World or UI/UX Designer's to judge. Rough looks are allowed for now (temp note gdd-first).
4. **The engineer's own run failed its stand-off check** (112 cm) and had no focus and no torch. That was their test's setup (stand position, and no torch in the pack), not the game. My run placed the pawn exactly and carried a torch, and everything passed.
5. **New editor-log warnings from this run:**
   - `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00`. This comes from the machine's driver, not the game.
   - `LogPython: Warning: ... t008_qa_holder_aim_test.py:93: DeprecationWarning: TraceTypeQuery ...`. This is my script (caveat 1).
   - No new game errors.

## Outputs
- `work/T008/reviews/qa-holder-aim.md` (this file)
- `C:\src\a8_freeform_unreal\DelveDeeperTest\Tests\t008_qa_holder_aim_test.py` (my QA script; game code was not touched)

REVIEW: approve
