task: T008
agents: development-qa-tester, development-software-engineer
---
A mistake in a test script gets mended and the test is run. Never run it again for a better picture or a number (the lead, December 28, 2026: "one run, one test"). Once a thing has been seen to work, it is not tested again until it changes. When `Tests/dd_moves.py` is in the project, use its moves and do not write your own. This note ends with T008.

What has been killing the test heroes is monsters, and not the floor: in the 8:06 AM chest test a creature walked up and hit the thief for 6 of 9 health while the lock was being picked, and in the 8:14 AM run two of them took all 9 in about a second. The editor log shows it as `DDEVENT hurt` and `strikes c1`. So unless the test is about a fight, heal the hero before each step, and use a warrior where the class doesn't matter. After going through a doorway, wait until the new level's things are there before you look for a door, a chest or loot.

Each script that uses `dd_moves.py` now writes its rows to its own file, `Saved/Screenshots/T008/<script>_results.txt`.

**Turning the hero (the Producer, December 25, 9:10 AM Eastern).** In a test script `unreal.Rotator(0.0, yaw, 0.0)` is wrong: the order is roll, pitch, yaw, so it tilts the hero's head up or down and does not turn them. `dd_moves.py` and seven tests had it, and that is why the pictures showed ceilings, why no hero hit a monster in any test today, and perhaps why the shop's haggle and "Buy and sell" were not found. It is mended in all of them. Always write the names: `unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)`. A run that failed before 9:10 at talking, chests, doors or fighting says nothing about the game yet: run it once more before you change any game code for it. A torch in the hand is a poor weapon (1 to 2 damage); put the knife back on before a fight.

**Things one of you found out, so that the others need not (9:45 AM Eastern).**
- `GetPrompt` cannot be called from a script. `get_prompt_text()` can (found by sw-haggle and sw-moves).
- Stand about 150 cm from a door or a chest, not 400 (sw-moves).
- The Escape key ends the whole play session in the editor. Close a page with its own button or its own key.
- "Target is up to date" is no fault: one build takes in everybody's code. The build of 9:11 AM has the sounds in it; I looked in the finished file.
- The haggle works in the game: won at 9:33 AM, and no second try on the same day.
- E does the subject that the prompt shows, and R goes to the next one. Until 10:01 AM `m.talk()` always did the first subject and still wrote PASS, so "Give him a coin" and "Pay for a reading" never happened. It now turns to the subject you name, and fails if it is not there. The coin and the reading are not proven broken: run those tests once more.
- Doors: `is_door_open` in the store is only ever true for doors that were unlocked or broken. A plain door that swings open is not written there, so every "open_door FAIL open False->False" before 11:25 AM says nothing about the door. `m.open_door()` now looks at the door's own leaf. E is a toggle: a second press shuts it again.
- Python knows the game's functions as `is_trap_sprung`, not `IsTrapSprung`. Until 11:30 AM `m.call()` failed silently on the second spelling and gave back None; it takes either now. A None from before then says nothing about the game.
- `m.start_hero()` sets one fixed seed (7004), so every new hero in a test throws the same dice. To try a chance several times, call `m.call(m.store(), "set_seed", <another number>)` after each `start_hero`. The real game starts with a random seed.

**Your own results (the Producer, December 25, 4:54 PM Eastern).** Editor runs take turns, but the next run of the same test writes over `Saved/Screenshots/T008/<name>_results.txt`. Since now, every run keeps its own copy of its results and of the editor log in its own folder, `work/unreal_logs/shots/<run>/`. `unreal_test.sh` prints that folder. Read your results there. An older result file is no longer printed at the end of a run.

**If the game crashes in code that nobody changed (December 25, 7 PM Eastern).** A header saved while another build is running can leave an old compiled file that the builder takes for a new one. The game then crashes in a place that makes no sense (it was `ArmsTintsFor` in `DDViewArms.cpp`). Touch the header that was changed last, for example `DDRules.h`, and build again. `NewCharacter` now wants a race as its seventh thing. `dd_moves.call` adds "human" when a test leaves it out.
