piece: fights
A new hero loses the first fights. The Producer needs numbers that make the start of the game a fair test and not a death sentence.

What was seen on December 25, all with a new level-1 warrior with 13 health and a knife:
- 1:15 PM and earlier: a hero who won against a cave crawler was left with 4 of 13.
- 2:06 PM (`t008_talk_test_results.txt`): lost to a cave crawler (`mon_1`) after 4 swings.
- 2:07 PM (`t008_rest_test_results.txt`): two crawlers of an ambush took the hero from 8 to 0 almost at once.
- 2:27 PM (`t008_whole_game_results.txt`): lost to an ore golem (`mon_2`) after 5 swings, and the golem was not dead. Everything after that in the walk through the whole game failed, because the hero was dead.
These files are in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/`. The test stands still and swings, so it plays worse than a person who steps back and blocks. Take that into account.

The numbers are in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/` (`rules.json`, the monsters', the items' and the floor's files), and the sums are in `DDRules.cpp` in `Source/DelveDeeperTest/`. Read the GDD on fighting, health, levels and death first. Where the GDD names a number, it stands.

Write `work/T008/design/fights.md`, one page:
1. The chance that a new warrior, thief and wizard each wins against one of each monster on floor 1, and the health left, by working out the sums. Say which weapon and armor they start with.
2. What you would change, as few numbers as you can, so that a new hero usually wins the first fight with about half the health left, two crawlers are dangerous, and the golem and the boss are for a hero with a level or better gear. Give the file, the field, the old number and the new one.
3. Which monsters stand in the rooms nearest the entrance, and whether the golem should stand further in.

Mark what is your proposal. When in doubt, lean on the fact-finders. We are smarter together.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
