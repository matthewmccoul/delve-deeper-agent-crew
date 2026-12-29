version: 1
task: T008
piece: holder-aim
author: development-software-engineer
status: blocked (game-side fix needs a look-rule decision; editor run NOT RUN)
inputs read: work/T008/briefs/T008-sw-holder-aim.md; work/T008/software_report_sw-sound-levels.md; DDTorchHolder.cpp; DDDemoCharacter.cpp (focus, camera); DDDemoInteractable.cpp; DDDemoDirector.cpp (holder spawn); ddfloor_torches.cpp (TorchBaseZ); Tests/t008_sound_levels_test.py (look_at, stand_for, hero_setup); Tests/dd_moves.py (start_hero, apply_active, stand_in_cell)
evidence: STATIC (code reading and arithmetic). Nothing built, nothing run in the editor.

## Question
Stand 90 cm in front of an empty wall holder, face it: does the player get "E  Put a torch here", and does E put a torch in and take it back out? The sound-levels test got focus "none" (runs 3 and 9).

## Finding: why focus is "none"
Numbers (STATIC unless marked):
- Holder mount: the holder root sits on the wall at TorchBaseZ = 172 cm above the floor (ddfloor_torches.cpp line 25, used at line 367).
- Aim point: ADDTorchHolder::GetOwnAimPoint returns the root transform of HolderFlameOffset (0, 10, 53.4) (DDTorchHolder.cpp lines 24, 136-141). So the aim is about 225 cm above the floor.
- Eye: the capsule is InitCapsuleSize(34, 88) and the camera sits 64 cm above the capsule centre (DDDemoCharacter.cpp lines 76-79). Eye is about 152 cm above the floor (SIMULATED: assumes the capsule centre is 88 cm above the floor; not checked in the editor).
- Eye to aim: about 73 cm higher than the eye.
- Angle at 90 cm, level view: atan(73.4 / 90) = about 39 degrees.
- Angle at the holder's reach limit (170 cm), level view: atan(73.4 / 170) = about 23 degrees.
- Look window: dd.Look.Angle 11 degrees, keep band 13 (DDDemoCharacter.cpp CVars, lines 42-50). Only the angle from the view line counts, pitch included.
- The sound test's look_at (Tests/t008_sound_levels_test.py line 140) sets pitch -8 (looking DOWN, which is the wrong way for a holder 73 cm above eye). The angle from its view was about 47 degrees.
- Filters that pass at 90 cm: reach 170 cm (90 passes), height difference under 250 cm (passes), prompt non-empty (SIMULATED: bag carried > 0 is needed for "Put a torch here"; the test said the hero was in the dungeon, so the prompt rule is not the cause here).

So focus is "none" for two reasons:
1. TEST (cause A): the test looked down 8 degrees. It did not face the holder. Leave the game alone for this part; the test must pitch UP to the aim point.
2. GAME (cause B): the holder's aim point is its flame base, 73 cm above a standing eye. A player at any distance inside the 170 cm reach who looks level cannot get the 11-degree window. The player would need to tilt up 23 to 39 degrees and hold the flame base in a small cone. Even the middle of the plate (about 186 cm, STATIC from the 172 base plus a body guess) is about 21 degrees from the eye at 90 cm, still outside 11. This is a real playability defect for wall-mounted things above eye height. Floor-level doors, chests and traps are not affected.

The brief's guess "hero was in town" is not the cause here: the sound test stood the hero in DemoLevel (map check passed).

## Decision: game NOT mended in this piece
A fix means changing the shared look rule (the aim point, or the window for wall-mounted things). That is a rule and playability decision for the team, not a single holder bug, and it touches DDDemoCharacter.cpp's focus code that every interactable uses. I did not change game code. Options for the team (PROPOSAL, not approved):
- (a) Aim the holder at the plate middle (root + about 14 cm), not the flame. Reduces the angle to about 21 degrees at 90 cm. Not enough alone.
- (b) Give wall-mounted holders a wider window (a per-class override, e.g. 30 to 40 degrees, with the aim at the plate). Enough for a level stance.
- (c) Both. Needs a decision on how far a wall item may be "aimed at" by a normal view.

## Test helper added (STATIC, syntax only)
- Tests/dd_moves.py: new `hero_in_dungeon(cls="warrior", name="Vell")`, placed just before `_hero_now`. Makes a new game and a hero, moves it onto the DUNGEON place from the pawn's spot, then calls apply_active, waits, and checks the map name contains DemoLevel. Setup trouble gives NOT RUN, never FAIL. Syntax checked with ast.parse (OK). NOT RUN in the editor.

## NOT RUN
- orchestration/unreal_build.sh: not run this piece. Game code was not changed, so no build was needed for the fix; the dd_moves.py edit is Python and runs in the editor only.
- orchestration/unreal_test.sh and the screen run (stand, face, read prompt, E in, E out): NOT RUN. Reason: stop limit reached; and a run that uses level pitch would only reproduce "none". The next piece should pitch up to the aim (about 39 degrees at 90 cm, computed from the eye and the aim point) and run the E checks once the team decides cause B.
- Not confirmed in the editor: eye height (152 cm), the holder's real mount height, whether the prompt shows with a torch carried, and whether E puts the torch in and takes it back out.

## Next steps for the Producer
- Team decision on cause B (options a, b, c above). The lead has said the team decides these questions.
- Then a small piece: the holder aim/window change (game code, small edit to DDTorchHolder.cpp and, if option b, a virtual in DDDemoInteractable.h read by UpdateFocusLook), a build, and one editor run of the E checks with the test pitched up.

## ISSUES
- FACT-FINDERS: Systems Analyst (and design team) - Wall torch holders are mounted about 172 cm up, with the flame aim at about 225 cm. A standing eye is about 152 cm, the look window is 11 degrees, and the reach is 170 cm, so a player cannot focus a holder from a level view at any distance. Which fix: lower the aim to the plate, widen the window for wall-mounted items, or both? It changes the shared look rule.
- Owner: Producer, to route the decision above.
- The eye height (152 cm) and the holder mount height are from code, not measured in the editor: owner, QA or the next engineer piece, once the screen run is done.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-holder-aim.md; Tests/dd_moves.py (hero_in_dungeon added)
ISSUES: see above
