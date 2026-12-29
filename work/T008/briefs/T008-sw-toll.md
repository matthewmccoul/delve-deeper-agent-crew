piece: the-win
**This job was begun on December 25 and stopped partway at 6:58 PM Eastern, for want of tokens and not for any fault. Its files are on the disk. Before you start, read what the last engineer was doing: `work/T008/packets/stopped_jobs_dec25.md`, under `sw-toll`, and the report that this brief names, if it is there.** `NewCharacter` now also wants a race. `dd_moves.call` adds "human" for the older tests.
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

The bandit boss guards the stairs, and going down them wins the demo. Today his toll is worked out from the hero's Charisma. The GDD says it follows his standing with the hero (line 385). Build section 5 of `work/T008/design/talk-rules.md`; the numbers are in `work/T008/design/talk_rules.json`.

1. In `DDDemoDirector.cpp`, `TollNow()` (around line 102) takes the toll from the stage the bandit crew holds this hero in: the same score the watchers judge each night. Charisma only bends it a little.
2. Hostile: he attacks on sight and offers no toll. Allied: he lets the hero through for nothing. In between: pay, fight, or leave.
3. Attacking or robbing one of the crew turns them hostile; note it as a deed for the night's judging.
4. However he was passed, going down the stairs wins. Look at what happens there now. It should be a real ending: a page that says so, with the hero's name, how they got past him, and the day, and then back to the title.

Play it four times from just before him: paid, fought, allied, and hostile. One picture of each ending or meeting. If `Tests/dd_moves.py` is there, use its moves.

**The judges are joined (the Producer, 12:05 PM).** Each night `DDWatchers::AssessAll` judges the hero through `DDJudge::Judge`, for all seven, and saves the score, the reason and a god's act (`action_id`, `check_name`, `check_bonus`) in the hero's `Watchers`. `UDDGameStore::NoteDeed(id)` writes down a deed each time it happens; `watchers.json` lists the deeds each watcher hears of and the most it counts in a night. Already written down: coins, purchases, sales, haggling, a rest in the dungeon, a bandit attacked.
For part 3: attacking is written down already. Add `robbed:bandit` and `gave:gift` where they happen in your part.

Write your report to `work/T008/software_report_sw-toll.md`, and to no other name.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.

New at 10:55 AM Eastern: the boss no longer says or promises anything about a hero who turns back. Leave that route and its lines out. A hero who walks away from the gate simply walks away, and the boss stays as he was.
