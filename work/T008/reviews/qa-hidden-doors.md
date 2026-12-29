version: 1
task: T008 (piece: hidden-door), brief `work/T008/briefs/T008-qa-hidden-doors.md`
author role: development-qa-tester
status: needs-revision (my test placed the hero badly; the game's find, open, save and load work)
inputs read: the brief; `work/T008/software_report_sw-hidden-door-look.md` (Round 2); `Tests/dd_moves.py`, `Tests/dd_t008_saves.py`, `Tests/t008_sw_first_start_2_reload_test.py`; DDSearch.cpp, DDGameStore_World.cpp, DDMenu.cpp, DDFloorDoor.h; the temp notes for T008; GDD sections named in my role file
evidence: EXECUTED, one run. The rows that depend on where the hero stood are VOID (see "Fault in my test")

# QA: hidden doors (e09 far side, e54, e57, e131, e133, e148), save/load, e02 walk

## The run
- Command: `orchestration/unreal_test.sh t008_qa_hidden_doors_test.py`. Exit 0, END PASS. It ran in the editor window.
- Test script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_hidden_doors_test.py`
- Wrapper log: `work/unreal_logs/test_t008_qa_hidden_doors_test_20261228T024544Z.log`
- Results (159 rows) and editor log: `work/unreal_logs/shots/test_t008_qa_hidden_doors_test_20261228T024544Z/` (`t008_qa_hidden_doors_test_results.txt`, `editor.log`). The 30-second screenshots are in the same folder.
- Named pictures 001–015: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_qa_hidden_doors_test_NNN_<door>_<side>_<when>.png`. I looked at each one once.
- Hero: Pip, Thief, level 1 (c1), on a test copy of the game. Torch lit (PASS). The heal-first note was followed.

## Fault in my test (the hero was stuck against the wall)
Every place the hero was put to stand says "wanted 250/200/150 cm, got 120 cm from the wall line". My `stand_side` teleports the hero to 120 cm and then sweeps him outward. The sweep never moved him, and holding W never moved him either: "moved 0 cm toward it" in all six blocked checks, and "-120 cm past" in all five walk-throughs. In the same run the e02 walk, placed a different way, moved 1548 cm under W. So the 120 cm teleport most likely put the capsule into the wall's own collision, and the pawn was pinned there. This is my script's fault, not the game's. Because of it:
- **"Blocks W" (6 rows) and "walk through" (5 rows) are VOID.** They are recorded as FAIL in the results file, but they are test artefacts, not game defects. Read them as NOT RUN.
- **The "before" pictures are too close.** The wall fills the whole frame, so I cannot see the full door outline from 250 cm. Where the camera shows anything, it is plain stone. Seven pictures are fully black. Both sides of e131 and e148, the far side of e133, the far side of e54 and the e131 after-load picture are black, even though the HUD says "one lit". The likeliest cause is the camera sitting inside or behind the wall mesh, but I cannot prove it. Those seven pictures cannot be judged either way, and I am **not** reporting them as a "black gap" defect.
- The run did not die, so the brief allows no second run. I have not run it again.

## Doors
| door | pictures before (side: what shows) | plain before? | blocks W | found how | E opens | walk through | after load |
|---|---|---|---|---|---|---|---|
| e09 (new_room side) | 001 new_room: close plain stone, no frame, hole or gap in view | yes, in the patch seen (too close for the whole door) | VOID | game Unlock ×3, "You find a hidden door", plugs 2→0 | not asked (done before) | not asked | found: revealed, plugs 0, store found (PASS). Picture 013: selection box and "E Open door"; too close to see a frame |
| e54 | 002 A: close plain stone. 003 B: black | A yes (patch); B can't judge | VOID | Unlock ×4 | PASS, 1 press | VOID | found: revealed, plugs 0 (PASS). Picture 014: box and prompt; too close to see a frame |
| e57 | 004 A, 005 B: close plain stone | yes, both sides (patch) | VOID | Unlock ×1 | PASS, 1 press | VOID | found: revealed, plugs 0 (PASS) |
| e131 | 006 A, 007 B: black | can't judge | VOID | Unlock ×2 (found after the load) | PASS, 1 press | VOID | unfound: not revealed, plugs 2, store not found (PASS). Picture 015: black |
| e133 | 008 A: close plain stone. 009 B: black | A yes (patch); B can't judge | VOID | Unlock ×7 | PASS, 1 press | VOID | unfound: plugs 2 (PASS) |
| e148 | 010 A, 011 B: black | can't judge | VOID | Unlock ×6 | PASS, 1 press | VOID | unfound: plugs 2 (PASS) |

Before it is found, each door logged revealed=False with 2 plugs. Each was found by the game's own Unlock spell (hotbar 1); every find was logged with a mana top-up, and none used the fallback. Each find gave the message "You find a hidden door", set the store's found flag and showed the prompt "E  Open door". Picture 012 (e54 side A, after it was found) shows the selection box and the prompt on the door, but the camera is too close to show a frame or door panel.

## Save and load (check 3): PASS
- With e09, e54 and e57 found, the test saved through the game's autosave call (`autosave_now`; written to disk), then loaded it through the menu (Load, autosave, Yes). The DemoLevel loaded and the active hero was c1. It then went up to town and back down so the floor was rebuilt from the loaded save.
- After the load, the three found doors were revealed (plugs 0, store found) and the three unfound ones were not (plugs 2, store not found). This is the data and actor state. The pictures are too close to confirm a frame by eye.
- Saves were put back. This run's new save folder was moved to `Saved/SaveGames/DD_T008_qa_hidden_doors_made`, which leaves 492 entries, as at the start.

## Ten-second walk (check 4): PASS
E opened e02 with one press. Then W was held once for 10 s with no break: map y went from −200 to 1348, through both the mine mouth and the entry hall, with no stall at the door and no drop in height. The hero stopped at 1348 after about 4 s, probably at the far wall of the entry hall.

## Editor log
Two new warnings. "LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA" comes from the graphics driver, not the game. The "GetSimulationTimeStep ... Max iterations 8" warning is excluded by a temp note. There were no errors, and the screenshots I looked at show no popup.

## What works and what is still unseen
- Works (EXECUTED): the hidden doors start hidden (2 plugs, not revealed); the game's Unlock finds them; E opens each found door with one press; found and unfound state survives a real save and load, including after the floor is rebuilt; and the e02 walk passes.
- Still unseen: plain wall seen whole from about 250 cm on each side; the hero being stopped by W before a door is found; walking through after it is opened; and a frame and door seen by eye after finding and after loading. These are gaps in my test, not defects found in the game.
- Design and spec findings: none.

STATUS: needs-revision
OUTPUTS: work/T008/reviews/qa-hidden-doors.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_hidden_doors_test.py (the run's results, log and pictures are at the paths above)
ISSUES:
- (Producer → next QA run) Re-run the same script once, with the stand fix: place the hero from the open middle of the room or corridor (a free spot a long way out, then sweep toward the door, or use the game's own spot), not by teleporting to 120 cm. The checks still owed are blocked by W, walk through, and the pictures from 250 cm, including the seven black ones. Everything else in the script ran cleanly.
- (Producer, question for the Software Engineer, low priority) Seven views near e54 B, e131, e133 B and e148 were fully black with a torch lit. This is probably my camera inside the wall. If a fixed run is still black at 250 cm, it becomes a lighting question for those corridors.
- (Producer) Possible leftover: py_compile may have left `Tests/__pycache__`. It is harmless.

REVIEW: reject - find, open and save/load persistence pass, but my test pinned the hero inside the wall's collision, so "blocks W", "walk through" and the 250 cm plain-wall pictures were never really tested

---

# Second run

- **Version:** v2.
- **Task:** T008-qa-hidden-doors-2 (piece: hidden-door).
- **Author:** development-qa-tester.
- **Status:** built.
- **Inputs read:**
  - brief `work/T008/briefs/T008-qa-hidden-doors-2.md`;
  - the first run above;
  - `work/T008/fact_finding/sw-hidden-door-look-2.2-squad.md`;
  - `Tests/dd_moves.py`;
  - `ddfloor_doors.cpp`;
  - the map the game loads (`floor1_map_16.json`);
  - the T008 temp notes;
  - the GDD parts in my role file.
- **Evidence:** rows are EXECUTED. Picture judgments are STATIC (read from the screenshots). Where I say what something probably is, that is SIMULATED.

The first run's results (all six start hidden, Unlock finds them, E opens them, and found/not found survive a save and load) stand and were not run again.

## Run
- **Command:** `orchestration/unreal_test.sh t008_qa_hidden_doors_test.py`. Exit 0, about 4 minutes, one run. The standing was right first time, so the allowed rerun was not used.
- **Logs:**
  - `work/unreal_logs/test_t008_qa_hidden_doors_test_20261228T030243Z.log`
  - results (136 rows, END PASS): `work/unreal_logs/shots/test_t008_qa_hidden_doors_test_20261228T030243Z/t008_qa_hidden_doors_test_results.txt`
  - the editor log and the eight 30-second shots are in the same folder.
- **Pictures:** `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_qa_hidden_doors_test_001…018_*.png`. I looked at all 18, and at shots 22-04-43 and 22-06-45 for popups. There were no popups.
- **Setup:**
  - `m.start_hero()` made Pip, a Lv 1 Thief (seed 7004). `go_down` passed.
  - The floor origin is (0,0), read from DDFloorMapActor.
  - The torch was lit, and the hero was healed before each step.
  - At the start, all six doors were revealed=False with 2 plugs each.
  - The run's save was moved aside to `DD_T008_qa_hidden_doors_made`.
- **Mended standing:**
  - The hero starts at the cell centre from the map (gx·800, gy·800).
  - "Can move" means W was held 0.5 s and the place was read again.
  - The hero then backs off to 300 cm from the door line if the centre is closer, faces the door, and the picture is taken from there.
  - Every side could move, so no row is NOT RUN.

## Results per door and side
- **"Before" columns:**
  - Plain wall = the picture shows plain brick, with no frame, hole, gap or stone standing out.
  - W stops = W held 3 s at the door. In every row the closest approach was 86 cm from the door line, with crossed=False and revealed=False afterwards. 86 cm is the same stop distance as at every ordinary wall.
- **"After" columns:**
  - Found = Unlock cast from 150 cm. In every row the message "You find a hidden door." appeared, revealed and store-found were set, and plugs dropped to 0.
  - Opened = one press of E.
  - Walk through = W held 4 s from the found side.

| door | side | start dist from line | can move | plain wall (picture) | W stops | found (casts / mana top-ups) | opened | after picture | walk through |
|---|---|---|---|---|---|---|---|---|---|
| e09 | new_room | 354 cm | PASS | PASS (002). A bandit stands in view; the wall around the door spot is plain brick | PASS | PASS (1 / 0) | PASS | 003: frame and open leaves, passage beyond | PASS: into smelter_hall, 586 cm past the line, no drop |
| e54 | c_3_1 | 300 cm | PASS | PASS (004). The orange band at the left edge is also in 006, so it is not the door | PASS | PASS (2 / 2) | PASS | 006: open wooden door, corridor beyond | PASS: into c_2_1, 714 cm past |
| e54 | c_2_1 | 600 cm | PASS | PASS (005), plain end wall | PASS | (found from c_3_1) | | | |
| e57 | c_6_11 | 400 cm | PASS | PASS (007) | PASS | PASS (2 / 2) | PASS | 009: frame, passage beyond | PASS: into room_7_11, 714 cm past |
| e57 | room_7_11 | 400 cm | PASS | PASS (008) | PASS | (found from c_6_11) | | | |
| e131 | c_12_11 | 300 cm | PASS | PASS (010) | PASS | PASS (1 / 1) | PASS | 012: open door, corridor beyond | PASS: into c_12_12, 714 cm past |
| e131 | c_12_12 | 600 cm | PASS | PASS (011), plain end wall | PASS | (found from c_12_11) | | | |
| e133 | c_4_10 | 300 cm | PASS | PASS (013) | PASS | PASS (1 / 1) | PASS | 015: open door, corridor beyond | PASS: into c_4_11, 714 cm past |
| e133 | c_4_11 | 600 cm | PASS | PASS (014), plain end wall | PASS | (found from c_4_10) | | | |
| e148 | c_12_5 | 300 cm | PASS | PASS (016) | PASS | PASS (1 / 1) | PASS | 018: open door with frame | PASS: into c_11_5, 714 cm past |
| e148 | c_11_5 | 600 cm | PASS | PASS (017), plain end wall | PASS | (found from c_12_5) | | | |

Summary:
- 11 of 11 sides were plain wall before the find, and W stopped the hero at all 11.
- 6 of 6 doors were found, opened with one E press, and walked through.
- In the "before" pictures, the old "You find a hidden door." lines are left over in the message log from earlier doors. The rows confirm revealed=False at the time of each picture.

## Item 3: black views
- **None.** All 18 pictures are lit with the torch. The seven views that were black in the first run are visible now from the open middle. That includes e133 from c_4_11, whose nearest lights were a PointLight at 140 cm and another at 1033 cm, and e131 from c_12_12, with a PointLight at 140 cm and three DDTorchHolders at 814 cm.
- So the first run's black pictures were my camera inside the wall, not lighting. That question is closed.
- In the "after" pictures (012, 015, 018), the far end of the passage beyond the open door is dark. That is unlit distance in a dark dungeon, as the temp note says the dungeon should be, not a black view.

## Item 4: entry hall at (5600, 1348)
- **Setup:** the hero stood at (5600, 1348, 100) facing yaw 90 (+Y, the way the walks went). Picture 001.
- **Line traces:** six traces (visibility and camera channels, at eye, waist and knee height) and one capsule trace all hit the same thing:
  - actor `DDSceneLayout_0` (label "T006_DungeonLayout", class DDSceneLayout, at 0,0,0);
  - component `StaticMeshComponent_2`;
  - impact at y 1382, 34 cm ahead.
- **Picture 001:** an orange-brown, rock-textured flat face fills the view, not the dungeon's brick. The HUD reads "Location: Entry hall".
- **Not the hall's far wall:** on the map the entry hall is cells (7,1) and (7,2), so it runs from y 400 to 2000, and its far wall would be near y 2000.
- **Not a closed door:** the hit is not an ADDFloorDoor. e02 is at (5600, 400), behind the hero.
- **So the question stays open:** something in the old T006 layout actor stands across the middle of the entry hall, about 600 cm short of its far end.
- That it is a leftover T006 mesh, and that it cuts the hall in half, is my inference (SIMULATED). I did not test whether the rest of the hall and its exits can be reached another way.
- Owner: Software Engineer, with the World Designer. This is separate from the hidden-door piece.

## Editor log
- Four warnings, no errors:
  - "LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA" comes from the graphics driver and was seen before.
  - Three LogPython DeprecationWarnings come from my own script (TRACE_TYPE_QUERY1/2 at lines 415, 442 and 443). They are from the test, not the game.
- The "GetSimulationTimeStep" warning is excluded by a temp note.
- Seen in passing, not judged: at c_11_5 the message "The trap goes off. A blast of grit and stale air hits you full in the face." appeared (017) and HP stayed 9/9. That is a trap in that cell, outside this brief.

## What works and what is still open
- **Works (EXECUTED):** the hidden-door piece is now fully covered.
  - Before it is found, a hidden door is plain wall from both sides and stops the hero.
  - Unlock finds it, E opens it, and the hero walks through.
  - Together with the first run, found and not found survive a save and load.
- **Open:** the entry-hall blocker (item 4), routed above.
- **Design and spec findings:** none.

STATUS: built
OUTPUTS: work/T008/reviews/qa-hidden-doors.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_hidden_doors_test.py
ISSUES:
- (Producer → Software Engineer / World Designer) The entry hall is blocked at y 1382 by `DDSceneLayout_0` "T006_DungeonLayout" `StaticMeshComponent_2`. It is not the far wall (about y 2000) and not a door. Check whether this is a leftover mesh cutting the hall.
- (Producer, minor, mine) The script uses the deprecated TRACE_TYPE_QUERY enums. They only cause warnings; change them if the script is used again.

REVIEW: approve
