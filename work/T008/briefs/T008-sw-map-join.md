piece: minimap
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

Join `DDMinimap.h` and `DDMinimap.cpp` (the map that uncovers as you walk) to the game. The plan is ready; carry it out.

1. The Producer has already copied the files into the project. Do not read or retype them whole.
   The one before you put in the saved field: `MapFog` in `DDGameTypes.h`, and `map_fog` in the save and load of `DDGameStore.cpp`. Sections 1 and 2 are done. Go on from section 3: the HUD, the key, the director.
2. Open `work/T007/parts_in/JOIN_minimap.md` and make its changes, one after another. For each: Grep the project for the anchor text (the line numbers are old), read a few lines around it, Edit. Go on to the next.
3. `orchestration/unreal_build.sh`, and mend what it complains about, until it ends with EXIT=0. Other engineers are building too: if a file that is not yours stops the build, wait a few minutes and build again.

The fog belongs to the Game and not to the hero: the GDD says "Map discovery is shared by all characters in a world".

Playing it is the next job's work, not yours. If your room runs out, stop and say which change you had reached, so the next one starts there. "Built" means it builds with your changes in.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
