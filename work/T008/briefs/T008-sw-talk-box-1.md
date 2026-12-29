piece: negotiate

One small step of the talk box. Start from `work/T008/software_report_sw-monster-talk-3.md`, sections 2 and 3: the last engineer read everything and gives the line numbers, so read only those lines. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`. 

Do only these: item 1 (a hint keeps only things with a place, and has a readable name) and item 2 (the Trade choice in the talk box, clamp 0..5; until the pick list exists it trades the first pack item, as the gift does now). Decided by the team: a monster may hint at a room, a monster area or a secret door (`talk-rules.md` 58). After a kill, a monster group does not trade with that hero. The bandits are different, because the GDD says killing a few of the crew "is not necessarily permanent if the adventurer later proves a useful partner": they trade again when their standing with that hero is threatening or better and one of them is there to talk to.

`TalkTrade` always says "trade": show the trade-plus-gold words when `GoldPaid` is above 0. One build. No test. Report in ten lines: `work/T008/software_report_sw-talk-box-1.md`.

When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
