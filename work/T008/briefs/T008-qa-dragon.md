piece: dragon

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: your part is the last review, in the game. Run `orchestration/unreal_test.sh t008_dragon_test.py` once (it opens the real editor window and takes pictures by itself), read what it says and the editor's log, look once at its pictures, and check the lead's words above against what happened: the dragon stands beside the entrance and clear of the arch, E carries the joke through all five lines with the right speaker on each, and 2 seconds after the punchline it breathes see-through fire into the air. Write to `work/T008/reviews/qa-dragon.md` and end your reply with one line: `REVIEW: approve` or `REVIEW: reject - <why>`.

The research team looked into whether Unreal keeps the dragon's fire as it was made, and found nobody who has tried it on 5.8: `work/T008/fact_finding/curator-dragon.1-research.md`. So look at three things while you are there: no fire can be seen while the dragon idles, the fire is see-through when it comes, and the dragon is in one piece.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
