piece: whole-game

The second review found small gaps between the GDD and the game. The places were read in the code (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/7_producer_check.md`). Mend all six:

1. **A found secret door pays its XP.** `rules.json` has `secret_found` (20) and nothing reads it. Award it once for each door, when the find is new (`MarkSecretDoorFound` / `RollSecretDoor`, `DDGameStore_World.cpp` near 1475-1508). Put it where any way of finding the door will pay, because finding by magic is coming.
2. **Chests follow the gods' favour,** as monsters' drops do (`DDWatchers::LootBiasFor`, `DDGameStore_Play.cpp:1129`; `DDChest.cpp` near 425 uses a fixed 1.0). Use the same bias in the same direction. Neutral favour changes nothing. The loot is still drawn once.
3. **A hero killed by a trap gets no XP for setting it off** (`DDGameStore_World.cpp` near 1720). A hero who lives gets it as now.
4. **The Help page's keys** (`ui.help.keys` in `words.json`) name Z (rest in the dungeon) and X (flee a fight). Use the page's own style.
5. **The key line at the top of the screen** (`DDDemoHUD.cpp`) also names F search, M magic, Z rest and X flee. It must fit at 1600 by 900.
6. **Creation page: the picked button cannot be read.** Pictures: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_sw_menu_tidy2_test_006_c6_warrior_picked.png` (Human, Male, Neutral, Warrior). The code wants dark words on bright amber (`Pick` in `DDMenuCreate.cpp`, near 290-310), but the button is drawn dark, so the words vanish. Make the picked one bright, or keep the words light and mark it with an amber frame.

One build and one run that covers all six: the XP before and after a secret door is found, a chest's roll at high and at neutral favour, and one picture each of the creation page, the Help keys and the key line. Ten lines at most in `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-small-gaps.md`.

sw-no-mana is at work in the same tree (`DDCombat.cpp`, perhaps `DDSpell.cpp`): leave those files alone, and if a build fails in a file that is not yours, wait a few minutes and build again. Do not touch the mana numbers in `rules.json`. To make a hero on the creation page: a name, an alignment, the class's main stat to 12, the class, Begin. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
