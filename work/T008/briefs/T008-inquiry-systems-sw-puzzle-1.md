piece: puzzle
The Critical Thinking Pipeline has reported on the carving that never takes focus: `work/T008/fact_finding/sw-puzzle.1-ctp.md`. Read it, then tell us what to do with it, in plain words and in under 400 words.

The Producer read the code and the test after the report came, and thinks that its first guess (the carving loses to another thing) does not fit. This is what the Producer found. Check it, and say plainly where it is wrong:

- The test row says "looks at none" at 10 of the 12 places. If the carving had lost to something else, that thing would be named. So one of the four gates turns the carving away, and reach, height and prompt all pass by the numbers. That leaves `DDTargetInSight`.
- The probe in `Tests/storeroom_puzzle_test.py` (lines 134 to 158) prints "hit nothing" and beside it a HitResult. In Unreal's Python, `line_trace_single` gives back None when nothing is hit. So the ray probably did hit something, and the script could not read what.
- The carving's press-E spot is an unseen cube at (3760, 1262, 80). The aim point is its middle, raised to 105. The carving that you see is another actor, `foreman_office_carving_3`: a solid slab 200 wide, 20 thick and 160 high at the same place. A ray to a point inside that slab meets the slab first, and the slab is not the target and is not attached to it. So the game says "not in sight".
- The three levers have the same kind of unseen cube, inside models 30 by 30 by 120. The trace is "complex", so it uses the real shape, and a ray can pass beside a thin lever.

The code: `DDDemoInteractable.cpp` lines 18 to 70, `DDDemoCharacter.cpp` lines 630 to 690, and `DDDemoDirector.cpp` lines 410 to 440, in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`. The layout: `Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json`.

The mend that the Producer has in mind: in `DDTargetInSight`, a hit also counts as "in sight" when the place it hits is on or inside the target's own box, made about 25 cm bigger. What else uses that function, and could this let a hero use something through a wall or a shut door?
