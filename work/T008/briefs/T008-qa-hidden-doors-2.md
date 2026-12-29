piece: hidden-door

This is the second half of your check of the hidden doors. Your first half stands and is not done again: all six start hidden, Unlock finds them, E opens them, and found and not found both live through a save and a load (`work/T008/reviews/qa-hidden-doors.md`). Your script put the hero into the wall, so these are still owed. Use the same script, `Tests/t008_qa_hidden_doors_test.py`, with the standing mended, and drop the parts that passed.

**Mend the standing.** Put the hero first in the open middle of the room or corridor on that side (the cell's centre, from the map the game loads; a cell is 800 cm across), and check that they can move: hold W for half a second and read the place. Then turn to face the door. Take the picture from where they stand, 250 cm or more from the door if the space allows. If the hero can't move, write NOT RUN for that row and go on; do not judge the door from it.

1. **Before it is found**, for e54, e57, e131, e133 and e148 from both sides, and for e09 from `new_room`: one picture with a torch lit. Is it plain wall, with no frame, hole, gap or stone standing out? Then hold W at it: it must stop the hero.
2. **After it is found and opened** (the game's Unlock, topped up as before): one picture, then hold W and walk through to the other side.
3. If a view is still black from the open middle with a torch lit, say which, and which lights are near.
4. **The entry hall.** In three walks the hero stopped at world (5600, 1348). The reader squad could not say what is there (`work/T008/fact_finding/sw-hidden-door-look-2.2-squad.md`). Stand there, take one picture facing the way they walked, and name the actor in front with a line trace. If it is the hall's far wall or a closed door, say so, and that question is closed.

One run. If your own script puts the hero wrong again, mend it and run once more: that is allowed this time. Read the editor log. Write the results as a "Second run" section in `work/T008/reviews/qa-hidden-doors.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 5400 seconds. End with STATUS, OUTPUTS, ISSUES, and one line `REVIEW: approve` or `REVIEW: reject - <why>`. Reject only for something the game does wrong.
