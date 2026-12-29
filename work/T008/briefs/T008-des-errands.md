piece: watchers

Done-list item 22. GDD, "Watchers and Town Characters", on the Mysterious Figure: "He asks the adventurer to do things for him, such as slay a monster, bring him an item, or go to specific coordinates and return to report what was there, and never reveals what these tasks are for. Usually he gives no reward, saying there is still much work to be done; rarely, he rewards the adventurer with rare items."

Today there is one errand, the ore lift (`Plugins/DelveDeeperContent/Content/Data/figure_ore_lift_quest.json`), and it works. After it he never asks again, and no reward is ever given: `SetRewardConfig` in DDQuestComponent is called by nothing.

Write `work/T008/design/errand-rules.md`: a second errand (slay a monster of a named type) and a third (bring him an item), one at a time and in turn, coming round again; the chance of a rare item and which items from the game's own item data; what the errands do to his opinion of the hero. One page, with the few lines he needs in his own voice (short, cold, never saying why) and test criteria.

Read `work/T008/fact_finding/inquiry-systems-homestretch-2.1-squad.md` first. The done-list is `demo_done_list.md` in the crew folder. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Rough is fine; the rule must work and no game rule is left out. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
