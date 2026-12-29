piece: shop-line-test

The lead's words, exactly: "create but don't implement a new dialog line for the shopkeeper. it still needs to be created, submitted for review, coded, submirred for review, everything like normal, just not written into the game"

From the Producer, and not from the lead: your part is the coding. The approved line is in `work/T008/design/shop_line_test.json`. Copy `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json` to `work/T008/parts_in/npc_dialogue.json` and put the line into that copy, in the shape the game reads, where the file says it goes. Check that the copy is still valid JSON and that the new line is the only difference from the game's file. The game project stays exactly as it is: nothing is written there, and no build or editor run is needed. Report to `work/T008/software_report_sw-shop-line.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
