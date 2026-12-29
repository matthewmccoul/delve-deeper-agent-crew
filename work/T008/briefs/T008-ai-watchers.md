piece: watchers
**Two answers for you.** You asked which API: the lead has settled it in their own words, Anthropic's. You and the others asked whether stand-ins can turn into made-up rules: a number the GDD leaves to testing may have a labelled stand-in; a rule it leaves unwritten has to be written down first and then followed. So every deed and every effect in your file needs its rule in plain words beside it. See "Conclusion" in `work/T008/fact_finding/consult-systems-designer.1-ctp.md` and in `work/T008/fact_finding/consult-software-engineer.1-ctp.md`; read only those parts.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`. The game's data tables are the `.json` files the code reads with `UDDMapLibrary::ReadDataFile`; find where they live before you write. You asked for this job. Design the daily judging for all seven: Hobb, the shopkeeper, the Mysterious Figure, three gods, and the bandits. Hobb is written already, in `work/T007/parts_in/DDWatchers.h` and `.cpp`, and is being joined right now by the Software Engineer: make his pattern serve all seven.

The lead's words: "if you build the gods, build them without an API key, but give them space for me to integrate in an anthropic api when i'm ready. you should be able to build them with a temporary stand-in code of your devising that makes decisions for them instead of an llm (it should be simple and for testing purposes only)".

Write:
1. `work/T008/design/watchers.md`, two pages at most: what each one can see, what the day's report to them looks like as text, and the small fixed answer they give back (a score from 0 to 100, a mood word, one authored thing to do from a list). The shape should suit one call to Anthropic's API for each watcher, later.
2. `work/T008/design/watchers.json`: for each of the seven, the deeds they care about and the points for each, and for the gods the list of things they may do within limits (change drop rates, a small bonus or penalty, place one enemy, give one item to one creature).
3. `work/T008/parts_in/DDWatchersAll.h` and `.cpp`: the stand-in brain that reads that file, behind one function that takes the day's report and returns the answer. No key and no network call. Every answer is written to the game's log as STAND-IN. Not joined and not built by you: end with the lines the Software Engineer needs to join it.

What makes this good: a player should be able to notice a change after one night, in someone's words or in the dungeon.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
