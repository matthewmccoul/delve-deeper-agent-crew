# Analyst reply: why focus drops in the golem fight (T008-inquiry-systems-sw-fight-view-4-1)

Version 1 · Task T008-inquiry-systems-sw-fight-view-4-1 (piece: fights) · Author: Development Systems Analyst
**Inputs read:**
- `work/T008/briefs/T008-inquiry-systems-sw-fight-view-4-1.md`, `work/T008/briefs/T008-sw-fight-view-4.md`
- `work/T008/software_report_sw-fight-view-4.md`, `Saved/Screenshots/T008/t008_fight_view4_results.txt`
- `Tests/t008_fight_view4_test.py`, `Tests/t008_sw_float_steps.py`
- `DDDemoCharacter.cpp`, `DDSceneCreature.cpp`/`.h`, `DDTalker.cpp`, `DDDemoInteractable.cpp`/`.h`, `DDCombat.cpp`, `DDDemoHUD.cpp`
- `Plugins/DelveDeeperContent/Content/Data/monsters.json`
- `work/T008/fact_finding/sw-fight-view-3.1-analyst.md`

**Evidence:** STATIC for code reading. SIMULATED for the angle arithmetic. Nothing was run.

## Summary
The "1 lost on the crawler" is a mistake in how the test counts. After the swing that kills the creature, the test still checks focus once. A dead creature's talker has an empty prompt, so it can never be the focus. That makes every fight score at least 1 loss, and the crawler's real count is 0. The golem's 6 are mostly real (about 5). They are not caused by the frame cut. The likely cause is the aim point: the focus gate now aims at the posed bone-box centre, which moves with every swing animation, while the camera pitch is set only once when the fight starts. A lost focus never stops the hero's blows from landing. It only hides the prompt and the amber frame. The question this raises: should a creature you are already fighting have to pass the same narrow 11°/13° look test as something you are just glancing at? The HUD's target panel already says no, and focus could follow the same rule.

## What I noticed
1. **Q2, counts after the creature fell: yes, one per fight. Known, from the code.**
   - In `_fight` (`Tests/t008_fight_view4_test.py`), each loop turn checks whether the creature is dead, then swings, then counts `if _focus_now() is None: lost += 1`.
   - So the killing swing is followed by a focus check on a dead creature.
   - `DDTalker::GetPrompt` (from line 316) returns empty when `IsDead()`, and `UpdateFocusLook` skips empty prompts (`DDDemoCharacter.cpp` ~949–1110). That check always counts as lost.
   - The crawler's 1 is exactly this. The golem's real count is 5, assuming it also died on a swing.
   - The test does not record the total number of swings, so "5 out of how many" is unknown. The golem has 30 HP (`monsters.json:15`) against a weapon doing 1–7, so it was probably 8–20 swings. That range is inferred.

2. **Q3, does lost focus stop blows? No. Known, from the code.**
   - `SwingKey` → `Combat->Swing()` (`DDDemoCharacter.cpp` 572–582). `DoBlow` (`DDCombat.cpp` 448–557) sweeps a sphere along the camera's forward line and hits the first living `ADDSceneCreature`. Focus plays no part, and the golem did fall.
   - What is lost while focus is gone:
     - the talk/peace prompt;
     - the amber outline (`DDDemoHUD.cpp` 803–835 draws both only when `GetFocus()` is non-null).
   - The target panel stays up, because `DrawTargetPanel` (427–458) falls back to `Combat->LastTarget()` within 250 cm while `FightOn()`.
   - So the player's cost is the GDD's "Negotiate" option disappearing mid-fight, plus a flickering frame. Damage output is unaffected.

3. **Q1, does the posed middle move out of 11°/13°? Likely, not measured.**
   - `PosedBodyBox()` (`DDSceneCreature.cpp` 413–429) is the union of all bone locations plus 20 cm, so its centre follows the clip.
   - When a large figure raises its arms during WindUp, the box grows upward and the centre rises.
   - The fight-start tilt aimed pitch at that centre once (results: golem pitch -16.3 → -27.9). Neither the test nor the code re-aims after that.
   - At 120 cm (the teleport used `max(stop-30,120)`, so 120 cm, not 110), the 13° keep-band is ±28 cm of drift. A golem's arm swing can plausibly move a bone-union centre that far. That figure is SIMULATED.
   - The talker has no mesh, so `DDLookAimOf` gives it no spread credit (spread = 0). The golem's width buys no tolerance.
   - The crawler is low and compact, at 83 cm with a -56° pitch, so its box barely moves.
   - Ruled out: the golem's `reach_cm` is 180 (`monsters.json:15`). At 120 cm it was already in reach, so it did not step toward the hero. Chase only runs while `PlayerDist > MeleeReachCm`.
   - Still possible: it turns toward the hero in WindUp/Strike (`TurnToward`, `TickFight` 687–776). That moves the centre only if the mesh is offset from the actor origin, which I could not check.

4. **Aim or frame cut?** It's the aim. The frame is drawn only after a focus exists, so it cannot cause a loss. The full-width frame is just the golem filling the view at 120 cm.

5. **What works.** The sw-fight-view-4 edits did what the earlier report asked:
   - the outline now goes to the creature, not the talker;
   - the aim is the body, not the talker's origin;
   - focus held at the tilt in both fights.

   The remaining fault is narrower than before.

## Patterns
This is the third round on the same symptom (fight-view 3, 3.1, 4). Each round fixed one real thing and measured the result with a test that cannot tell what kind of loss happened. The test records no angle at the loss, no swing total, and includes the post-death artefact. *Inference:* the loop keeps going because the test reports a count, not a cause. One logged number per loss (the angle to the aim point, the keep-limit, the animation state) would have answered Q1 in one run.

The second repeat is the setup. The golem's walk failed again (1572 cm away after 90 steps) and the teleport was used. The test placed the hero, not the game.

## Questions I asked
- *What is the purpose of this?* What is focus for during a fight? For the prompts. Blows don't need it. That makes the 11° gate a tool for choosing among targets, and it should not drop a target that is already chosen. This led to the proposal.
- *Is this one failure or several that look alike?* Several: the post-death artefact (1 per fight) plus the drift of the pose centre (golem only).
- *Is there already a solution in the codebase?* Yes. `DrawTargetPanel`'s fight-keep is the same idea, already working.
- *What evidence would change my mind?* A logged loss angle under 13° would rule out the drift and point to `DDTargetInSight` (the golem's own limbs blocking the view) or the |dz| < 250 filter. I couldn't test this.

## What I looked into
No helpers and no web search. This was a question about local code, and the code answered most of it. Unfound:
- the golem mesh's offset from its root;
- the bone extents per clip;
- the total number of swings;
- the angle at each loss.

## Questions for the developer
- During a fight, should the talk/peace prompt stay on the creature you're fighting even while you glance a little away? (The proposal assumes yes. It is a UI behaviour choice, not a game rule.)

## Proposals
**PROPOSAL 1: fight-keep for focus (the smallest real fix; I endorse the Producer's idea).**
Make the edit in `UpdateFocusLook` (`DDDemoCharacter.cpp`), where the current focus is tested against `KeepLimit`.

If all of the following hold, the current focus skips the angle test:
- the fight is on (`bFightOn`/`FightOn()`);
- the focus's attach parent is an `ADDSceneCreature` that is not dead (its prompt is non-empty) and `IsHunting()`;
- D2D < `FocusReach()` and |dz| < 250;
- `DDTargetInSight` passes.

A new candidate inside 11° still wins through the existing pool/hold logic, so the player can still turn to a door or another creature. Focus drops as soon as the creature dies, leaves reach, or goes out of sight. This copies the `DrawTargetPanel` LastTarget pattern, about 10 lines. It changes no constraints or authority.

- *Alternative A:* give a monster talker a spread equal to the `PosedBodyBox` horizontal half-width, in `DDLookAimOf` or the talker. Big bodies then cover more angle in and out of fights. This is more general, but it is still an angle test, so drift can still beat it.
- *Alternative B:* fix the aim at a body centre cached at fight start, or the capsule centre, instead of the live pose centre. This stops the jitter but drifts if the creature moves.

**PROPOSAL 2: make the test report causes, not counts (Software Engineer, small).**
- Skip the focus check after the killing swing.
- Record the total number of swings.
- On each loss, log the angle to the aim point, the keep-limit, D2D, dz and the `InSight` result.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer (via Producer): Proposal 1, fight-keep in `UpdateFocusLook`.
- Software Engineer (via Producer): Proposal 2, test fixes. Remove the post-death check, record the swing total, log the angle and filters at each loss.
- Producer: the walk to the golem failed again and the test fell back to a teleport (to 120 cm, not 110). Whoever owns the path to the golem should look at it.
- Unknown, owner Software Engineer: the golem mesh's offset from its actor origin, and how far its bone-box centre moves per clip. Only a logged run can say.
- Developer (via Producer): should the fight prompt stay on the creature being fought while the player glances slightly away? This is a UI behaviour choice.
