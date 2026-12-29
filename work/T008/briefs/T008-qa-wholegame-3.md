piece: whole-game
Play the whole game again with `Tests/t008_whole_game.py` in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Read your own last report first. Since then the first fights were made fairer and the ore golems stand farther in (`work/T008/software_report_sw-fights.md`).

Last time the main hero died to an ore golem, and the script went on with a dead hero, so 20 failures said nothing about the game. The dead world after a death was a fault of the game (`work/T008/software_report_sw-after-death.md` says what was mended). Mend the script too: when the hero's health is 0, stop that walk, start again from the last place where the hero was alive (`dd_moves` can start a new hero and go down), and say so in the results. Use the hero the way a careful player would: a hero with the usual starting numbers (16 health for a warrior), wearing what they bought, drinking the potion when the health is low, and walking round a fight they can't win.

What we want to know is whether a player can get from the first step to the boss's stairs and win: town, shop, mine, a fight, its loot, a chest, a rest, the boss, the toll or the fight, the stairs. A mistake in the script is yours to mend. A fault in the game: write it down and go on.

Give the list of steps with what happened, and the three things that most keep this from being a whole game. Look at the pictures. Report: `work/T008/qa_report_qa-wholegame-3.md`.

**The Critical Thinking Pipeline's answer to your request (qa-wholegame-2.1)** is in `work/T008/fact_finding/qa-wholegame-2.1-ctp.md`. Read "The answers together" before you start. Three things in it are for your script:
- `_start_hero` in `t008_whole_game.py` never calls the step that a player's menu goes through (`apply_active`, as `dd_moves.start_hero` does). Use the way a player goes.
- After a death the page stays open and takes every key until somebody chooses. Choose Wait or Switch, as a player would, before you play on.
- A walk that stalls is a FAIL, also in the row about the fallen hero.

In the picture of 5:20 PM (`paid_meet.png`) the bandit boss stands with his back to the hero. Say whether he faces a hero who walks in through the door.

**From the fights' engineer (added by the Producer, 6:52 PM Eastern, December 25):** the first crawler is in the mess hall alone. Look once at the rows of `t008_fights_crawler_results.txt` in `work/unreal_logs/shots/test_t008_fights_crawler_test_20261225T231155Z/`. An earlier run stopped with "DDSceneDoorway: Internal Error - ObjectInstance is null!" The test now tries again when that happens. If you meet it, say when. The creatures that come upon a resting hero have not been seen in the game since they were changed.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
