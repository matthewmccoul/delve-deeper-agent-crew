Read check:
- work/T008/review_briefs/T008-style-dragon.md: 12 lines
- work/inputs/style_guide.md: 150 lines
- work/inputs/references/information_rules.md: 12 lines
- work/placeholders.csv: 77 lines (no dragon row)
- work/inputs_pictures/: all 40 images viewed in one batch (ui_refs_01-07, dungeon_stills_01-06, eq1_gallery_01-25, typography_refs_01-03)
- work/T008/assets/dragon/dragon_preview.png: image viewed
- work/T008/assets/dragon/dragon_clips.gif: image viewed (the Read tool shows one frame: a 2x2 grid with two angles per clip, the lower row labelled "FireBreath")
- work/T008/assets/dragon/OUT/firebreath_sheet.png: image viewed (the FireBreath clip as a frame strip, two angles)
- work/T008/assets/dragon/OUT/gif_frame50.png: image viewed (the FireBreath clip at its height)

Evidence: STATIC (I inspected the images; I ran nothing and did not open the model in the viewer).

# Style report
Candidate: the dragon, work/T008/assets/dragon/ (preview and GIF). Type: a 3D creature asset with animation clips (idle and FireBreath). Round: 1.

Context: the dragon stands beside the dungeon entrance, in town. The T008 town-daylight note says the dim-torch, cold-stone and no-saturated-colour rules describe the dungeon and are not applied to town, so M2 and P5 are left out (not applicable). It is not a placeholder: work/placeholders.csv has no dragon row, so it gets no allowance and M1, M4 and A1 are judged as usual.

| Rule | Result | Reason |
|---|---|---|
| P1 (HARD) | not applicable | P1 covers UI and text, and the candidate has none. |
| P2 | not checked | P2 counts palette colours per game screen, and I had only renders on a plain background, no in-game screen. |
| P3 | not applicable | P3 is about selection highlights, and the candidate has none. |
| P4 | pass | The red-orange family appears where P4 allows it: the fire, and the rust-red wings of a fire-breathing beast. |
| P5 | not applicable | The model is placed in town, and the town-daylight note lifts the dungeon colour limit there. In any case its colours are muted: charcoal, bone, rust and amber. |
| M1 | partial | The colours are earthy and fit the game (charcoal hide, bone spikes and claws, rust membranes), but the surfaces are flat-shaded and smooth, with no scale, scar or wear. |
| M2 | not applicable | M2 is the dungeon's dim-torch rule, and the dragon stands in daylit town. |
| M3 | pass | Nothing is polished metal, glass, plastic or sci-fi; the shading is matte throughout. |
| M4 | partial | It is dark, spiky and not cute (amber eyes, spined back, bone-tipped tail), but it is too smooth and primitive to read as weathered or slightly strange, and in side view the head is a little dog- or dinosaur-like. |
| M5 | not checked | It needs an in-engine shot beside the other creatures and the dungeon gate to judge whether it shares one look with them. |
| A1 | not checked | Weight and timing need the motion, and I saw a frame strip and one GIF frame. The poses (head rearing back, then the plume) suggest a deliberate move, but that is not proof. |
| A2 | not applicable | The candidate has no floating text. |
| A3 | pass | The fire is a pale, translucent orange-salmon plume aimed straight up, with no rainbow, bloom or neon. It matches the lead's "35% opacity fire into the air". |
| A4 | not applicable | The candidate has no torch. |
| T1-T4, U1-U6 | not applicable | The candidate has no text or UI. |
| N1-N6 | not checked | The knock-knock dialogue is not among the files I was given (preview and GIF), so the category is dropped. |
| I1-I7 | not applicable | The asset shows no stats, scores or hidden features. |

Category scores (kept: Palette 15, Materials 15, Animation 10, total 40, so each kept weight is scaled by 100/40 = 2.5; dropped because nothing in them applies or could be checked: Typography, UI, Narrative, Information):
- Palette: 37.5 x (1 / 1) = 37.5. P4 passes, and it is the only rule that could be checked.
- Materials: 37.5 x (2.0 / 3) = 25.0. M3 passes; M1 and M4 are partial because the surfaces are smooth and unweathered.
- Animation: 25 x (1 / 1) = 25.0. A3 passes: faint, upward, palette-warm fire.

Overall score: 87.5

What to change (polish for a later round; none of it blocks the dragon, since rough is allowed under gdd-first):
1. Hide surfaces (M1): "worn, chipped, soot-stained": add a scale or crack pattern, darker soot near the mouth and nostrils, and chips on the spikes and claws, so the charcoal hide is no longer a smooth capsule.
2. Head and silhouette (M4): "weathered and slightly strange, not cute": lengthen the jaw, put a heavier brow ridge over the amber eyes and add horns that sweep back, so the side view stops reading as a dog. Tattered edges on the wing membranes would help too.
3. In-engine check (M5, A1): when the QA run takes a shot of the dragon beside the dungeon entrance, give the next style round that shot and the full GIF, so M5 and A1 can be scored.

Reference comparison:
- eq1_gallery_13 (black dragon cover): the dark body with lighter horn and claw accents matches; the cover's dragon has wrinkled, scaled, ragged-winged surfaces, and this model has none yet.
- eq1_gallery_22 (dragon breathing a fire jet): the reared head and the breath matches the pose; the cover's fire is a dense, saturated jet, while ours is deliberately faint, at 35% as the lead asked.
- eq1_gallery_23 (Claw of the Dragon, which the lead says looks like town): our dragon sits in that daylit town. Charcoal, rust and bone will stand out well against its violet mountains and warm timber.
- typography_refs_03 (Monster Manual red dragon): it shares the rust-red wing membranes and spined back, and the reference is much more sinuous and textured.

Verdict: accept
