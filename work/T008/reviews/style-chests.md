Read check:
- work/T008/review_briefs/T008-style-chests.md: 8 lines (read in full, this stretch).
- work/inputs/style_guide.md: 149 lines (read in full, this stretch; v0.1 draft, default path).
- work/inputs/references/information_rules.md: 11 lines (read in full, this stretch; I1 to I7, I1 to I3 HARD).
- work/inputs/retired_rules.md: 6 lines (read in the earlier stretch of this run; no retired rule is cited, so nothing is skipped).
- work/placeholders.csv: 77 lines (read in the earlier stretch of this run; grep for "chest" EXECUTED this stretch: the only hit is the mon_2 row, which mentions "the chest" in its description; no row is for the chest asset, so no placeholder allowance).
- work/inputs/references/split_palette.md: 64 lines (read in full, this stretch).
- work/inputs/references/materials_description.md: 35 lines, ui_description.md: 22 lines, typography_description.md: 24 lines (read in the earlier stretch of this run).
- work/T008/reviews/pictures/chest_look_shut.png: image viewed (this stretch).
- work/T008/reviews/pictures/chest_look_open.png: image viewed (this stretch).
- work/inputs_pictures/typography_refs_02.jpg: image viewed (this stretch).
- work/inputs_pictures/ui_refs_05.jpg: image viewed (this stretch).
- work/inputs_pictures/: all 41 images (6 dungeon stills, 25 eq1 gallery, 3 typography refs, 7 ui refs) were opened earlier in this run, before the context was compacted. Not all re-opened in this stretch; the two cited here were re-opened.

# Style report

- Candidate: treasure chest, in-game, two states (shut; open after the hero took the contents, so it is empty).
- Type: asset (in-game 3D chest and its open state).
- Round: 1.
- Evidence: STATIC (visual inspection of the two pictures, by eye; no pixel measurement was run). Both pictures were taken at 10:25 AM Eastern, after the 10:10 chest-size fix, so scale and light are valid.
- Scope: the chest only. The hero's hands, shield and blade, the HUD and all on-screen text are another piece and are not judged. Town is not in these pictures; the dungeon rules apply.

## Rule table

| Rule | Result | Reason |
|---|---|---|
| P1 (HARD) | pass | No pure white or pure black on the chest in either picture; the lock glow is amber and the straps are dull iron-brown. |
| P2 | not checked | Counts colours per screen across the whole HUD, not the chest; outside this piece. |
| P3 | partial | The lock plate glows amber in the shut picture and still glows in the open picture, after the chest is empty; the glow is a constant decoration, not a selection state. The GDD allows a chest indicator, so the glow is partly acceptable, but it must not stay on. |
| P4 | fail | The open chest's interior is a bright, saturated red fill. Ember red is for danger, hostility, damage or fire only; a treasure chest's lining is none of these, and the fill reads as a warning colour. |
| P5 | partial | The timber (orange-brown) sits near the reference's "Flesh, leather, wood" tones (#8F5E36, #A47941, #C0934F in split_palette.md). The open-chest red reads more saturated than any colour in the table (STATIC, by eye, not measured). |
| T1 to T4 | not checked | No text on the chest is judged; on-screen text is another piece (brief). |
| U1 | not checked | No panel on the chest. |
| U2 | partial | The chest is the target and is named only by the prompt text "Entry hall chest, by the gallery door  E Open the chest"; no 2 px Torch amber outline is drawn on the chest in either picture. |
| U3 | not checked | The chest is not a control; its glow is judged under P3. |
| U4 | not checked | No icon on the chest. |
| U5, U6 | not checked | Message log and panel text: another piece. |
| M1 | partial | Timber and dull iron straps are the right materials, but the wood is clean, with little grain wear and no dust, grime or rot, so it does not read as worn dwarven timber. |
| M2 | partial | Warm light on the chest against dark walls fits the dim torch rule, but the floor and stone around it are warm brown rather than cold dark stone, and the chest sits in a bright warm pool of light. |
| M3 | pass | No polished metal, glass or plastic on the chest; the straps and lock read as dull metal. |
| M4 | partial | The chest is plain and clean: not cute, but not weathered or slightly strange as a prop should be. |
| M5 | pass | Chest timber, straps, floor and walls share one warm, low-saturation grade in the pictures. |
| A1 | not checked | Stills only; the lid's motion cannot be judged from a still. |
| A2 | not checked | No floating text on the chest in these pictures. |
| A3 | not checked | No effect is visible on the chest in these stills; the lock glow is judged under P3. |
| A4 | not checked | Torch flicker cannot be judged from stills. |
| N1 to N6 | not checked | No dialogue or narration on the chest; the prompt and log text are another piece. |
| I1 to I3 | not checked | Not applicable: no enemy HP, relationship number or score is shown by the chest. |
| I4 | pass | A visible chest is allowed ("visible monsters, objects, traps, and chests use 3D models", GDD Dungeon view), and the amber lock is a visible chest indicator ("Visible loot, chest, and trap indicators", GDD HUD). Nothing in the pictures reveals a hidden feature. |
| I5, I6 | not checked | Not applicable: no seer or god output is shown. |
| I7 | not checked | The message-log lines are text, another piece. |

Placeholder allowances: none. The chest is not an open row of work/placeholders.csv, so no rule is waived.

## Category scores

Kept categories: Palette, UI shape and layout, Materials and environment, Information rules. Dropped: Typography (no rule checked; its rules are about text, which is outside this piece), Animation and effects (no rule checked; stills only), Narrative tone and voice (no rule checked; no text judged). Kept weights 15 + 15 + 15 + 10 = 55, so each kept weight is rescaled by 100 / 55 = 1.818.

- Palette: weight 15 x 1.818 = 27.3. Points: P1 pass 1 + P3 partial 0.5 + P4 fail 0 + P5 partial 0.5 = 2.0 of 4 checked. 27.3 x 2.0 / 4 = 13.6.
- UI shape and layout: weight 15 x 1.818 = 27.3. Points: U2 partial 0.5 of 1 checked. 27.3 x 0.5 / 1 = 13.6. (Only one UI rule applies to a chest, so this score depends on U2 alone.)
- Materials and environment: weight 15 x 1.818 = 27.3. Points: M1 0.5 + M2 0.5 + M3 1 + M4 0.5 + M5 1 = 3.5 of 5 checked. 27.3 x 3.5 / 5 = 19.1.
- Information rules: weight 10 x 1.818 = 18.2. Points: I4 pass 1 of 1 checked. 18.2 x 1 / 1 = 18.2.

Sum of the four category scores: 13.6 + 13.6 + 19.1 + 18.2 = 64.5. No HARD rule failed (P1 passed), so the verdict rule gives revise, because the score is under 80.

## What to change

1. Open-chest interior (P4, P5). The element: the red fill inside the lid in chest_look_open.png. Change it so Ember red is not used: make the interior a dark lining in Deep umber #2A211B (style guide section 1 palette), and show the loot in Old gold #C9A24A inside. "Ember red appears only for danger, hostility, damage or fire." The red fill also reads as danger, so a player could take it for a warning.
2. Lock glow (P3). The element: the amber lock plate in both pictures. Change it so the lock is dull rust-dark iron (Dungeon stone #4A4540 family) when the chest is not targeted, and the glow goes out when the chest is open. "Torch amber is only for selection, focus and highlight, never for decoration." A lit lock on an empty, open chest reads as still locked, which a player could take for a fault.
3. Target outline (U2). The element: the chest while it is the selected target. Draw a 2 px Torch amber outline around the chest only while it is targeted. "The selected target or control gets a 2 px Torch amber outline; nothing else uses that outline." The prompt text may stay, but the outline is the rule.
4. Lid shape (a mistake a player could take for another chest; not a guide rule, flagged for the lead's test). The shut lid in chest_look_shut.png has a barrel-curved top; the open lid in chest_look_open.png looks flat-topped. Keep the same curved lid in both states so it reads as one chest.
5. Wear (M1, M4). The element: the timber and the straps. Darken the wood and chip the plank edges, add grime and dust on the lid top, and make the straps rust-dark. "Surfaces read as worn dwarven stonework: cut stone, rust-dark metal, timber, tallow and torch light, moss, bone, dust." "Monsters and props are weathered and slightly strange."
6. Light and surroundings (M2). The element: the floor and stone around the chest, and the bright pool of light on it. Make the dungeon stone cold and dark (Dungeon stone #4A4540 and Pit black #14110F from the style guide palette) under dim warm torchlight, with deep shadow at the edges. "Lighting is dim, warm torch light against cold, dark stone, with deep shadow." (The floor is the environment piece; the chest's own pool of light is the part that counts here.)

Polish list (rough, not a reason to reject; to do later): the hinge and lid detail; wood grain depth; the lid-open motion (A1, once the motion can be judged); torch flicker on the chest (A4).

## Reference comparison

No approved (accepted) references yet: the guide's section 8 holds seed rows only, and the seed references were used for comparison here.

- Closest: typography_refs_02 (TSR Dungeons & Dragons Basic Set cover, viewed this stretch). An open timber treasure chest at the lower right of a torch-lit dungeon, holding gold coins and gems. It matches the candidate in form and setting. It differs in contents: the reference's treasure reads gold and jewel-coloured, where the candidate's open chest is a red fill.
- ui_refs_05 (viewed this stretch): a stone pentagram room with a glowing purple pedestal and stone HUD frames. It shows no chest, so it is a setting comparison only. It matches the stone-frame look of the HUD, not the chest.
- Palette: split_palette.md lists timber (#8F5E36, #A47941, #C0934F) and gold (#DC9048, #E5AF5A) from the Endless Quest paintings. The candidate's timber fits those tones; its open-chest red does not appear in the table's use list for loot.

## What would earn my approval

The chest is recognisable at once as a dungeon treasure chest: barrel-topped timber with iron bands, a lock, the right size beside the floor tiles and the hand, and no mistake in its size. For approval, change four things. First, the open chest's interior must stop being a bright red fill: make it a dark Deep umber lining with the loot in Old gold, so red is never used where it could read as danger (P4, P5). Second, the amber lock must stop glowing on a chest that is empty and open; it should be dull rust-dark iron, and the amber should appear only as a 2 px outline when the chest is the selected target (P3, U2). Third, keep the lid's barrel curve in the open state, so the chest does not look like a different one when opened. Fourth, make the wood and straps look worn, with grime, chipped edges and rust-dark iron, and set the stone around it cold and dark under dim warm light (M1, M2, M4). Those are the changes that will bring the chest into line.

Picture the chest as it would stand in the dark of an old dwarven mine, a barrel of grey-brown timber bound with rust-dark iron, its lock dull as an old coin, its lid heaved up on creaking hinges. Inside the lid the lining is the colour of old shadow, and in it the gold lies stacked in plain, honest heaps, with no red glare to shout of blood. The lock goes dark when the hero has had her gold, and only when she reaches for the chest does a thin band of amber run around its edge. It is the sort of chest that a grizzled adventurer, sword drawn and breath short, would open with a sigh, knowing it held the coin that paid his way: the same chest that the cover art of the old Basic Set shows, spilling gold on the flagstones of a torch-lit vault.

Verdict: revise

REVIEW: reject - revise (score 64.5, no HARD rule failed): the open chest's red lining reads as danger (P4), the lock keeps glowing on the empty chest (P3), and the chest has no amber target outline (U2); fix those and the chest should reach approval.

Overall score: 64.5
