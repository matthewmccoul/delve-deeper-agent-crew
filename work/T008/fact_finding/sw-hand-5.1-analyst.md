## Summary

I don't think any of the three options will fix it, because the hand and the shopkeeper are not standing in the same light. I looked at `beside_shopkeeper_light_hero.png`. The shopkeeper throws a sharp shadow forward and to the left on the ground, so she is in direct sun. The camera stands under a roof edge: you can see its underside and beams across the top of the frame. So the hand is most likely lit only by the blue sky. The report's own numbers fit this. The almost-grey blade and the warm skin both come out tinted by the same strongly blue light. In the mine, the same hand material comes out warm peach under torchlight. So the material does carry the warm colour, and the light that falls on it decides how it looks. Before building anything, run one test that changes no game code: is the hand in direct sun when the picture is taken?

## What I noticed

- **The colour written to the hand is warm, and the code is doing what it should.** The written value (0.7828, 0.5073, 0.3409) is a light peach skin colour (report §2, §2a; `DDViewArms.cpp:343`). The red value is 2.3 times the blue. A flat white texture multiplied by that value *is* that colour. So the report's statement in §6 that a factor "cannot add... the warm tone" is wrong about hue. A painted texture adds detail. It does not add warmth beyond its average colour.
- **Working back from the pixels to the light that must be falling on the hand** (my arithmetic: I decoded the screen colours back to linear values and divided by each surface's own colour; it assumes a plain tone curve):
  - Knuckles (129, 130, 141) divided by the skin colour gives a light of about 0.28 : 0.44 : 0.78 (red : green : blue).
  - The report says the blade box (66, 90, 125) shows the background. In the picture, box (790,300)-(800,380) sits on the blade, which reads slate blue there. The numbers are identical in both pictures because the blade is identical in both. Divided by the blade's almost-grey colour (0.189, 0.198, 0.212) multiplied by the 0.45 dim, it gives a light of about 0.29 : 0.51 : 0.95.
  - Two surfaces with very different colours give the same strongly blue light. That points to the light as the cause, not the skin material (inferred, and strongly supported).
- **The mine control** (report §4): the same skin material comes out (253, 201, 125) under torchlight. So the warmth survives when warm light reaches it. I observed this from the report's numbers.
- **The hand and the shopkeeper are in different light** (I viewed the picture; this is inferred and still to be tested):
  - The shopkeeper's shadow falls toward the lower left, so the sun comes from behind the camera on the right, and she is in it.
  - A roof edge crosses the top of the frame directly above the camera.
  - The hand faces up toward the sky. The face is upright and faces the sunlit street.
  - So "the same town light" was not true of this comparison.
- **Why the dark hero's hand reads right:** low-albedo brown skin under blue light still reads as a brown-grey. The blue cast shows most on the lightest skin. This is the same pattern seen since sw-hand-cold.
- **The "white glove" look has a second, smaller cause:**
  - Albedo: the hand's colour (sRGB about 229, 188, 158) is very light, and probably lighter than the painted face.
  - Flatness: it has no painted shading or knuckle detail.
  - Both make it read as a glove even apart from hue. Option (a) would help with this second cause only.

## Patterns

This is about the fifth round on this hand: cold, cold-2, cold-3, cold-4, and now hand-5 over four runs. Every round has adjusted a *number* (ratio, dim, cap, factor), and each read-back confirmed the number was right. Meanwhile the picture never changed. The sw-hand-cold-2 analyst already named "blue sky light" as likely (`work/T008/fact_finding/sw-hand-cold-2.1-analyst.md:49`). But the brief's premise, that both stand in the same light, was never checked against the picture itself. This is the same lesson as the giant-chest note: look at the picture and ask what is really in it. My inference is that the comparison shot was set up once and then trusted, so every round measured against a control that was not one.

## Questions I asked

- **What is the real difference between the two?** The material read in §2 compared the materials. Nobody compared what *falls on* them, and that is the difference I found.
- **What would change our minds?** A trace that shows the hand in direct sun, with the hand still cool. Then roughness or a texture becomes worth trying.
- **Is this one problem or several?** Two. The hue comes from the light. The glove look comes from albedo and flatness.

## What I looked into

I sent no helpers and ran no searches. The pictures, the report and the code were enough.
- STATIC: I read the code: `DDViewArms.cpp` lines 60–375, and `DDDemoGameMode.cpp` lines 26–128. The town keeps the level's own SkyLight, which captures the blue sky. Only the dungeon dims and warms it.
- STATIC: I viewed both town pictures.
- SIMULATED: the light ratios above.

## Questions for the developer

- Should a light hero's hand look warm in the shade in town, or only in the sun? Under a blue sky, pale skin in shade does look cooler in real life. The lead's ruling, "the town's light stays as it is", leaves this open.

## Proposals

**PROPOSAL 1 (before options a to c): settle the premise with one editor run, changing no game code.**
1. In the test script, trace a line from the hand's world position, and another from the shopkeeper's head, toward the sun (the reverse of the DirectionalLight's forward direction). Log whether each is blocked.
2. Take a second picture with the pawn moved a few metres into open sun, facing the same way, or with the shopkeeper's head still in frame.

Then decide:
- If the hand is in shadow and comes out warm in the sun, accept it, which is option (c) with a reason, or set the comparison in matching light.
- If it is still cool in full sun, the cause is elsewhere. The first-person hand may be lit differently, for example by Lumen GI picking up the sky that fills the top of the screen. Only then try more.

**On the three options:**
- **(b) Roughness 0.9:** unlikely to shift the colour. Ordinary skin reflects about 4% as gloss, so going from 0.8 to 0.9 roughness barely changes it. It costs a run and teaches little. Skip it unless PROPOSAL 1 points to reflections.
- **(a) Body skin texture:** worth doing later for the flat "glove" look, not for the hue. It is an asset and UV decision, so it goes to the Asset Curator, and it waits for textures, like the dirt and the cuffs.
- **(c) Accept:** fine if PROPOSAL 1 confirms the shade.

None of these change constraints or authority. A fix that moves the hand into sun or alters the town's light would touch the lead's ruling, and the lead decides that.

**PROPOSAL 2: correct two statements in the report.** The blade box sits on the blade, not the background, so the blade does measure blue. That blue comes from the light, not a bright edge. And §6 should say that a flat factor carries hue, not that it cannot.

STATUS: done
OUTPUTS: none
ISSUES: Producer, put PROPOSAL 1 (the sun trace plus a picture in open sun) in the next sw-hand brief before choosing a, b or c. Owner: Producer, then the Software Engineer. The light-in-shade question goes to the lead. The blade-edge check in report §5 stays open: I did not measure an edge close-up either.
