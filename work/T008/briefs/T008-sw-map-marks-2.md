piece: minimap
A short job in one file, `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMinimap.cpp`. The UI/UX Designer sent the map back a second time: `work/T008/reviews/ux-map-2.md`. What they said is right already stays as it is.

**Why the colours come out too light (measured by the Producer, 5:58 PM Eastern).** The numbers in lines 12 to 23 are the palette's screen values divided by 255, but the game takes them as linear light and brightens them. The floor is written as 0.78, 0.70, 0.52 and shows as #E5DABF. The dark edge is written as Pit black #14110F and shows as #50453F. The panel shows as #786D5D. So a palette colour typed in the same way would come out too light again. Turn it with `FLinearColor::FromSRGBColor(FColor(r, g, b))`, or `FLinearColor(FColor(r, g, b))`.

1. **Palette colours, turned the right way:** the panel becomes Deep umber #2A211B, and the edge, the shut door, the chest, the way up and the arrow keep the palette names that they have in the code. Leave the floor, the walls, the open door and the words as they are. They were chosen by eye and they read well.
2. **The big map:** a border and the unknown ground in Dungeon stone (its value is in `work/inputs/style_guide.md`), on the Deep umber panel.
3. **The way down:** the way up's three steps, mirrored, with the same dark edge and in the same Bone. Add its row to the key, with the words "Way down", which are in line 47 already (PROPOSAL). The coral square goes.
4. **The chest beside the hero:** the review could not see a known chest on the big map. By the numbers the arrow should not cover a chest one square away, so look before you change anything: take the big map with the hero two squares from a known chest, and once more with the hero one square from it. If the arrow covers it, make the arrow smaller. If the chest is missing, find out why and mend it.

It builds, EXIT=0, and the map's test runs once more. Leave the pictures as `map_small.png`, `map_big.png` and `map_big_beside_chest.png` in `Saved/Screenshots/T008/`. Then measure the panel, the edge and the way down in the picture itself, and write the values that you find in the report, beside the palette's.

The research team looked for a written source on this and found none: `work/T008/fact_finding/inquiry-systems-sendback-9.1-research.md`. The measurement above stands in its place, for `DrawRect` only. `DrawText` was not measured, so leave the words' colours alone.

The Development Systems Analyst's answers are in the reply of `T008-inquiry-systems-sendback-9`. Report: `work/T008/software_report_sw-map-marks-2.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
