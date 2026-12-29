piece: preview

The magenta hero on the character creation page: the cause is known. Mend it, tidy up after the hunt, and take the pictures. This job replaces sw-preview-4, which was stopped by the Producer because its fallbacks would have been magenta too.

The cause, read from Unreal's source and matched to the 7:16 AM Eastern picture:
- `FSlateColor()` is (1, 0, 1), magenta (`SlateCore/Public/Styling/SlateColor.h` 52-55). `SImage` starts with that colour, and only `SImage::Construct` replaces it, with white by default (`SImage.cpp` 30-33). `SDDTurnView` and `SDDSwatchView` in `DDCreatePreview.cpp` have their own `Construct`, which never sets it. `SImage.cpp` 57 multiplies the picture by it, so green becomes 0. The known patch of 218 172 139 is drawn as 218 0 139 in `probe_page.png`, to the number.

Do, in one build:
1. In `SDDTurnView::Construct`, beside `SetImage(&Brush)`: `SetColorAndOpacity(FLinearColor::White);`.
2. Take out the test aids: `SDDSwatchView`, `SquareTarget`, `PatchTexture`, `ProbeNow`, the probe log lines, the town copy, and their row in `DDMenuCreate.cpp` (about 725-764). Leave `DDCreatePreviewProbe.cpp` for the Producer if you can't delete it. No fallback is needed: no copy into a UTexture2D, no UI material, no hero in the world.
3. The Systems Analyst read that the 512 x 768 picture is squeezed into a 320 x 480 box beside the patches, so the hero looks stocky. Show it whole and in its own proportions.
4. The menu pauses the game (`DDMenu.cpp` 348), and the world's timers stop with it, so the second picture that `Redraw` asks for with `SetTimerForNextTick` is probably never taken. Use a clock that runs during a pause (`FTSTicker`, or the widget's own active timer), and stop it when the page closes.

Then one run of the page test, with new `sw_human.png` and `sw_yeti.png` in `Saved/Screenshots/T008/`. Look at them. The skin must match the highlighted skin square beside it. The lead said of this page that it is "awfully dim, cloudy, and blue": if the hero is still dim or blue with the right tint, set the preview's own lights so that the hero is clear and well lit, in the same job.

Not run by anyone yet: that this mend works. Say plainly in the report what the pictures show. Ten lines: `work/T008/software_report_sw-preview-5.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
