piece: shop-line-test

The lead's words, exactly: "create but don't implement a new dialog line for the shopkeeper. it still needs to be created, submitted for review, coded, submirred for review, everything like normal, just not written into the game"

From the Producer, and not from the lead: your part is the last review. The Software Engineer's work is `work/T008/parts_in/npc_dialogue.json`. Check without the editor that it is valid JSON in the shape the game's dialogue loader reads, that the approved line in `work/T008/design/shop_line_test.json` is there word for word, that it is the only difference from the game's own `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json`, and that the game's own file does not have the line. It is not in the game, so there is nothing to play. Write to `work/T008/reviews/qa-shop-line.md` and end your reply with one line: `REVIEW: approve` or `REVIEW: reject - <why>`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
