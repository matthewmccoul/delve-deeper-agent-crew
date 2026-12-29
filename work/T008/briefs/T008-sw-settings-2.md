piece: settings-menu

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.

Your own report on the first round is `work/T008/software_report_sw-settings.md`. The Producer's answers to it:

1. **Resume must go back where the player came from.** You reported that when a character already exists, Settings opened from the creation page closes the menu on Resume. That can strand a player who is making a new hero after a death. Mend it: from creation, Resume (and Escape) returns to creation, with what was typed and chosen on the form still there. From the pause menu it closes the menu, as now. If another full page can open Settings, it returns there too.
2. **Window default: fullscreen window.** Write it with the other first-time defaults.
3. The "No limit" label is clipped at the right edge of its button: give it room.

Do not touch anything else. The dungeon walls are being changed by another engineer now (`Plugins/DelveDeeperContent/Source`, `DDDemoGameMode.cpp`, `DDSceneLayout.cpp`): do not edit those files, and if their half-finished code stops your build, wait and try again.

Test: one short editor run that opens creation while a hero exists, types a name, opens Settings, presses Resume, and shows that the creation page is back with the name in it. The packaged-build checks (VSync, quality kept after a restart, old settings replaced) and the Medium and Epic pictures are the Producer's: do not do them.

Write in `Source/DelveDeeperTest/DDMenu*`, `Tests`, and add to your report. Stop limit: 3600 seconds. End with STATUS, OUTPUTS and ISSUES.
