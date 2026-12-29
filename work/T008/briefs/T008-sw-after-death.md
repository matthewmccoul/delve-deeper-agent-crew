piece: whole-game
**This job was begun on December 25 and stopped partway at 6:58 PM Eastern, for want of tokens and not for any fault. Its files are on the disk. Before you start, read what the last engineer was doing: `work/T008/packets/stopped_jobs_dec25.md`, under `sw-after-death`, and the report that this brief names, if it is there.** `NewCharacter` now also wants a race. `dd_moves.call` adds "human" for the older tests.
After a hero dies and a **new game** starts in the same session, the new hero stands in a dead world. The QA Tester found it in the walk through the whole game: the reply is `agent_design/tests/logs/T008-qa-wholegame-2__20261225T175200Z.json`, and the rows are in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_whole_game_results.txt`, from row 15 on.

What was seen: the thief died in the mine, and the test then started a new hero with `start_hero` (`Tests/dd_moves.py`), which starts a new game. From then on the screen was black, the line "The dark takes you" stayed, the store said the hero was in town while the mine was still loaded (that is why every talker was a bandit and there was no way down), 55 swings killed nothing, and doors and chests did not answer E.

What works, so it is a good thing to compare with: after a death, Switch to another hero leads to a living hero in town (`Tests/t008_fetch_test.py`, 20 of 20 at 4:13 PM). That way calls `ApplyActiveCharacter` in `DDDemoGameMode.cpp`.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. This is a short job. Start changing files within your first few steps.

1. Read what "New Game" on the menu does, what "New character" does, and what loading a save does, when the hero on the screen has fallen. Each must end the fallen state (the dark, the page, the stopped controls and swings) and put the new hero where the store says that hero stands, loading the town when it is another place.
2. Mend it in the game, in one place that all three ways go through. If only the test's own way in is wrong and a player can't get there, mend `dd_moves.py` and say so plainly.
3. Write `Tests/t008_after_death_test.py`: die in the mine, start a new game, and check that the new hero stands in town with a bright screen, talks to Hobb, goes down, opens a door and hurts a creature. Then die again and load a save made before the death, with the same checks.

It builds, EXIT=0. Report: `work/T008/software_report_sw-after-death.md`. The Critical Thinking Pipeline was asked about this too; if `work/T008/fact_finding/qa-wholegame-2.1-ctp.md` is there, read it.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
