piece: settings-menu

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.

## The lead's words (December 27, 2026)

> our demo is taking a 14th gen i9 and a 4080 laptop gpu and pushing them to HOT near immediately.

> i'd also like to set settings to the middle somewhere on default and have a menu to change that

## What follows is the Producer's, not the lead's

What was found: the packaged game has no frame limit and no VSync, and every quality group except resolution sits at 3 (Epic). See `%LOCALAPPDATA%\DelveDeeperTest\Saved\Config\Windows\GameUserSettings.ini`. `[SystemSettings] t.MaxFPS=60` was added to `Config/DefaultEngine.ini` today as a stopgap. A value set there outranks the game's own user settings, so a menu could not change it: move the default into the user settings and take that stopgap out. `Config/DefaultEngine.ini` holds a security token: never print, copy or quote that line.

Build a **Settings** page in the game's menu, beside Save & Load and Help (`Source/DelveDeeperTest/DDMenu.cpp`, `DDMenu.h`), in the menu's present style. Use Unreal's own `UGameUserSettings`; do not write a second settings system.

On the page:
1. Overall quality: Low, Medium, High, Epic. **Default: Medium** (the middle).
2. Frame limit: 30, 60, 90, 120, 144, No limit. **Default: 60.**
3. VSync: on or off. Default: off, since the frame limit does the work.
4. Window: fullscreen window or windowed.

A change takes effect at once, is saved, and is still there after the game is closed and opened again.

The defaults must also reach a player who already has a `GameUserSettings.ini` from an earlier package (it says Epic and no limit). Do that once, without wiping choices made later on the new page.

A new player sees the character creation page first. The settings must be reachable from there as well, or the page must say how to reach them.

## Out of scope
The dungeon walls, meshes and materials (`Plugins/DelveDeeperContent/Source`): a separate piece, not decided. Do not change lights, colours or the Debug Notes box. No new art.

## Paths
Write in `C:\src\a8_freeform_unreal\DelveDeeperTest\Source\DelveDeeperTest`, `Config` and `Tests`, and your report `work/T008/software_report_sw-settings.md`.

## Done when
- It builds.
- One run, in the real editor window with one focus at launch: open the page, change each setting, and read back the engine's live values (`t.MaxFPS`, `r.VSync`, the scalability levels) after each change. Reopen the settings from disk and show that they held.
- One picture of the page. A picture is to look at once and is never a gate.
- Compare one torch-lit dungeon view and one town view at Medium and at Epic, and say plainly if Medium loses anything that a player needs to see.
- The editor log is read, and new warnings are reported.

Time any run that measures speed only when nothing else is building. Keep each test run short. Stop limit: 6000 seconds. Say what you ran and what you did not run.

End with STATUS, OUTPUTS and ISSUES.
