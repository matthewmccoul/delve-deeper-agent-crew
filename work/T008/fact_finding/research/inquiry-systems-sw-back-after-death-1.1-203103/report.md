**Answer: not confirmed for UE 5.8.** No source I could reach settles whether `Shot showui` or `RequestScreenshot(..., bInShowUI=true)` captures widgets added with `AddViewportWidgetContent` in a PIE viewport, or where the file lands. The best reading is that the showui path captures the Slate window, so the menu overlay may appear. That comes from reading code (note 4), not from a test. Run a test before the menu checks rely on it.

**Notes check:** n1, n2, n3 and n4 are all present. I did not read the other files in this folder (q1–q4, review*), as they are outside the four notes named.

**Findings, with sources**
- Game code: `AddViewportWidgetContent` is called at DDCombat.cpp:253 (priority 50) and DDMenu.cpp:337 (priority 100, menu frame). Game code has no screenshot calls. I checked this by grep: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/
- Epic API (labeled UE 5.9; notes n1, n2 report it, I did not open it): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FScreenshotRequest/RequestScreenshot. `bInShowUI` means "Whether or not to show SlateUI." The screenshot can be read from memory via the viewport's `OnScreenshotCaptured` delegate. No save directory is given.
- Epic taking-screenshots doc (labeled 5.9; n1 and n3 report it, I did not open it): https://dev.epicgames.com/documentation/en-us/unreal-engine/taking-screenshots-in-unreal-engine. HighResShot works in PIE. The default folder is `Saved\Screenshots\Windows` in the project. It has no UI option and says nothing about widgets.
- Forum bug report, UE 5.8.1, Aug 16, 2026, opened by me: https://forums.unrealengine.com/t/slate-fslaterhirenderer-screenshotstate-causes-editor-crash/2744185. With the editor window minimized or occluded, `Shot showui` never completes: no file is written and TakeScreenshot returns false. The editor crashes on the render thread minutes later. A follow-up (Sep 30, 2026) reports the same on 5.8.2. Its claim that 5.8.3 is unchanged comes from reading source, not from a test. This is user-reported, not Epic.
- Engine code (note 4 only, unverified): GameViewportClient.cpp:4288-4301 parses `showui`; 2378-2418 calls `FSlateApplication::TakeScreenshot` on the window when bShowUI is set; restrict-to-viewport uses the game viewport widget at 2397-2404. I could not check these lines. The install path /mnt/c/Program Files/Epic Games/UE_5.8 is not reachable from this session.
- Community thread, "HighResShot with UUserWidget," https://forums.unrealengine.com/t/highresshot-with-uuserwidget/49110, not opened by me. One post says HighResShot skips UMG and HUD because they draw after the GBuffers. Another says `Shot ShowUI` captures UMG. Both are single-user reports.

**Where the notes disagreed**
- Does showui capture UI? n2 and n3 cite the 49110 thread for yes. n1 cites it for "HighResShot does not." Only forum posts back either claim.
- Thread 49110 date: n1 says undated, n2 says 2015, n3 says 2021. Not resolved, since I did not open it.
- 5.8.2/5.8.3: n1 says the path is unchanged in both. The forum shows 5.8.2 reproduced and 5.8.3 only by source reading.
- Save path: n1 and n3 cite the Epic doc, while n2 and n4 say they did not find it. The doc is labeled 5.9 and gives the HighResShot folder, not confirmed for the bShowUI overload.

**Not found**
- An official 5.8 statement on whether bShowUI captures `AddViewportWidgetContent` widgets in PIE.
- The save directory for `Shot showui` or the bShowUI overload in 5.8. The engine source was not reachable.
- Whether the bShowUI branch runs in an embedded PIE viewport. It needs a valid `GetWindow()` (note 4 cites GameViewportClient.cpp:2380). Not verified.
- Whether our test scripts use HighResShot. n4 reports `take_high_res_screenshot` in T003, T004 and T006 scripts. I did not check.

**Unsure (my inference, no source states it)**
- If the editor window is visible and valid, a showui capture should include the menu overlay, because the widget sits in the window's tree. Untested.
- Automated runs with the editor minimized or in the background may fail or crash the editor. Check the window state first.
- HighResShot probably misses the menu, per community reports, but that is weakly sourced.
- Next step: one PIE session with a visible window and the menu open. Run `Shot showui`, check `Saved\Screenshots\Windows`, and compare with a HighResShot shot.
