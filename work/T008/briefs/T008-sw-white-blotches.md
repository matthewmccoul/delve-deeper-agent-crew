piece: settings

The first-start fix works in the finished game: `work/T008/fact_finding/sw-settings-5-producer.md`. One thing on those pages looks wrong, and it is a new job.

What the Producer saw (`C:\src\a8_package\shots\settings_1_page.png`, 1920 x 1200, Medium, no character made yet): behind the dark menu cover, bright pure-white streaks and blotches lie across the top and left of the screen. With Epic, on the creation page, there were a few white specks at the edges in the same places (`races_3_yeti_mage.png`, same folder). Once a hero stands in the town they are gone (`races_4_in_town.png`). They are not the pale specks on the hero's shirt, which are skin showing through.

What that suggests, not checked: a dimmed picture can't hold pure white under a dark cover, so the world behind the page may be giving values that are not numbers, or far too bright, where the camera waits before there is a hero (inside or under something, or at the world's start point). Find out from the code what the view is before a character exists and what lies behind the menu.

Do this: make those pages show a plain dark background, with no white. The simplest fix that works is welcome: for example, a menu cover that hides the world fully while there is no hero, or not drawing the world at all then, which would also spare the graphics card. Keep the hero preview on the creation page working, keep the pause menu in play as it is (the world dimmed behind it), and take nothing out of the game. While you are there, move the Settings button on the creation page so it no longer lies over the Alignment panel.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`, files `DDMenu*.cpp/.h` and `DDCreatePreview.*` if you must. Build once. Anything that is only in the editor must be guarded, since this goes into a finished game. One editor test with one picture of each page if it is cheap; the Producer looks at it in the next package. Report: `work/T008/software_report_sw-white-blotches.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 3600 seconds. End with STATUS, OUTPUTS and ISSUES.
