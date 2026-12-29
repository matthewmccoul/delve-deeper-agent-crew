piece: day
You asked for this job, and nine of the eleven roles said the same thing: the day is the spine everything hangs from.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`. The game's data tables are the `.json` files the code reads with `UDDMapLibrary::ReadDataFile`; find where they live before you write. The GDD leaves many numbers to be found in testing. Choose sensible ones, mark them PROPOSAL, and keep them in data so they are easy to change. Read what the code and data already have before you add a rule, so nothing is made twice. 

Write `work/T008/design/day-rules.md` and `work/T008/design/day_rules.json`: what happens, in order, when a day passes. Cover rest in town, rest in the dungeon (safe, or broken by an ambush), and Wait after a death (one update for the whole wait, with its length). Cover what a good rest gives and a broken one does not (hit points, fatigue, levels, the XP cap, the skill point), fewer monsters of a kind after many are killed and how that comes back a little each day, and when each of the seven watchers is asked. Each part gets: the rule in one plain sentence, its numbers, one worked example a tester can check. The lead has ruled that a rest at the inn heals fully and is free for now; that stands.

The Software Engineer builds straight from your two files, so keep them short and exact. Two pages at most.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
