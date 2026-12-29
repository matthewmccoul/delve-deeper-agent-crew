piece: dragon

**What the lead wants:** a new dragon beside the dungeon entrance who tells you knock-knock jokes when you press E, and breathes see-through fire into the air after the punchline.

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: your part is the last look, in the game. The project is `C:\src\a7_submission\DelveDeeperTest`. For this look your test runner has the hands, `orchestration/hands.py` (its top says how): he opens the game, gives it one small order at a time (go to dragon 250, press E, look up 20, back 1, wait 3), and gets a picture and a few words after each. He is big, E only reaches 280 cm, and the fire goes up into the air, so tell the runner what you want to see and let him step back or look up to see it. The game stands still between orders, so the last E and the wait for the fire go in one order. If the hands won't start, the ready-made `Tests/walk_up_test.py` does the job (`who` dragon, `stand` 250, `back` 700). Name the pictures and the GIF that show him best in your review, by path: the Style Guide Agent judges his look from them after you. Your test tools are yours to have changed: if one can't show you something, your test writer mends it, in the game's `Tests/` folder or `orchestration/hands.py` and nowhere else. The game's code, data and content are not yours or his to change; a fault there goes in your review. Write to `work/T009/reviews/qa-dragon.md` and end your reply with one line: `REVIEW: approve` or `REVIEW: reject - <why>`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
