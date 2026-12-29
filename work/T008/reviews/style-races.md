Read check:
- work/T008/review_briefs/T008-style-races-2.md: 11 lines, read in full.
- work/inputs/style_guide.md: 150 lines, read in full (v0.1 draft).
- work/inputs/references/information_rules.md: 11 lines, read in full (I1 to I7).
- work/placeholders.csv: 76 lines. Searched for T008, races, yeti, human, dwarf, elf and hobb; rows 14, 26 to 28 and 35 read (truncated). No open row covers work/T008/assets/races/.
- work/T008/assets/races/four_races_side_by_side_2.png: image viewed (Human, Dwarf, Elf; the Yeti in this sheet is not judged, per the brief).
- work/T008/assets/races/yeti_3.png: image viewed (the Yeti candidate).
- work/T006/assets/hobb/views/front.png: image viewed (comparison only; the other Hobb views were not opened).
- work/inputs_pictures/: all 41 images viewed: eq1_gallery_01.jpg to eq1_gallery_25.jpg, ui_refs_01.jpg to ui_refs_07.jpg, dungeon_stills_01.png to dungeon_stills_04.png, dungeon_stills_05.webp, dungeon_stills_06.png, typography_refs_01.jpg to typography_refs_03.jpg.
- The reference PDFs (work/inputs/references/eq1_gallery.pdf and others) were not opened separately; the covers were read from the copies in work/inputs_pictures/.
- Temporary notes for T008 (hook context): t008-town-daylight, t008-reviews, t008-walls, t008-hobb, t008-debug-readout, t008-job, t008-run-command.
- Evidence: STATIC (inspection of the PNG renders and pictures). Nothing was executed. orchestration/view_model.sh was not run, because the brief supplies the renders.
- Tool use outside this role's allowance: one Bash read of work/placeholders.csv (cut and sed), and directory listings in the earlier context. Nothing was changed by them.

# Style report

- Piece: races
- Candidates: Human, Dwarf, Elf, Yeti
- Type: asset (3D player-character models, shown as static renders)
- Round: 2 (taken from the brief's file name; the brief does not state a round)
- Output path: work/T008/reviews/style-races.md

## Scope and assumptions
- Applicability. The guide's rules are written for UI, text, environment, props, monsters and animation. A static race figure can show only some of them. I checked P5, M1, M3 and M5. M2 (lighting) and M4 (monsters and props) are `not checked`: lighting belongs to the scene, and races are player characters, not monsters. The town-daylight note covers town, its buildings and its people, so it does not change these figures. This is my assumption, and it goes to ISSUES.
- Categories dropped (no rules checked): Typography (no text in a model), UI shape and layout (no UI), Animation and effects (static renders show no motion or effects), Narrative tone and voice (no text), Information rules (I1 to I3 are HARD, but the figures show no enemy HP, relationship display or line, so they cannot fail; I4 to I7 do not apply to a figure). Kept categories: Palette (weight 15) and Materials and environment (weight 15). Rescaled to 100: 15 x 100 / 30 = 50 each.
- Placeholders. None. No open row of work/placeholders.csv covers work/T008/assets/races/. No waiver is applied. Section 10 waivers would apply only to an open row.
- The viewer's labels (human, dwarf, elf, yeti, front, threequarter, closeup) and the grey background are not game text and are not scored.
- Colours are judged by eye from the PNG renders, not measured. P1 applies only to UI and text, so it is `not checked` here.
- Scoring rule for each category: pass 1, partial 0.5, fail 0; category score = rescaled weight x (points / rules checked).

---

## Candidate: Human

Type: 3D player-character model, static render (STATIC). Source: four_races_side_by_side_2.png. Long pale-blond to grey hair; grey beard; black long-sleeved shirt with small gold flecks; dark-grey trousers; brown boots. Even, flat shading.

| Rule | Result | Reason |
|---|---|---|
| P5 | pass | The shirt is near-black, the trousers dark grey and the hair and skin muted. The gold flecks are Old gold, which is in the table. No neon or pastel colour is visible. |
| M1 | partial | The clothes read as clean, modern wear (a black long-sleeved shirt and dark trousers). There is no visible wear, dust, rust, timber or bone, so the figure does not yet read as worn dwarven-mine life. |
| M2 | not checked | Lighting is the viewer's flat light. In-game light is set by the scene. Needs an in-game render under torch light; none was supplied. |
| M3 | partial | Skin, hair and shirt share one smooth, matte-but-even shading with a faint sheen that reads as moulded plastic. There is no clear gloss, so this is not a fail. |
| M4 | not checked | A player race, not a monster or prop. |
| M5 | partial | The four figures share one look with each other (same head build, shading and fleck treatment on the human and dwarf). Against the Hobb stand-in (front.png) and the painted covers, they share no common filter or texture treatment (see Reference comparison). |
| P1, P2, P3, P4, T1 to T4, U1 to U6, A1 to A4, N1 to N6, I1 to I7 | not checked | Category dropped. P1 to P4 and U1 to U6 apply to UI and text; T1 to T4 to type; A1 to A4 to motion and effects; N1 to N6 to text; I1 to I7 to information shown on screen, which the figure does not show. |

Placeholder allowances: none.

Category scores:
- Palette (weight 50 after rescale): P5 pass, 1 of 1 checked = 50.0.
- Materials and environment (weight 50 after rescale): M1 partial, M3 partial, M5 partial, 1.5 of 3 checked = 25.0.
- Dropped: Typography, UI shape and layout, Animation and effects, Narrative tone and voice, Information rules.

Candidate total: 75.0 (50.0 + 25.0).
Candidate score: 75
Candidate verdict: revise (no HARD rule failed; below 80)

Identity read (not a scored rule): reads as a man, the baseline of the four. Nothing ties him to the old mine or the town; the black shirt and boots look modern (section 0: "never modern").

What to change:
1. Shirt and trousers, M1: replace the clean black long-sleeved shirt with worn cloth in Deep umber (#2A211B) or Dungeon stone (#4A4540), with frayed cuffs and dust at the hem and boots. Make the surfaces read as worn, with dust and grime. The gold flecks may stay only as deliberate Old gold trim, not as scattered specks, which read as noise.
2. Skin, hair and beard, M3: remove the even moulded sheen. Use a matte skin with a grained finish, and a rougher beard and hair texture.
3. Shared look, M5: give the figure the same texture filter or tint as the dwarf, elf, yeti and Hobb.
4. Identity, section 0: swap the plain modern shirt cut for a jerkin or coat of the mine's town, so the figure does not read as modern.

---

## Candidate: Dwarf

Type: 3D player-character model, static render (STATIC). Source: four_races_side_by_side_2.png. Shorter, broad and stocky; grey-blond hair and grey beard; the same black shirt with the same gold flecks as the human; dark trousers; brown boots. Even, flat shading.

| Rule | Result | Reason |
|---|---|---|
| P5 | pass | Near-black shirt, dark trousers, muted hair and skin. The gold flecks are Old gold. No neon or pastel colour is visible. |
| M1 | partial | The clothes are a clean, modern black shirt and dark trousers. Nothing in the render reads as dwarven stonework, rust-dark metal, dust or worn leather. The beard and stocky build are the only dwarf cues. |
| M2 | not checked | Viewer's flat light; in-game light is set by the scene. Needs an in-game render under torch light. |
| M3 | partial | Same even, matte-but-moulded shading on skin, beard and shirt as the human, with a faint plastic sheen. Not a clear fail. |
| M4 | not checked | A player race, not a monster or prop. |
| M5 | partial | Shares the human's build and fleck treatment, so it matches the human and the set. Does not share a filter or texture treatment with Hobb or the painted covers. |
| Other rules | not checked | Category dropped, for the same reasons as the human. |

Placeholder allowances: none.

Category scores:
- Palette (weight 50 after rescale): P5 pass, 1 of 1 = 50.0.
- Materials and environment (weight 50 after rescale): M1, M3 and M5 partial, 1.5 of 3 = 25.0.
- Dropped: Typography, UI shape and layout, Animation and effects, Narrative tone and voice, Information rules.

Candidate total: 75.0.
Candidate score: 75
Candidate verdict: revise (no HARD rule failed; below 80)

Identity read (not a scored rule): reads as a short, stocky, bearded man. It does not yet read as a dwarf of the old mine: its only cues are build and beard, and it wears the human's shirt (section 0: "old, worn, dwarven mine").

What to change:
1. Dwarf cues on the surfaces, M1: add stonework-era detail: a rust-dark iron belt buckle or mail, a timber-and-leather belt, and stone dust on the trousers and boots. Replace the black shirt with the muted worn cloth used for the human (Deep umber #2A211B or Dungeon stone #4A4540).
2. Skin and beard, M3: matte skin and a grained beard, not a moulded sheen.
3. Shared look, M5: the same texture filter or tint as the human, elf, yeti and Hobb.
4. Identity, section 0: add at least one dwarf cue beyond build and beard (armour, a tool, or a stone or ore mark on the clothes), so that a player sees a dwarf before a short man.

---

## Candidate: Elf

Type: 3D player-character model, static render (STATIC). Source: four_races_side_by_side_2.png. Tall, slim; black hair in a topknot; pointed ears; long khaki or olive-tan coat over a grey-patterned high-collared shirt; dark trousers; brown boots. Even, flat shading.

| Rule | Result | Reason |
|---|---|---|
| P5 | pass | Khaki-olive coat, grey shirt, black hair and dark trousers are muted, inside the table's earthy range. No neon or pastel. |
| M1 | partial | The long coat reads as modern outerwear, and the grey-patterned shirt as a clean printed pattern. There is no timber, bone, rust or dust. |
| M2 | not checked | Viewer's flat light; in-game light is set by the scene. Needs an in-game render under torch light. |
| M3 | partial | Skin and hair show the same even, moulded sheen as the other two humans. Not a clear fail. |
| M4 | not checked | A player race, not a monster or prop. |
| M5 | partial | Shares build, shading and surface style with the human and dwarf. No common texture treatment with Hobb or the painted covers. |
| Other rules | not checked | Category dropped, for the same reasons as the human. |

Placeholder allowances: none.

Category scores:
- Palette (weight 50 after rescale): P5 pass, 1 of 1 = 50.0.
- Materials and environment (weight 50 after rescale): M1, M3 and M5 partial, 1.5 of 3 = 25.0.
- Dropped: Typography, UI shape and layout, Animation and effects, Narrative tone and voice, Information rules.

Candidate total: 75.0.
Candidate score: 75
Candidate verdict: revise (no HARD rule failed; below 80)

Identity read (not a scored rule): the pointed ears, height and slim build read clearly as an elf. Keep them.

What to change:
1. Coat and shirt, M1: replace the khaki modern coat with worn cloth or leather in muted olive or Deep umber (#2A211B), with frayed hems, a timber or bone clasp and dust at the hem. Let the grey shirt read as worn cloth, not a clean printed pattern.
2. Skin and hair, M3: matte skin and hair with grain, not a moulded sheen.
3. Shared look, M5: the same texture filter or tint as the human, dwarf, yeti and Hobb.

---

## Candidate: Yeti

Type: 3D player-character model, static render (STATIC). Source: yeti_3.png only, with three views: front, threequarter and closeup. Shaggy white-grey fur on body and arms, patchy and faceted; dark brown ragged trousers; white fur boots; a brown diagonal strap across the chest to a brown belt. The head is a smooth, flat-faced, blue-grey mask with brown eyes, a flat nose and a downturned mouth.

| Rule | Result | Reason |
|---|---|---|
| P5 | partial | The face is a pale, cool blue-grey, closer to pastel than to the table's warm greys (Dungeon stone #4A4540, Bone #D8CBB0). It is not saturated, so this is a partial, not a fail. The white fur is in the same family. |
| M1 | pass | The torn trousers with ragged edges, the matted, ragged fur and the worn brown strap read as worn, not clean. No dust or rust is shown, but the surfaces are visibly used. |
| M2 | not checked | Viewer's flat light; in-game light is set by the scene. Needs an in-game render under torch light. |
| M3 | partial | The face in the closeup is a plain, smooth sculpted surface with no grain or fur blend at its edges, and reads as moulded plastic. The fur is not glossy. Not a clear fail. |
| M4 | not checked | Yeti is a playable race (GDD: "Races: Human, Elf, Dwarf, and Yeti"), not a monster or prop. |
| M5 | partial | The yeti's head and body treatment does not share a texture filter with the other three figures in the set, or with Hobb. |
| Other rules | not checked | Category dropped, for the same reasons as the human. |

Placeholder allowances: none.

Category scores:
- Palette (weight 50 after rescale): P5 partial, 0.5 of 1 = 25.0.
- Materials and environment (weight 50 after rescale): M1 pass, M3 and M5 partial, 2 of 3 = 33.3.
- Dropped: Typography, UI shape and layout, Animation and effects, Narrative tone and voice, Information rules.

Candidate total: 58.3, shown as 58.
Candidate score: 58
Candidate verdict: revise (no HARD rule failed; below 80)

Identity read (not a scored rule): reads as a yeti by its fur, its heavy build and its strap. The face is the weak point: a player will read the blue-grey mask as a mistake or as an unfinished head.

What to change:
1. Face colour, P5: change the pale, cool blue-grey face to a muted tone from the table, such as Dungeon stone (#4A4540) or a bone-tinted grey between Dungeon stone and Bone (#D8CBB0). Keep it dark enough to read as skin, not as a pastel.
2. Face surface, M3: add grain, shadow and fur blending at the edges of the face, so the head does not read as a smooth moulded mask.
3. Shared look, M5: give the yeti the same texture filter or tint as the human, dwarf, elf and Hobb.
4. Keep M1: keep the torn trousers, the ragged fur, the brown strap and the belt, which already read as worn.
5. Not scored, but a player may take it for a mistake: the closeup shows gaps in the fur and hard faceted breaks along the arms, chest and boots, and the front and threequarter views show the same breakup. This is a mesh fault, not a style rule. The Asset Curator or Software Engineer should check the fur mesh.

---

## Reference comparison
All rows in style guide section 8 are seed rows (the user's own picks), so this comparison is required. Comparison is against the painted covers in work/inputs_pictures/eq1_gallery_01.jpg to eq1_gallery_25.jpg (copies of work/inputs/references/eq1_gallery.pdf), and the other reference pictures as noted. STATIC.

- What matches: the painted covers have worn cloth, fur, leather and weathered metal, with folds, shadow and volume. The four figures use muted hair and clothing tones (dark greys, khaki, olive) that sit inside the palette.
- What clashes: the figures have flat, even shading and a moulded sheen. The black shirts and khaki coat read as modern dress. The covers have volume and wear, and nothing in them is smooth moulded plastic.
- Closest image, per figure:
  - Human: eq1_gallery_12.jpg (The Dragon's Ransom, #16: a blond warrior in a red cape and worn leather, beside a gold hoard and a dragon).
  - Dwarf: eq1_gallery_05.jpg (Revolt of the Dwarves, #5: armoured riders on horseback). No painted dwarf figure was seen in the covers; the armour and grit are the nearest match, and this is a weak match.
  - Elf: eq1_gallery_04.jpg (Return to Brookmere, #4: a warrior with a sword and a blue-green cloak). The cover does not show pointed ears clearly, so it matches the costume and paint, not the ears.
  - Yeti: eq1_gallery_02.jpg (Mountain of Mirrors, #2: a blue-skinned, fur-cloaked, orange-haired figure in the snow). The blue skin has a precedent in this cover; what it lacks for our figure is the painted volume and fur texture.
- Town setting: the town note's reference, eq1_gallery_23.jpg (Claw of the Dragon), applies to town, its buildings and people in daylight, with real cloth colour and visible folds. The four race figures are judged against the covers above, not against the town setting.
- Hobb stand-in (work/T006/assets/hobb/views/front.png, open placeholder row 35): its primitive blocks and muted cream-tan palette are in keeping with the table, but its construction (blocky primitives) does not match the four figures' realistic build. This is the M5 clash between the two.
- ui_refs_01 to 07, typography_refs_01 to 03 and dungeon_stills_01 to 06 were viewed. They are not figure comparisons. The dungeon stills show the dim torch light that M2 would test in game; no in-game race render was supplied for that test.

What would earn my approval:

**Human.** Keep the human as the plain baseline, but make him a man of the mine's town. Change the black long-sleeved shirt to dark, dust-toned cloth or a leather jerkin in Deep umber (#2A211B) or Dungeon stone (#4A4540), with frayed cuffs and grime on the boots (M1). Give skin, hair and beard a matte, grained finish rather than a moulded sheen (M3), and put him in the same texture treatment as the others and Hobb (M5). Any gold flecks on the shirt should stay only as deliberate Old gold trim, not as scattered specks. A rough version that meets these still earns approval.

He stands in the square like a man who has bled for his coin: a coat of dust and cheap wool, boots scuffed pale with the road, lank hair over a grey beard grown out of the mine's grit. Nothing about him glows. He is the plain fighting man the old covers painted, close in spirit to the blond warrior in a red cape and worn leather beside the gold hoard in eq1_gallery_12.jpg.

**Dwarf.** Give the dwarf cues beyond build. Keep the stocky frame and the beard, and add dwarven-mine surfaces: a rust-dark iron belt buckle or mail, a timber-and-leather belt, and stone dust on the trousers and boots (M1). Replace the black shirt with the muted worn cloth of the human. Matte the skin and beard (M3) and give him the shared texture treatment (M5). A player must see a dwarf before a short man (section 0). A rough version that meets these still earns approval.

He is the shortest of the company and the broadest, a bearded man who has spent years hauling ore out of the old deep halls: an iron-banded belt, rust in the buckle, grit in the beard, and no polish anywhere on him. Set him beside the armoured riders of the Revolt of the Dwarves in eq1_gallery_05.jpg, with the same iron and grime on him, and he belongs to the same shelf of covers.

**Elf.** Keep the pointed ears, the height and the slim build, which already read as elf. Replace the khaki modern coat with worn cloth or leather in muted olive or Deep umber (#2A211B), with frayed hems, a timber or bone clasp and dust at the hem (M1). Let the grey shirt read as worn cloth, not a clean printed pattern. Matte the skin and hair (M3) and give her the shared texture treatment (M5). A rough version that meets these still earns approval.

She moves through the ruined halls with the grace of a bowstring and the weariness of someone who has walked too far below the sun: a long coat dulled by deep-mine dust, a bone clasp at the throat, and ears pricked for every sound. Set her beside the warrior with the sword and the blue-green cloak in eq1_gallery_04.jpg, and she belongs to the same range of covers.

**Yeti.** Repaint the face so it is not a flat, pale blue mask. Move it to a muted tone from the table, such as Dungeon stone (#4A4540) or a bone-tinted grey between it and Bone (#D8CBB0), dark enough to read as skin (P5). Add grain, shadow and fur blending at the face's edges so it reads as skin and not as moulded plastic (M3). Close the gaps and hard facets in the fur so the coat reads as matted and worn. Keep the torn trousers, ragged fur, brown strap and belt, which already read as worn (M1). Give the yeti the shared texture treatment (M5). Confirm which yeti is the current build, because the first sheet's yeti has a different face (see ISSUES). A rough version that meets these still earns approval.

He is the mountain's own: a pale, matted shape of fur with a face the blue of the yeti-like man in eq1_gallery_02.jpg, who stands in the snow with his fur cloak over his shoulders. That painted creature has real shadow in its fur cloak and folds in its clothing. This one wears a mask where a face should be, and the gaps in his coat would make a player think the mountain broke him, rather than that he lives there.

Overall score: 58
Reference comparison: see the section above. Seed references only; the Claw of the Dragon cover (eq1_gallery_23.jpg) is the town reference, not a figure reference.
Verdict: revise

REVIEW: reject - the four race figures score under the style guide (Yeti 58, Human, Dwarf and Elf 75): they read as moulded, clean and modern rather than worn dwarven-mine people, and the Yeti's blue mask face and fur gaps would be taken for mistakes.
