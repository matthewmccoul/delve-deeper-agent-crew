piece: negotiate
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

Today a creature can only be fought or fled from. Build the third way: talking. The rules are in sections 1 to 4 of `work/T008/design/talk-rules.md`, the numbers in `work/T008/design/talk_rules.json`: copy that file into the project's data folder and read them from there.

Two short jobs share this; yours is the inside. A new file, `DDTalk.h` and `DDTalk.cpp`:
1. Each hero has a score with each group (cave crawler, ore golem, mine wraith, and the bandits, whose score is the one the watchers keep). It is saved, and a stage is read from it.
2. One function for each choice: ask for peace, give a gift, ask about the dungeon, buy, ask for loot. Each says whether it is possible and why not, rolls, changes the score, pays XP once for each stage, and gives back which kind of line should be said.
3. A gift takes a real item from the pack; which items count as which kind goes in the data. "Level" is the same level the search formula uses.
4. A group at peace does not attack. When it is struck, it is hostile again. Grep for where a creature first notices the hero, and ask the group's stage there.

5. The rules were mended after a hunt for loopholes: follow version 2, sections 2 to 6. A gift's worth is its gold, or the price the shop asks for the item. Take out the old `FDDRules::TalkPassChancePct` (`DDRules.cpp` around line 1584, `DDRules.h` around 261, its settings near `DDRules.cpp` 423 and the `talk_pass_` entries in `rules.json`): nothing calls it.
6. Killing a creature after it gave up its loot still pays experience, but drops nothing.

It builds, EXIT=0, and one test key or console command makes a talk happen so that the log shows a yes and a no. The box the player sees is the next job.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.

New at 10:55 AM Eastern: the boss no longer says or promises anything about a hero who turns back. Leave that route and its lines out. A hero who walks away from the gate simply walks away, and the boss stays as he was.
