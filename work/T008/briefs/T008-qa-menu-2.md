piece: rest

The start menu and the rest page, through their buttons. (a) New Game leads to the creation page, and a hero made there (name typed, race, class, points, Begin) stands in town. (b) Load brings back a saved game: the same hero, day and gold. (c) On the rest page, a hero with two classes picks which class earns XP until the next rest, and the next XP goes to that class. (d) Close the Character page and open it again after a level: the numbers are right. Report: `work/T008/qa_report_qa-menu-2.md`.

Press the menus' own buttons (`dd.click "<label>"`), not the functions behind them: the functions have passed their own tests already. No walking. One launch, short, with a picture of each page. If a label cannot be pressed that way, say which one and go on. What fails goes in the report with the row and the picture; mend nothing in the game.

The done-list is `demo_done_list.md` in the crew folder. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`; the test helpers are in `Tests/`. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
