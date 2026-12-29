piece: whole-game

The lead's words (`producer_talk.md`, "Entry: the character creator is dim, cloudy and blue"): "The charachter creator is awfully dim, cloudy, and blue"

The Producer's words from here on. Done means: the character is bright and clear, in true colors, with no haze and no blue or purple.

Your mend works: the packaged game opened at 4:54 AM and the character is in the preview now. But the whole picture is purple, the character with it, in the package and in the editor alike. Look once at `/mnt/c/src/a8_package/shots/cold_25.png` and `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/creation_human.png`.

Most likely (from the code, not proven): `DDCreatePreview.cpp` stands the model 50,000 units below the level, and the capture still draws the level's fog and sky there, which cover everything in purple. Have the capture draw only the preview's own meshes and lights: a show-only list, and the show flags for fog, atmosphere, volumetric fog, clouds and sky light off; a plain dark backdrop; enough light of its own to see skin, hair and cloth in their true colors. Turn the model so it faces the player at the start (it stands sideways now), and frame it from head to foot.

Also: the arrows for face, hair, beard and clothes are drawn in the same dark brown as a chosen button, so they look switched off. Give them the look of the other buttons, and see that one press changes the picture.

One build, one short run of the creation page: a picture for a human and a yeti, and one after pressing a hair arrow and a skin tone. Report in ten lines: `work/T008/software_report_sw-preview.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
