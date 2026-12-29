piece: preview

The hero on the character creation page has colours now. Pale skin and white fur are still burnt out to white. Read `work/T008/software_report_sw-preview-7.md` first.

What the Producer sees, read from the code and the pictures and not run: your sweep set the preview's own lights to 0.005, 0.01 and 0.02, four times over, and the three pictures are the same. So those lights are not what lights the hero. TownLevel has a sun (DirectionalLight, intensity 10, `Tests/t006_town_level.py` 7 and 99). A directional light has no place and no end, so it reaches the model at Z -50000, and the hard shadows in `sw_yeti.png` look like a sun's.

1. Put the preview's meshes and its two lights on lighting channel 1 only (channel 0 off), so that neither the sun nor any other light of the level reaches the hero. Check that a new part mesh gets the channel too.
2. Then set `dd.preview.lightscale` so that the palest skin keeps its colour and shading beside its square, and the darkest is still easy to see. Sweep widely in one run: 0.0005, 0.002, 0.01, 0.05. Make the best one the default.
3. Add a small test call that picks a skin by its number, guarded like the other test switches so that it does nothing in a shipping build (`DDMenu.h` and `DDMenuCreate.cpp` are yours for this; sw-menu-tidy-1 has them open as well: save whole edits at once).
4. The first clothes may be grey by design: look at the cloth colours in `looks.json` before you call it a fault.

One build, one run: human palest, human darkest, yeti, at the value you chose. Look at the pictures. Ten lines: `work/T008/software_report_sw-preview-8.md`. If the skin is close to its square, that is enough: this is a demo.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `DDCreatePreviewProbe.cpp` is gone already. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
