piece: watchers
A small job: a god's gift. The gods judge the hero each night, and one who is friendly or allied may choose to give an item. The choice is made and saved already: in `JudgeOne` (`DDWatchers.cpp`), `State.ActionId` is `give_item` on such a night. Nothing happens after that yet. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`.

The rule, from the design: one creature in the dungeon carries the item until it is killed. It never lies on the floor, and it never appears in the hero's pack.

1. When a god picks `give_item`, choose one item and one kind of creature (`mon_1`, `mon_2` or `mon_3`; never a bandit or the boss), and keep both with that watcher's state on the hero, saved and loaded with it. If a gift from that god is still out there, leave it as it is and give no second one.
2. The items for each god go in `watchers.json`, as a short list for each, from the things in `items.json`. Marked PROPOSAL. Good: healing and protection. Neutral: useful tools. Evil: weapons.
3. In `ResolveMonsterKill` (`DDGameStore_Play.cpp`), the next kill of that kind by that hero drops the item, beside its usual loot, and the gift is spent. A kind that gave up its loot by talk (`TalkLootTaken`) still drops a god's gift.
4. Log one `DDEVENT god gift` line when it is placed and one when it is found.

A short test, `Tests/t008_god_gift_test.py`, with `Tests/dd_moves.py` and `Tests/t008_judges_test.py` as the pattern: make a god friendly, pass nights until a gift is out, kill one of that kind through the store, and see the item on the ground; save and load in between. Report: `work/T008/software_report_sw-god-gift.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
