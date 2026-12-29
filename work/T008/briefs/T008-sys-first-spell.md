piece: whole-game

Every class knows one spell from level 1, but some heroes can never cast theirs. The Development Systems Analyst found it: a Warrior starts with 5 mana plus his Wisdom modifier, and Mend costs 4, so at a modifier of -2 he has 3 mana and cannot cast it (`/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/rules.json`, classes and races; `spells.json`; the sum is in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDRules.cpp`, MaxMana).

Decide the numbers so that every hero who can be made on the creation page can cast their first spell at least once with full mana. Go through all three classes and all four races at the lowest stats that the page allows, not only the Warrior. Ways already named: a lower cost for Mend, more mana for the Warrior at level 1, or a floor so that a hero's full mana is never below the cost of the class's starting spell. Choose the smallest one that covers every case, or a better one of your own. Take no spell and no rule away.

Write the decision, with the sums for the worst case of each class, to `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/decisions-first-spell.md`, at most 30 lines, marked PROPOSAL (the lead has said that the crew decides). If it is a change of numbers only, make it in the game's `rules.json` or `spells.json` yourself, keep the file valid JSON and say which lines you changed. If it needs code, change no data and say exactly what the Software Engineer should write.

When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
