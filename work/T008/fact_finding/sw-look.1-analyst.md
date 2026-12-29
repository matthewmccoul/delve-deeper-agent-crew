# The look build checked against sheet §2, open question 3 (e08/e09) and open question 4 (timed actions)

- Version: 1
- Task: T008-inquiry-systems-sw-look-1 (piece: look)
- Author: Development Systems Analyst
- What I read: the inquiry brief; `work/T008/briefs/T008-sw-look.md`; the sw-look reply (`agent_design/tests/logs/T008-sw-look__20261227T063712Z.json`); `work/T008/design/look-rules.md`, including the sw-look build notes; the code in `DDDemoCharacter.cpp` (lines 260–329 and 625–850), `DDDemoInteractable.cpp` (lines 18–101), `DDDemoDirector.cpp` (lines 485–532, 895–920, 1409–1525) and `DDSearch.cpp` (lines 50–112); and the results file `work/unreal_logs/shots/test_storeroom_puzzle_test_20261227T054508Z/storeroom_puzzle_results.txt`.
- Evidence: STATIC (code reading), plus one EXECUTED test log written by an earlier run. I ran nothing myself. Bash was refused to me, so all of this comes from reading.

## Summary
The build follows sheet §2 closely, and I found nothing that contradicts the sheet. The real risk is in the doors, and it is not the one the engineer named. **e09 is not a focus gap**: its prompt is always empty, so it is never focusable by design. F searches by distance (4 m), and finding the door replaces the marker with a linked one. **e08 probably is a gap, and it was already there before this build.** An earlier test already recorded its sight line blocked by a floor door's wooden leaf, the same fault e13 had. If so, the storeroom door's break, pick and magic-key actions cannot be reached in play, under the new rule or the old one. The puzzle is then the only way to open it, while the GDD says a locked door can be picked, opened with magic or broken. The best question: should linking e08 the way e13 was linked be its own small job now, ahead of more tuning of the look values?

## What I noticed

**The build matches §2 (STATIC).**
- The eye is `GetPlayerViewPoint`, and the line includes pitch (lines 727–733).
- The aim point is the centre of the colliding bounds, never lower than root + 25, and it follows a door's `LinkedDoor` (`DDLookAimOf` and `DDSightTargetOf`). It is worked out again every tick.
- The effective angle is `max(0, raw − atan(min(spread, MaxRadius)/dist))` (lines 771–774).
- The order is holder give-way, then the smallest angle, then a 0.5° tie that goes to the nearer flat distance. There is no fallback.
- The hold only applies while the current focus still qualifies. Dropping a focus or gaining one from none happens at once, as §2.7 says.
- Legacy mode is the old body, unchanged.

**Three small things in the code that are not in the sheet.** These are inferred from the code; none was seen in play.
1. **The tie rule depends on order.** The tie compares each thing against the best found so far, not against the true smallest angle. Take A at 3.0°, B at 3.4° and nearer, C at 3.8° and nearer still: B replaces A, then C replaces B, although C is 0.8° from A. In practice that needs three things inside about 1°, so it is rare. Comparing against the smallest angle found would fix it.
2. **There is no hysteresis at the edge of the gate.** A thing at about 11° drops out at once and comes back at once. With a little hand shake the prompt and outline may flicker in and out. The hold does nothing here, because it only damps a switch between two valid things. A common fix is a slightly wider gate for keeping a focus than for gaining one (for example, gain at 11°, keep up to 13°). That would be a PROPOSAL for the designer.
3. **The spread is generous.** It is half the widest side of a world-aligned box, and it is given in every direction, up and down too. A door turned 45° gets a larger spread than its real width, but the 50 cm cap limits the effect. This is a feel question for play, not a defect.

**e09 (STATIC, high confidence).** `PromptFor` returns an empty prompt for `SecretDoor` every time (`DDDemoDirector.cpp` line 912), so the prompt filter removes it before any aim is judged. That is by design. F calls `DDSearch::SearchHere`, which rolls for each hidden secret `ADDFloorDoor` within `kSearchReachCm`, measured by distance, with no focus involved (`DDSearch.cpp` lines 92–111). When the door is found, `FindSecretDoor` destroys the old marker and calls `SpawnDoorMarker(E09)`, which does set `LinkedDoor` (lines 1458–1474 and 1523). The missing link on e09 therefore has no effect. sw-look's note (c) puts e08 and e09 together; only e08 needs work.

**e08 (EXECUTED evidence from an earlier run, medium-high confidence).** In the storeroom test from 05:45 UTC (00:45 AM Eastern), line 20 reads `e08 | … | sight blocked | hits DDFloorDoor_5 / WoodMesh at (4400,3100,145) … BLOCKED`. The marker is a 5 cm cube at the hall centre + 110 (lines 499 and 505), with no link. That is the same arrangement as e13 before sw-locks-2 linked it (lines 518–528). Every focus-driven key reaches e08 only through `Focus.Get()` (E, Q, M; lines 267, 313 and 325). If the trace is blocked from every side, the "Break it / Pick the lock / Use the magic key" prompt never appears.

Limits on this:
- It is one view, from the side at 90° and 250 cm, not from straight in front.
- I could not confirm that `DDFloorDoor_5` is the e08 door; it is likely, given where the hit was.
- It is the same under both rules, because both use `DDTargetInSight`. It is a fault that was already there, not something the look build caused.

**Open question 4 (STATIC). sw-look's answer is right in substance, but its reason needs a fix.** The character reads `Focus.Get()` only when a key is pressed. A timed action is started with `Target->RunAction(...)` on the thing itself (line 290), so it stays tied to that thing. Search is not a focus action at all: it is a roll over everything within 4 m. I did not read the timer inside `RunAction`, so "keeps going even if the hero leaves reach" is not checked by me. Also, the comment at line 294 says "F searches a hidden secret door that is in focus", but it sits above `CycleAction` and is out of date.

**What is working.** Splitting the work into a design sheet, then the build, then a QA step has done its job. The designer named the e08/e09 risk before anything was built, and the engineer checked it against the source and passed it on instead of guessing. The missing piece is that nobody re-read the test results that already held the answer (line 20 above).

## Patterns
This is the second time a 5 cm marker sitting inside its own door leaf has hidden a door from the sight test: e13, fixed in sw-locks-2, and now very likely e08. My guess is that the fix was made for one marker and not turned into a rule. A Grep for `SpawnInteractable(` calls that set no `LinkedDoor` but sit on an `ADDFloorDoor` would show whether any others remain. As far as I could see, e08 is the only one left.

## Questions I asked
- *What evidence do we already have?* This turned up line 20 of the storeroom results. The proof was already sitting in a log.
- *Is this one problem or two that look alike?* Two: e09 is fine by design, and e08 is a real gap.
- *What effects downstream have not been considered?* At the edge of the gate the outline can flicker, and the hold does not cover that case.
- *Is the claim "it doesn't matter" defended?* "Search keeps its starting target" turned out to be the wrong framing: Search has no target at all.

## Questions for the developer
- Should a locked door's pick, break and magic-key routes count as GDD elements for this demo? The GDD's Doors line says yes. If they do, the e08 link belongs in the next build job, ahead of tuning the look values.

## Proposals
- **PROPOSAL A, e08 link (fix the game; no change to constraints).** Link `StoreroomDoor->LinkedDoor = FindFloorDoor("e08")` and move the marker as was done for e13 (lines 521–528). Then add one line to the storeroom test: stand in front of the closed e08 and require focus to be e08 with the "Break it" prompt. The other option is to tag the e08 leaf as a `DDSightPiece` of the marker. Either way, check that the seal piece `storeroom_storeroom_seal_2` does not block the trace as well.
- **PROPOSAL B (designer's call).** Compare the tie against the true smallest angle, and add a small keep-band to the gate, as starting values to try.
- **PROPOSAL C (QA).** The no-focus case (sheet §4.1, "turn 15° away") is still NOT RUN. Fold it into qa-look together with the e08 line above, as one launch.

STATUS: done
OUTPUTS: none
ISSUES:
- e08 is very likely unfocusable, so its locked-door routes cannot be reached. Owner: Software Engineer / Director, routed by the Producer.
- Whether `DDFloorDoor_5` is e08 is unconfirmed. Owner: QA.
- The leave-reach behaviour of a timed action inside `RunAction` was not read. Owner: next sw-look.
- The look values (11°, 50 cm, 0.15 s) are still untested in play. Owner: the team, under the lead's Dec 27 note.
- I could not run anything: Bash was refused in this run.
