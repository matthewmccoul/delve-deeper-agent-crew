piece: whole-game

Build the two afflictions, Stunned and Poisoned, from `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/afflictions.md`. The page is the team's decision and is complete: sources, chances, times, what each stops, the healer, the words, saving, the data keys and where the hooks go. If something there cannot be built as written, build the nearest thing that keeps the rule, and say so.

What matters most, in this order:
1. A stunned hero cannot act, and X says "You are stunned and cannot flee!" with no free blow and no XP. It wears off, and the six seconds without a new stun hold.
2. The healer cures poison for gold, also at full HP.
3. `PoisonDaysLeft` is in the save and comes back after a reload. Old saves load with 0.
4. Poison never takes the last HP, and does nothing in town or while a page is open.

sw-small-gaps and the magic for secret doors were built just before you in `DDGameStore_World.cpp`, `DDDemoDirector.cpp` and `DDDemoHUD.cpp`: read them as they are now.

Beside that, one small thing in `DDDemoDirector.cpp`: a player in the packaged game reads "Demo: Floor 1, the storeroom puzzle and the Mysterious Figure quest, running through the DelveDeeperContent plugin." in the message log on entering the dungeon (line 633). Take that line away from the player (the editor's log may keep it), and show no "Demo:" or "Log:" label in front of the messages that a player reads. The box headed Debug Notes on the HUD stays as it is.

One build. One run for tests 1, 5, 6 and 8 of the page, using a console command that sets off the afflictions, which must not be in a shipping build. Add one real fall into the pit and one real dart volley, so that a player's own way to each is seen. One picture of "Stunned" and one of "Poisoned" on the screen. Twelve lines at most in `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-afflictions.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. Other engineers may be building in the same tree: save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. To make a hero on the creation page: a name, an alignment, the class's main stat to 12, the class, Begin. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
