piece: dragon

**What the lead wants:** a new dragon beside the dungeon entrance who tells you knock-knock jokes when you press E, and breathes see-through fire into the air after the punchline.

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: your part is the dragon itself: model, rig, idle and fire breath. The guide is `agent_design/3d_model_pipeline/README.md`; follow its steps in order, one page at a time as you reach each step. The dragon is made new, starting from the guide's `reference/characters/_template.py`. The fire is part of the model and belongs to the `FireBreath` clip: it goes up into the air and isn't there at any other time (`08_clips.md`). The 35% is the opacity you set. Colours come from `work/inputs/style_guide.md`. Write everything into `work/T009/assets/dragon/`: your character file, `dragon.glb` (rigged, both clips inside), `dragon_preview.png` and a GIF of both clips. Register: `work/T009/register/curator-dragon.md`. No Unreal. The others are working beside you, so these names are fixed: the model is `dragon`, its file is `work/T009/assets/dragon/dragon.glb`, its two clips are `Idle` and `FireBreath`, it fits in a space 400 cm by 400 cm and 350 cm high, and the speaker in the dialogue file is `dragon`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
