piece: hidden-door

The engineer before you ran out of working room after the smaller half. Their report, with a design and two open questions, is `work/T008/software_report_sw-hidden-door-look.md`: read it first. Your working room is small, so read with searches and line ranges and never a whole long file.

What is wrong: before the secret door e09 is found, its place shows a wooden door frame, set back from the wall, filled with stone in larger blocks (`Saved\Screenshots\T008\t008_qa_fixed_walls_test_003_e09_before_find.png`). The GDD: "Hidden features stay concealed until found."

What must be true: until it is found, the place looks like the plain wall on either side, from both rooms: no frame, flush with the wall face, the same stone at the same size. When it is found, by search or by the Unlock spell, the frame and the door appear as they do now. A found door stays found after a save and a load. Finding, XP, opening, blocking and the map work as before.

A simple way, if it fits: while the door is hidden, hide the frame, and stand one ordinary wall piece in the opening on each room's side, made by the same code as the wall beside it, lined up with that room's own wall face and wide and high enough to cover the frame. On finding it, take the two pieces away and show the frame. Because each piece lines up with its own room's wall, it does not matter if the door stands in a corridor join. The Critical Thinking Pipeline is looking at that question now: its report will be `work/T008/fact_finding/sw-hidden-door-look.1-ctp.md`. Look once whether it is there, and don't wait for it.

First count the secret doors on this floor in the data. If e09 is the only one, make it work for e09 in a way that another could use, and leave the loading of others alone. If there are more, treat them all alike.

The other half is written and not tested: the pieces are now set to Static last (`ddfloor_walls.cpp`, `ddfloor_floors.cpp`, `DDFloorMapActor.cpp`). It is built and tested together with yours.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`. This goes into a finished game: guard anything that is only in the editor. Leave `DDMenu*` and `DDCreatePreview.*` alone. Build. Then run `Tests/t008_qa_fixed_walls_test.py` once with `orchestration/unreal_test.sh`, look at the pictures of e09 before and after, and count the "has to be 'Movable'" lines in the log. If you run short of room, write what is done and what is left, so the next engineer can go on. Report: a "Round 2" section in the same report file. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 5400 seconds. End with STATUS, OUTPUTS and ISSUES.
