# What the Producer checked across all the code (searches only, nothing run; about 2:25 AM Eastern, December 27)

The squads read parts of the code, so some of their "no" answers mean only "not in the files I had". A search of every source file settles these:

Really missing:
- Flee. No code for it anywhere: no free attack from each enemy, no flee XP. "flee" appears only as an example in two comments.
- The hero held to a fixed position during combat. No code found.
- The gods changing loot, changing stats, and placing enemies. Loot and enemy placing are switched off in watchers.json and nothing in the code would use them. Gods giving an item to a creature works, and a searching bonus does.
- Lines for the three monster types when they talk. None in npc_dialogue.json.
- Fatigue. Named by the GDD (rest restores it); nothing in the game.
- A packaged PC build. No staged build was found in the project folder.

Not missing, whatever a squad said:
- An ambushed rest does start the fight (DDMenuShop.cpp 983).
- The inn is free (rules.json cost_gold 0). Its full heal is the lead's own rule of December 23.
- The day is on the screen (DDDemoHUD.cpp 696). A looked-at creature's condition is shown in words (DDDemoHUD.cpp 377).
- The help pages, creation with point-buy, the save page and the hotbar are in DDMenu, DDMenuCreate and DDDemoHUD.
- A second class works (sw-second-class-2, 16 of 16 rows). Locked chests and the stuck door work in tests (status of 1:23 AM).
- The purse no longer comes back after a reload (sw-purse-taken).

In work now: the look mechanic (torch holders, the storeroom door e08), backups, the healer's second pass, Hobb's one rumor a day and picking at random, the god's gift lines and quiet morning lines, and a walk of the long road by a new mage and a new thief.

Known and small: debugSAVE and debugLOAD buttons on the player's save page; Hobb cannot give a rumor about standing with the gods; four hidden places have placeholder lines; the Elf's coat is missing and race labels are cut off; the wait after death has no floor input (the demo has one floor); the length of the wait does not reach the judges; a judgment night cut short by closing the game does not resume.

"Done" means (the Producer's reading, told to the lead): a new character can reach the win by hand, every system in the GDD's demo scope is present and working however rough, and the stated counts are met. The final hand-play is the lead's. The lead's words: "the primary goal is a demo that plays."
