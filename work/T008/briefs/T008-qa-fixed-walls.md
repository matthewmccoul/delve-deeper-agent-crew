piece: fixed-walls

The walls, floors and ceilings of the dungeon are now fixed in place and share 126 shapes (`dd.Walls.Fixed`, which is 1 by itself, so set nothing). It was measured and it is faster, but nobody has played against the new walls. Test these four things in ONE editor run, with one new script, `Tests/t008_qa_fixed_walls_test.py` in `C:\src\a8_freeform_unreal\DelveDeeperTest`:

1. A plain door opens when the hero looks at it and presses E, and the hero can walk through the opening into the next room.
2. The hero walks at a plain wall for 3 seconds and is stopped by it: he doesn't end up on the other side. Try three walls in different rooms, one of them right beside a doorway.
3. The hidden door e09 looks like wall before it is found, the hero can't walk through it, and after it is found (Unlock spell or search) it opens and he can walk through.
4. The hero walks ten seconds through two rooms and never falls through the floor.

Take one picture each of a plain wall, the open door and the found hidden door. The walls must show stone, not a checker pattern.

Work from what is there: `Tests/dd_moves.py` has the moves (`start_hero`, `find_door`, `open_door`, `stand_in_front`, `key`, `shot`), and `Tests/t008_qa_secret_magic_test.py` already finds e09. A teleport to a starting place is fine and is logged; the walking itself must be real key presses.

Run it with `orchestration/unreal_test.sh`. A game package may be building when you start: the test waits its turn by itself, so give it time. Read the editor log it prints for new warnings and errors. Change no game code. If something fails, say what you saw and stop: the Producer sends it to the maker. If the script itself is at fault, mend it and run once more.

Background: `work/T008/software_report_sw-fixed-walls.md`. Results to `work/T008/reviews/qa-fixed-walls.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 3600 seconds. End with STATUS, OUTPUTS, ISSUES, and one line `REVIEW: approve` or `REVIEW: reject - <why>`.
