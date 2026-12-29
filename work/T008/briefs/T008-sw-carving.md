piece: puzzle
A short job: let the hero read the carving in the foreman's office. The rest of the storeroom puzzle works. It opened the door and held through a save and a load at 5:22 PM Eastern.

Read first: the Critical Thinking Pipeline's report, `work/T008/fact_finding/sw-puzzle.1-ctp.md`, and the Development Systems Analyst's answer on it, the reply of `T008-inquiry-systems-sw-puzzle-1` (in `agent_design/tests/logs/`). The Producer's own finding, to be tested and not trusted:

- The test row says "looks at none" at 10 of the 12 places. If the carving had lost to something else, that thing would be named. So one of the four gates turns the carving away, and reach, height and prompt all pass by the numbers. That leaves `DDTargetInSight`.
- The probe in `Tests/storeroom_puzzle_test.py` (lines 134 to 158) prints "hit nothing" and beside it a HitResult. In Unreal's Python, `line_trace_single` gives back None when nothing is hit. So the ray probably did hit something, and the script could not read what.
- The carving's press-E spot is an unseen cube at (3760, 1262, 80). The aim point is its middle, raised to 105. The carving that you see is another actor, `foreman_office_carving_3`: a solid slab 200 wide, 20 thick and 160 high at the same place. A ray to a point inside that slab meets the slab first, and the slab is not the target and is not attached to it. So the game says "not in sight".
- The three levers have the same kind of unseen cube, inside models 30 by 30 by 120. The trace is "complex", so it uses the real shape, and a ray can pass beside a thin lever.

**What the Development Systems Analyst says against it:** the probe is blind, so its "hit nothing" proves nothing either way. The levers are solid pieces too, and they work. A wider sight test could let a hero use something through a door or past a wall. So look first, and change the game after.

1. **Look.** Mend the probe in the test so that it names what it hits. `Tests/t006_qa_dungeon_test.py`, lines 155 to 182, shows how to read a HitResult (`to_tuple()`, or `break_hit_result`). Use the game's own eye, its aim point (the middle, raised to 25 cm above the root) and `trace_complex=True`. From two places in front of the carving, and from two in front of one lever, write one row each with what the ray hits. Write a row too for each other thing in reach, with its angle, and which one wins. This is one run, with no change to the game.
2. **Mend what the run shows, as narrowly as you can.** If the slab that the hero sees is in the way of its own unseen spot, let the game treat that one piece as part of the target, the way a door marker already points to its door in `DDSightTargetOf`. Do that before you think of making the sight test wider for everything. A wall or a shut door must still stop the hero. If something else is the cause, mend that.
3. **Play it once:** read the carving, the three levers in the right order, and the storeroom open. Take one picture with the carving's words on the screen, `carving_read.png`.

It builds, EXIT=0. Report: `work/T008/software_report_sw-carving.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
