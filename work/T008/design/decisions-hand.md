piece: decisions

# Decision: the pale hand in town

Decided by: the team (Style Guide Agent, art-director function), Dec 27, 2026, under the lead's authorization quoted in the brief (work/T008/review_briefs/T008-style-decide.md). This is the team's decision. It is not the lead's words.

## The question
A light-skinned hero's hand looks like a chalk-white glove in the town's light. Must it be fixed before the demo is done, and if so, what is the smallest fix?

## Decision
**No. It does not have to be fixed before the demo is done.** I agree with the Producer's view (work/T008/packets/crew-decisions.md, line 21) and do not overrule it.

**Stop all hand-colour runs now.** No more traces, shade controls or light readouts for the hand until every GDD demo element is in and working.

**Smallest fix, for later.** Do it only once the demo is otherwise done, and spend no more than one bounded job on it. Change no lights.
1. Static read with no editor run: open the parent material of MID_skin_3 and check that BaseColorFactor is multiplied into Base Color, and that no texture parameter or vertex colour overrides it. (This is the analyst's Proposal B in work/T008/fact_finding/sw-hand-7.1-analyst.md.)
2. If it is not wired, wire it. That is one material edit.
3. If it is wired, the paleness comes from the light, so darken the lightest skin tone's factor (the value behind the first swatch) by about a third and push it slightly toward warm. That is a data change, not a light change.
4. Take one picture in town at midday, look at the hand in it, and stop. "Done" means the hand reads as warm skin rather than chalk, judged by eye against the skin on the cover of Claw of the Dragon (work/inputs_pictures/eq1_gallery_23.jpg). Rough is fine.

## Why
- **The lead's goal decides it.** "the primary goal is a demo that plays" (the brief), and "all dev work here on out is about getting gdd elements in and working, perfection can be waited on" (temp note gdd-first). A hand that is too pale stops no GDD system. You can still move, fight, search, trade, rest and die and recover, and the player can still tell it is a hand holding a knife.
- **The GDD does not ask for it.** Player Feedback asks for a first-person view with 3D models and a clearly identified adventurer. Skin tone under daylight is not a demo element.
- **It is a real flaw in the look, so it stays on the list.** Every reference cover paints skin warm and peachy even in full daylight: eq1_gallery_23 (the town reference), 16, and others. A grey-lavender hand matches none of them. It stays recorded as polish rather than being declared fine.
- **The cost so far is out of proportion.** This is about the seventh round (sw-hand-1 to sw-hand-7, plus cold-2 and cold-3). Each round has narrowed the question without changing a pixel. The analyst flagged that nobody has said what "done" is for the hand; it is defined above.
- **The evidence points to light, not a broken asset.** The same hand reads warm (253, 201, 125) under mine torchlight (sw-hand-6.1, as cited by the analyst). At runtime slot 0 is MID_skin_3, with the warm factor (0.783, 0.507, 0.341). The town lights are white (sun 10, 6500 K; sky 4.5). So the asset is probably fine in the dungeon, where most of the demo is played.

## Pictures viewed (STATIC: I looked at them, I ran nothing)
- work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T032331Z/shot_22-23-57.png (Dec 27, after the 10:10 Dec 25 chest fix). Town, Ada Lv 1 Thief, at the shop door. The right hand holding the knife reads pale grey-lavender with cool shading, and no warmth at all. It is clearly a hand gripping a knife and does not block anything in view.
- work/unreal_logs/shots/test_T008_hand_read_20261227T005030Z/shot_19-50-56.png (Dec 27). The same view, and the same pale hand.
- work/unreal_logs/shots/test_t008_races_hero_test_20261227T051226Z/shot_00-12-53 to shot_00-15-25.png (the newest folder). The character-creation screen for each race. The hand is not in view. Five skin swatches, light to dark, show at the bottom. The preview picture is a flat purple box, with the figure barely visible in it (see ISSUES).
- I read the reports: work/T008/software_report_sw-hand-7.md and work/T008/fact_finding/sw-hand-7.1-analyst.md.
- References: all 41 images in work/inputs_pictures/, viewed at the start of this run.
