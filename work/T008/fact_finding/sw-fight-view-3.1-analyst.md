I read the code and found the answer. It's neither of the two guesses as the engineer framed them, though it is closer to (b). The frame cut sw-fight-view-3 added can never run.

## Summary
A creature is never the thing the hero focuses on. Its talker is. `ADDSceneCreature` is a plain `AActor` (`DDSceneCreature.h:19`). The focus code only looks at `ADDDemoInteractable` actors (`DDDemoCharacter.cpp:978`). Every ordinary creature gets an `ADDTalker` attached to its figure (`DDSceneLayout.cpp:414-428`), and that talker is what gets focused. So the HUD's `Outlined` is the talker, `Cast<ADDSceneCreature>(Outlined)` at `DDDemoHUD.cpp:848` is always null, and the creature-only cut never runs. The same goes for the `PosedBodyBox` branch in `DDOutlineBounds` (`DDDemoHUD.cpp:575`): a focused creature never reaches it. In the fv3_creature picture there was no focus at all. The free-band cut could not have hidden anything there. The best question this raises: how many earlier frame mends were checked against the creature class when the thing actually on screen is the talker?

## What I noticed
- **No prompt means no focus (observed, STATIC).** The prompt is drawn whenever `GetFocus()` is non-null (`DDDemoHUD.cpp:807-815`), whatever the frame does. The engineer's report says there was "no frame and no focus prompt" (`software_report_sw-fight-view-3.md`, item 7). So nothing was in focus. Hypothesis (a), the cut hiding the frame, is ruled out twice over: the cut doesn't apply to talkers, and it couldn't hide a prompt anyway.
- **Why nothing was in focus (inferred).** The talker has to come within 11° of the view line to be picked up (`dd.Look.Angle`; the keep-band is 13°). Where it aims is the centre of the creature's whole mesh bounds (`ADDTalker::GetOwnAimPoint`, `DDTalker.cpp:299-312`). The crawler sat low at about 110 cm with the view level, and the Producer saw the dot on the floor far behind it, so the angle down to it would be far over 11°. The Producer's reading is right: the look rule is working, and no fight had begun to tilt the view.
- **After the tilt, a crawler can still lose its frame (inferred, STATIC).** The tilt aims at the centre of `PosedBodyBox()` (`DDDemoCharacter.cpp:509`). Focus aims at the centre of `GetComponentsBoundingBox(false)`, and the sw-fight-view-2 comment says those mesh bounds "ran far past it". At 110 cm, a gap of about 21 cm between those two centres is enough to push the talker past 11°. Then there is no focus, no prompt and no frame. I can't measure that gap from the code.
- **Even when the talker is focused, the frame isn't the creature's (observed, STATIC).** A talker is framed with `DDTalkerBodyBox`, which looks for `pelvis` and `head` bones (`DDDemoHUD.cpp:510-530`). If they are missing, or the box isn't person-sized, it uses a 60×60×180 cm person box at the talker's spot (`DDDemoHUD.cpp:571`). I didn't check which happens for a crawler. Either way it isn't `PosedBodyBox` and it gets no free-band cut. A crawler's frame body sitting wholly under the hotbar can't happen today because the cut never runs. A tall box with a corner behind the near plane can still be hidden by the 90% rule (`DDDemoHUD.cpp:688`).

## Patterns
Two frame jobs in a row (sw-fight-view-2 and -3) and the earlier analyst report (`fact_finding/sw-fight-view-2.1-analyst.md`, item 1) all treated `Cast<ADDSceneCreature>` as a meaningful test on the outlined target. None of them traced where `Outlined` comes from. My guess is that each brief pointed at a line range (834-877), so readers stayed inside it. The class split, a body actor plus a separate talker actor for talking, lives in another file. The test passed on doors and plates and failed only on the one kind of target that goes through a talker.

## Questions I asked
- *What is this really, the creature or something standing in for it?* That turned up the talker, the main finding.
- *What would have to be true for the prompt to be missing too?* No focus at all, which rules out the cut.
- *Are two parts of the system aiming at different "middles" of the same thing?* Yes: the tilt uses the posed bones, the focus uses the mesh bounds.

## Questions for the developer
- None that block this fix. The team can decide whether bandits, whose talkers are also attached to figures, should get the creature frame. That depends on whether a bandit figure's parent actor is an `ADDSceneCreature`, which I didn't confirm.

## Proposals
**PROPOSAL 1: the smallest edit, for the frame.** In `DDDemoHUD.cpp` at line 810, after `Outlined = DDSightTargetOf(Focus);`, add:
```cpp
if (ADDSceneCreature* Body = Cast<ADDSceneCreature>(Focus->GetAttachParentActor())) { Outlined = Body; }
```
With that one line, `DDOutlineBounds` uses `PosedBodyBox()` and the creature-only cut at line 848 finally applies, as sw-fight-view-3 meant it to. Town people's talkers aren't attached to creatures, so they keep their person frame. Doors and plates are unchanged. The other option is to resolve the parent only inside the frame block, but that means making `Box` non-const and touching more lines.

**PROPOSAL 2: optional, for focus after the tilt.** In `ADDTalker::GetOwnAimPoint` (`DDTalker.cpp:306-311`), aim at `Me->PosedBodyBox().GetCenter()` instead of the mesh-bounds centre. Then the dot the tilt lands on and the point focus judges are the same. This changes the focus rule, not the frame. The brief said to change nothing about the frame, the words or the tilt, so the Producer should decide whether it goes in the same job. Without it, Proposal 1 may still show nothing at arm's length.

Evidence: STATIC (code read). I ran nothing and didn't look at the picture myself. No helpers or web searches were used; none were needed.

STATUS: done
OUTPUTS: none
ISSUES: (owner Producer) Next brief for "fights": apply Proposal 1, one line in `DDDemoHUD.cpp` at line 810, and decide on Proposal 2 (`DDTalker.cpp` `GetOwnAimPoint`). For the re-run, take a picture of a crawler at arm's length after a fight has begun and the view has tilted, and check for both the prompt and the frame. (owner Software Engineer) While building, check whether a crawler's figure has `pelvis` and `head` bones. That only matters if Proposal 1 is not taken.
