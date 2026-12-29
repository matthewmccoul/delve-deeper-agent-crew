piece: dragon

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: your part is putting the dragon in the game. The code is written (`work/T008/software_report_sw-dragon-code.md`). Put the jokes from `work/T008/design/dragon_jokes.json` into the game's `npc_dialogue.json` and the entry from `work/T008/design/dragon_place.json` into its `town_layout.json` (both in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/`), bring in the model with `Tests/t008_dragon_import.py`, and build if any code changed. Then write `Tests/t008_dragon_test.py` with `Tests/dd_moves.py`: a hero stands in front of the dragon, E is pressed through one whole joke, and one picture is taken of the dragon and one of the fire. Close the start page first (`close_menu()` in `Tests/t008_rowan_play.py` shows how). The QA Tester runs it; you do not need to. Report: `work/T008/software_report_sw-dragon-in.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
