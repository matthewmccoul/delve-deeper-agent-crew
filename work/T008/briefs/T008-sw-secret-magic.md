piece: whole-game

The GDD: "Secret doors can be plain, locked, or stuck, and must first be found by searching or with magic." Searching works. Magic does not: `HandleMagicInteract` (`DDDemoDirector.cpp` near 1468) knows the storeroom door only, though the Help page says "M: magic for locks and secrets".

Put it in:
1. A hero who knows a door spell (kind "door", Unlock) and casts it near a secret door that is not found yet, by its hotbar key or by M, finds that door: same reach as a search, the spell's own mana and chance. On success the door is revealed through the path a search uses (`DDSearch` RevealFoundDoor / `FindSecretDoor("magic")`), for every secret door and not only e09, with a line in the log. On a miss the mana is spent and the log says that nothing answers.
2. **No prompt, frame or mark may show at the wall before the door is found.** That would give the secret away.
3. A magic key opens a lock and finds nothing. It must not be used up here.
4. Without the spell, M at a bare wall does what it does now.
5. The XP for a found secret door (`secret_found`) is being put into the store by sw-small-gaps (`DDGameStore_World.cpp`). Do not edit that file: call it, and check that your way of finding pays it once. If you cannot do without a change there, say exactly which line in your report.

Your files: `DDDemoDirector.*`, `DDSearch.*`, `DDSpell.*`, `DDDoors.*`. sw-no-mana may still be in `DDSpell.cpp` or `DDCombat.cpp`: look before you edit.

One build, one run: a Thief casts Unlock at e09's wall until it is found, with the mana, the XP and the door before and after, and one picture of the found door. Eight lines at most in `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-secret-magic.md`. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. Other engineers are building in the same tree: stay in your files, save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. To make a hero on the creation page: a name, an alignment, the class's main stat to 12, the class, Begin. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
