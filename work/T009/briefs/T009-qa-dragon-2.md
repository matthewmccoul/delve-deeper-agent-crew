piece: dragon

**What the lead wants:** a new dragon beside the dungeon entrance who tells you knock-knock jokes when you press E, and breathes see-through fire into the air after the punchline.

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: you sent the dragon back because no fire appears after the punchline. There is a fire in your own film: `work/unreal_logs/hands/20261229T065410Z/film_006_09.jpg`, a tall orange and red plume over his open mouth. Nothing has been changed since, and whether he passes is yours to say; I only want you to have seen that picture. It's in one frame because the fire comes about 2 seconds after the punchline and lasts almost 2 seconds, and your runner was walking backward with the view on the grass for most of that time.

What the pictures don't show yet is what a player sees. So have your test runner do what a player would do: one short play with the hands (`orchestration/hands.py`), stand where E works, tell the joke to the punchline, and look up at him without walking. The punchline, the look up and the wait go in one order, for example `press E, look up 35, wait 4`; before that, count the E presses so that the fifth one is in that order. If his head and the fire don't fit in view from there, say so, and say what a player would see. The game stands still between orders.

Judge it as a player: is there see-through fire going up into the air after the punchline? Don't measure the opacity or the seconds. What you already passed (the dragon, the jokes, the place) stays passed. If the fire is there but too hard to notice, that is a fair reason to send it back; say what you saw, and the Software Engineer makes it glow.

Name the pictures that show the fire best, by path: the Style Guide Agent judges his look from them after you. The game's code, data and content are not yours to change. Add this look to the top of `work/T009/reviews/qa-dragon.md` and end your reply with one line: `REVIEW: approve` or `REVIEW: reject - <why>`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
