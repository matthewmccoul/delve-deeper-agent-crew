piece: whole-game

The packaged game opened for the first time at 4:22 AM. It starts, reads its rules and shows character creation. Look once at `/mnt/c/src/a8_package/shots/cold_25.png`: the preview is a purple sky with no character in it, and the arrows for face, hair, beard and clothes are greyed out. In the editor the same page works.

The body meshes are in the package (`Content/T007/body_m`, `body_f`, `Content/T008/elf` and so on, in `/mnt/c/src/a8_package/out/Windows/Manifest_UFSFiles_Win64.txt`), so something that finds or shows them works only in the editor. Look for: finding assets by listing folders on the disk or through the Asset Registry, `WITH_EDITOR` code, mesh or skeletal data that needs a cook flag (for example CPU access), a material without the "used with skeletal mesh" flag, and paths to `/Engine/BasicShapes/...`, `/Game/Props` or `/Game/Materials` loaded by name only and so never cooked. The start is `DDCreatePreview.cpp` and `DDAssets.cpp`. The purple is the sky or a missing material: find which.

Then go through every asset the code loads by name (`LoadObject`, `StaticLoadObject`, `FObjectFinder`, string paths in the data files) and check it against the manifest; anything missing will be missing in play as well. Mend it in code or in `Config/DefaultGame.ini`. You may not make assets. One editor build. The Producer packages again. Do not touch `C:\src\a8_package`. Report: `work/T008/software_report_sw-package-look.md`.

When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
