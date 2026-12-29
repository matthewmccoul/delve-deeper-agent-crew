piece: negotiate
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. Talking to monsters: the rules (`work/T008/design/talk-rules.md`, version 4) are approved by the Critic. The engineer before you made a good plan with exact lines: `work/T008/software_report_negotiate.md`, sections 2 and 4. Read that, then only the lines it points to.

Settled by the Producer since: `talk_rules.json` in the data folder is now an exact copy of the design, version 4, and the old code it removed is gone and builds. The bandits' group is `bandits`, and they start at 30, threatening, as the GDD says; `watchers.json` has it. `mon_1` is the cave crawler, `mon_2` the ore golem, `mon_3` the mine wraith. A gift is worth its gold, or the shop's price. A kill after the group gave up its loot pays XP and drops nothing. Nothing else in the rules needs an answer before you build.

Your part is the inside, and nothing else:
1. `FDDTalkState` in `DDGameTypes.h`, saved and loaded beside the watchers. An older save loads with the starting scores. Do this first.
2. `DDTalk.h` and `DDTalk.cpp`, in pieces of at most 250 lines: the score and the stage of each hero with each group (the bandits' score is the watcher's own); one function for each of the five choices, which says whether it is possible and why not, rolls, changes the score, pays XP once for each stage, and gives back the kind of line to say; the day's cap, closed choices, one gift a day, and loot once for each hero and group.
3. A console command, `dd.talk <choice> <group>`, that makes one happen and writes a `DDEVENT talk` line.

It builds. Run a short test that uses the command until the log shows a yes and a no, then saves and loads. Creatures, kills and the boss are the next job, and the box the player sees comes after that. Report: `work/T008/software_report_sw-talk-core.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
