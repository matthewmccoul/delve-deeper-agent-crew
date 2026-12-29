Read check:
- work/T008/review_briefs/T008-style-hands.md: 9 lines (read).
- work/inputs/style_guide.md: 150 lines (read).
- work/inputs/references/information_rules.md: 11 lines (read; I1 to I7 scored under section 7).
- work/placeholders.csv: 77 lines (read before this compaction; open rows checked against the candidate's names).
- work/inputs/retired_rules.md: 6 lines (read before this compaction; no rule retired).
- work/inputs/references/materials_description.md, split_palette.md, typography_description.md, ui_description.md, gdd_identity_passages.md (read before this compaction).
- work/inputs_pictures/ (41 images): viewed earlier in this run, before this compaction; not reopened in this stretch. Flagged in ISSUES.
- work/T008/reviews/pictures/hands_torch_town.png: image viewed (STATIC).
- work/T008/reviews/pictures/hands_light_skin.png: image viewed (STATIC).
- work/T008/reviews/pictures/hands_dark_skin.png: image viewed (STATIC).
- 08_Final_GDD_Extracted.txt and the temporary notes t008-*.md: in context.

# Style report

Candidate: the hero's own hands, as seen in three game pictures (hands_torch_town.png, hands_light_skin.png, hands_dark_skin.png), with the held torch and held blade. Type: 3D asset in first-person view. Round: 1.

Evidence: STATIC (inspection of three stills). No motion, no sound and no pixel readings were taken. Colour values are the lead's measurements from the brief, not re-measured by me.

Answers to the lead's questions:
- Skin tone: by eye, the dark hand in hands_dark_skin.png is visibly darker than the light hand in hands_light_skin.png under the same warm light. The lead's values (162 72 27 dark, 223 145 73 light) fit what I see. Pass by eye.
- The flame: in hands_torch_town.png the flame sits on the cap at the top of the torch shaft with no visible gap. Pass by eye.
- Left hand: hidden in hands_torch_town.png, which the lead calls a choice; I do not count it as a fault. In the two dungeon pictures the left hand holds a small dark object I cannot identify at this size (see I4 and What to change 5).
- Anything a player would take for a mistake:
  1. hands_torch_town.png: the held hand is pale cool blue-white and reads lit cold, not by the flame. It looks like a glove or a mannequin hand. (P5, M3, M5)
  2. hands_torch_town.png: the town is dim and blue-grey, with no sky visible. The user's direction (note t008-town-daylight) says town is in broad daylight. This is not a numbered guide rule, so it is reported as a user-direction fault and not scored.
  3. Both dungeon pictures: the held blade has a clean bright edge highlight and reads as new steel. (M3, M4)
  4. The brief calls the held item a knife. In both dungeon pictures it is sword-length, with a cross-guard and a blade about two-thirds of the hand-to-head height. This is a naming question for the Producer, not a style rule.
  5. Both dungeon pictures: the left-hand object is unclear. This is rough, not a style fault.

Rule table (STATIC):

| Rule | Result | Reason |
|---|---|---|
| P1 (HARD) | not checked | Pure white cannot be read by eye from the pictures. The crosshair dot in all three and the HUD text may be #FFFFFF. Pixel readings needed (ISSUES 1). |
| P2 | not checked | Colours per screen need pixel sampling; not countable by eye. |
| P3 | pass | Torch amber #E0A040 appears only as the focus prompt "E Talk to Hobb / R Something else" in hands_torch_town.png and as warm scene light in the dungeon pictures; not decoration on the hands. |
| P4 | pass | The flame in hands_torch_town.png is fire. The dark hand (162 72 27, close to Ember red #A8381F) is skin, not a coloured element. |
| P5 | partial | "no saturated colors outside the table (no neon, no pastel)": the held hand in hands_torch_town.png is a pale cool blue-white, a pastel outside the table. The two dungeon hands are warm and sit near Torch amber and Ember red. |
| T1 to T4 | dropped | No authored type belongs to the hands candidate. HUD text in the pictures is outside this piece. |
| U1 to U6 | dropped | No panel, control or menu is the candidate. |
| M1 | partial | "surfaces read as worn dwarven stonework": the hands and held props are smooth and flat-shaded. In both dungeon pictures the floor reads as flat orange planes with little wear. |
| M2 | partial | Dungeon pictures only: "dim, warm torch light against cold, dark stone, with deep shadow". The light is warm, but the stone reads bright orange with little cold dark stone or deep shadow. Not applied to hands_torch_town.png, which is town (note t008-town-daylight). |
| M3 | partial | "no clean polished metal, glass, plastic, concrete or sci-fi panels": the hands read as smooth matte plastic or mannequin in all three pictures; the blade has a clean bright edge highlight. |
| M4 | partial | "monsters and props are weathered and slightly strange": the held torch shaft and the blade are clean and unweathered. Not cute, so half credit. The mine wraith in hands_dark_skin.png is weathered, but it is not part of this candidate. |
| M5 | partial | "one look across packs": the pale cool hand and the blue-grey torch band in hands_torch_town.png do not share the warm look of the two dungeon hands. |
| A1 | not checked | Stills only; no movement shown. |
| A2 | not checked | No floating text visible in the three pictures. |
| A3 | pass | The flame uses fire colour; no rainbow, bloom or neon particles visible. |
| A4 | not checked | Flicker cannot be judged from stills. |
| N1 to N6 | dropped | No dialogue is the candidate. The one NPC line visible, "Hobb Teague: Well now. Mind the crutch, it's no friend to puddles. Sit a spell.", is noted for the dialogue piece and not scored here. |
| I1 (HARD) | pass | The creature panel in hands_dark_skin.png shows "Mine wraith / Unhurt": a general condition only, with no HP or mana. |
| I2 (HARD) | pass | No relationship number, bar or meter is visible in the three pictures. |
| I3 (HARD) | pass | The visible NPC line states no score or stage. |
| I4 | not checked | The object in the left hand of the two dungeon pictures cannot be identified at this size. If it is a hidden item, I4 must be checked again. |
| I5 | not checked | No seer content in the candidate. |
| I6 | not checked | No god content in the candidate. |
| I7 | pass | The log lines in hands_torch_town.png record events the player took part in (a purchase, a sale, Hobb's line) and one visible status; no hidden value is shown. |

Placeholder allowances: none granted. No open row in work/placeholders.csv names the hero's own hands. The brief does not name the held torch file, so I cannot match the prop to a row. If the lead confirms the held torch is T006-torch_hand (open), that prop could take the section 10 waivers (M1, M2, M4, M5, A1) as a placeholder, and then it must still meet P1 to P5, M3 and A2 to A3. The hands themselves are judged in full.

Category scores:
Dropped: Typography (T1 to T4), UI shape and layout (U1 to U6), Narrative tone and voice (N1 to N6), because none of them is the candidate. Kept weights: 15 + 15 + 10 + 10 = 50, so the rescale factor is 100 / 50 = 2. Rescaled weights: Palette 30, Materials 30, Animation 20, Information 20.
- Palette: 3 rules checked (P3, P4, P5); points 1 + 1 + 0.5 = 2.5. Score 30 × 2.5 / 3 = 25.0. P3 and P4 pass; P5 partial; P1 and P2 not checked.
- Materials and environment: 5 rules checked (M1 to M5), all partial; points 2.5. Score 30 × 2.5 / 5 = 15.0.
- Animation and effects: 1 rule checked (A3, pass); points 1. Score 20 × 1 / 1 = 20.0. This rests on one rule.
- Information rules: 4 rules checked (I1, I2, I3, I7, all pass); points 4. Score 20 × 4 / 4 = 20.0.

Overall score: 80.0 / 100. Thirteen of the 21 rules in the kept categories were checked; eight were not checked (P1, P2, A1, A2, A4, I4, I5, I6).

Why not accept at 80.0: the guide's verdict rule would allow accept at this total, since no HARD rule has failed. I do not give it, for three reasons. P1 is a HARD rule and is not checked, so the no-HARD-fail condition is not shown. The score rests on thin checks (one Animation rule). And a player would take the cool pale hand and the dim town for mistakes, against the user's direction. These are repairable in a rough pass, so the verdict is revise, not reject.

What to change:
1. The held hand in hands_torch_town.png (P5, M3, M5): the hand is a pale cool blue-white. Change it to a warm, matte skin tone inside the palette's warm family (Bone and Torch amber, per P5 "no saturated colors outside the table (no neon, no pastel)"), lit by the flame, with creases and grain so it is not "clean polished ... plastic" (M3).
2. The town scene in hands_torch_town.png (user direction, note t008-town-daylight; not a numbered rule): show open sky and broad daylight, as the user asked and as in eq1_gallery_23, with the hand lit by that daylight and by the flame. Route to the owner of the town and world piece.
3. The torch shaft and the blade (M4, M3): the torch shaft needs soot, a rust-dark binding and a scuffed grip, so it is "weathered and slightly strange" (M4). The blade's bright edge highlight needs to be toned down to rust-dark metal, so it is not "clean polished metal" (M3). The Materials reference says: "Reserve shine, glow and sparkle for treasure, magic and creatures."
4. The dungeon floor and walls behind the hands in hands_light_skin.png and hands_dark_skin.png (M1, M2; scene, not the hands): the stone reads as flat orange planes. Change to "dim, warm torch light against cold, dark stone, with deep shadow" (M2), and add visible wear to the stone so it reads as "worn dwarven stonework" (M1).
5. The left-hand object in both dungeon pictures (polish list; I4 not checked): make the object readable at play size, or leave it out. If it is a hidden item, it must not show before it is found (I4). This is rough, not a reason for the verdict.
6. P1 (HARD): the crosshair dot, the HUD text and any white in the three pictures need pixel readings before P1 can be checked (ISSUES 1). This is a measurement, not a change to the hands.
7. The item named "knife" in the brief is sword-length in the pictures. Settle the name with the Producer (ISSUES 3). This is not a style rule.

What would earn my approval:
First, the pale hand in the town picture (What to change 1 and 2). The hero's hand around the torch should be a warm, matte skin tone from the palette's Bone and Torch amber family. It should be lit by the flame and by open daylight, with visible creases and grain, so it reads as a hand and not a glove, and the town should show a clear sky, not a dim blue-grey room. For the warmth, use the dark hand in hands_dark_skin.png as the benchmark: under the same torch light it reads warm, not blue. The closest reference for warm torch light is dungeon_stills_05, and the closest for open-sky daylight is eq1_gallery_23 (Claw of the Dragon).
In the voice of a sword-and-sorcery novel: "The hand that closed on the torch in the mountain town was warm, the brown-gold of a man who has hauled rope and wrung wet cloth all his life, its knuckles ridged with creases and its fingers bitten gold by the flame. Above it the sky lay open and blue over the crooked roofs, and the light of the day fell on everything, so that nothing in that square could hide in the dark."

Second, the held props (What to change 3). The torch shaft should look used, with soot on the cap, a rust-dark binding and a scuffed grip. The blade should be dull, rust-dark iron, its edge highlight toned to firelight running along old steel rather than fresh polish. The closest reference is dungeon_stills_05, where the torch and the stone show wear in the warm light.
In the voice of a sword-and-sorcery novel: "The blade came out of its scabbard the colour of old rain-dark iron, its edge dulled by a hundred bad doors and worse dungeons. The torchlight ran along it the way a rat runs along a rafter: quick, sure, and only for a moment, because the steel had long ago stopped wanting to shine. The torch in the other fist was blackened at the cap, bound with cord gone grey, and its shaft smelled of pitch."

Reference comparison:
No approved references yet: section 8 has seed rows only, so I compared against the seed rows and the rules.
- materials_description.md (seed): "Reserve shine, glow and sparkle for treasure, magic and creatures." The blade's bright edge runs against this line.
- split_palette.md (seed): dark, drab dungeon with vivid contents. The two dungeon hands are the vivid contents and fit this, and the pale town hand does not.
- dungeon_stills_05 (warm sconce light in a dark cave) is the closest dungeon reference for the warm hands and the worn props. eq1_gallery_23 (Claw of the Dragon, open-sky daylight) is the closest for the town and the user's note.
These images were viewed earlier in this run; the comparison rests on that view.

Verdict: revise. The score is 80.0, but P1 (HARD) is not checked and the town hand and the dim town are real faults a player would notice. Anything short of clear approval is a reject, and revise is a type of reject.

Verdict: revise
REVIEW: reject - the town hand reads as a cold pale glove, the town is dim against the user's daylight direction, and P1 (HARD) is not yet measured; the rough dungeon hands are otherwise recognisable and fine.
