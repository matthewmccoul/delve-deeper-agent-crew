# QA report: look (T008-qa-look)

- version: 1
- task ID: T008-qa-look (piece: look; plan step 3)
- author role: development-qa-tester
- status: needs-revision (1 real defect, 3 criteria blocked by the test run, 3 not run)
- inputs read: `work/T008/briefs/T008-qa-look.md`, `work/T008/design/look-plan.md`, `work/T008/fact_finding/looking-analyst-2.md`, `work/T008/design/look-rules.md` (§4 criteria 1-9), `work/T008/fact_finding/sw-look.1-analyst.md`, game source `DDDemoCharacter.cpp` (UpdateFocusLook 721-838, UpdateFocusLegacy 650-715), `DDDemoInteractable.cpp` (DDLookAimOf 30-49, DDTargetInSight 51-99), `DDTorchHolder.cpp`, `Tests/dd_moves.py`, `Tests/dd_outline.py`, the temp notes for T008
- evidence labels: EXECUTED (one run, logs below); STATIC (source reading, marked where used). Nothing is labelled SIMULATED.

## The run (EXECUTED, launched once)

- Build: current (`work/unreal_logs/build_20261227T064109Z.log`). Switch: new rule on (`dd.Look.Legacy 0`, Angle 11, MaxRadius 50, Hold 0.15).
- Command: `orchestration/unreal_test.sh t008_look_qa_test.py`, exit 0.
- Wrapper log: `work/unreal_logs/test_t008_look_qa_test_20261227T070022Z.log`
- Run folder (rows, editor log, 7 timed shots): `work/unreal_logs/shots/test_t008_look_qa_test_20261227T070022Z/`
- Result rows: `.../t008_look_qa_test_results.txt` (191 rows: PASS 116, FAIL 7, BLOCKED 7, N/A 16, NOT RUN 1, INFO 29). "R<n>" below means row n of that file.
- Named pictures: `C:/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/look_*.png`. I looked at look_pair_1_a, look_dungeon_DDTorchHolder and look_wide_door_maxr50, plus timed shot_02-05-47.
- Test script (mine; it is not game code): `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_look_qa_test.py`. The brief names only the report path; the run needed a script. No game code was changed.
- Editor log: 4 warnings, none from game code. They are TSR 16-bit VALU (NVIDIA); the deprecated `TraceTypeQuery` in my script (line 204); and two minimap footprint overlaps, at 5,2 (foreman_office/puzzle_clue_site) and at 6,4 (smelter_hall/puzzle_controls_site). No popups showed in the shots.
- **Hero state:** after pair 2 (R180) the warrior died. look_wide_door_maxr50 shows "The dark takes you. Choose: wait…", and shot_02-05-47 shows "You have died." A dead hero gets no focus (`HeroDown()`, STATIC). So every row from R183 on that expects a focus tells us nothing. Those rows are marked BLOCKED here, overriding the script's FAIL. The fault is in my test, not the game. Probable cause: mon_3 went hostile (R172) and the heal-before-step did not cover the late steps.

## Result table

| case | spec_ref | build | result | label | log (rows) | defect_id |
|---|---|---|---|---|---|---|
| C1 town doors: aim at 150 cm focused; 15° yaw and 15° pitch off not focused; turned away none; wall between none | rules §4.1 | 20261227T064109Z | pass (DDSceneDoor_0) | EXECUTED | R1-R57 | - |
| C1 town talkers (shopkeeper, innkeeper, hall_desk, healer, seer), TorchBarrel, TownFigure | rules §4.1 | same | pass | EXECUTED | R1-R57 | - |
| C1 dungeon chests 01-03, bandit_boss, ctl_cart/furnace/pick, descent, gold_purse, talkers mon_1-3 | rules §4.1 | same | pass | EXECUTED | R58-R171 | - |
| C1 torch holder (h_0_-150, h_800_-150, h_2400_-150): aim at 120 cm, pitch +15.4 | rules §4.1, §3 holder row | same | **fail**: focus none all three times (the off and away rows pass) | EXECUTED | R122, R129, R135 | D1 |
| C1 door markers (e01, e02, e08, e13), Hobb, DDSceneDoor_1, obj_carving | rules §4.1 | same | blocked: the script found no clear stand 125-180 cm away | EXECUTED | e.g. R112 | T1 |
| C2 chest vs door (pair 1 chest_02/e169; pair 2 chest_03/e89): the dot on each focuses that one | rules §4.2 | same | pass | EXECUTED | R173, R175, R178, R179 | - |
| C3 body in a doorway | rules §4.3 | same | not-run: no DDBodyInteractable in the run | EXECUTED (absence) | R181 | T2 |
| C4 holder gives way to a door | rules §4.4 | same | not-run: no stand found; also cannot pass while D1 stands | EXECUTED (absence) | R182 | D1, T2 |
| C5 hold: one prompt change per sweep | rules §4.5 | same | pass, weak: pair 1 changed once (chest→door), and pair 2 went chest→none→door→none with no change back. The 1°-apart setup the spec asks for was not built: the pairs were 47-52° apart. | EXECUTED | R177, R180 | T3 |
| C6 wide door edge, MaxRadius 50 vs 0 | rules §4.6 | same | blocked: hero dead (script said FAIL) | EXECUTED | R185, look_wide_door_maxr50.png | T4 |
| C7 noticed plate + E | rules §4.7 | same | not-run: the warrior noticed neither plate in 20 searches | EXECUTED (absence) | R189, R190 | T2 |
| C8 `dd.Look.Legacy 1` restores the old choice | rules §4.8 | same | blocked: hero dead (script said FAIL ×3) | EXECUTED | R186-R188 | T4 |
| C9 the outline frames GetFocus | rules §4.9 | same | pass (one picture): look_pair_1_a shows the frame round chest_02, the focus the row reports, with its prompt | EXECUTED (screenshot) | R173-R174 | - |
| Old-style stands (pitch 0, aimed at the root, as `dd_moves`/`dd_outline` do) | rules §5 | same | info: still focused are SceneDoor_0, TownFigure and bandit_boss. **No longer focused:** every talker, TorchBarrel, every chest, cart, furnace, pick, descent, gold_purse and the holders | EXECUTED | "old-stand" rows | F1 |

What works: the core of the new rule does what look-rules §2 says. It picks the thing under the dot, turning 15° away gives nothing with no fallback, a wall in between gives nothing, and chest vs door goes by the dot, not by nearness. This holds across 25 things of 10 kinds in town and dungeon (116 passes).

## Defects and findings (all routed through the Producer)

### D1: Torch holders can never be focused (class: bug; owner: Software Engineer)
- Repro: new rule on. Go to the dungeon with no torch carried, so the prompt is "A torch would fit here". Stand 120 cm from holder h_0_-150 and put the dot on `GetLookAimPoint(holder)` (pitch about +15). Read `GetFocus`.
- Expected: the holder is focused (rules §4.1; §4.4 "the dot on the bracket alone focuses the holder"; §3 holder reach 170).
- Actual: focus none, the same at three holders (R122, R129, R135). The off-angle rows behave correctly.
- Likely cause (STATIC, not proven): `DDTorchHolder` turns collision off on every part (`SetCollisionEnabled(NoCollision)`), so `DDLookAimOf` falls back to the box of all components at the root, which is at the wall face. `DDTargetInSight` then hits the wall it is mounted on, and since the holder has no colliding part and no `DDSightPiece` tag, the trace never counts as clear. My script's own sight check allows a hit within 40 cm of the aim point, which is why it reported the stand as clear while the game said no. The legacy rule calls the same `DDTargetInSight` (line 673), so holders may be unfocusable under legacy too. That is not tested (C8 blocked).
- Log: run folder above, R122-R140; picture look_dungeon_DDTorchHolder.png. The picture is black because the dungeon is unlit with no torch, so it neither shows nor rules out the cause.

### F1: Old tests stand at pitch 0 and no longer focus most things (class: process / test finding; owner: Software Engineer for `dd_moves.py`/`dd_outline.py`, QA for the test files)
- STATIC: 27 test files set pitch 0.0. Among them: `dd_moves.py` (lines 228 and 243, its only pitch settings), `dd_outline.py`, `t007_chest_test`, `t007_play4d_*`, `t008_chest_test`, `t008_locks_test`, `t008_thief_pick_test`, `t008_town_talks_test`, `t008_whole_game`, `t008_toll_paid_test`, `t008_rest_test`, `t008_fights_crawler_test`, `storeroom_puzzle_test`.
- EXECUTED: the old-stand rows show that this stand now fails for talkers, chests and most dungeon objects.
- Look-rules §5 already proposes the fix: aim `stands()` at `GetLookAimPoint`. Until that is done, earlier "seen working" tests that use those stands will fail for the test's reason, not the game's. This is the game working as the approved rule says, not a game bug.

### T1-T4: Limits of my test (class: process; owner: QA, the next qa-look run)
- T1: the stand finder gives up on door markers, Hobb, SceneDoor_1 and the carving. It needs a wider search, or an approach from the corridor side.
- T2: C3, C4 and C7 need setup. Kill the hero and Switch to get a body in a doorway. Pick a holder beside a door (after D1). Use a Thief, or call the notice hook directly, for a plate.
- T3: C5 needs two things about 1° apart, for example two door markers side by side.
- T4: keep the hero alive for C6 and C8. Heal and clear hostiles before each late step, check `HeroDown` and fail loudly when the hero is dead. Then rerun C6 and C8.

## Not judged
- The "Storeroom puzzle" and "Quest (Mysterious Figure)" debug lines (temp note).
- Anything seen over the 1/8 walls (test setting only).
- Whether the new rule feels better is the user's call; nothing here judges play feel.

STATUS: needs-revision
OUTPUTS: work/T008/qa_report_qa-look.md; test script (not named in the brief) /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_look_qa_test.py
ISSUES: D1 holders unfocusable → Software Engineer. F1 old pitch-0 test stands → Software Engineer (dd_moves/dd_outline aim at GetLookAimPoint). C3, C4, C5 (1° setup), C6, C7 and C8 still need a second qa-look run once D1 is fixed and the script mends T1-T4 are in, which is one more launch for the Producer to allow. FACT-FINDERS: Development Systems Analyst - should DDTargetInSight treat a collision-less wall mount (the torch holder) as seen, for example by tagging its parts DDSightPiece or by moving its aim point off the wall, and does the same gap hit any other collision-less interactable? D1 blocks the torch loop and criterion 4.

REVIEW: reject - torch holders cannot be focused under the new rule (D1), and the wide-door and legacy criteria are still unproven because the hero died before those steps.
