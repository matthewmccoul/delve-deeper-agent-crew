## Summary

The software engineer has the cause right, and the test was the right place to fix it. The game's focus rule is fine. The floor is fine too: it does exist, as the room slab, 20 units thick with its top at Z +10 (`DDFloorMapActor.cpp:520-531`). The test put the hero's capsule at Z 0, which is inside that slab, and he dropped out of it. The test file itself records "hero fell to Z -49 and below" (`Tests/t008_locks_test.py:86-87`). The empty `Floors` list is not a missing floor and does not need the World Designer: it is left over from a decision in T004 round 2. The more useful question is why this piece has now failed twice on where a test puts the hero, and the answer is a shared test helper.

## What I noticed

- **Putting the hero at Z 100 is the right fix** (STATIC: I read the code; I did not run anything). Line 642 of `DDDemoCharacter.cpp` skips a target when the height gap is 250 or more, or when it is out of reach or has no prompt. Line 648 then requires a clear line of sight from the hero's eye. A hero who is falling through the slab fails one or both checks, depending on how far he has fallen:
  - at Z -49 the height gap is only 49, so the line-of-sight check is the likelier one to skip the chest;
  - once he is more than 250 below, the height check skips it.

  The engineer named only the height check. That is not quite proven, but it changes nothing: both checks behaved as designed, and both pass once the hero stands on the slab. Moving the floor would have been wrong. Chests, doors (`ddfloor_doors.h:43`, "the door stands on the floor top") and walls are all measured from that slab.
- **`Floors` is empty on purpose** (STATIC). `DDFloorMapActor.cpp:526` says: "T004 round 2: the grid's slab is the room's one floor piece (the shell's room floors are no longer spawned)". Line 528 adds that every room slab is spawned visible (T004 round 5). So the shell's `Floors` list at line 673 is a leftover. The count check at line 838 compares 0 with 0 and always passes, and the hide id set on a hidden room's rectangle at line 708 never reaches a floor piece. Nothing a player sees depends on it. It is a small code tidy-up for the Software Engineer, and it is not World Designer work. The only design matter nearby, whether a hidden room's floor should be hidden, was already settled in T004 round 5, so it is not open now.
- **The door tests pass only because of the order the tests run in** (STATIC). The door tests (`t008_locks_test.py:202, 215, 239`) use `dd_moves.stand_in_front`, and `dd_moves.py:225` and `:241` keep the hero's current Z (`pl.z`). The doors pass now only because the chest tests run first and leave the hero at Z 100. If someone reorders the tests, or a test starts the hero somewhere else, e13 fails again. The engineer flagged this for QA.

## Patterns

The sw-chest-lock piece has had four build runs. In at least two of them the cause was where the test put the hero, not the game:
- sw-locks-2 placed him "in the void", outside the room (quoted in `t008_locks_test.py:75-76`);
- sw-chest-lock-4 placed him inside the slab.

My inference: the shared helpers in `dd_moves` copy the hero's current position rather than finding the floor. Every test that teleports the hero has to work around them. Each work-around fixes one test file, and the next file hits the same problem.

## Questions I asked

- **Where is the fix best placed?** In the test, not the floor, for this run. In the long run it belongs in the shared helper.
- **What does this vestige cost?** Almost nothing at play time. It does cost reader time: this run spent time on it, and so did a git search of the plugin history for floor adds that were removed.
- I did not reread the critical-thinking question file in this short inquiry run.

## Questions for the developer

None. This is routine test-tooling work inside the approved task.

## Proposals

- **PROPOSAL (to QA, or whoever owns `dd_moves.py`):** make `stand_at`, `stand_at_point` and `stand_in_front` put the hero at a fixed standing height (Z 100, the spawn height), or trace down to the floor, instead of keeping his current Z.
  - The alternative is to leave it, with each test setting the height itself as `t008_locks_test.py` now does.
  - This does not change any constraint or anyone's authority.
- **PROPOSAL (to the Software Engineer, low priority):** delete the empty `Floors` list, the dead floor count it feeds, and the line-708 hide id, or add a comment that says they are leftovers from T004 round 2.
  - The alternative is to leave them. They do no harm, but they cost the next reader time.
  - This does not change any constraint or anyone's authority.

STATUS: done
OUTPUTS: none
ISSUES: QA Tester / test-helper owner: `dd_moves.py:225, :241` keep the hero's current Z, so the door tests depend on running after the chest tests. Software Engineer (optional tidy-up): `DDFloorMapActor.cpp:673/708/838` are leftovers from T004 round 2. World Designer: nothing to route on `Floors`. My reading of the focus failure as line of sight rather than height at Z -49 is inferred from the code and the recorded Z; I did not run anything. I could not view the full reply JSON because Python is not on my allowed tools, so I read it in excerpts with Grep.
