piece: maps

The big map says "Chests known: 1" and shows no gold mark, probably because chest_01 (X 5300, Y 635) is under the hero arrow. You may edit `Tests/t008_minimap_test.py` (or add a test) and `Source/DelveDeeperTest/DDMinimap.cpp` in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Read first: `work/T008/software_report_sw-map-marks-2.md`, and any Analyst answer for sw-map-marks-2 under `work/T008/fact_finding/`.

Add a `beside_chest(squares, label)` step, take `map_big_beside_chest.png` and a two-squares picture, then decide: draw the chest over the arrow, or shrink the arrow (`ArrowRadiusCells`). Accept when a known chest shows on the big map even while the hero stands on or beside its square. Stop limit: two test runs.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
