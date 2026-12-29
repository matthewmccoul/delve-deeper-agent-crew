piece: dragon

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: the dragon works, and QA sent it back because one test run did not show four things (`work/T008/reviews/qa-dragon.md`). Read that and your own report, `work/T008/software_report_sw-dragon-in.md`. The game itself is not being changed: keep the model, the jokes and the place as they are. Change `Tests/t008_dragon_test.py` so that one run shows all four:

1. The 2 seconds: do not move the hero after the punchline. Watch from the punchline on, and write down the seconds until the dragon stops playing Idle and starts FireBreath. The flame itself shows about 1 second into that clip, because the head goes back first.
2. The 35%: read the opacity value back from the two fire materials on the dragon standing in the level, and print it. A material instance holds it, so no animated opacity is needed.
3. No fire at idle: one picture before the joke, from far enough back that the whole head is in the frame.
4. Clear of the arch: one picture that has the dungeon entrance and the dragon both in it.

And one picture of the fire, with the whole dragon in the frame. Take it on a second joke, so that it does not disturb the timing of the first. Pictures are for looking at once: if one comes out badly, say so and leave it. Copy the pictures into the run's own folder under `work/unreal_logs/shots/`, because each run writes over the last one's. If the timing or the opacity turns out wrong in the game, fix that in the game and say so.

Write `work/T008/software_report_sw-dragon-show.md`, and name the run's folder in it.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
