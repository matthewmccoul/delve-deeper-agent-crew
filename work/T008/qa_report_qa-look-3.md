piece: look

# QA report: T008-qa-look-3 (magic key on e08; a dead hero's body)

- version: 2 (filled in after the one editor run; version 1 was the skeleton written before it)
- task ID: T008-qa-look-3
- author role: development-qa-tester
- status: done. All 5 cases pass.
- inputs read:
  - `work/T008/briefs/T008-qa-look-3.md`
  - `work/T008/analysis/qa-look-2_rows_0358.txt`
  - `Tests/t008_look_qa2_test.py` and `Tests/dd_moves.py`
  - Source: `DDDemoDirector.cpp`, `DDDemoInteractable.cpp` (BuildActionPrompt), `DDDoors.cpp` (UseAtOnce), `DDBodies.cpp`/`.h` (PlaceNow, CarryHome), `DDGameStore_World.cpp` (BringBodyHome), `DDGameStore.h`, `DDGameTypes.h` (FDDBody)
- evidence label: EXECUTED
  - Run: `work/unreal_logs/test_t008_look_qa3_test_20261227T101047Z.log`
  - Rows and editor log: `work/unreal_logs/shots/test_t008_look_qa3_test_20261227T101047Z/`

**Not repeated.** These passed in qa-look-2's 3:58 AM run: torch holders, the e08 focus and prompt, the noticed plate, and the switch to the old rule.

## Script

The new short script is `Tests/t008_look_qa3_test.py`, in the project folder. Its helpers come from `t008_look_qa2_test.py`. Its rows go to `Saved/Screenshots/T008/t008_look_qa3_test_results.txt`, and a copy is in the run folder above.

How the script avoids last run's "ObjectInstance is null":
- `go_down` reports PASS as soon as the store says Dungeon, which can be before the dungeon level has loaded. The script now waits until the world name no longer holds "Town" and the level's doors exist.
- It searches for the body again, by its class, every time it uses it. It never holds an actor across a wait.
- Every ERROR row carries the traceback. No ERROR row came up in this run.

## Cases

| case_id | spec_ref | preconditions | steps | expected | method |
|---|---|---|---|---|---|
| K1 | brief (1); GDD Consumables, "A magic key opens one lock, once"; DDDemoDirector e08 actions | Pip (thief) in the dungeon, door e08 closed | add con_key x1; stand 150 cm away and aim at the e08 marker | focus on the e08 marker; the prompt has a third choice ("of 3"; without the key it is "of 2") | EXECUTED |
| K2 | brief (1) | K1 | press R until the E part of the prompt shows the magic key; focus stays on e08 | "E  Use the magic key" | EXECUTED |
| K3 | brief (1); GDD Doors, Consumables | K2 | press E | the door opens (store `is_door_open("e08")` becomes true; the prompt goes away); con_key goes 1 -> 0 | EXECUTED |
| B1 | brief (2); GDD Death and Persistent World State | Pip dies in the dungeon; Switch to Cole; Cole goes down | find Pip's body actor again after the level loads; stand 150 cm away and aim | focus on the body; prompt "E  Carry Pip home" | EXECUTED |
| B2 | brief (2); GDD Win and Loss, Switch, "attempt retrieval of the dead adventurer's body for revival" | B1 | press E | store body state becomes Home; the body actor is gone from the floor | EXECUTED |

## Results

Build: the editor build current at 2026-12-27 10:10 UTC (no rebuild; run `test_t008_look_qa3_test_20261227T101047Z`). The log path for every row is `work/unreal_logs/shots/test_t008_look_qa3_test_20261227T101047Z/t008_look_qa3_test_results.txt`.

| case_id | build | result | label | log path (row) | defect_id |
|---|---|---|---|---|---|
| K1 | 20261227T101047Z | pass | EXECUTED | results rows 6-9 | - |
| K2 | 20261227T101047Z | pass | EXECUTED | results row 11 | - |
| K3 | 20261227T101047Z | pass | EXECUTED | results row 13 | - |
| B1 | 20261227T101047Z | pass | EXECUTED | results rows 15-22 | - |
| B2 | 20261227T101047Z | pass | EXECUTED | results row 24 | - |

Summary row: PASS 10, INFO 6, no FAIL, no ERROR. END row: "script finished, 26 rows".

### What happened

**K1: the key is offered.**
- After `add_item` the hero holds 1 con_key, and e08 is closed in the store.
- The hero stands 150 cm (2D) from the door. Focus is on `DDDemoInteractable[e08]`.
- The prompt is "Locked      E  Pick the lock      R  Other ways (1 of 3)".
- The magic key is the third choice, not the first. My skeleton guessed it would be first; the code lists Pick, then Break, then the key. That is fine for the brief, which says to choose it with R.

**K2: the key is chosen with R.**
- Two R presses gave "Locked      E  Use the magic key      R  Other ways (3 of 3)".
- Focus stayed on e08 throughout.
- Screenshot: `Saved/Screenshots/T008/qa3_e08_key_chosen.png`. The hotbar shows "Magic key x1".

**K3: E opens the door and uses up the key.**
- Store `is_door_open e08` went False -> True. con_key went 1 -> 0. The prompt is empty afterwards and focus is none.
- In `qa3_e08_after_key.png`:
  - The door stands open onto the storeroom shelves.
  - The message log reads "The storeroom door is open. The controls are idle." and "The storeroom door opens."
  - It also reads "Your key turns with a click. The key is spent and will not turn again."
  - The Magic key is gone from the hotbar.

**B1: the body can be targeted.**
1. Pip took 999 damage: hp 0, and the body record says Lying in the Dungeon.
2. The death menu appeared, in the timed shot `shot_05-11-43.png`. It reads "You have died. / Pip / Wait / Switch / Cole / New character".
3. Clicking Switch, then Cole, made Cole (c2) active, in town.
4. `go_down` took Cole down, and the dungeon level was up after 0.5 s.
5. One `DDBodyInteractable` was found at once, with the prompt "E  Carry Pip home". The record now says Retrieving.
6. Aiming at it gives focus `DDBodyInteractable[c1]` with the prompt "E  Carry Pip home".
7. `qa3_body_focus.png` shows Pip's body on the floor, outlined, with the prompt under it.

**B2: E takes the body up.**
- The body record went to Home/Town, and no body actor naming Pip is left.
- Focus moved to the ore cart behind where the body lay.
- `qa3_body_after.png` shows the floor empty. The log reads "Someone has carried your body back to town. The healer can bring you round for 10 gold."

The stale-object error from qa-look-2 did not come back.

### Small things seen, not verdicts on the brief's questions

These are for the Producer to route or drop. None of them blocks the two questions.

1. **Content (Narrative Designer / Software Engineer), minor.**
   - When Cole carries Pip home, the log says "Someone has carried **your** body back to town. The healer can bring **you** round for 10 gold."
   - The active hero is Cole, and it was Pip's body, so the "your" and "you" read as if Cole had died.
   - The same line may be meant for the Wait case, where the dead hero is the one reading it.
   - PROPOSAL: for a carried body, name the body ("You carry Pip's body back to town. The healer can bring Pip round for 10 gold.").
   - Not filed as a defect: no approved text rule covers this line.
2. **UI, minor (UI/UX Designer).** In `qa3_body_focus.png` and `qa3_body_after.png`, the ore cart's floating world label "Ore cart" is drawn over the HUD's control line ("R other ways  T torch  N map"), and the two overlap. This is polish, so it is for later under the gdd-first note.
3. **Observation only; not judged, per the debug-readout note.** After the key opened e08, the debug line read "door: open (via pick_lock)". Under that note this is not a fail, and I make no judgment on it. I give it only as information for whoever owns the storeroom puzzle's record of how the door was opened, in case anything later reads that value, such as XP or a watcher's action counts.

### Editor log (new warnings and errors, `Saved/Logs/DelveDeeperTest.log`)

- `LogPython: DeprecationWarning: TraceTypeQuery.TRACE_TYPE_QUERY1 ... Use ECC_VISIBILITY`
  - This comes from my test script, at line 156. It is harmless, and it is mine to change in a later script.
- `DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)` and `at 6,4 (smelter_hall, puzzle_controls_site)`, x2 each. These were seen in earlier runs and are not new to this work.
- `LogCharacterMovement: Max iterations 8 hit ... 'DDDemoCharacter_0'`. This is a one-off; the script places the pawn by hand.
- `LogD3D12RHI: TSR 16-bit VALU is disabled on NVIDIA`. This is about the machine's graphics driver.

There were no errors and no popups: the timed shots `shot_05-11-12.png` and `shot_05-11-43.png` show only the game and the death menu.

### Screenshots

- Timed shots: `work/unreal_logs/shots/test_t008_look_qa3_test_20261227T101047Z/` (2 PNGs).
- Shots the script took, in the project's `Saved/Screenshots/T008/`:
  - `qa3_e08_key_offered.png`
  - `qa3_e08_key_chosen.png`
  - `qa3_e08_after_key.png`
  - `qa3_death_menu.png`
  - `qa3_body_focus.png`
  - `qa3_body_after.png`

I read the timed shots and four of the script's shots: key_chosen, after_key, body_focus and body_after.

### Verdict

- (1) Yes. A magic key opens the storeroom door e08: R chooses it, E opens the door, and the key is gone.
- (2) Yes. A dead hero's body can be targeted ("E  Carry Pip home") and taken up by the switched-in hero: the store marks it Home and it leaves the floor.

STATUS: built
OUTPUTS: work/T008/qa_report_qa-look-3.md; Tests/t008_look_qa3_test.py (project folder)
