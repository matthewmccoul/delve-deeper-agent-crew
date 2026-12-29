piece: dragon

What the lead wanted: a new dragon standing beside the dungeon entrance, out of the way of the arch, who tells a knock-knock joke one line per E press (dragon "Knock knock", player "Who's there?", dragon setup, player "<setup> who?", dragon punchline), and then, about 2 seconds after the punchline, breathes see-through (35% opacity) fire up into the air.

Use the hands, `python3 -I orchestration/hands.py` (its top says how). If the hands won't start, use `Tests/walk_up_test.py` with walk_up.json: who dragon, stand 250, back 700, press E five times, seconds 8, gif true.

Orders, roughly (change them as you need to get the view):
1. `start`
2. `go to dragon 900` - the whole dragon and the dungeon arch in one view. If the arch isn't in the view, turn until both are.
3. `go to dragon 250`
4. `press E` four times, one order each (picture after each, so I can read each line).
5. Last order in ONE go: `press E, back 2, look up 25, wait 5` - the punchline, then step back and look up so the fire in the air is in view while it happens. If the fire is still going at the end, `wait 3` once more.
6. `stop` (makes the GIF, prints new errors).

Show me, by path: the picture with dragon and arch together; the picture after each E, with the words on screen; the picture(s) where the fire is in the air; the GIF; and any new errors from the log. Don't measure anything; just tell me in a few plain words what you saw in each picture.
