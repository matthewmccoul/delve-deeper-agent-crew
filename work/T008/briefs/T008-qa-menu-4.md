piece: rest

The parts of `briefs/T008-qa-menu-2.md` that did not run, after sw-first-start mended the first start (`work/T008/software_report_sw-first-start.md`; if it is not there yet, say so and end). Your script `Tests/t008_qa_menu_2_test.py` crashed on `get_map_name`: mend that. By the menus' own buttons:

(b) Load a saved game from Save & Load: the hero, the day and the gold are back.
(c) The rest page: choose which class earns the XP; the "[now]" mark moves to it. In the dungeon it is the rest page, in town the inn's.
(d) The Character page after a level gained: the new level, HP and the skill point to spend.
(e) On Save & Load at the very start, with no game loaded: Backup, the debug save and load, and New Character are shown. Press each once. A button that cannot do anything there must say so or not be shown; tell what each one does.

One launch if it can be done in one. A picture of each page. Mend nothing in the game. Put any saved games you move aside back. Test: `Tests/t008_qa_menu_4_test.py`. Report: `work/T008/qa_report_qa-menu-4.md`. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.

Added 7:32 AM Eastern by the Producer: only one kind of new hero has been made through the page so far, a Human Neutral Warrior. In the same run make two more through the page itself: a Thief and a Mage, of two other races that the rules allow. Read before you raise the stat that the class can't be taken and that the page says why, and after it that Begin makes the hero.

Added 7:41 AM Eastern by the Producer, one more row in the same run: a gift of gold that counts. Read the group's stage at that moment and its bar in `talk_rules.json` 69 (hostile 5, threatening 15, neutral 30, friendly 45, allied 60), and give the crawlers that much gold: the score goes up. sw-fight-view-1 gave 5 after an item gift had raised the stage to threatening, so a trifle was the right answer there.
