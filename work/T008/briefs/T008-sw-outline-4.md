piece: target-outline
**This job was begun on December 25 and stopped partway at 6:58 PM Eastern, for want of tokens and not for any fault. Its files are on the disk. Before you start, read what the last engineer was doing: `work/T008/packets/stopped_jobs_dec25.md`, under `sw-outline-4`, and the report that this brief names, if it is there.** `NewCharacter` now also wants a race. `dd_moves.call` adds "human" for the older tests.
The amber line, last small job. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, the code is `Source/DelveDeeperTest/DDDemoHUD.cpp`. Start changing it within your first few steps.

The Producer ran `dd_outline.py` at 5:38 PM Eastern on December 25 with the newest build. The run's own log is `work/unreal_logs/shots/test_dd_outline_20261225T223759Z/editor.log` (the lines with `DDOUTLINE`). What it says:

1. **Hobb still has no line, because his box has no size.** `box=[X=-420 Y=4040 Z=0 .. X=-420 Y=4040 Z=0]`: both corners are the spot where he stands. So `DDOutlineBounds` finds no part of him that has a size. His body may hang on another actor or on parts that are skipped. Find what draws a talker and use the box of that. When a box still comes out smaller than 20 cm any way, use a person's size at that spot instead: 60 cm wide and deep, 180 cm high. Creatures are not outlined, so this is for talkers only.
2. **The door's line takes in some wall.** Its box is 200 by 40 by 240 cm, which is the whole piece the door hangs in. Use the leaf alone, if the leaf is a part of its own.
3. **The chest is right.** At 150 cm the hero looks over it, and the box lies below the picture (726 to 1232 on a screen 720 high). In `Tests/dd_outline.py`, look down at the chest, as a player would.
4. The two screen sizes in the log are the editor's window before and after it is made large. The line is worked out anew for each, so leave that alone.

Then remove the `DDOUTLINE` log line, run the test once, and look at the four pictures. The Development Systems Analyst was asked about this too: `work/T008/fact_finding/sw-outline-3.1-analyst.md`, if it is there.

It builds, EXIT=0. Report: `work/T008/software_report_sw-outline-4.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
