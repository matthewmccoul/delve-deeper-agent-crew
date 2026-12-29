Read check:
- work/T008/review_briefs/T008-style-chests-3.md: 7 lines
- work/inputs/style_guide.md: 149 lines
- work/inputs/references/information_rules.md: 11 lines (rules I1 to I7, scored as section 7)
- work/T008/reviews/style-chests-2.md: 108 lines (my round 2)
- work/T008/software_report_sw-chest-open.md: 64 lines
- work/T008/assets/chests/build_log.txt: 11 lines
- work/placeholders.csv: header read; searched for `chest_base|chest_lid|chest_hoard`: no matches
- work/T008/assets/chests/chests.png: image viewed (1120x1156, four panels)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/chest_look_shut.png: image viewed (1280x720)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/chest_look_open.png: image viewed (1280x720)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/chest_look_empty.png: image viewed (1280x720)
- work/inputs_pictures/: all 41 images viewed this run (dungeon_stills_01-06, eq1_gallery_01-25, typography_refs_01-03, ui_refs_01-07)

All evidence is STATIC: I looked at pictures and read files. I ran no viewer, no editor and no test. I could not read the screenshots' file times, because listing outside the crew folder is blocked.

# Style report

Candidate: chests (chest_base_PLACEHOLDER.glb, chest_lid_PLACEHOLDER.glb, chest_hoard_PLACEHOLDER.glb), as the model sheet shows them and as they look in the game.
Type: asset (prop, 3D model), with in-game pictures
Round: 3

The pictures are valid. All three in-game pictures show the mine: cut stone walls and floor, no grass. Each shows one chest at the right size, about knee height in front of the player, so these are not from the build with the giant chests. The amber box round the chest belongs to `target-outline` and is not judged here. The debug lines are not judged either (temporary note t008-debug-readout). Both title labels are old: the sheet says "round 2" and the game says "Torches 0 of 3".

What this round asked for, and whether it was done (chests.png):
- Lid dust: done. The lid top is now even, dark, weathered timber under rust-dark straps, and the camouflage blotches from round 2 are gone. The dust film is so thin it hardly reads, but it is even, and even is what I asked for.
- Goblet (my "round gold knob"): done. It is now a dull, lumpy gold shape on the right of the heap, with no clean bright highlight.
- Blue gem: done. By eye it is a muted teal-green that matches Arcane teal #4F8A78. I did not measure it. The other gem is a small dark red.

| Rule | Result | Reason |
|---|---|---|
| P1 (HARD) | pass | No pure white or pure black on the chest, in the sheet or in the game; P1 is about UI and text, and the chest adds none. |
| P2 | not checked | P2 counts the colours on a whole screen, and the HUD on that screen is not this candidate. |
| P3 | pass | The chest uses no Torch amber as decoration; the amber box round it is the separate `target-outline` piece. |
| P4 | pass | The only red is one small gem in the hoard, which reads as a jewel colour, not as Ember red used for decoration. |
| P5 | partial | The round-2 fault is fixed: the gem is now Arcane teal, not saturated blue. But in the game the chest shows as a bright, saturated orange timber (chest_look_shut.png), well away from the dark umber wood of the model sheet. |
| M1 | partial | The model sheet passes in full: worn dark timber, rust-dark iron straps and corners, a matte grey lock plate and a dark lining. In the game the timber reads as light, fresh orange board, and the "rust-dark metal" straps fade into the same orange. |
| M2 | partial | In the game the light is warm, which is right, but the stone round the chest is warm orange-brown rather than "cold, dark stone", and there is no "deep shadow" near the chest. The chest is lit brighter than the floor it stands on. This depends mostly on the room's light, not on the asset. |
| M3 | pass | No clean polished metal: the goblet is dull now, and the lock plate and straps are matte. The flat disc on top of the heap has a slightly lighter rim, which is minor. |
| M4 | pass | The chest is weathered and heavy, with a domed lid, iron bands and squat feet, and nothing about it is cute. |
| M5 | pass | In the game the chest shares the room's warm cast and does not stand apart from the stone as if it came from another pack. (The pale board and pale hands in the same pictures belong to other pieces.) |
| I1 (HARD) | pass | The chest shows no enemy HP or mana. |
| I2 (HARD) | pass | The chest shows no relationship numbers, bars or meters. |
| I3 (HARD) | pass | The chest's prompts ("Entry hall chest, by the gallery door", "E  Open the chest", "(open)") give no score, stage or hidden mechanic. |
| I4 | pass | It is a visible chest, not hidden loot; the GDD lists visible chests with indicators. Nothing on it gives away a hidden feature. |

Dropped categories: Typography (no text in the asset), UI shape and layout (U2 belongs to the separate `target-outline` piece, and U1 and U3 to U6 do not apply to a prop), Animation and effects (I saw no motion; the open state is still pictures), and Narrative (the log lines "The lid creaks up.", "You find 3 gold." and "You find Healing potion." come from the chest-open code, not from this asset). These are the same categories dropped in round 2.

Placeholder allowances: none. The brief and the file names call the chests placeholders, but `work/placeholders.csv` has no row for chest_base, chest_lid or chest_hoard, so section 10 grants nothing and every rule above is scored. (If the register held an open row for them, M1, M2, M4 and M5 would be waived and the score would be 32.8 + 37.5 + 25.0 = 95.3. The verdict would be the same.)

Category scores:
Kept weights: Palette 15, Materials 15 and Information 10, total 40, so each weight is multiplied by 100 / 40 = 2.5.
- Palette: 37.5 x (P1 1 + P3 1 + P4 1 + P5 0.5) / 4 = 37.5 x 3.5 / 4 = 32.8. The model's colours are right now; only the in-game orange keeps P5 at partial.
- Materials and environment: 37.5 x (M1 0.5 + M2 0.5 + M3 1 + M4 1 + M5 1) / 5 = 37.5 x 4 / 5 = 30.0. The asset is right; how it looks under the game's light is what costs points.
- Information rules: 25 x 4 / 4 = 25.0. The chest gives nothing away.

Overall score: 87.8 (32.8 + 30.0 + 25.0). It was 82.8 in round 2. No HARD rule fails.

What to change:

Must change before the chests stay in:
1. Which way the chest faces, or which way its lid opens (staging; owners: whoever places the chests and whoever owns the chest-open code). In chest_look_open.png and chest_look_empty.png the lid swings up toward the player, and its domed back hides the inside. The player sees no gold, no goblet and no gem, only a wall of lid. The lock plate does not show in the shut picture either, so the player looks to be standing at the back of the chest. Turn the chest so the lock plate faces the way the player comes in, as in the model sheet, so that the open lid falls away from the player and the hoard shows. This is not a rule of the guide, but a chest whose treasure is never seen is wrong, not just rough. The guide's split-palette reference (drab dungeon, vivid contents) depends on the contents being seen.
2. The in-game orange (P5, M1, M2; owners: the Software Engineer for the light and import, the Asset Curator for the material). In the game the chest shows as bright, saturated orange timber, while the same model under the viewer's torchlight is dark umber wood with rust-dark iron. Find out whether the cause is the room's light, the player's torch, or the material coming in too bright, and bring the chest back to "rust-dark metal, timber" (M1) under "dim, warm torch light against cold, dark stone, with deep shadow" (M2): darker than the floor round it, not brighter. Take one new picture with the lock side toward the player, so the fix and item 1 can be judged together.

Can wait (fine for a rough demo):
3. The lid dust is now so thin it hardly reads. If the final chest wants dust, make it a little stronger, but keep it even (M1).
4. The flat gold disc on top of the heap has a slightly lighter rim. Dull it to match the goblet (M3).
5. The things already listed in round 2: a straighter chord inside the open lid (build_log.txt still gives 0.075 m), hinges that show, wood grain, chipped edges, and A1 and A4 seen in motion once the lid animation can be watched.

Reference comparison:
- typography_refs_02.jpg (Basic Set cover): still the closest picture. Its open chest stands with its lid thrown back, away from the viewer, and the gems and gold spill toward us. The model sheet's open panels now match it in shape and in colour: dark wood, a vivid heap. The in-game pictures do not, because the lid faces the player and the heap is hidden.
- eq1_gallery_16.jpg and eq1_gallery_18.jpg (gold heaps): the hoard's warm, dull gold and its few small jewels sit well with these heaps now that the goblet is dull and the gem is teal.
- dungeon_stills_01 to 06 and ui_refs_01 to 07: here the stone is cold grey or teal, and warm light falls in pools. The in-game pictures show the whole room washed one orange, chest included. That clash is with the room's light more than with the chest, and it is why M2 is partial.

Verdict: accept
