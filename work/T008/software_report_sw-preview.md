version: 0.1 | task T008 | job sw-preview | author development-software-engineer | status: needs-revision
inputs read: work/T008/briefs/T008-sw-preview.md; temp notes t008-preview, t008-own-report, t008-one-editor, t008-shared-builds, t008-test-scripts; DDCreatePreview.cpp/.h; DDMenuCreate.cpp; DDAssets.cpp (Tint, lines 85-139); editor log Saved/Logs/DelveDeeperTest.log
evidence: build EXECUTED; test run EXECUTED; picture judgement and log reading STATIC

1. Done (EXECUTED): build of DDCreatePreview.cpp and DDMenuCreate.cpp succeeded, "Result: Succeeded", EXIT=0 (work/unreal_logs/build_20261227T102238Z.log).
2. Done (STATIC): capture shows only the preview's meshes and lights (ShowOnlyComponent); fog, atmosphere, volumetric fog, sky light, clouds, light shafts, bloom and post-process are off; clear colour PitBlack.
3. Done (EXECUTED picture, STATIC judgement): framing fits head to foot with margin (sw_human.png, sw_yeti.png); the model turns on the "<" arrow (sw_yeti_arrow.png shows a side view).
4. Done (EXECUTED picture, STATIC judgement): the "<" ">" arrows now draw in the same DeepUmber/Bone look as the other buttons (Never() in DDMenuCreate.cpp).
5. NOT MET: the figure is still solid magenta/purple on black in all three pictures (human, yeti, turned). Trousers and cloth read dark, skin and body read magenta. The log shows DDEVENT tint_read for sleeve, leather, wood, metal, steel only; no skin or hair tint line appears, so the body likely keeps its imported material. No missing-texture or material-compile error is in the log. Cause not found; the fix is not claimed.
6. NOT RUN: a picture after pressing a hair arrow and a skin tone. The test cannot target the hair "<" (same text as the others) or the skin swatches (no text). The test file marks both NOT RUN.
7. Test run EXECUTED: Tests/t008_sw_preview_test.py, results Saved/Screenshots/T008/t008_sw_preview_test_results.txt (open_page PASS, sw_human PASS, sw_yeti PASS, sw_yeti_arrow PASS, hair_arrow and skin_tone NOT RUN, END PASS). Test log work/unreal_logs/test_t008_sw_preview_test_20261227T102705Z.log.
8. Pictures: Saved/Screenshots/T008/sw_human.png, sw_yeti.png, sw_yeti_arrow.png; run folder work/unreal_logs/shots/test_t008_sw_preview_test_20261227T102705Z/ (2 shots saved; editor window not captured by unreal_shot.sh, the test ended first).
9. Facing: FacingYaw = -90 is unconfirmed; the pictures look front-on; flip to +90 if the back shows.
10. Lights: the level's directional light may still reach the preview (show-only does not filter lights); not checked.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-preview.md; DDCreatePreview.cpp/.h, DDMenuCreate.cpp (edited, shared); Tests/t008_sw_preview_test.py; Saved/Screenshots/T008/sw_human.png, sw_yeti.png, sw_yeti_arrow.png, t008_sw_preview_test_results.txt; work/unreal_logs/build_20261227T102238Z.log; work/unreal_logs/test_t008_sw_preview_test_20261227T102705Z.log
ISSUES:
- Magenta/purple body is unresolved (item 5). Owner: Producer, to route to a fresh engineer or the Systems Analyst.
- Hair "<" and skin swatches cannot be pressed by dd.click. Needs a DDTestInput.cpp change (index argument or named press), outside this brief. Owner: Producer.
- FACT-FINDERS: Systems Analyst - the creation preview shows a magenta body although the tint code reads base colours fine and the log shows no error; the skin and hair tints never log. Need the cause and which material slot names the body uses (rendering, material import), since a guessed fix risks the wrong one.
- FACT-FINDERS: Systems Analyst - confirm the model's forward axis (FacingYaw) and whether the level's directional light reaches the preview, since show-only lists may not filter lights.
- Picture from the editor window: unreal_shot.sh could not capture because the short test ended before it ran; the test's own screenshots were used. Owner: Producer, for a longer test or a held window.
