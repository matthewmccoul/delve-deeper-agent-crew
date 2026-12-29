piece: whole-game

Five small mends to the pages, seen in the packaged game (`/mnt/c/src/a8_package/shots/play_4b_character_end.png`, `play_5_pack.png`, `play_6_spells.png`).

1. **Character page:** scrolled to its end with the mouse wheel, the last line ("Miss chance 36%...") is still cut. A spacer has been tried and only moved the cut. Find why the scroll box ends below the panel's own edge (its height, a missing fill slot, padding or clipping) and mend that. If the spacer is then not needed, take it out.
2. **Pack & Equipment page:** the lower buttons' notes and the Back button hang below the panel. Same look, same cure.
3. **Spells page:** the spell reads "Spell mend". Show the name the player knows, "Mend", here and wherever else a spell shows its internal name.
4. **Fight words:** "hit 1" is drawn over "X: Flee" when the blow lands low. Move the floating word or the prompt so that both can be read.
5. **Creation page:** the class notes grow by a line when an alignment is picked, and the stat buttons under them jump. Keep room for two lines from the start, so that nothing moves under the pointer.

One build, one run, one picture of each at 1600 by 900. Ten lines at most: `work/T008/software_report_sw-menu-tidy-2.md` in the crew folder, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/`.

sw-test-tools-2 may still be at work in the same tree (`DDTestInput.cpp`, `DDGameStore_Play.cpp`): save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. To make a hero on the creation page: a name, an alignment, STR to 12, Warrior, Begin. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
