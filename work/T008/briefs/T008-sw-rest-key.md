piece: dungeon-rest
The player can press Z in the dungeon to rest. The plan of the engineer before you is good, with the exact lines, so you need to read little else: `work/T008/software_report_sw-rest-2.md`. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Do items 1, 2, 3 and 5 of its plan: the key, the question page, the refusal while hunted, and the words.

Hunted means a living creature whose state is Notice, Chase, WindUp or Strike, as the plan has it. The Producer has settled that, and that the two rests may repeat a few lines of code. Neither needs asking again.

When a rest is broken by an ambush, say the ambush line and call one empty function, `DDAmbush::Begin(UWorld*)`, in a new file `DDAmbush.cpp` with its header. The next job fills it with the fight.

Start with the key: make that change before you read the shop page. Then build. Then a short test, `Tests/t008_rest_test.py`, with `Tests/dd_moves.py`: go down, press Z, take a picture of the question, answer yes, and check health and day. Repeat until there has been one safe rest and one ambush, with a new `set_seed` each time. Write your report to `work/T008/software_report_sw-rest-key.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
