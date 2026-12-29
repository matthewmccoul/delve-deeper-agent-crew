piece: whole-game

The GDD: "Raising a group's stage grants XP, and so do other negotiated outcomes, such as loot or help. Each stage change grants XP only once per group. The negotiation path is meant to yield more XP than combat. Specific values are TBD in balancing". Today the steps pay 10, 20, 30 and 40 for each group, once, and a kill pays 25 to 90, 200 for the boss (`/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/talk_rules.json` near 160-175, `monsters.json`, the defaults in `DDTalk.cpp` near 24-37).

Set the numbers so that the talking path pays more than the fighting path, and say what you compare: one group met once, talked up as far as a hero usually gets, against killing that group; and the same over several days, when killed groups come back and a stage pays only once. Keep every rule as it is: a stage pays once for each group, a flight pays very little. Watch the pace of levels 1 to 10 (`rules.json`, xp_need), so that one gift does not jump a level.

Change `talk_rules.json` yourself if numbers there are enough, keep it valid JSON, and check in `DDTalk.cpp` that the game reads them and not its own defaults. If code is needed, change nothing and say exactly what. Leave `rules.json`, `monsters.json` and `traps.json` alone: an engineer is about to edit them. If you want a number changed there, say which.

Write the decision with the sums before and after in `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/decisions-talk-xp.md`, at most 30 lines, marked PROPOSAL (the lead has said that the crew decides). When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
