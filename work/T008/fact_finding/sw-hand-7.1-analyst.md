Version 1 · Task T008-inquiry-systems-sw-hand-7-1 · Piece: hands · Author: Development Systems Analyst
Inputs read: work/T008/briefs/T008-inquiry-systems-sw-hand-7-1.md; work/T008/briefs/T008-sw-hand-7.md; work/T008/software_report_sw-hand-7.md; work/T008/fact_finding/sw-hand-6.1-analyst.md; work/T008/fact_finding/sw-hand-7.2-research.md; Tests/t008_sw6_sun_trace.py; Source/DelveDeeperTest/DDSceneLayout.cpp (lines 47, 223–235, 290–320, 718–739); Plugins/DelveDeeperContent/Content/Data/town_layout.json; the run 2 editor log (work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T032331Z/editor.log, lines 2006, 2019, 2054).
Evidence label: STATIC (I read the records) and SIMULATED (my own geometry and reasoning). I started no helpers and ran no web searches. The WEB items below come second-hand from the research report.

## Summary
The failed shed-wall control does not mean the shed is somewhere other than where the script expects. The generator's own log line gives the shed's size, and with the layout's yaw the trace line has to cross the shed's west face. It probably doesn't mean the shed has no trace collision either: the roof trace from inside was blocked in both modes, and the shed is one single mesh. The likelier answer is that at yaw 90 the shed's front faces west, toward where the trace comes in, and the front is open or has a gap at the height the trace runs, so no geometry sits on that line. Nobody has looked at a picture of the shed's west face, so this is still an inference.

On the pale hand, the readout counts against a material override: slot 0 at runtime is the MID itself, carrying the warm factor. Nobody has read the material graph, so whether that factor really reaches Base Color is unknown. Lighting is still the best-supported cause: a white sun, the sun behind the viewer, sky fill on high-albedo skin. The question this raises: this is about the seventh round on the hand's colour, and every test has checked that a step ran, never that its target was there. Should the next run fix that, or should the lead first say whether a pale hand blocks the demo?

## What I noticed

**1. The shed is where the script aims (STATIC plus SIMULATED geometry).**
- town_layout.json line 22 puts ore_shed at pos (1000, 8000, 0), yaw 90.
- DDSceneLayout.cpp lines 722–739 build a "building" from its part meshes under /Game/T006/<model>/…/StaticMeshes. The layout's `size` field is not used for the geometry.
- The run 2 editor log, line 2019, says the shed has 1 part mesh, bounds X −400..400, Y −340..340, Z 0..440, so it is centred on its pivot.
- DDSceneLayout.cpp line 47 says yaw 90 makes the front face −X. Local X then maps to world Y and local Y to world −X, so the world footprint is about x 660..1340, y 7600..8400, z 0..440.
- The wall trace runs from (400, 8000, 200) to (1000, 8000, 200). It crosses x = 660 inside the footprint's y and z ranges, and it would cross it with the layout's 900×700 size too.
- The layout root sits at the world origin: the shopkeeper was found at exactly its layout position (−1750, 1250, 0).
- Nothing else in the layout stands on that line. lamp_12 is at (1000, 7000) and crate_8 at (1100, 8700).
- So a wrong placement is very unlikely.

**2. The shed most likely has query collision (STATIC plus inference).**
- The roof control from (1000, 8000, 150) upward was blocked in both modes, and the shed is the only mesh at that spot.
- FinishComponent (lines 223–235) sets QueryAndPhysics when bCollide is true, and bCollide = bSolid || bFloor (line 718). ore_shed has solid true.
- The research team found the strings "CollisionTraceFlag", "UseComplexAsSimple" and "BodySetup" in ore_shed.uasset, but could not read the values. Unreal generally writes a property name into the file only when its value differs from the default. This suggests (inference) that the mesh is set to Use Complex As Simple. That would make complex-off and complex-on trace the same visual triangles, which fits the identical results in every row.

**3. What's likely: there is no geometry on the trace line (inference, not seen).**
- With yaw 90, the shed's front is its west side, which is exactly where the wall trace enters.
- An ore shed with an open front, a wide doorway or a gap at z = 200 would give clear/clear. The roof would still block from inside, and that is what happened.
- Less likely: faces that point the wrong way, or single-sided collision. I think double-sided is the default, but I have not checked.
- Also less likely: the trace regression with complex-as-simple meshes reported in the forum (see What I looked into). The roof hit argues against a total miss.
- What would tell these apart: a trace from the inside out, traces at the north, south and east walls, and one picture of the west face.

**4. The trace tool can now give both answers.**
- Ground blocked and sky clear both passed, so the tool can report a hit and a miss.
- The sun traces from the hand and the shopkeeper's head (clear/clear) are therefore not void. They are unproven against the shop's 14 parts (log line 2006), because no control was ever aimed at the shop's own roof.

**5. Hit identity is "unknown" in every blocked row (STATIC on the script; SIMULATED on the cause).**
- `_hit_text` expects a tuple (ok, hit). Anything else becomes ok = bool(res) with hit = None.
- My recollection, unverified in this project: when a UE Python function returns a bool and also has out-params, the bool is dropped. A hit then returns the HitResult itself and a miss returns None. That would give exactly this pattern: hits read correctly as blocked, with no name.
- Because of this, nobody can yet say which object blocked any trace.

**6. Pale hand: an override is unlikely; the texture or graph is unverified (STATIC from the readout).**
- The run 2 readout shows DDRightHand slot 0 = MID_skin_3 with BaseColorFactor (0.783, 0.507, 0.341). No other material sits in that slot at runtime.
- The sun is white (6500 K, use_temperature True, intensity 10) and the SkyLight is white (4.5), so the lights add no warm tint.
- The sun direction is (0.383, −0.663, 0.643), about 40° up. That fits sw-hand-6.1's reading that the faces we see point away from the sun.
- The same hand read warm (253, 201, 125) under mine torchlight (sw-hand-6.1). That argues against a texture that washes the factor out.
- Nobody has read whether the parent material multiplies BaseColorFactor into Base Color, or whether a texture parameter or vertex colour overrides it. That is the open point.
- Both pictures were taken in run 2, which overwrote run 1's. They are newer than the 10:10 chest fix, so the giant-chest note does not void them.

## Patterns
- **Tests prove a step ran, not that its target exists.** This is the giant-chest lesson again. The wall control assumed a wall at a spot no one had looked at. The hit name was never read, so a "blocked" row cannot say what it hit.
- **Rounds on one symptom.** This is about the seventh run on the hand's colour (sw-hand-1 to sw-hand-7). Each round answers the last question and opens a narrower one. Inference: the crew keeps going without anyone having said what "done" looks like for the hand.
- **Things work where they were looked at directly.** The torchlit hand reading, the light readout and the generator's bounds log are the solid evidence in this chain. Each came from reading the actual object, not from a stand-in assumption.

## Questions I asked
- **What would have to be true for this to fail?** For the wall: the wall is absent on the line, or the trace misses it. Placement is ruled out by the bounds log, so the geometry is the open point.
- **What are we assuming?** That an ore shed has four solid walls. That BaseColorFactor reaches Base Color. Neither has been checked.
- **Who else has hit this?** The forum thread on complex-as-simple trace misses (second-hand). It is not a strong fit, because the roof still blocked.
- **Is this redundant?** The sun traces and the light readout now agree with sw-hand-6.1's lighting explanation. Another trace run adds less than one look at the material graph.
- **What's the real purpose?** A hand that reads as skin in broad daylight. Whether "pale" fails that is the lead's call, not the trace tool's.

## What I looked into
- I ran no helpers and no searches. The research report (sw-hand-7.2-research.md, WEB, second-hand, moderate confidence) says:
  - Epic's docs: Trace Complex hits complex collision only where it is enabled, and complex-as-simple makes simple queries hit the triangle mesh.
  - Forum thread 2664614 reports traces missing on complex-as-simple meshes in UE 5.6.1 / 5.7 Preview.
  - The report's claim that the building generator could not be found is wrong: it is DDSceneLayout.cpp lines 722–739.

## Questions for the developer
1. Does a pale hand in broad daylight block the demo, or is it polish for later? (sw-hand-6.1 asked this too, and it is still unanswered.)
2. The test-only sun/SkyLight toggle stays off, per your ruling. Is a static read of the hand's material graph and texture parameters an acceptable stand-in?

## Proposals
- **PROPOSAL A, the next sw-hand run (no change to constraints):**
  - Fix `_hit_text` to accept a bare HitResult or None, and print the hit actor and component names.
  - Keep the west trace, and add an inside-out west trace (1000→400) plus north, south and east wall traces of the shed, all in both modes.
  - Add an upward control from under the shop's roof at (−2400, 1000).
  - Take one picture of the shed's west face, and look at it for an opening and for the right size.
  - Alternative: swap the shed control for a well-known solid (the well at (−600, 0)), and leave the shed's geometry for later.
- **PROPOSAL B, before any further editor run on the colour:** read the parent material of MID_skin_3 statically: is BaseColorFactor multiplied into Base Color, and are a base texture parameter or vertex colours used? If it is wired correctly, stop chasing an override and treat the hand colour as a lighting and exposure matter, within the lead's no-light-change ruling.
- **PROPOSAL C (it touches what counts as done, so the lead decides):** close the hand-colour work at this round unless the lead says it blocks the demo.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer: `_hit_text` in Tests/t008_sw6_sun_trace.py likely misreads UE Python's return shape, which makes hit identity "unknown". Fix it before the sun traces are trusted against the shop.
- Research team / Producer: sw-hand-7.2-research.md says the building generator was not found. It is DDSceneLayout.cpp lines 722–739. Correct this in the next brief.
- Lead, via the Producer: does a pale hand block the demo? (Same question as in sw-hand-6.1.)
- FACT-FINDERS: reader squad - read the parent material of MID_skin_3 (the hand's skin material) and say whether BaseColorFactor is multiplied into Base Color or a texture or vertex colour overrides it. This decides whether the pale hand is a material fault or lighting, without another editor run.
