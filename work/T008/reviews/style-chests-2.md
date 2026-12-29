Read check:
- work/T008/review_briefs/T008-style-chests-2.md: 7 lines (read in full, this stretch).
- work/inputs/style_guide.md: 149 lines (read in full, this stretch; v0.1 draft, default path).
- work/T008/reviews/style-chests.md: 95 lines (read in full, this stretch; round 1, score 64.5, revise).
- work/T008/assets/chests/chests.png: image viewed (this stretch; 1120 x 1156, four panels).
- work/T008/assets/chests/build_log.txt: 1 file read in the earlier stretch of this run (cat, EXECUTED); scale figures taken from it.
- work/placeholders.csv: 77 lines (read in full in the earlier stretch of this run; grep for "chest" and for "chest_(base|lid|hoard)" EXECUTED this stretch: the only "chest" hit is the mon_2 description, and no row names the new chest files).
- work/inputs/references/information_rules.md: 11 lines (read in full in the earlier stretch of this run; I1 to I7, I1 to I3 HARD).
- work/inputs/references/split_palette.md: 64 lines (read in full in the earlier stretch of this run).
- work/inputs_pictures/: all 41 images (6 dungeon stills, 25 eq1 gallery, 3 typography refs, 7 ui refs) were opened earlier in this run, before the context was summarised. They were not all re-opened in this stretch. The reference comparison below relies on those earlier views.

# Style report

- Candidate: treasure chest, placeholder model set (chest_base, chest_lid, chest_hoard), with shut and open states. Viewer pictures in chests.png.
- Type: asset (3D model and its open state).
- Round: 2 (round 1 was work/T008/reviews/style-chests.md).
- Evidence: STATIC. Judged by eye from chests.png; no pixel measurement was run. The picture is a model-viewer sheet, not a game screenshot, so the scale is checked from build_log.txt (chest about 0.95 m wide and 0.50 m tall, normal size, not the giant-chest fault). The amber line on the lock and the pool of light and floor are not in the model and are not judged here.
- Scope: the chest model only. The HUD, the selection outline (U2), the floor and room light (M2), and the hero's hands are other pieces.
- Round-1 changes, checked: the lining is now dark brown-black with no red fill (P4 fixed); the lock plate is grey and not glowing in all four panels (P3 fixed for the model); the wood is darker with rust-tinted straps (M1 part fixed); the lid is hollow and opens to show its inside (the brief's change).

## Candidate: chests

### Rule table

| Rule | Result | Reason |
|---|---|---|
| P1 (HARD) | pass | No pure white or pure black is visible on the chest in any panel; the darkest areas (lining, shadow under the lid) are brown-black (STATIC, by eye, not measured). |
| P2 | not checked | Counts colours per screen across the whole HUD; outside this piece. |
| P3 | pass | The lock plate is grey metal in all four panels and does not glow; no amber is drawn on the model. The amber target line is an engine piece, checked under U2. |
| P4 | pass | The open lining is dark brown-black, not a red fill. One small red dot sits on the gold heap; it reads as a gem, not as danger, so it is not counted against P4. |
| P5 | partial | The small blue gem on the top of the gold heap is a saturated blue that is not in the palette table (the nearest table colour is Arcane teal #4F8A78). The timber, rust straps and gold are in the table's family. |
| T1 to T4 | not checked | No text on the chest; text is another piece. |
| U1 | not checked | No panel on the chest. |
| U2 | not checked | The 2 px Torch amber outline is drawn by the game around a selected target, not by the model, so the picture cannot show it. Check it in an engine screenshot with the chest targeted (see What to change, item 7). This rule decides the verdict (see Category scores). |
| U3 | not checked | The chest is not a control; its glow is judged under P3. |
| U4 | not checked | No icon on the chest. |
| U5, U6 | not checked | Message log and panel text: another piece. |
| M1 | partial | Rust-tinted straps and the dark, worn plank front read as worn timber and iron. The pale top does not read as dust: it is a spread of regular, dark, roughly rounded blotches over pale grey-brown, which reads as a camouflage or lichen pattern rather than settled grime. Chips on the plank edges are not readable at this scale. |
| M2 | not checked | Floor, pool of light and stone are not in the model. The torchlight panel (d) is warm and dim, which fits the rule for the chest itself, but cold stone and the light belong to the Software Engineer's piece. |
| M3 | partial | The lock plate, bands and straps are matte. The round gold knob on the right of the heap carries a clean highlight and reads as polished metal, which the rule forbids. |
| M4 | pass | The straps are rust-stained, the top is mottled, and the wood is dark and worn; the chest is weathered and not cute. |
| M5 | not checked | Only this one asset is in the sheet; M5 is judged across packs. Check the chest beside the other props in an engine shot. (Round 1 marked M5 pass on the chest's own grade; this round is not scored, because the rule is across packs.) |
| A1 | not checked | Stills only; the lid's motion cannot be judged from a still. |
| A2 | not checked | No floating text in these pictures. |
| A3 | not checked | No effect is drawn in the model. |
| A4 | not checked | Torch flicker cannot be judged from stills. |
| N1 to N6 | not checked | No dialogue, narration or on-screen text on the chest. |
| I1 (HARD) | pass | Nothing on the chest shows enemy HP or mana. |
| I2 (HARD) | pass | No relationship number or bar is shown by the chest. |
| I3 (HARD) | pass | No exact score or stage is shown by the chest. |
| I4 | pass | A visible chest is allowed (GDD, Dungeon view: "visible monsters, objects, traps, and chests use 3D models"). The shut chest shows no contents; the gold appears only when the lid is open. Nothing reveals a hidden feature. |
| I5, I6 | not checked | No seer or god output is shown. |
| I7 | not checked | No message-log text in these pictures. |

Placeholder allowances: none. The three chest files (chest_base_PLACEHOLDER.glb, chest_lid_PLACEHOLDER.glb, chest_hoard_PLACEHOLDER.glb) have no open row in work/placeholders.csv (grep EXECUTED this stretch). The word "placeholder" in the brief or the file names grants nothing; only the register does, so every rule above is scored as it stands. The Asset Curator or the Producer must add open rows if they are to count as placeholders. I did not edit the register. If that happens, section 10 waives M1 and M4 (and M5, which is already not checked), so they leave the scoring. Materials would then rest on M3 alone (0.5 of 1), and the score falls to 76.6, which is a revise. The waiver therefore lowers the score here; it does not lift it, and the piece would need a re-review once the register is updated.

### Category scores

Kept categories: Palette, Materials and environment, Information rules. Dropped: Typography (no text), UI shape and layout (no UI rule can be judged from the model; U2 is an engine check), Animation and effects (stills only), Narrative tone and voice (no text). Kept weights 15 + 15 + 10 = 40, so each kept weight is rescaled by 100 / 40 = 2.5.

- Palette: weight 15 x 2.5 = 37.5. Points: P1 pass 1 + P3 pass 1 + P4 pass 1 + P5 partial 0.5 = 3.5 of 4 checked. 37.5 x 3.5 / 4 = 32.8.
- Materials and environment: weight 15 x 2.5 = 37.5. Points: M1 partial 0.5 + M3 partial 0.5 + M4 pass 1 = 2.0 of 3 checked. 37.5 x 2.0 / 3 = 25.0.
- Information rules: weight 10 x 2.5 = 25. Points: I1 pass 1 + I2 pass 1 + I3 pass 1 + I4 pass 1 = 4 of 4 checked. 25 x 4 / 4 = 25.0.

Sum: 32.8 + 25.0 + 25.0 = 82.8. No HARD rule failed (I1 to I3 and P1 pass), so the verdict rule gives accept (82.8 is 80 or more).

Sensitivity: the accept rests on U2, which is not judged from the model. If the engine shot shows the 2 px amber outline, UI enters at 1 point and the total is 87.5 (accept). If it shows a partial outline, UI enters at 0.5 and the total is 73.9 (revise). If there is no outline, the total is 60.2 (revise). The category weights are then rescaled over 55 instead of 40.

### What to change

Before the chests go into the build (each one is a scored partial; fixing it raises the score):

1. Pale top of the lid (M1). The element: the mottled pale grey-brown top, on the shut chest (visible in the shut panels; the open lid's inside is dark). The Asset Curator asked whether it reads as dust or as camouflage: it reads as camouflage or lichen, not as dust. Change it so the rule's dust is a thin, even film that settles in the lid's grooves and along the iron bands, is thinnest at the top edges where the dark wood shows through, and carries no regular dark blotches. Rule M1: "surfaces read as worn dwarven stonework: cut stone, rust-dark metal, timber, tallow and torch light, moss, bone, dust." Fixing it lifts the score to 89.1.
2. Gold knob (M3). The element: the round gold knob on the right of the heap, which has one clean highlight. Change it to a dull, tarnished, uneven gold so that it no longer reads as polished metal. Rule M3: "no clean polished metal, glass, plastic, concrete or sci-fi panels." This is small and costs little.
3. Blue gem (P5). The element: the small saturated blue gem at the top of the heap. Change it to Arcane teal #4F8A78 from the palette table, or to a dark garnet-brown that sits inside the table's family. Rule P5: "no saturated colors outside the table (no neon, no pastel)."

Engine checks before the chest is treated as final (not model changes; they decide the verdict or the look in play):

4. U2 (gate). The element: the chest while it is the selected target, in an in-game screenshot taken at or after the 10:10 AM build. Check that a 2 px Torch amber outline is drawn round it and that nothing else uses that outline. Rule U2: "the selected target or control gets a 2 px Torch amber outline; nothing else uses that outline." If the outline is partial or missing, the verdict becomes revise (see the sensitivity note).
5. M2 and the light (Software Engineer's piece). The element: the floor, stone and pool of light around the chest in the room. Rule M2: "lighting is dim, warm torch light against cold, dark stone, with deep shadow." Check in the room; the chest's own torchlight panel is already warm and dim.
6. M5 (across packs). The element: the chest beside the other props in the dungeon. Rule M5: "assets from different packs share one look through a common filter, tint or texture treatment." Check that the chest's dark timber and rust match the other props.

Can wait (not scored here; for the polish list):
7. Open lid shape. The shut lid is domed; the open lid's top edge reads straighter (build_log: the deepest point of the open lid's curve is 0.075 m off its chord). This is not a style-guide rule; round 1 asked that the barrel curve be kept in both states. Check the two states side by side in an engine shot, and change it only if they read as two different chests.
8. Hinges and lid detail, grain depth in the planks, and chipped plank edges (round-1 polish list). Check whether the chips read at game distance.
9. A1 (the lid's opening motion) and A4 (torch flicker on the chest): check in motion, not in stills.
10. The darker wood from round 2 is accepted as it stands. Keep it; no further change is asked.

### Reference comparison

No approved (accepted) references yet: the guide's section 8 holds seed rows only. The seeds used here:

- Closest: typography_refs_02.jpg (TSR D&D Basic Set cover). An open timber treasure chest in a torch-lit dungeon, holding gold coins and gems. It matches the candidate in subject: an open timber chest with gold in it, in dim torchlight. I did not measure colours against it; the comparison is by eye.
- ui_refs_05.jpg: a first-person dungeon crawler screenshot; a setting comparison only (dungeon lighting and stone), not a chest comparison.
- eq1_gallery_23.jpg (Claw of the Dragon cover): daylight town reference; not used for the chest, which is a dungeon asset.

Candidate score: 82.8
Candidate verdict: accept

Note: accept sends the chests to the user's approval queue. The accept rests on the rules judged from the picture; the U2 engine check (item 4) must be made before the chest is treated as final.

What would earn my approval: not needed; this candidate is accepted.

Overall score: 82.8
Verdict: accept

REVIEW: approve - chests pass on the model rules judged from the picture (82.8, no HARD rule failed); U2 outline check in an engine shot is the condition, and the pale lid top, gold knob and blue gem should be fixed in the next pass.
