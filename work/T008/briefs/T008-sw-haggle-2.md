piece: haggle
Haggling works (`work/T008/software_report_sw-haggle.md`). Four small things are left. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`.

1. The shopkeeper's feelings: `sw-watchers` has joined the seven watchers to the game. Let haggling read the shopkeeper's stage in place of the fixed 0, and let a win or a loss be one of the deeds the shopkeeper judges.
2. In `npc_dialogue.json` the shopkeeper still has a "Haggle" subject marked as not finished. Haggling is on the shop page now, so take the subject out.
3. When there is no haggling left today, the button is gray and its reason stands beside it.
4. The healer's paid healing, if the GDD asks for healing of living heroes: search it for "healer". The lead's ruling stands, that a night at the inn heals fully and is free. Reviving works already; leave it alone.

Then run `Tests/t008_haggle_test.py` once more. Report to `work/T008/software_report_sw-haggle-2.md`.

**The judges are joined (the Producer, 12:05 PM).** Each night `DDWatchers::AssessAll` judges the hero through `DDJudge::Judge`, for all seven, and saves the score, the reason and a god's act (`action_id`, `check_name`, `check_bonus`) in the hero's `Watchers`. `UDDGameStore::NoteDeed(id)` writes down a deed each time it happens; `watchers.json` lists the deeds each watcher hears of and the most it counts in a night. Already written down: coins, purchases, sales, haggling, a rest in the dungeon, a bandit attacked.
Part 1 is done by that: `ShopkeeperStage` now finds a real score, and wins and losses are judged. Only check it. From the Systems Designer's review: add to the test the price of one thing before and after a win, for buying and for selling, and that the price on the list is the price paid; take one picture in that same run; and let the shopkeeper say the won and lost lines from `watcher_lines.json`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
