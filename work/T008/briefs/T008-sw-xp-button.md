piece: classes

The lead's words (December 27, 2026; `producer_talk.md`, "Entry: a leveling test for the second class"):

> "Second class might benefit from a leveling test. As in, make some "experience gaining button" in game and use it to level up. See if both classes level up and affect the player as per the gdd on multiclassing"

What follows is the Producer's. Read `work/T008/software_report_sw-second-class-2.md` first; do not rebuild what it built.

1. **The button.** On the Character page, beside the classes: one that gives the class now earning XP as much as it can hold (`AddXp`, so the GDD's cap stops it one point short of the second level up). It gives XP only. The level itself still comes from a good rest, as the GDD says. It is a developer's button: put it inside `#if !UE_BUILD_SHIPPING` like the others in `DDMenu.cpp`.
2. **The leveling test**, with no walking: a new hero who meets two classes' requirements takes the second one. Use the button and the inn, choosing at each rest which class earns, and take both classes up several levels, one well past the other. Give the hero whatever the inn costs.
3. **What to show, before and after each level,** in one table in the report: each class's own XP and level, the combined XP, maximum HP, maximum mana, melee and spell bonus, what they may wear and cast, and skill points.

The GDD's rules to hold it to: each class keeps its own XP total and its own table; the level is given on a successful rest, to the selected class only; XP stops one point below the second level above the current one; each level gives one skill point; and for each class-derived value (HP, mana, bonuses, proficiencies) the hero uses the highest value any of their classes gives at its present level, never the sum. So a Warrior 2/Mage 2 has the Warrior's HP and the Mage's mana, and a Mage 9/Warrior 2 may have the Mage's HP. Say plainly which of these came out right and which did not, and mend what did not.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Report: `work/T008/software_report_sw-xp-button.md`. Rough is fine; the rule must work. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
