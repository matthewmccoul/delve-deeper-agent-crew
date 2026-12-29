# Analyst reply: T008-inquiry-systems-sw-fight-view-2-1

**Version 1** · Task T008, piece "fights" · Development Systems Analyst · Evidence: STATIC (code read, one screenshot looked at) and SIMULATED (my own sums). I built and ran nothing.

**What I read:**
- the brief `work/T008/briefs/T008-inquiry-systems-sw-fight-view-2-1.md`
- `DDDemoHUD.cpp`, lines 500–889 (`DDOutlineBounds`, `DDOutlineScreenBox`, the frame cut)
- `DDSceneCreature.cpp`, lines 412–429 (`PosedBodyBox`)
- `DDDemoCharacter.cpp`, lines 487–522 (the tilt when a fight starts)
- `DDCombat.cpp`, around line 567
- `Plugins/DelveDeeperContent/Content/Data/monsters.json` (reach values)
- the reply log `agent_design/tests/logs/T008-sw-fight-view-2__20261227T140202Z.json`
- the screenshot `Saved/Screenshots/T008/t008_fight_view2_002_sw_fv2_golem_word.png`

## Summary
**(a) Yes, the cut does both, in some cases.** It applies to every target, so doors and plates included. A frame that already sat inside the free screen space doesn't change. But a tall door seen up close loses its top edge and shrinks. A plate low on the screen, below the top of the hotbar, now gets no frame at all, even though it had one before.

**(b) Yes, and the golem screenshot shows it happening.** At 1280×720, with the debug notes on, the free space is about 349 px tall: from about y 275 to about y 622. The golem at arm's length fills all of it, which is 100% against an 80% limit. Under the code as I read it, a creature that close never gets a frame.

That same screenshot does show a frame, filling the whole band. So either it was taken before the 80% rule went in, or I am misreading something. I can't tell which from the records.

The best question it raised: what is the frame for when the creature already fills the view? The target panel names it anyway.

## What I noticed
**1. The cut applies to everything except along X (observed, STATIC).** In `DDDemoHUD.cpp` around lines 834–877, MinY and MaxY are clamped into [FloatTopBand, FreeBottom] for any target. The `Cast<ADDSceneCreature>` check guards only the 80% hide. The engineer's reply says the same: "The cut also applies to doors and plates."

**2. Doors shrink, plates can vanish (inferred from the code, SIMULATED):**
- **Doors:** the frame's top is moved down to FloatTopBand. The frame stays, but its top bar no longer marks the real top of the door.
- **Plates:** a plate seen near your feet projects below FreeBottom, so `MaxY <= MinY`, and the frame is turned off. Plates are lit up when they are "noticed" (lines 820–828), and that is exactly when you are standing near one looking down. So the case that matters most for plates is the one this breaks.

**3. The band is cut across the full width, but the panels are not (observed, STATIC):**
- The hotbar is drawn only at the right (`BarX = ClipW - 16*Scale - BarW`).
- The minimap is only at the top right.
- The band is cut across the whole screen anyway, and the code itself marks this as "conservative".

So frames are cut in screen areas where no panel is drawn, such as the bottom centre. In the screenshot, the golem's frame stops at y≈622, at x 545–770. The hotbar starts at about x 775, so that cut is not hiding the frame from anything there.

**4. The band is small at 720p with the debug notes on (observed in the screenshot):**
- Scale is 1, so FreeBottom = 720 − 96 = 624.
- The debug-notes box ends at about y 275, and that sets FloatTopBand.
- That leaves a band of about 349 px, and 80% of it is about 279 px.

The debug notes are test notes that "do not count" (the user, 2026-12-22). Even so, while they are on screen they shrink the space a frame can use.

**5. The tilt makes (b) certain, not just likely (observed, STATIC).** When the fight starts, the view's pitch is aimed at the creature's body-box centre (`DDDemoCharacter.cpp`, lines 487–522). That centres the creature, so up close its box reaches past both edges of the band. After clamping it fills 100% of the band.

**6. What works.** The cut keeps the frame off the hotbar and the status boxes, and in the screenshot the "miss" word and the frame both read clearly. The 20 cm bone padding also makes the frame fit the golem's real shape better than the capsule did.

## Patterns
This is one rule meant for one case (creatures overlapping the HUD) that was written to apply to everything. The same thing happened with "conservative" full-width cuts. **Inferred:** each fix is checked against the picture it was made for, here a golem, and never against the other targets it also touches, here doors and plates. There is no screenshot of a door or plate taken after the change.

## Questions I asked
- **"Who benefits from this?"** Creatures do. Doors and plates only lose by it, which is what (a) found.
- **"What would change this?"** The screen size and the debug box decide whether a creature at arm's length keeps its frame. At 720p with the notes on, almost nothing that close does.
- **"Where is this a problem?"** The plate near your feet, the very moment its frame matters.
- **"What evidence is missing?"** A picture of a plate, of a door, and of a close creature taken after the 80% rule went in. None was found.

## What I looked into
I sent no helpers and ran no web search. The question could be answered from the code. My confidence is high on (a) and on the band arithmetic in the screenshot. It is medium on exactly how far away the frame comes back, because I assumed a 90° FOV, since I found no FOV setting, and I assumed an eye height.

The bone box takes in every bone. If a mesh has IK or weapon bones away from the body, the box gets bigger and the frame disappears from even farther away. I haven't checked whether these meshes have such bones.

## Questions for the developer
- When a creature fills the view, should it still have a frame? Or is the target panel enough?
- Should the debug-notes box count when working out the free screen space?

## Proposals
- **PROPOSAL 1 (small; no constraint or authority change):** Cut only creature frames, or cut only against the rectangles the panels actually cover: the hotbar's own X range, the minimap's own X range, and the status boxes. Doors and plates would then keep their old frames.
  - Alternative: for doors and plates, skip the cut when the frame doesn't actually overlap a panel.
- **PROPOSAL 2:** For a creature that fills the band, draw the cut frame anyway instead of hiding it. Or draw short corner marks instead of a full rectangle.
  - Alternative: keep hiding it, but say plainly in the piece's row that "close-range targets are named by the panel only".
- **PROPOSAL 3:** Build the posed box from the main body bones only (pelvis to head, plus the limbs), not from every bone.

Following the "sloppy if you have to" note, Proposal 1 alone is enough to undo the plate regression. Proposals 2 and 3 are polish.

STATUS: done
OUTPUTS: none
ISSUES:
- No picture of a door, a plate, or a close creature taken after the 80% rule went in. The golem shot shows a frame the current code should hide, so its timing needs checking (owner: Software Engineer or QA, on the next run of this piece).
- Plates seen up close probably lose their frame (STATIC + SIMULATED), which would undo frames that worked before (owner: Software Engineer; the Producer routes it).
- The FOV and eye height are assumed, not read from the code (owner: Software Engineer, for confirmation).
