piece: preview

The figure on the character creator is still pure magenta (red 255, green 0, blue 255 on the lit side) in the pictures of 6:12 AM Eastern, `Saved/Screenshots/T008/sw_human.png`. The lead asked for this page to be put right. Two engineers have worked on it: `work/T008/software_report_sw-preview.md`, `software_report_sw-preview-2.md` if it is there, and `fact_finding/sw-preview.1-research.md`.

What the Producer read in the records, for you to test and not to take on trust:

- sw-preview-2's probe ran on the first frame of the page (frame 1, 11:01:29 UTC, `Saved/Logs/DelveDeeperTest-backup-2026.12.27-11.02.25.log`, lines `preview_probe`; these use UTC, which is five hours ahead of Eastern). It read green as present, and the page's drawing was blamed. But what it read was grey: head 0.557 0.530 0.553, and a base colour of 0.2158 for skin and cloth alike. 0.2158 is the engine's default grey, not the skin's colour (0.74 0.52 0.38 or the texture). So the probe may have seen a stand-in material before the real one was ready, and the magenta may come later. Nobody has read the target at the moment the page is magenta.
- The art is not magenta: the skin texture in `work/T007/assets/body_m/body.glb` has a mean of 218 172 139; the colours painted on the body's points are white; hair and clothes have none.
- The picture is taken only when the looks change and once more on the next tick. A material that becomes ready later is not in it until the next change.

One build, with every reading in it, so that one run settles it:
1. At 1, 5 and 10 seconds after the page opens: read the target (final colour and base colour) at the head, the chest and the clothes; log each slot's material name, its parent, whether its shaders are ready and whether it is made for skeletal meshes.
2. Beside the figure, for the test only, draw a small target filled with a known skin colour (218 172 139) through the same brush. If that comes out wrong, the page is at fault; if it is right, the figure's material is.
3. For the test only, a copy of the same body in the town in front of the normal camera, one picture. If that is magenta too, it is the material everywhere.

Then mend the cause it shows, take the test aids out, and take the three pictures again. The picture must be looked at before you call it done: skin the colour of the chosen square, hair and clothes in their own colours. If the cause turns out to be the asset's material, say exactly what is wrong with it; the Asset Curator owns the assets and you do not make any.

A step to fall back on if the cause is not found in that one run: give the preview its own simple lit material from the engine (one that takes a colour and a texture), set for each slot by code. Rough is fine, a magenta hero is not. Report in ten lines: `work/T008/software_report_sw-preview-3.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Reference (study only): `/mnt/c/Users/matth/DelveDeeperTest_bake`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
