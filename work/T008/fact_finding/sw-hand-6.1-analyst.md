I'm writing up the answer now. I just confirmed that town buildings are marked `solid: true`, so they do get collision turned on.

---

**Version:** 1 · **Task:** T008-inquiry-systems-sw-hand-6-1 · **Author:** Development Systems Analyst · **Piece:** hands
**Inputs read:** the inquiry brief; the sw-hand-6 brief and report; the sw-hand-5.1 analyst note; `Tests/t008_sw6_sun_trace.py`; the sw6 results file; the two sw5_1 hero pictures (I viewed them myself); `DDDemoGameMode.cpp`, `DDViewArms.cpp`, `DDSceneLayout.cpp`; `town_layout.json`.
**Evidence:** STATIC (code, data and pictures I inspected), SIMULATED (my reasoning). I started no helpers and ran no web searches; Bash was refused.

## Summary
Yes, one more editor run is worth it, but not the bare two-trace control. As it stands, the sw-hand-6 trace has never once been seen to hit anything in town. Of its 14 rows, every trace came back "clear". The one built-in comparison, the shopkeeper's head trace, actually started at z=0 because the bounds lookup came back empty, and nothing flagged it. So the "not in shade" result is unproven. The pictures already weaken the shade theory anyway. In the "open sun" picture there is visibly nothing overhead, the wood, ground and Hobb-side surfaces around the hand look warm, and the hand stays pale blue-white. Even a perfect control would only tell us the trace can be trusted. It would not tell us why the hand is cool. The best question this raises: **if the hand is cool in plain sun, is it getting any direct sun on the faces we can see, or is it lit almost only by the sky?** One run with controls, light readouts and a test-only light toggle can answer that.

## What I noticed
- **The trace cannot yet be trusted (observed, STATIC).** The results file has no blocked trace in it, and a grep of `work/unreal_logs` found no town trace ever reporting a hit. The script traces with `trace_complex=False`, so it hits only simple collision. Town buildings are `"solid": true` in `town_layout.json` (lines 9–22), which gives them `QueryAndPhysics` through `DDSceneLayout.cpp` (line 718 and `FinishComponent`, line 231). But whether the imported building and roof meshes actually *have* simple collision bodies is **unknown**: nobody has looked. If they don't, a complex-off trace passes through roofs and always says "clear".
- **The built-in comparison was broken and nobody noticed (observed).** `_head(shop)` returned z=0, so the shopkeeper trace started on the ground. The script raised no error and the report doesn't name it as a failed control. The report does honestly say there is no positive control.
- **The open-sun spot was chosen with the same unproven trace (observed).** `find_open_sun` picked the spot 200 cm east because the trace said "clear" there. So the shade/sun picture pair has no independent contrast from the trace. It only has whatever the pictures themselves show.
- **The pictures argue against the shade theory regardless (STATIC/SIMULATED).** The sun lies behind the camera and to the right, about 40° up (direction (0.383, −0.663, 0.643)). The roof the 5.1 analyst saw is in front of and above the camera, on the side away from the sun, so it can't be what blocks the sun from the hand. In the open-sun picture the shopkeeper's shadow falls forward-left as expected, sunlit surfaces read warm or neutral, and the knuckles move only (129,130,141) → (136,135,145): seven grey levels, no warm shift.
- **The sun itself probably isn't blue (inferred).** Other surfaces in the same sun read warm. The town code (`DDDemoGameMode.cpp` 26–128) leaves the town's sun and SkyLight untouched. But the sun's colour and temperature were never logged, so this is likely, not known.
- **The material is not the likely cause (inferred).** It's a flat warm factor (0.78, 0.51, 0.34) on white, and the same hand reads warm (253,201,125) under mine torchlight. A material that can show warm under warm light is not tinting itself blue.
- **What remains likely (inferred, not tested):** the faces of the hand we see point away from a sun that sits behind the viewer, so they mostly get sky light (blue) plus Lumen bounce. The hands are camera-attached meshes with `CastShadow(false)` and no first-person or lighting-channel settings (`DDViewArms.cpp` 180–192). High albedo with flat shading makes that sky fill read as a pale "glove". This fits every number we have. Nobody has ruled it out or in.
- **Working well:** the sw-hand-6 engineer stayed within the stop limit, corrected the earlier report's two claims in writing, and said plainly that there was no control. That honesty is why this question could be asked at all.

## Patterns
- **A test "passes" without proof it could fail (observed, repeating).** This is the giant-chest lesson again: the chest test passed because the chest opened, while the chest was a hundred times too big. Here, 14 PASS/INFO rows came from a trace that has never been seen to hit anything. I infer the scripts check that their steps *ran*, and nothing makes them show that what they measure is *there*.
- **Silent fallbacks.** Bounds that come back empty give z=0 instead of an error. The same shape (a default value standing in for a failed lookup) is worth watching for in other test scripts.
- **Round count.** This is roughly the sixth round on the hand's colour. Each round tested one theory (material, then shade, then sun), and none was set up to separate the remaining causes. I infer the rounds are long because each one asks "is it X?" and not "which of X, Y, Z?".

## Questions I asked
- *What would change our minds?* A blocked control trace under a roof, plus the hand still cool in visibly open sun, would close shade for good. The pictures already nearly do that. A warm knuckle reading with the SkyLight briefly off would point to sky fill. A cool reading with the sky off would point to the sun's colour or the material/MID.
- *Is this one problem or several?* Probably two: whether the trace is trustworthy (a test-tool problem), and why the hand is cool (a lighting problem). The proposed bare control settles only the first.
- *What is the real difference between the two pictures?* Overhead cover differs, yet the hand barely changes. That says shade was never the main lever.
- *Who is affected downstream?* Any later script that reuses this trace as a sun or shade check, for example for Hobb, signs or market stalls. A control now protects them.

## What I looked into
Code, data and pictures only (STATIC). I started no helpers and ran no web searches, so there is no web confidence to report. Evidence gap: whether the town's building and roof meshes carry simple collision. Opening the mesh assets or tracing with complex on would settle it.

## Questions for the developer
1. Under your ruling (don't move the hand into the sun, don't change the town's light), may a **test script only** switch the sun or the SkyLight off for one reading and then back, with no saved change to the game? It's the cleanest way to tell sky fill from sun colour. If not, the run can log colours and intensities instead, but that's weaker.
2. Is the hand's current pale, cool look a blocker for you, or acceptable as rough for the demo while other pieces go ahead? The answer sets how much more editor time this deserves.

## Proposals
**PROPOSAL 1: one combined run (for the next sw-hand brief).** Stop limit: one run, plus one re-run if only the script was wrong.
- (a) **Controls:** a trace straight down from the hand, which must hit the ground, and a horizontal trace into a building wall plus one up through a roof from under its eaves, which must be blocked. Run each with `trace_complex=False` **and** `True`. If the complex-off traces miss and the complex-on traces hit, the meshes lack simple collision, and the sw-hand-6 result is void.
- (b) **Fix the head control:** fail loudly when the bounds are empty. Use the shopkeeper's actor location plus a fixed height. Replace the deprecated enum name.
- (c) **Log the light:** the sun's colour, temperature, intensity and use-temperature flag; the SkyLight's intensity and colour; and the hand component's material/MID parameter values at runtime.
- (d) **Optional, only if the lead says yes to question 1:** knuckle readings with the sun off, and with the SkyLight off, restored at once, test only.
- (e) **Look at the picture** and say in the report whether a roof is visibly over the hand.

Alternatives: (i) just the bare two-trace control. It's cheap, but it leaves the colour question where it is. (ii) Skip the control and close shade on the pictures alone. That's defensible, because the pictures are strong, but the trace stays untrustworthy for any later use. I recommend PROPOSAL 1. Item (d) touches the lead's ruling, so it is flagged and needs the user's decision. The rest changes no constraints or authority.

**PROPOSAL 2: test scripts prove they can fail.** Any test that measures presence or absence (a trace, a pixel or an actor count) also runs one case where the answer must come out the other way, and fails on default or empty values. This is a process proposal for the Producer to route to the Software Engineer and QA. It changes no authority.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: put PROPOSAL 1 into the next sw-hand brief (minus item (d) unless the lead allows it). Route PROPOSAL 2 to the Software Engineer and QA.
- Lead (via Producer): question 1, the test-only sun/SkyLight toggle under the "don't change the town's light" ruling; question 2, whether the hand colour is a blocker.
- Software Engineer: in `t008_sw6_sun_trace.py`, fix `_head` returning z=0 on empty bounds, replace the deprecated enum, add the complex-on traces.
- Evidence gap (Software Engineer): whether the town building and roof meshes have simple collision. Unknown, and PROPOSAL 1(a) settles it.
