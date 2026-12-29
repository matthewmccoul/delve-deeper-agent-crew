piece: whole-game

Demo_Homestretch_review #2 begins. The lead's words: "When it gets there, run the same kind of "Demo_Homestretch_review" process again, fresh, to ensure nothing gets missed." And of the first one: "coordinate with the systems analyst to use 5-7 fact-finder missions across at least 2 kinds of fact-finder teams to look over the GDD and the game and find what still needs doing for the demo to be complete, and how to structure/order that work."

Added by the Producer. All 21 rows of `demo_done_list.md` in the crew folder are ticked. You design the missions; the Producer launches them. **Fresh** means: go back to the GDD and to the game as it is today, not to the first list. The squads should not be told what review #1 decided, or that a thing is done; let them find it or fail to. What review #1 could not see is worth most: look at how its missions were cut (`work/T008/homestretch_1/0_analyst_missions.md`) and cut these another way.

Read `/mnt/c/src/Rep-One/fact_finders/README.md`. Teams: research (up to nine researchers answer one question each, web or our own files, then a reviewer), reader squad (reads large sets of files in full), CTP (questions a problem from every side). The GDD: `08_Final_GDD_Extracted.txt` in the crew folder. The game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/` (Source, Plugins/DelveDeeperContent/Content/Data, Tests), and pictures of the packaged game from 10:36 AM today in `/mnt/c/src/a8_package/shots/` (`play_1` to `play_8`).

What the lead has ruled, which the missions must respect:
- "Winning is not a game element", and a walk through every room is not a test. "Does this door open?" is a real show of whether something is in the game. "Is there a clear path to the end room?" is.
- "all dev work here on out is about getting gdd elements in and working, perfection can be waited on". Rough is fine; a rule left out is not. Polish goes on its own list.
- The team decides; nothing goes back to the lead. The live AI model for the judges waits for the lead's key; a stand-in judges until then.

Loose ends to place in a mission or to answer yourself: about 40 fact-finder answers in `work/T008/fact_finding/` that the desk calls not used yet; two minimap footprints that overlap at 5,2 and 6,4; whether the floor can be walked from the stairs to the boss (the Systems Analyst is reading that now: `work/T008/fact_finding/sw-fight-view-6.1-analyst.md`); a warrior with 3 mana whose only spell costs 4; a found trap plate that looks like the floor around it.

Write 5 to 7 missions, at least two kinds of team, no two doing the same work. For each give: a heading `## Mission N: <title>`; `team:` research, squad or ctp; what to find out; what to make from it; and the files, one per line as full paths (for a squad, every file it must read; keep a squad under about 300 KB; check that each file exists; a rule must not come back "not found" only because its file was not given, so give each rule the files it runs through, and split a mission when that makes it too big). A mission that needs another's results says so under `after:`. Change nothing.
