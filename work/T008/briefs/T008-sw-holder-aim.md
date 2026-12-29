piece: holder-aim

From the Producer, December 27, 2026, 10:59 PM Eastern. The sound-levels test stood the hero about 90 cm from a wall torch holder and the game's focus was "none" (`work/T008/software_report_sw-sound-levels.md`, runs 3 and 9). Find out if a player who stands in front of an empty holder and looks at it gets "E  Put a torch here", and if E puts the torch in and takes it back out.

1. Read how focus is chosen (`DDDemoCharacter.cpp`, `ADDTorchHolder::GetOwnAimPoint`) and what the sound test did. The likely reasons are the test's own aim, or a new hero who was in town; those are guesses.
2. If the game is at fault, mend it. If only the test was, leave the game alone and say so.
3. In `Tests/dd_moves.py` add one shared helper, `hero_in_dungeon()`: it makes and activates a hero, sets the place to the dungeon before `apply_active_character` so the hero is not sent to town, waits, and checks the map. Setup trouble is NOT RUN, never FAIL. `stand_in_cell` is already there: use it.
4. One editor run with those two helpers: stand in front of an empty holder, face it, read the prompt, press E, look for the lit torch, press E again, look for it back in the bag. Use E as a player would, not a direct call.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. When in doubt, lean on the fact-finders. We are smarter together. Report: `work/T008/software_report_sw-holder-aim.md`. Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
