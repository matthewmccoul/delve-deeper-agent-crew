piece: settings-menu

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.

You asked the Systems Analyst (sw-settings-2.1). The answer is in `work/T008/fact_finding/sw-settings-2.1-analyst.md`. Read it before you start. The preview figure is reused and not copied; that question is closed.

It found a fault that stops the shipped game from building: `DDMenuPages::ParkCreation()` and `DropParkedCreation()` in `DDMenuCreate.cpp` were put inside the `#if !UE_BUILD_SHIPPING` block that belongs to the test command `dd.skin`, and `DDMenu.cpp` calls them everywhere.

1. Move those two functions out of that block, and put the `dd.skin` comment back together above its own command.
2. Look through the other code you added in rounds 1 and 2 for the same slip: anything the shipped game calls must be outside such a block.
3. When the creation form is parked and the menu closes, remove the preview figure too, if that is a small change.
4. Build the editor once. No editor test: the Producer packages the shipped game next, and that is the test.

Write only in `Source/DelveDeeperTest/DDMenu*`, and add a few lines to `work/T008/software_report_sw-settings.md`. Another engineer is testing the walls in the editor: wait your turn for the build. Stop limit: 1800 seconds. End with STATUS, OUTPUTS and ISSUES.
