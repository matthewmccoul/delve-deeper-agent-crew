piece: sound-levels

The lead's words, December 27, 2026, 10:15 PM Eastern: "To my ears, the torch is loudest. But maybe thats off. Roll back the ambient sounds so they should be about half as loud as the hit, and try again with the mic test". Everything after this line is the Producer's.

The Producer measured the sounds in the running game through the laptop's microphone. These volumes put the loudest moments of the background at about half of the hit (`snd_hurt`) or under it. Put them in the game:

1. `Source\DelveDeeperTest\DDSound.cpp`, `GainFor`: `snd_town_loop` 1.5 becomes 0.065; `snd_torch_crackle_loop` 1.5 becomes 0.23. `snd_chest_open` stays 1.5. `snd_dungeon_loop` stays 1.0: it is under half already. Mend the comment, which says these sounds were found quiet: that check looked at the average level only.
2. `DDTorchHolder.cpp` starts the crackle "at place", and nothing the Producer could find gives it a distance, so a torch burning in a wall holder may crackle at full volume over the whole floor, once for each lit holder. Check it in the code and the asset. If it is so, give a sound played at a place a simple fall-off, full within about 200 cm and silent by about 1500 cm, for the holder's crackle only. Leave the other sounds as they are.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`. This goes into a finished game: guard anything that is only in the editor. Build once. Then one editor run: light a torch in a holder, stand beside it and then 2000 cm away, and log whether the crackle is still audible to the player there (the sound's own volume or range, not a listening test). The Producer measures the levels again afterwards. Report: `work/T008/software_report_sw-sound-levels.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
