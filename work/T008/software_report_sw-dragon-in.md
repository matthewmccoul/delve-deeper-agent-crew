Version: 1
Task: T008
Author role: development-software-engineer (piece: dragon, run T008-sw-dragon-in)
Status: built (placed and run in the editor; not tested by QA; not marked seen-working)
Inputs read: work/T008/briefs/T008-sw-dragon-in.md; work/T008/design/dragon_jokes.json; work/T008/design/dragon_place.json; work/T008/design/dragon_place.md; work/T008/reviews/critic-dragon.md; work/T008/briefs/T008-curator-dragon.md; work/T008/software_report_sw-dragon-code.md; agent_design/3d_model_pipeline/11_engine_notes.md; Tests/t008_dragon_import.py; Tests/t008_dragon_import_result.txt; Tests/t008_dragon_test.py; Tests/dd_moves.py; Source/DelveDeeperTest/DDTalker.cpp (joke path); DDSceneLayout.cpp (LoadModel, FindIdleClip); DDDemoDirector.cpp (AddMessage); DDDemoHUD.cpp (feed draw); the run result files and screenshots listed below; the dragon.py model builder (FireBreath clip length, 4.8 s).
Evidence label: EXECUTED for the import, the three test runs and the build (logs below). STATIC for the placement and joke data checks. The 35 percent opacity, facing, collision and hidden flame are NOT RUN (see below).
Times: US Eastern.

## What was built

1. **Jokes.** `Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json`: a new NPC `dragon` (name "Dragon", subject speaker "dragon", label "Hear a joke") with the 14 setup and punchline pairs from `work/T008/design/dragon_jokes.json`. Parses. Editor log: "T006 talk: 10 people loaded from npc_dialogue.json".
2. **Placement.** `Plugins/DelveDeeperContent/Content/Data/town_layout.json`: a `figure` piece `dragon` (model `dragon`, pos [1500, 11550, 0], yaw 190, size 400 x 400 x 350, solid, name "Dragon"), last in the list (114 pieces). Per `dragon_place.md`, it is east of the arch (`mine_entrance`) with a 400 cm gap.
3. **Model.** Imported with `Tests/t008_dragon_import.py` into `/Game/T006/dragon` (skeletal mesh, skeleton, physics asset, 2 animation sequences `dragonIdle` and `dragonFireBreath`, 9 material instances). The fire slots (fire_outer, fire_core) use `MI_T008_FireSeeThrough` at Opacity 0.35 (translucent parent `M_T008_FireSeeThrough`).
4. **Joke round** (already in `DDTalker.cpp`, from the code piece; no change this stage): E on the dragon posts "Knock knock.", then the hero's name posts "Who's there?", then the dragon posts the setup with a full stop, then the hero posts "<setup>, who?", then the dragon posts the punchline. The dragon then waits 2 s and plays the FireBreath clip once, and E does nothing during the breath.
5. **Test.** `Tests/t008_dragon_test.py` (Unreal project, Tests folder). Walks through one whole joke with `dd_moves` moves; takes a dragon picture and a fire picture. The on-screen words are checked from the message log lines (`[Demo] <Speaker>: <text>`), because the HUD feed is drawn with canvas text and the page dump reads 0 text blocks. The pictures are the visual record.

No C++ changed in this stage, so no build was needed. The last build of the code piece is `work/unreal_logs/build_20261228T114834Z.log` (6:48 AM Eastern, Succeeded, DelveDeeperTestEditor).

## Runs (all EXECUTED, `orchestration/unreal_test.sh`, visible editor)

| Run | Script | Time (Eastern) | Log | Result |
|---|---|---|---|---|
| Import | t008_dragon_import.py | 6:55 AM | work/unreal_logs/test_t008_dragon_import_20261228T115537Z.log | RESULT: PASS, exit 0 |
| Test 1 | t008_dragon_test.py | 6:59 AM | work/unreal_logs/test_t008_dragon_test_20261228T115924Z.log | J1 to J3 FAIL (the test read canvas text, which cannot be read; the log showed the lines spoken). J4, J5 NOT RUN. Fire picture: no flame visible (head cut off). |
| Test 2 | t008_dragon_test.py | 7:04 AM | work/unreal_logs/test_t008_dragon_test_20261228T120416Z.log | Every row PASS (J1 to J5 log lines, both pictures). Fire picture at 500 cm: head and snout cut off at the top; only a faint flame at the top edge. |
| Test 3 | t008_dragon_test.py | 7:09 AM | work/unreal_logs/test_t008_dragon_test_20261228T120938Z.log | Every row PASS (start, stand 250 cm, prompt "E  Hear a joke", 14 jokes, J1 "Knock knock.", J2 "Who's there?", J3 "Hoard.", J4 "Hoard, who?", J5 "Hoard you the first time, no need to shout!", dragon picture, stand 900 cm, fire picture, END). Fire timing INFO 4.61 s. |

Test 3 result file: `work/unreal_logs/shots/test_t008_dragon_test_20261228T120938Z/t008_dragon_test_results.txt`. Its editor log copy is in the same folder. Editor log warnings for every run: only the known "LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA..." line. No new warnings.

### Changes to the test between runs
- Test 1 to 2: the on-screen check reads the message log line instead of the page text (the page text cannot show canvas text). The fire picture step back was added.
- Test 2 to 3: `BACK_OFF` 500 cm to 900 cm. At 500 cm the dragon's raised head and the flame were cut off at the top of the frame (picture seen in run 2).

## What the pictures show (viewed)
- Test 3 fire picture (`Saved/Screenshots/T008/t008_dragon_test_002_fire.png`, copy of the run's picture is in the Unreal Saved folder; it is overwritten by each run): the whole dragon east of the arch, the flame at the tip of the raised snout, the joke in the feed ("Dragon: Knock knock." to "Dragon: Hoard you the first time, no need to shout!"). The flame is small and faint at this distance.
- Test 3 dragon picture (`t008_dragon_test_001_dragon.png`): the dragon's body and legs with the "E  Hear a joke" prompt, and the joke in the feed. The head is cut off at the top of the frame, because the picture is taken at 250 cm (the distance the prompt needs).

## Timing
- The fire clip is 4.8 s (`dragon.py`, FB_T) and starts about 2 s after the punchline line. The fire picture was taken 4.61 s after the punchline key press, which is inside the breath. The 2.6 s target in the test was not met, because the dragon picture and the step back come first. This is an INFO row; it is not a pass or fail.

## NOT RUN (not checked by anyone yet)
- 35 percent opacity of the flame, by eye (the import log says it was set; the pictures do not measure it).
- Facing: the dragon is at yaw 190; the pictures look like it faces the hero, but no one has checked the front side of the model against the hero's direction.
- Collision: the physics asset is present; the collision mode was not checked, so the hero may be able to walk through the dragon.
- The 2 s wait before the breath, measured from the picture (only the log timing was taken).
- The hidden flame at rest (the flame shows only in the FireBreath clip; the pictures show it in the breath only).
- Walk-through with the arch and the entrance: not checked (sloppy level, by the lead's direction).

## Critic findings (work/T008/reviews/critic-dragon.md, verdict CONSISTENT, MINOR only)
- Two punchlines end in "?" ("Orange you glad..." and "Water you doing..."). The code adds "!" only when the punchline has no ., !, or ? mark, so these keep "?". Not changed; for the Narrative Designer to decide.
- "Ember me? I'm the one who warmed your supper last night!" suggests a dragon-cooking fact in the town's lore. Not changed; for the Narrative Designer to decide.

## ISSUES
- Owner: QA Tester. Check the fire picture by eye for the 35 percent look and the flame. The dragon picture cuts the head off at 250 cm; say if the picture should be taken at the wider distance instead (a test-only change).
- Owner: World Designer. Check the dragon's place and facing east of the arch, and whether the hero can walk through it (collision not checked).
- Owner: Narrative Designer. The two MINOR punctuation points and the supper line (see above).
- Owner: Producer. The on-screen words are checked from the log line, not from the screen. Asking whether the message feed can be read from Python (a UFUNCTION or test hook) would let the test check what is on screen.

FACT-FINDERS: research - Can the Dev Theatre HUD message feed (`ADDDemoDirector` messages, drawn by `ADDDemoHUD` with canvas DrawText) be read from a Python editor test, so the test can check the on-screen words instead of the log line? Needed because the page dump reports 0 text blocks for canvas text; the log check is a proxy, and it matters for QA's on-screen checks.

STATUS: built
OUTPUTS: work/T008/software_report_sw-dragon-in.md; Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json; Plugins/DelveDeeperContent/Content/Data/town_layout.json; Tests/t008_dragon_import.py; Tests/t008_dragon_test.py (both under /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/); work/unreal_logs/shots/test_t008_dragon_test_20261228T120938Z/
ISSUES: see the list above (QA: fire look and dragon picture framing; World Designer: facing and collision; Narrative Designer: two punctuation points and the supper line; Producer: feed read-back for tests).
