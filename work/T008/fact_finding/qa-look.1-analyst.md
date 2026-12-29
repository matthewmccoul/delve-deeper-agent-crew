# Thoughts: why the torch holders can't be looked at

**Version:** 1 · **Task:** T008-inquiry-systems-qa-look-1 (piece: look) · **Author:** Development Systems Analyst
**Inputs read:**
- the brief `work/T008/briefs/T008-inquiry-systems-qa-look-1.md`
- QA's reply `agent_design/tests/logs/T008-qa-look__20261227T064855Z.json`
- `DDDemoInteractable.cpp` (lines 18–101 and 249–254)
- `DDTorchHolder.cpp` and `.h`
- `DDDemoDirector.cpp` (lines 274, 420–423, 648–653 and 665–681)
- `DDDemoCharacter.cpp` (lines 646–800)
- `DDTraps.cpp` (lines 185–227 and 691)
- `DDBodies.cpp`, `DDTownFigure.cpp`, `DDTalker.cpp`
- the plugin file `ddfloor_torches.cpp` (lines 553–568)

**Evidence label:** STATIC (I read the code) and SIMULATED (I reasoned about what the engine does). Nothing here was run.

## Summary
I think the torch holder isn't lost because it has no collision. It's lost because of one leftover piece. The holder never hides the empty root mesh it gets from the base class, and that mesh still has collision. So the sight check aims at the holder's root point, and the plugin puts that point exactly on the wall's face. The trace then ends in the wall and hits the wall every time. That fits all three holders failing, and it would break the old focus rule (dd.Look.Legacy) the same way, because both rules use DDTargetInSight. The fix I'd choose is to change where the check aims, not to add tags. Tagging the holder as part of the wall would let it be "seen" through that wall from the other side. The best question this raised: why did DDSightPiece tags, which were made for one carving, start to look like the general answer? The aim-point rule itself is the weak part.

## What I noticed
- **How the aim is chosen** (observed, STATIC). In `DDDemoInteractable.cpp`, `DDLookAimOf` aims at the centre of `GetComponentsBoundingBox(false)`, the box around parts that have collision. Only if that box is invalid does it use the box around all parts. The aim is then raised to at least root height + 25 cm. `DDTargetInSight` traces one line on the Visibility channel from the eye to that aim. It counts the thing as seen only if the line hits nothing, hits the thing itself, or hits a part the thing lists as a DDSightPiece.
- **The holder** (observed, STATIC). In `DDTorchHolder.cpp`, every visible part (wall_plate, arm, holder_cup, holder_soot) and every torch part is set to NoCollision. The holder never calls `Setup()` or `HideStandIn()`. So the root `Mesh` it inherits keeps its default collision and has no mesh asset. Markers the director spawns are different: they all go through Setup and HideStandIn (`DDDemoDirector.cpp` lines 648–653). The holder is the odd one out.
- **Where the holder sits** (observed, STATIC). `ddfloor_torches.cpp` sets `Place.Location = FacePoint(Origin, Face, T, TorchBaseZ)`. That puts the root on the wall's face line, and the director spawns the holder right there (line 274).
- **The likely mechanism** (inferred; based on how I remember the engine works, not checked). A registered static mesh part with collision on but no mesh still adds a valid box of zero size at its own location. So the "colliding" box is valid, and the aim becomes root + 25 cm, a point on the wall's surface. A trace ending exactly on a blocking surface hits it. Without that zero-size box, the all-parts box would put the aim a few cm out from the wall, roughly where the plate and cup are, and the trace would probably be clear.
- **What works** (observed). Chests, loot, search stones, the torch barrel, scene creatures and most door leaves all have real collision, so the trace hits the thing itself. The carving works because it was given its own `DDSightPiece:foreman_office_carving_3` tag (lines 420–423).

## Patterns
This is the second time a wall-mounted thing has failed the sight check. The carving was the first, and it was patched with a tag that applies to that one thing. That suggests the problem sits in the rule itself (inferred). The check assumes the aim point is in open air in front of the object. That assumption fails for anything whose reference point is on or in a wall. Other places where it could happen (not proven; each needs checking):
- **Trap wall pieces** (`DDTraps.cpp` lines 185–227). Every part is NoCollision, and one piece is placed on a nearby wall. The all-parts box would stretch toward the wall and pull the aim with it. Line 691 runs DDTargetInSight on the plates.
- **The Mysterious Figure** (`DDTownFigure.cpp`). The GDD puts him behind a sewer drain's bars. His constructor only adds a Quest component. If the director spawns him, he gets HideStandIn, which means no collision. Whether his aim ends up inside the drain wall depends on where he's placed, and I couldn't find that.
- **Any director marker placed against a wall.** After HideStandIn its stand-in has no collision, so it aims at the centre of its parts.

Things that lie on the floor (bodies) or block on their own (chests) look safe.

## Questions I asked
- *What is the real problem here, rather than the symptom?* The question was framed as "no collision". The code says it's "the aim point is on the wall's surface". Those lead to different fixes.
- *Who else is affected?* This gave the trap and Figure list above. The old focus rule is affected too, since it uses the same check.
- *Is there a workaround already in use, and does it carry over?* DDSightPiece tags do work, but only for a part with its own piece id. A holder hangs on a shared wall, and tagging that wall would make the holder visible from the far room. I'd say it doesn't carry over safely.
- *What would make this happen again?* The next thing put flush against a wall. That's why the fix belongs in the shared aim code.

## What I looked into
I didn't send out helpers or run web searches this time. The question could be answered from the code, and the engine behaviour I rely on (a zero-size but valid bounding box from a colliding part with no mesh) is from memory of the UE5 source, not checked. Confidence: medium. Confidence is high that the aim lands on the face line *if* that box is valid. The cheapest way to confirm it is a log line printing `DDLookAimOf` and the trace's hit actor for one holder.

## Questions for the developer
None that the team can't decide. Under the lead's Dec 27 note this is the team's call.

## Proposals
**PROPOSAL B (recommended): fix the aim, not the sight rule.** Owner: Software Engineer. Two small changes; either one alone probably fixes the holder:
1. In `DDLookAimOf`, treat a colliding box with near-zero size as invalid, so it falls back to the box around all parts.
2. Give interactables an aim point a class can override. For the holder, that's the root moved about 10 cm out from the wall (its +Y) at cup height. The flame offset (0, 10, 53.4) is already a good point.

A third option: the holder could simply call `HideStandIn()` on its root mesh, like the director's markers do, which removes the zero-size box. This doesn't change any constraint or authority.

**PROPOSAL D (optional, together with B):** give the holder's plate and cup collision for traces only: block Visibility, ignore Pawn. The trace then hits the holder itself, which DDTargetInSight already counts as seen. This alone won't fix it while the aim is still on the wall's face.

**Alternatives I wouldn't use:**
- (A) Tagging the holder as a DDSightPiece of the wall it hangs on. Holders on the far side of that wall would count as seen through it, and the plugin's walls may not carry piece ids.
- (C) Stopping the trace a few cm short of the aim. This sees through any wall thinner than the margin, and nobody knows how thick the walls are.

**After the fix:** QA re-runs check 4 and the old-rule check, and also looks at one trap plate whose piece is on a wall. A one-time log of DDTargetInSight results and aim points for every interactable seen from one standing spot would sweep for the rest of this class in one go.

STATUS: done
OUTPUTS: none
ISSUES:
- The fix belongs to the Software Engineer: PROPOSAL B (aim point, or HideStandIn on the holder's root), with D optional.
- QA re-runs look check 4 and the dd.Look.Legacy check after the fix. Neither was ever run, because the hero died first.
- The mechanism is inferred from reading the code and from memory of how the engine works. It is not confirmed by a run. A one-line log of the aim point and hit actor would confirm it.
- Trap wall pieces and the Mysterious Figure's drain placement may have the same gap. They are unchecked, and their owners are the Software Engineer and QA.
