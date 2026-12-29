# Analyst reply: T008-inquiry-systems-sw-locks-2-1 (piece: search-and-traps)

Version 1 · Task T008 · Author: Development Systems Analyst · Inputs read: `work/T008/briefs/T008-sw-locks-2.md`, `work/T008/software_report_sw-locks-2.md`, `agent_design/tests/logs/T008-sw-locks-2__20261227T030403Z.json`, `Tests/t008_locks_test.py`, `Tests/dd_moves.py`, `DDDemoCharacter.cpp`, `DDDemoInteractable.cpp`, `DDDemoDirector.cpp`, `DDChest.cpp`, `DDGameStore_World.cpp` (lines 834–923). Evidence labels: the code reading is STATIC, the test results quoted from the report are EXECUTED, and my guesses are SIMULATED. I ran nothing myself.

## Summary
Nobody has measured either failure yet. The first run had a readout, and it found a real bug in e13: the marker had no linked door, so the sight check hit the door itself and failed. That readout was removed before the second run, so the run that tested the fix could not show focus, sight or where the hero stood. The test's own "PASS" lines for placing the hero report where the script meant to put the hero, not where the hero actually ended up. So "hero inside room_1_7 (901, 5307)" is a target the script aimed at, not a measured position. Using the last run to check, not to fix, is the best use of it: keep the readout in, measure the hero's real position, and count "door_held" lines. My best question: **are the hero and the focus where the test thinks they are when E is pressed?**

## What I noticed

**What is known, and from where**
- **Run 1, EXECUTED** (`software_report_sw-locks-2.md`): e13 focus was none on all 12 presses. The candidate was `DDDemoInteractable_9` with no LinkedDoor, the sight trace hit `DDFloorDoor_10`, and the result was inSight=0. That makes sense in the code: `DDTargetInSight` passes only if the hit actor is the Goal or attached to it, and with no link the Goal is the small marker cube, not the door (`DDDemoInteractable.cpp` 18–69, STATIC).
- **The fix, STATIC** (`DDDemoDirector.cpp` ~501–514): it sets `StuckDoor->LinkedDoor = FindFloorDoor("e13")` and moves the marker to door + (0,0,110). This is the same setup that already works for e45 through `SpawnDoorMarker`.
- **Run 2, EXECUTED** (`Saved/Screenshots/T008/t008_locks_test_results.txt`): e13 had 12 blows, broken=False, break_logged=False. The warrior's chest showed refused=False and pick_job=False. The thief's chest had tries=12 and failed_tries=0. The readout had already been removed, so focus is unknown.
- **The hero's position is not measured, STATIC.** In `t008_locks_test.py`, `stand_inside_room` aims at a fixed `ROOM_CENTRE=(800,5600)`, moves the pawn to `(tx, ty, ol.z)` (the chest's root Z, which is floor level), and prints PASS with the computed (tx, ty) without reading the position back. In `dd_moves.py` 214–253, `stand_at` always returns True once the pawn exists. It keeps the pawn's old Z and checks neither floor nor walls, even though its docstring says "on solid floor". So `stand_in_front`'s PASS for e13 is also unmeasured.
- **The chest is not chosen by id, STATIC.** `_locked_chest()` returns the first DDChest that offers "Pick the lock", not chest_03.
- **The e13 test cannot tell failures apart, STATIC.** Row 4 checks only `is_broken` and the log line "stuck door breaks". If focus works, every E press is a strength roll through `AttemptDoor(..., "break")`, and a failed roll logs "door_held". The test does not look for it, so "no focus" and "12 failed rolls" give the same FAIL.
- **What has worked:** e45 passed (row 3a), and so did row 3b. Both use markers with a linked door. The run-1 readout found the real fault on its first try, so this method of looking works.

**What is only likely (SIMULATED)**
- **The chest:** with the capsule centre placed at floor Z, the capsule is pushed into the floor. Run 2's editor log has "LogCharacterMovement max iterations for DDDemoCharacter_0", and run 1 had a fall-through and respawn, which fits this. If the hero is pushed out or respawned, they are not near the chest when E is pressed. Then there is no focus, so E falls back to "disarm a noticed plate", and nothing gets logged. That explains "no refusal or pick message" without any fault in the chest code. Working back from the numbers, the chest is at about (950, 5165), roughly 460 cm from the fixed room centre. The script then places the hero 250 cm from it, so a wall in between is possible too.
- **e13:** the link fix is probably correct. The leaf was the hit actor in run 1, and it is now the Goal. What else could still block it:
  - `FindFloorDoor("e13")` returning null at spawn time (unlikely, since `SpawnPlainDoorMarkers` iterates over the floor doors right after);
  - the hero's 2D distance from the marker being 280 cm or more, or a height gap of 250 cm or more, because `stand_at` kept an old Z;
  - another candidate inside the 35° cone winning focus;
  - 12 straight failed strength rolls. With seed 7300 this is possible but unlikely.

**What nobody could find out:** whether e13 gets focus after the fix; where the hero actually was at each E press; whether chest_03 is the chest the test used; the warrior's Strength and the actual break chance.

## Patterns
- The scripts report what they meant to do, not what happened. `stand_inside_room` and `stand_in_front` both print PASS from intent (observed, STATIC). Anyone reading the report then treats a target as a fact. I infer this is how "(901, 5307)" got into the question.
- A readout was taken away right before the run that needed it. The two-run limit ran out on one finding and one blind check (observed). The same thing will happen to run three if the brief again asks to "fix, then remove the readout" inside one run.
- Places where E was pressed with no visible result (no focus, so no message) behave exactly like a code bug, from outside. Without a log line for "no focus at E", every miss looks the same.

## Questions I asked
- **"How do we know this is true?"** Asked of the hero's position, it found that the position was never measured. This was the most useful question.
- **"What would change if this were different?"** Asked of the e13 fix, it showed the test cannot see the difference between no focus and failed rolls.
- **"Who benefits / who is this for?"** Asked of the readout removal: removing it kept the code tidy, but it cost the evidence. That trade is wrong while a piece is still failing.
- **"Where is this in relation to that?"** Asked of the chest and the fixed room centre: they are about 460 cm apart, which is a real distance in this dungeon.

## What I looked into
I used no helpers and no web search. The question is about our own code, and the records answered it (STATIC). One python3 call to print the run JSON was refused ("requires approval"), so I read the file with Read instead.

## Questions for the developer
- None that block this. One optional question: is it acceptable for a test script to fail itself when the measured hero position is more than about 50 cm from its target? It is a small rule, but it is a change to how test steps report.

## Proposals
**PROPOSAL: the next (third) run should check, not fix.** It should keep the readout from run 1 and add these:
1. **At each E press,** log the focus actor name, the sight-trace hit actor, the **measured** pawn location (`get_actor_location()` read back, not the target), and for e13 whether `StuckDoor->LinkedDoor` is valid (log it once when the director spawns it).
2. **For the chest:** choose the chest by Id `chest_03`. Place the hero at the chest's Z plus the capsule half-height (about 90–100 cm), or use `stand_at`, which keeps the current standing Z, on the room side. Read the position back and FAIL the step if it is more than about 50 cm off. Wait about 1 s for movement to settle before pressing E.
3. **For e13:** after each press, look in the log for "door_held" and "door_broke" as well as "stuck door breaks", and report the counts. That tells "no focus" (none of the three lines) from "bad luck" (held×12) from "broke, but not recorded" (door_broke with no break line).
4. **Remove the readout only after a run shows both rows passing,** in a later run, not in the same one.

Alternatives: (a) Make the fix now as well: place the chest step at standing height, and leave the readout in. This is a bigger change in one run, but it fits "sloppy if you have to". (b) Raise the run limit to two more runs. The user would have to approve that, since it changes the bound in the brief.

None of this changes constraints or authority, except alternative (b).

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: put "Proposals" 1–4 into the next sw-locks brief for the software engineer. Say plainly that the third run is a checking run, with the readout kept.
- Software Engineer: in `stand_inside_room` and `dd_moves.stand_at`, report PASS from the position read back after the move, not from the target. The pawn is placed at floor Z (`ol.z`). `_locked_chest()` does not choose chest_03 by Id.
- Producer / user: raising the stop limit past one more run needs the user's approval.
- NOT RUN: the python3 tally of the run JSON (Bash not approved). I read the file instead; nothing was lost.
