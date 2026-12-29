# Haggling, second job (written by the Producer, December 25, 2026, 1:45 PM Eastern)

The Software Engineer on this job built its parts and ran its test at 1:19 PM. The test passed, 24 of 25 rows (`Saved/Screenshots/T008/t008_haggle_test_results.txt`). The engineer then opened another file by mistake, `dd_moves_results.txt`, which is from a run at 9:06 AM and shows the shop not opening, and began to look for a fault that is not there. The Producer stopped the run and closed the job from the results.

- The shopkeeper's score: wins and losses are written down as deeds, and the judge counts them.
- The "Haggle" subject is out of `npc_dialogue.json`. Haggling is on the shop page.
- The button is gray when there is no haggling left today, and the reason stands beside it.
- Prices: a torch of 2 gold cost 1 after a win and 2 after a loss. One try a day; it opens again the next morning. A torch sold for 1 gold before and after a win, because a tenth more of 1 gold is still 1, so the sale's gain has not been seen on a costlier thing.
- The one failed row: `watcher_lines.json` was not in the game's data folder. The Producer copied it there from the design folder. The shopkeeper saying one of the lines has NOT been seen yet; the next run of `t008_haggle_test.py` shows it.
- The healer, item 4: NOT DONE. The GDD (line 325) says that a healer heals all afflictions at once for gold, with rates still open. It is still to be built.
