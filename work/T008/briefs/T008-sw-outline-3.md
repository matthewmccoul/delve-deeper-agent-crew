piece: target-outline
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. A thin amber line should mark the one thing E would use: a person, a chest, a door, a found trap. It showed once, round a town door, at 1:09 PM. It did not show round Hobb, a chest or a mine door in the 1:46 PM run.

The two reports before you: `work/T008/software_report_sw-outline-2.md`, and the Systems Analyst's answer to that engineer's question, `work/T008/fact_finding/sw-outline-2.1-analyst.md`. Read the answer before you start.

What the Producer saw in the code (`DDDemoHUD.cpp`, about lines 504 to 545). Take it as a lead to try and not as proven:
- The frame is drawn only when all eight corners of the target's box are in front of the camera, and the box is made from every part that can collide, or from every part when none does. A part that is there only to notice the hero, or a name sign, can make that box reach behind the hero, and then nothing is drawn. Try the box of the visible meshes alone.
- The corners are placed with the player's screen, and the bars are drawn on the HUD's canvas. In a picture of another shape the two don't agree: at 1:26 PM the frame stood to the left of the chest. The HUD's own `Project()` uses the canvas.
- When a corner is behind the hero, clip the frame at the edge of the screen and still draw it closed.

The test (`Tests/dd_outline.py`): at the door it had the chest in focus, and at "none" it had the door, so those two stands are wrong. Turn the hero to face the thing itself. The pictures of the game window that the runner takes count as much as the test's own.

Make your first run the measuring run in part (a) of the Analyst's answer. In the test, a wrong thing in focus is a FAIL and not a note (settled by the Producer). Two or three runs are fine. A run gives the editor back a few seconds after it ends now. Settled already: a creature standing between the hero and the target blocks the line, and a plate behind a wall can't be disarmed.

Tests and builds go only through `orchestration/unreal_build.sh` and `orchestration/unreal_test.sh`. Report: `work/T008/software_report_sw-outline-3.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
