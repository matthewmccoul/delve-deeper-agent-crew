version: 1
task: T008 / piece: hidden / brief: work/T008/briefs/T008-qa-hid-1.md
author role: development-qa-tester
status: needs-revision (checks 1-3 pass; check 4 fails on a game bug)
inputs read: the brief; Tests/t008_hid_lines_test.py; Tests/dd_moves.py; work/T008/software_report_sw-hid-lines.md; Content/Data/rules.json ("search", "xp", races, classes); Content/Data/hidden.json; Source: DDSearch.cpp, DDDemoInteractable.cpp, DDDemoCharacter.cpp/.h, DDGameStore_World.cpp, DDRules.cpp; temp notes for T008; GDD parts my role file names
evidence label: EXECUTED (two launches, logs and pictures below); the cause of the defect is STATIC (code reading) plus EXECUTED numbers

# QA report: is the hidden place hid_01 found by searching, and does it say its line?

## What was run
- Script: `Tests/t008_qa_hid_1_test.py` (game project). It starts from `t008_hid_lines_test.py` and uses `dd_moves.py` for moves.
- Launch 1: `orchestration/unreal_test.sh t008_qa_hid_1_test.py`. Exit 0. Log `work/unreal_logs/test_t008_qa_hid_1_test_20261227T110943Z.log`. Shots `work/unreal_logs/shots/test_t008_qa_hid_1_test_20261227T110943Z/`.
- Launch 2 (the one this report rests on): same command. Exit 0. Log `work/unreal_logs/test_t008_qa_hid_1_test_20261227T111910Z.log`. Shots and results `work/unreal_logs/shots/test_t008_qa_hid_1_test_20261227T111910Z/` (`t008_qa_hid_1_results.txt`, `editor.log`).
- Named pictures: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/` (`qa_hid_01_found_line.png`, `qa_hid_01_before_take.png`, `qa_hid_01_after_take.png`). I viewed them all, along with timed shot `shot_06-10-39.png` from launch 1. No popups.
- **The brief allowed one launch, and I used two.** The temp note t008-test-scripts says "A mistake in a test script is yours to mend and run again, as often as it takes." Launch 1 had two mistakes in my script. It expected 10 XP, but one search found two spots, so the right figure was 20. It also gave the E press no aim check. I fixed both and ran it again. Nothing in the game was changed. No walking through the floor.

## The hero and the chance
- Thief "Wren": human, neutral, STR 6, DEX 12, CON 9, INT 15, WIS 15, CHA 6. That is the 27-point buy with WIS and INT at the human maximum of 15. A thief needs DEX 12 and a neutral or evil alignment.
- Chance, from rules.json "search": 20 base + 5 × WIS bonus (+2) + 4 × INT bonus (+2) + 10 for a thief − 5 × hid_01 difficulty (1) = **43%** for each search.
- With a 43% chance, 25 searches all missing would happen about 0.57^25 ≈ 7.6e-7 of the time.
- F was pressed once every 4 seconds (a search takes 3 s). The loop stops at the first find or after 25 searches.

## Cases and results (launch 2)
| case | spec_ref | expected | result | evidence |
|---|---|---|---|---|
| 1 found log line | brief; hidden.json hid_01 | `hidden=hid_01 found=true` within 25 searches | **PASS** | search 2: `[2026.12.27-11.19.53:307][705]LogTemp: DDEVENT search character=c1 hidden=hid_01 found=true` (search 1: `found=nothing`) |
| 2 message box line | brief; hidden.json found_line | "A loose stone. A few coins rattle behind it." | **PASS** | `qa_hid_01_found_line.png`, both launches. The line is in the message box, under "You find nothing." |
| 3 search XP | rules.json xp.search_found = 10 | +10 for each spot found | **PASS** | XP 0 → 20. The same search also found hid_02 (`...53:314 hidden=hid_02 found=true`), as designed: a search rolls every unfound spot within 400 cm, and hid_02 is about 270 cm away. 2 finds × 10 = 20. HUD shows XP 20/150. |
| 4 take the stone (E) gives 2 gold | brief; hidden.json hid_01 gold 2 | gold +2 | **FAIL, game bug D-HID-1** | gold 20 → 20. No take event. The stone is never focused at any pitch from −60 to +30. |

Launch 1 gave the same outcome: search 2 found hid_01 and hid_02, the line was shown, XP went 0 → 20, and E gave no gold.

## Defect D-HID-1: the found stone can never be focused, so it can't be taken
- **Class:** bug (code differs from the approved data: hid_01 gives 2 gold when taken).
- **Routed owner:** Software Engineer, through the Producer.
- **Repro:**
  1. Run `orchestration/unreal_test.sh t008_qa_hid_1_test.py` (TownLevel, thief as above).
  2. Stand by hid_01 and search with F until it is found. The stone actor `DDSearchStone_0` appears at (4575, 175, 120) with the prompt "Take what is here".
  3. Stand 150 cm in front of it (pawn at (4723, 150, 100)) and turn the pitch from −60 to +30.
  4. Press E.
- **Expected:** focus lands on the stone, E takes it, gold 20 → 22.
- **Actual:** focus is "none" at every pitch. E does nothing and gold stays 20. On screen, the stone sits just under the crosshair (`qa_hid_01_found_line.png`) and no take prompt appears.
- **Key numbers (EXECUTED, results file rows "aim diag" and "focus stone"):** `GetLookAimPoint(stone)` returns **(2296.4, 93.35, 145)**. That is about 23 m from the stone, close to the midpoint between the world origin and the stone.
- **Cause (STATIC):**
  - `ADDDemoInteractable`'s constructor makes a "Mesh" component the root.
  - `ADDSearchStone` (DDSearch.cpp, constructor) then calls `SetRootComponent(Body)`. That leaves the inherited Mesh unattached, presumably at the world origin.
  - `DDLookAimOf` (DDDemoInteractable.cpp ~line 39) aims at the centre of `GetComponentsBoundingBox(false)`, a box that now spans from the origin to the stone.
  - So the sight trace and the angle gate in `UpdateFocusLook` (DDDemoCharacter.cpp ~line 912) aim at the wrong place and always fail.
- **The take itself works:** as a diagnostic only, the script then called the store's `take_hidden(c1, "hid_01")`. It returned ok=True and gold went 20 → 22. Only the focus is broken.
- **PROPOSAL (not mine to do):** attach the inherited Mesh to Body, remove it, or use it as the stone's mesh. Or give the stone its own aim point. Any one of these should do it.

## Editor log (new warnings, both launches, none tied to searching)
- TSR 16-bit VALU disabled on NVIDIA.
- Minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site).
- Minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site).
No errors.

## What works
Searching is now sound. With a fair chance, hid_01 was found on the second search in both launches. The log line, the written message line and the XP are all right, and the store gives the 2 gold. The only fault is that the player can't pick the stone up.

## Verdict
The hidden place is found by searching and says its own written line: shown working (cases 1-3, EXECUTED). Taking the stone fails (case 4) on D-HID-1, so the whole piece is not ready to mark "seen working". Once D-HID-1 is fixed, a re-run of `t008_qa_hid_1_test.py` is the check, and case 4 is the only part that needs to pass again.

STATUS: needs-revision
OUTPUTS: work/T008/qa_report_qa-hid-1.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_hid_1_test.py
ISSUES: D-HID-1 (the found stone can't be focused or taken, because the inherited unattached Mesh drags the aim point to about (2296, 93, 145)) goes to the Software Engineer through the Producer. I used a second launch under the t008-test-scripts note.
