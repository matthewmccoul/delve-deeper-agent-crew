piece: doors

The storeroom door e08 now goes through the same rolls and records as every other door (`work/T008/software_report_sw-old-door.md`). Its own test (`Tests/t008_olddoor_e08_test.py`) pressed E and M and nothing happened. In its pictures (`Saved/Screenshots/T008/olddoor_e08_after_e.png`) no door prompt shows: the hero stands beside the door frame, looking along it, so nothing was in focus. The same spot failed the same way at 2:44 AM (`t008_look_e08_test_results.txt`: marker aim, yaw 110.6, sight blocked). At 5:11 AM `Tests/t008_look_qa3_test.py` stood in front of the door by its `stand_spots` and aimed at `GetLookAimPoint`; it had the prompt "Locked  E Pick the lock  R Other ways", and the magic key opened the door.

Mend the test: stand and aim as `t008_look_qa3_test.py` does, and do not press a key until the prompt is there. Then, in one run:
1. A warrior breaks the door (R to the break, then E, or the key that the prompt names): the log shows a strength roll, failed or opened, and tries go on until it opens. The hero's deeds then hold `door:break`.
2. A fresh game, the magic key: the door opens at once, the key is used up, and the deeds hold `door:key`.
3. A thief picks: a roll in the log; on success the deeds hold `door:pick`. If a thief would need a third game in the run and the time does not allow it, write NOT RUN.

You change no game file. If the prompt is there and a key still does nothing, that is the finding. Report in ten lines: `work/T008/qa_report_qa-old-door-1.md`. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
