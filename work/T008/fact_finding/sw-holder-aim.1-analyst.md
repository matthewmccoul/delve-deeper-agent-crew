# Wall torch holders: lower the aim to the bracket and keep the 11° window

version: 1 · task: T008 · piece: holder-aim · author: Development Systems Analyst (one-question run; nothing written to disk)
inputs read: `work/T008/briefs/T008-sw-holder-aim.md`; `work/T008/software_report_sw-holder-aim.md`; `work/T008/briefs/T008-qa-holder-aim.md`; `work/T008/design/look-rules.md` (the table and test cases); `work/T008/software_report_sw-look-3.md` line 19; `DDTorchHolder.cpp` (whole file); `DDDemoCharacter.cpp` lines 41–50, 76–79, 155–265 (input), 983–1063; `DDDemoInteractable.cpp` lines 32–104; `DDDemoDirector.cpp` lines 275–287; `ddfloor_torches.cpp` lines 25, 32, 61, 366–367.
evidence: STATIC (reading the code) and SIMULATED (arithmetic). Nothing was run. The job's JSON reply could not be printed (Bash needed approval), so I used its Markdown report.

## Summary
The engineer's numbers are right, but the question is framed in a way that hides the real defect. Not being able to focus a high holder from a level view is not a fault. The game has free mouse look (`DDDemoCharacter.cpp` lines 155, 265), and the look rule is "the dot rests on the thing". The real defect is that an empty holder's aim point sits in empty air, where the flame would be. That is about 50 cm above the bracket the player can see. The team's own look-rules document already says the holder's aim is "bracket bounds on the wall" (`look-rules.md` line 44, test case 4 at line 64). The code drifted from that in sw-look-3. So the fix is to bring the code back in line with the agreed rule, and the shared look rule does not change. My answer is to lower the aim to the bracket and not widen the window. The best open question is whether the QA run now going (`qa-holder-aim`) will pass without anyone noticing that the dot was pointing at nothing.

## What I noticed
- **The numbers check out (STATIC).** The holder spawns at `TorchBaseZ` = 172. Its aim is `HolderFlameOffset` (0, 10, 53.4), so about 225 cm. The capsule is 88 cm half-height and the camera sits 64 cm above its centre, so the eye is about 152 cm (SIMULATED, because it assumes the capsule rests on the floor). The window is 11° with a keep band of 13°, and the holder's reach is 170.
- **The player can look up (STATIC, observed).** Mouse2D drives `AddControllerPitchInput`, and the angle in `UpdateFocusLook` is a 3D angle that includes pitch. "Cannot focus from a level view" is true, but it is not a playability defect. The Producer's line in the QA brief, "A player looks up at a thing that is up", is right on this point.
- **The aim is on nothing when the holder is empty (STATIC, observed).** `SetPlace` hides every torch part until a torch is placed (`DDTorchHolder.cpp` lines 77–84). What the player sees is `wall_plate`, `arm` and `holder_cup`. The flame base is where the top of a torch would be, and nothing is drawn there.
  - A player who puts the dot on the cup they can see is aiming well below the aim point. I don't know the cup's height in the model.
  - If the cup sits about 20–30 cm above the root, the gap between "dot on the cup" and "dot on the aim point" is about 13° at 90 cm (cup about 29° up, aim about 42° up). That is outside the 11° window. At 140 cm the gap is about 10°, which is just inside. (SIMULATED, from a guessed cup height.)
  - So up close a player can look straight at the holder and get nothing. Further back it works almost by luck.
- **Where the drift came from (STATIC, observed).** `software_report_sw-look-3.md` line 19 is where the flame-base aim point was added. The design document asked for bracket bounds. A likely reason (inferred): the holder parts are `NoCollision`, so `GetComponentsBoundingBox(false)` finds nothing. The fallback `(true)` then takes in the hidden torch parts as well. That made the bounds centre unreliable, and the flame became a convenient fixed point instead.
- **What is working.** The engineer did not quietly change shared focus code that every interactable uses, and asked instead. The test fault (the sound test looked down 8°) was split cleanly from the game question.

## Patterns
This is the third look-rule case I have seen this shape in (inferred, from `look-rules.md` line 73 and the hidden-door pieces): an aim point is computed from data, not from what is on screen. A test sweeps pitch until it finds that point, so the test passes, and nobody asks whether the dot is on the visible object. It is the same lesson as the giant chests note: the test passed because the action worked, but nobody checked the picture against the thing.

## Questions I asked
- **"What is the real problem here?"** It is not the level view. It is an aim point that is not on the visible object. This changed the answer.
- **"Is there already documentation on this?"** Yes. `look-rules.md` already decides the holder's aim (bracket) and has a test case for it (case 4). No new rule is needed.
- **"What are the downstream effects of widening the window?"** A 30–40° window inside a 170 cm reach would pick up holders while the player looks at a door or chest next to them. Only the give-way rule would hide that. It would also bend the "dot rests on it" principle for one class of object, and the lead has asked to keep or retire give-way only after testing (`look-rules.md` line 79).

## Questions for the developer
- When a holder is lit, should the aim point move up to the burning torch, or stay on the cup? The cup works in both states because the torch rises out of it. Following the torch is the more "honest" choice, at the cost of a little code.

## Proposals
**PROPOSAL 1 (no change to the shared rule; it restores the agreed one).** Change `ADDTorchHolder::GetOwnAimPoint` so it returns the middle of the visible bracket: the bounds of `wall_plate`, `arm` and `holder_cup` only, combined by hand because they have no collision. Do not use the flame offset. Keep 11° and 13°. Expected result: a player who looks at the holder focuses it at any distance inside 170 cm.
- Alternative (b), widening the window for wall items: not recommended, for the reasons above. If play shows it is still hard, try `dd.Look.MaxRadius` or a small spread value for the holder first. Both are tuning, not a rule change.
- Alternative (c), both: not needed unless (1) fails in the editor.

**PROPOSAL 2 (for the QA run now going).** Ask `qa-holder-aim`, or the next QA run, to record one more thing at 90 cm: a picture at the pitch where the dot is on the visible cup, and whether the prompt shows there. A pitch sweep alone will "pass" against an aim point in empty air, so its approval would not mean that a player looking at the holder can use it.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: route Proposal 1 to the next software engineer piece for holder-aim. It is a small edit to `DDTorchHolder.cpp`, then a build, then the E-in/E-out run that was never done. It restores `look-rules.md` line 44 and does not change the shared rule.
- Producer → QA (`qa-holder-aim`): add the "dot on the visible cup" check (Proposal 2), or read its approval as covering only a pitch sweep.
- Not known from the records: the cup's height in the torch model, and the measured eye height. Owner: the next engineer or QA editor run.
- Small: the job's JSON reply could not be read here (Bash needed approval). The Markdown report was used instead.
