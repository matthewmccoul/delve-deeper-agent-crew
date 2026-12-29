piece: dragon

**What the lead wants:** a new dragon beside the dungeon entrance who tells you knock-knock jokes when you press E, and breathes see-through fire into the air after the punchline.

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: your part is where the dragon stands. In `/mnt/c/src/a7_submission/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/town_layout.json` the arch is `mine_entrance`, its doorway is `mine_door`, and heroes coming up arrive at `from_dungeon`. Write the one new entry, in that file's own shape (`"id": "dragon"`, `"model": "dragon"`, `"kind": "figure"`), to `work/T009/design/dragon_place.json`, with a line of reasons in `work/T009/design/dragon_place.md`. Change nothing in the game project. The others are working beside you, so these names are fixed: the model is `dragon`, its file is `work/T009/assets/dragon/dragon.glb`, its two clips are `Idle` and `FireBreath`, it fits in a space 400 cm by 400 cm and 350 cm high, and the speaker in the dialogue file is `dragon`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
