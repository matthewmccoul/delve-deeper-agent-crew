piece: whole-game

The lead's words (`producer_talk.md`, "Entry: the character creator is dim, cloudy and blue"): "The charachter creator is awfully dim, cloudy, and blue"

The Producer's words from here on. Read `work/T008/software_report_sw-preview.md`: haze, framing, turning and arrows are mended, and the figure is still pure magenta (`Saved/Screenshots/T008/sw_human.png`). Done means true colors: skin, hair and cloth as chosen.

What the pictures say: every part is magenta, skin, hair, cloth and shoes alike, and before the haze was taken away the blue sky was purple. So the green is probably lost from the whole picture, and not from one material (inferred, not proven). Do not guess at it. Find where it is lost first: in the editor, read one pixel of the figure straight from the render target (`UKismetRenderingLibrary::ReadRenderTargetRawPixel` or `ExportRenderTarget`). If green is there, the loss is in how the page draws it (the brush, the target's format or its alpha). If it is not, the loss is in the capture: try an 8-bit target (`RTF_RGBA8_SRGB`), another capture source (`SCS_SceneColorHDR`, `SCS_BaseColor`), and a plain gray material on one part, all in one build behind a debug switch, so that one run tells them apart. The research team may have written `work/T008/fact_finding/sw-preview*-research.md` by then: look. You may build as often as this needs. Take the debug switch out at the end.

Then a background a little lighter than black, and let the tests press the hair arrow and the skin squares (a name or an index for `dd.click` in `DDTestInput.cpp`). Pictures: a human, a yeti, one after a hair arrow, one after another skin tone. Report in ten lines: `work/T008/software_report_sw-preview-2.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
