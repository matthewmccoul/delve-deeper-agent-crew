Read check:
- work/T008/review_briefs/T008-style-hands-2.md: read (5 lines).
- work/T008/reviews/style-hands.md: read (100 lines, previous round, for comparison).
- work/inputs/style_guide.md: read in full (150 lines).
- work/inputs/references/information_rules.md: read (11 lines), rules I1 to I7 scored under Information.
- work/placeholders.csv: searched with Grep for hand, sword, shield, arm, hero, blade and torch (76 rows); no `open` row covers the hero's hands, sleeves, arms, held blade or board.
- Screenshots (STATIC, image viewed): /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/beside_shopkeeper_light_hero.png, beside_shopkeeper_dark_hero.png, mine_light_hero.png.
- work/inputs_pictures/: all 41 images opened (image viewed): dungeon_stills_01 to 06 (01, 02, 03, 04, 06 .png; 05 .webp), ui_refs_01 to 07 (.jpg), typography_refs_01 to 03 (.jpg), eq1_gallery_01 to 25 (.jpg). eq1_gallery_23.jpg confirmed as the cover of Claw of the Dragon (Endless Quest Book #34).
- Temporary notes in force for T008 (t008-debug-readout, t008-giant-chests, t008-hobb, t008-job, t008-reviews, t008-run-command, t008-town-daylight, t008-walls) were read at session start and applied.
- Timestamps: not confirmed. A Bash `ls` on the screenshot folder was refused by the sandbox, so I could not read file times. Town screenshots show open sky (STATIC inference that they are after the 10:10 build). The mine screenshot's orange wash matches the pre-fix chest blur described in t008-giant-chests; its time is unknown.

# Style report

Candidate: hands (the hero's hands, sleeves, held blade and left-hand board, as shown in the three pictures named by the brief)
Type: asset (first-person hands and held item, in town and in the mine)
Round: 2 (previous round: `work/T008/reviews/style-hands.md`, score 80.0, revise)

Reading of the names: `light` and `dark` in the file names are read as the two hero skin variants (HUD names Ada and Dara, same town light), not as lighting. Confirm with the Producer (see ISSUES).

Rule table:

| Rule | Result | Reason |
|---|---|---|
| P1 (HARD) | not checked | P1 governs UI and text. The hands and blade are neither. The HUD text is not the candidate. No pixel readings were possible by eye. |
| P2 | not checked | Per-screen colour count cannot be judged by eye. Town screens are exempt from palette-dim rules under t008-town-daylight (whether P2 applies to town is an open question, see ISSUES). The mine picture's light is not judged until retaken (t008-giant-chests). |
| P3 | not checked | No Torch amber is placed on the hands or blade. The mine picture's orange wash may be the pre-10:10 blur, so it is not judged. |
| P4 | pass | No Ember red appears on the hands, sleeves or blade in any of the three pictures. |
| P5 | partial | beside_shopkeeper_light_hero.png: Ada's hands are a cool near-white glove, off the palette table and pastel-leaning. beside_shopkeeper_dark_hero.png: Dara's hands are warm tan with finger modelling, in the Bone family. Whole candidate partial because one variant still fails. |
| T1 to T4 | dropped | No text or typeface in the candidate. |
| U1 to U6 | dropped | No UI panel is the candidate. |
| M1 | partial | The blade is bare bright steel with no rust-dark metal or dust, and the hands are clean. The left board and sleeve cuffs show some wear, so the rule is only partly met. |
| M2 | not checked | Town is in daylight (t008-town-daylight), so M2 does not apply there. mine_light_hero.png shows a flat orange wash on the hands and board, with no torch held ("Torches 0 of 3"). It matches the pre-10:10 chest blur in t008-giant-chests and its time is unconfirmed, so it is not judged. |
| M3 | partial | The blade has a bright specular line on its edge in all three pictures, which reads as polished metal. Ada's hands read as smooth glossy gloves, close to plastic. Dara's do not. |
| M4 | partial | Both sets of hands are clean and unmarked (no scars, grime, nicks or worn cuffs) and read as neat, not weathered. Ada's are smooth and mitten-like. |
| M5 | partial | Ada's hands clash visibly with the shopkeeper's warm pale peach hand at the right edge of beside_shopkeeper_light_hero.png. Dara's match the shopkeeper's skin in the same picture. Ada's variant fails M5 as the brief describes it. |
| A1 | not checked | A still cannot show movement. |
| A2 | not checked | No floating text is on the hands in the stills. |
| A3 | not checked | No effect is placed on the hands. The mine's orange glow may be the pre-fix blur and is not judged. |
| A4 | not checked | No torch flicker is shown in the stills. |
| N1 to N6 | dropped | No dialogue or narrative text is the candidate. |
| I1 (HARD) | pass | No enemy HP or mana is shown. The only HP and Mana shown are the hero's own (HUD "HP 13 / 13", "Mana 4 / 4"). |
| I2 (HARD) | pass | No relationship number, bar or meter is shown. The HUD bars are HP, Mana and XP only. |
| I3 (HARD) | pass | No line states an exact score or stage. The prompt "E Talk to the shopkeeper  R Something else (1 of 3)" names none. |
| I4 | pass | The held board and blade are shown openly, and no hidden feature is revealed by the hands. |
| I5 | not checked | No seer on screen. |
| I6 | not checked | No god influence shown. |
| I7 | not checked | No message log is in the candidate pictures. |

Placeholder allowances: none. No `open` row in work/placeholders.csv covers the hero's hands, sleeves, arms, held blade or left-hand board. T006-torch_hand is a torch grip model and is not the hero's hand. So M1, M2, M4, M5 and A1 are scored and not waived.

Category scores:
Rescaling: Typography, UI, Narrative and Animation are dropped. Animation has no rule checkable on stills (A1, A2, A3, A4 all not checked). Kept weights: Palette 15 + Materials 15 + Information 10 = 40. Rescaled weights: Palette 15 x 100 / 40 = 37.5; Materials 37.5; Information 10 x 100 / 40 = 25.

- Palette: 37.5 x (points 1.5 / rules checked 2) = 28.1. P4 pass (1) and P5 partial (0.5). P1, P2 and P3 not checked.
- Materials: 37.5 x (points 2.0 / rules checked 4) = 18.8. M1, M3, M4 and M5 partial (0.5 each). M2 not checked.
- Information: 25 x (points 4 / rules checked 4) = 25.0. I1, I2, I3 and I4 pass. I5, I6 and I7 not checked.

Overall score: 71.9 (28.1 + 18.8 + 25.0 = 71.9). Verdict rules: no HARD rule fails, but the score is below 80, so the candidate is not accepted.

What to change:
1. Ada's hands (beside_shopkeeper_light_hero.png), rule P5 and M5: take the cool near-white off Ada's hands. Give them the same warm, pale skin as the shopkeeper's hand in the same daylight and as Dara's hands in beside_shopkeeper_dark_hero.png. Remove the pastel look so that the hands sit in the warm Bone family (#D8CBB0) and read as one look with the townspeople.
2. The held blade (all three pictures), rules M3 and M1: remove the bright specular line on the edge. Make the steel dull and rust-dark, with dust or patina in the fuller and at the guard, so that it is "rust-dark metal" and not "clean polished metal".
3. Both sets of hands (all three pictures), rules M4 and M1: add weathering: grime at the knuckles and nails, a healed scar or nick, and worn cuffs, so that the hands are "weathered and slightly strange, not cute", and the surfaces show "dust" and "worn dwarven stonework" wear as M1 asks. Keep the same treatment on both variants.
4. The mine picture (mine_light_hero.png), rule M2: retake it after the 10:10 AM build, and confirm its time. If the orange wash is still there, the hands must sit in "dim, warm torch light against cold, dark stone, with deep shadow", not in a flat orange glow on the hands and board. Check the retake against dungeon_stills_05.webp.

What can wait (not needed to stay in for this demo):
- The left-hand board: a flat dark slab, not clearly a shield. I4 passes, so a readable shield shape can come later.
- Finger and sleeve detail beyond the points above.
- Motion of the hands and held blade (A1), floating text (A2) and torch flicker (A4): these need a clip, not a still.
- P1 and P2 on the HUD text and per-screen colour count: a pixel reading is needed, and this is outside the hands.

Reference comparison:
No approved reference rows yet: all 16 rows of section 8 are `seed`, and none is `accepted`. The comparison below uses seed references as examples only.
- Daylight town skin and clothes: eq1_gallery_23.jpg (Claw of the Dragon, Endless Quest #34). Open sky, warm timber, and a red-shirted hero with real skin tones. This matches the brief's town look. Dara's hands in beside_shopkeeper_dark_hero.png are in the same family; Ada's hands are not.
- Monster Manual cover, typography_refs_03.jpg: the user's note says the Monster Manual feels like town. It is the daylight, open-sky reference for the town's colour.
- Dim warm torch light against cold dark stone: dungeon_stills_05.webp (warm flames on cold grey-blue stone, deep shadow). This is the closest for M2 in the mine picture.
- Blade in a dim stone room: ui_refs_04.jpg (Dungeon-Master-style HUD). A grey sword lies on the floor of a dim stone room. Its edge still catches a light line, so it is not a clean model of dull, rust-dark steel for M1 and M3. Use it for the room's dim stone and the blade's scale only. ui_refs_05.jpg is a party panel in a stone chamber and is not a blade reference.
- Not a close match: the eq1 covers with rainbow, neon or pastel colour (for example eq1_gallery_06.jpg), which show the look to avoid under P5.

What would earn my approval:
Make Ada's hands the same warm, pale skin as the shopkeeper's hand in the same daylight, so that they match Dara's hands in beside_shopkeeper_dark_hero.png and sit in the warm Bone family rather than a cold near-white glove. Use the open-sky daylight of eq1_gallery_23.jpg (Claw of the Dragon) as the town reference: real skin tones, warm timber, nothing pastel. Take the bright line off the blade and give it dull, rust-dark steel. Add grime, a scar or a nick, and worn cuffs to both sets of hands. For the mine, retake mine_light_hero.png after the 10:10 build and check the hands against dungeon_stills_05.webp: dim warm torch light on cold dark stone with deep shadow, not an orange wash.

Picture it as a sword-and-sorcery novel, all sun and dust: the hero lifts his hands in the market square of the mountain town, and the high sun lays warm colour across them, the same warm pale colour as the shopkeeper's hand beside the barrel, nothing bleached and nothing like a glove. The blade hangs dull and rust-dark in his grip, a grey old thing that has seen worse than a goblin's teeth, its edge pitted and its fuller grimed with the black dust of the mine. Then he steps through the mouth of the mine, and the torch in his other fist gutters low and amber against walls as cold as a tomb, and his scarred knuckles fade half into shadow, lit only as the painted cavern of the old wall-fire is lit, with the deep dark pressing close about him.

Verdict: revise

ISSUES:
- Producer: confirm that `light` and `dark` in the file names mean the Ada and Dara skin variants, not lighting. The report treats them as the two variants.
- Producer: confirm the timestamps of the three pictures. The Bash `ls` was refused, so the 10:10 status is an inference from the open sky. The mine picture's orange wash may be the pre-fix blur.
- Producer: the brief calls the held item a "knife"; in all three pictures it is sword-length. Correct the record for the next brief.
- Producer: no open register row covers the hero's hands, sleeves or held blade. If any is a stand-in, add a row (section 10 then applies only to that open row). Nothing is waived here.
- Producer: P2 may or may not apply to town screens. t008-town-daylight exempts "palette-dim" rules for town, but P2 counts colours per screen and is not a dim rule. Decide before scoring P2 on town.
- Producer: P1 (HARD) needs pixel readings of the HUD text and the paler hands before it can be scored. P1 applies to UI and text only.
- Asset Curator (via Producer): retake mine_light_hero.png after the 10:10 build, with the time recorded, and state if the orange wash is gone.

STATUS: built (review report written; no content made or changed)
OUTPUTS: work/T008/reviews/style-hands-2.md
ISSUES: see the list above.

REVIEW: reject - the hero's hands still read as a cold near-white glove on Ada (P5, M5), the blade has a bright polished edge (M3), the hands are unweathered (M4), and the mine light cannot yet be judged (M2 unconfirmed); score 71.9, revise.
