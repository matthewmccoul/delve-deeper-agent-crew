piece: dragon

What the lead wanted: a dragon by the dungeon entrance tells a knock-knock joke, one line per E press, and about 2 seconds after the punchline breathes see-through fire up into the air.

Play it once with the hands (`orchestration/hands.py`), the way a player would. Don't walk during the joke.

1. `python3 -I orchestration/hands.py start`
2. `python3 -I orchestration/hands.py do "go to dragon 250"` (E must reach; it reaches 280). Check the screen says "E Talk to Dragon". If not, step closer and try again.
3. Four orders, one at a time: `do "press E"` four times. After each, note the line said. The fourth should be "... who?" from the player.
4. The fifth E, the look up and the wait in ONE order: `do "press E, look up 35, wait 4"`.
5. One more order to see the rest: `do "wait 3"`.
6. If his head and the air above it were cut off from where you stood, say so, and what was in view instead. Don't redo the joke.
7. `python3 -I orchestration/hands.py stop`

Show me: the path of every picture and film frame from steps 4 and 5, and name the frames where you see fire or flame above his head (orange, red, see-through, anything like it). Say plainly if you see none. Also the folder of the run, the GIF, and any new errors `stop` printed. Don't measure anything, and give no pass or fail.
