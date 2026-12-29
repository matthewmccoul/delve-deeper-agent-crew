Read check:
- work/T009/review_briefs/T009-style-dragon.md: 14 lines
- work/T009/reviews/qa-dragon.md: 62 lines
- work/inputs/style_guide.md: 150 lines
- work/inputs/references/information_rules.md: 12 lines
- work/placeholders.csv: 80 lines (row `T009-dragon`, `work/T009/assets/dragon/dragon.glb`, status `open`)
- GDD (08_Final_GDD_Extracted.txt): loaded in full through CLAUDE.md
- work/inputs_pictures/: all 41 images viewed in one batch (ui_refs_01-07, dungeon_stills_01-06, eq1_gallery_01-25, typography_refs_01-03)
- work/unreal_logs/hands/20261229T065410Z/film_006_09.jpg: image viewed (fire plume, best frame)
- work/unreal_logs/hands/20261229T065410Z/film_006_08.jpg: image viewed (fire start, motion blur)
- work/unreal_logs/hands/20261229T065410Z/look_006.jpg: image viewed (whole body, Claws joke)
- work/unreal_logs/hands/20261229T065106Z/look_004.jpg: image viewed (side view, daylight)
- work/unreal_logs/hands/20261229T065106Z/look_009.jpg: image viewed (close-up, "E Talk to Dragon")
- work/unreal_logs/hands/20261229T065106Z/look_010.jpg: image viewed (close-up, "E Go on", Ember joke)
- The three hands.gif files named in qa-dragon.md: not opened as animations. I judged from the stills taken from the same runs.

Evidence: STATIC (inspection of the QA runs' screenshots). I ran nothing.

# Style report
Candidate: the T009 dragon as he stands in the game (model, joke dialogue, upward fire breath), beside the dungeon entrance in town. Type: asset + dialogue + effect. Round: 1.

Context I applied, from the brief and the T009 notes: the town is in broad daylight (the guide's dim torch light and cold stone are about the dungeon); the see-through fire and the knock-knock jokes are the lead's own choice. The lead set the form, so I judge only the execution within it.

| Rule | Result | Reason |
|---|---|---|
| P1 (HARD) | not checked | P1 covers UI and text. The joke lines show in the game's existing HUD log panel, which this piece did not make, and a JPEG can't prove whether a hex value is exact. To check it I would need the widget's colour values. The text reads as off-white, not stark white. |
| P2 | not checked | The colour count is per screen, and every screen here is mostly the existing HUD, which is outside this piece. |
| P3 | pass | The dragon's small orange eye is the only near-amber touch. Nothing on the model uses Torch amber as a broad decoration (P3). |
| P4 | pass | The only red-orange is the fire plume in film_006_09.jpg, which is fire, the use P4 allows. |
| P5 | pass | The body is near-black, the belly is a muted mustard close to Old gold, and the horns and claws are bone-grey. Nothing is neon or pastel (P5). |
| M1 | waived (placeholder) | Open register row T009-dragon. |
| M2 | waived (placeholder) | Open register row T009-dragon. He also stands in town daylight per the T009 note. |
| M3 | pass | Matte, flat-shaded surfaces throughout. No polished metal, glass, plastic or sci-fi sheen (M3). |
| M4 | waived (placeholder) | Open register row T009-dragon. |
| M5 | waived (placeholder) | Open register row T009-dragon. |
| A1 | waived (placeholder) | Open register row T009-dragon. |
| A3 | pass | The breath is a thin, see-through orange-red plume rising straight up. It is not rainbow, not bloom-heavy and not neon (A3), and it matches the lead's 35% opacity. |
| N1 | partial | Short and wry, as N1 asks, but the humour is wordplay, not concrete physical detail. Example: "Ember-ber when you could just walk past a dragon? Neither do I!" (the lead chose the joke form). |
| N2 | partial | No slang and no real-world names, but knock-knock is a modern joke form and the guide's dislikes include "quippy humor" (N2). The lead asked for it by name, so it is not marked fail. |
| N3 | pass | Every line is far under 20 words, e.g. "Claws the door, you're letting the heat out!" (N3). |
| N4 | partial | The lead's own spec carries the punchline's "!", but the opening "Knock knock!" is neither shouted nor threatening. The lead wrote it as "knock knock" (N4). |
| I1 (HARD) | pass | No HP or mana is shown for the dragon. Only the player's own bars are on screen (I1). |
| I2 (HARD) | pass | No relationship meter or standing display comes with the dragon (I2). |
| I3 (HARD) | pass | No line states a score or a hidden mechanic (I3). |

Not applicable, so not scored: A2 (no floating text), A4 (no torch), N5 (no blanks), N6 (no violence), I4-I7 (no hidden features, seer, god influence or log values involved). Typography T1-T4 and UI U1-U6 are not checked: the dialogue uses the game's existing HUD font, log panel and prompt boxes, which this piece did not make.

Placeholder allowances (register ID T009-dragon):
- M1: the final model must read as part of the worn, old world. Its surfaces need texture (scale, dust, wear), not flat untextured colour.
- M2: in the dungeon, it must sit under dim, warm torch light with deep shadow. In town daylight this rule does not apply.
- M4: the final dragon must look weathered and slightly strange, never cute. The current blocky, low-poly build reads as a toy at a distance.
- M5: the final model must share the town's and dungeon's texture treatment, so it doesn't look like it came from another pack.
- A1: idle and breath movement must look heavy and deliberate, not floaty.

Technical (reported separately, not scored): the asset path `work/T009/assets/dragon/dragon.glb` matches the open register row. The QA report notes that from talking range (250 cm) the head and plume are out of frame. That is a placement and camera matter, not a style one.

Category scores:
Dropped: Typography (10) and UI (15). No rules were checked there, because the dialogue sits in the existing HUD. Weights kept: 15+15+10+25+10 = 75, so each weight is multiplied by 100/75.
- Palette: 15 x 100/75 = 20 x (3/3) = 20.00. P3, P4 and P5 all pass.
- Materials: 15 x 100/75 = 20 x (1/1) = 20.00. Only M3 is scored, and it passes. M1, M2, M4 and M5 are waived.
- Animation: 10 x 100/75 = 13.33 x (1/1) = 13.33. A3 passes and A1 is waived.
- Narrative: 25 x 100/75 = 33.33 x (2.5/4) = 20.83. N3 passes. N1, N2 and N4 are partial because of the joke form.
- Information: 10 x 100/75 = 13.33 x (3/3) = 13.33. All three HARD information rules pass.

Overall score: 87.5. It is above 80 with no HARD rule failed.

What to change (optional polish. None of it blocks):
1. Opening line, N4: write "Knock knock." (or "Knock knock"), keeping exclamation marks "only for shouted or threatening lines". The punchline's "!" stays, since it is the lead's spec.
2. Future punchlines, N1: where the joke allows, lean toward "specific physical detail" of the mine and the dragon (soot, stone, heat, gold), as "Claws the door, you're letting the heat out!" already does.
3. When the placeholder is replaced, M1/M4: the final model should be "weathered and slightly strange... not cute", with textured worn surfaces in place of flat colours.

Reference comparison: eq1_gallery_22 (#33, the gold dragon, Caldwell) is the nearest. Its dragon breathes a single bright orange stream from a raised head, and this dragon's upward red-orange plume follows the same idea in a muted, see-through form. eq1_gallery_15 (Elmore's red dragon head) and eq1_gallery_13 (Caldwell's black dragon) show where the final model should go: scaled, horned, heavy and textured. The current flat-shaded, boxy build clashes with them, and that is what the placeholder allowance covers for now. The dark body with a pale belly and bone horns fits the guide's palette and these paintings' earthy colouring.

Verdict: accept
