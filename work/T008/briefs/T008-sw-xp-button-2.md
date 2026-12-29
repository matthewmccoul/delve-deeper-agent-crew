piece: classes

The XP button is written in `DDMenuPack.cpp` ("DEV: max XP to earning class") and not yet compiled. Your job is the leveling test, and nothing else.

Write `Tests/dd_leveling_two_class.py`, starting from `Tests/dd_second_class.py`, which already takes a second class. No walking. A hero who meets both classes' needs holds two classes. Then, round by round: choose which class earns, give it XP the way the button does (`AddXp(id, 100000)`; press the button itself once, if a test can), and rest at the inn. Take one class to about level 4 and the other to about 2, turn about.

At every step print one row: each class's own XP and level, combined XP, maximum HP, maximum mana, melee bonus, spell bonus, what they may wear and cast, skill points. Beside HP, mana and the bonuses, print what each class alone would give at its level.

It is right when: XP stops one point below the second level up; the level comes only after the rest, and only to the class chosen; each level gives one skill point; HP, mana, bonuses and proficiencies are always the HIGHEST any one class gives, never the sum. Build once the shared tree compiles, run it once, and report the table in `work/T008/software_report_sw-xp-button-2.md`, saying plainly which came out right and which did not.

The lead's own words: `producer_talk.md`, "Entry: a leveling test for the second class". Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Read only the lines you need, search before you read, and write your report early: the last run ran out of room. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
