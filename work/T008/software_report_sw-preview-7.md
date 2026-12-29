Version 0.1 | Task T008 | Author: development-software-engineer (piece: preview) | Status: needs-revision | Inputs: brief T008-sw-preview-7, sw-preview-5.1 analyst report, build log build_20261227T124147Z.log, test results t008_sw_preview_test_results.txt | Evidence: EXECUTED (one build, one test run) and STATIC (viewing the pictures). Not tested: QA tests.
1. Fix 1 (linear-light ratios): TintRatio (DDBodies.cpp), ArmsTintsFor (DDViewArms.cpp) and Ratio (DDCreatePreview.cpp) convert value and base with FromSRGBColor per channel and guard zero base. Build: EXECUTED, work/unreal_logs/build_20261227T124147Z.log, Result: Succeeded, no error C.
2. Fix 2 (redraw run): one core-ticker handle, 0.1 s period, minimum 3 s, maximum 30 s, stops when materials stop compiling; started on page open and on SetLooks; cancelled in Remove. Code: STATIC. The test waited 31 s after open, but no log line shows the run stopping, so that is not confirmed.
3. Fix 3 (lights): key intensity = dd.preview.lightscale (default 0.01) x distance squared; fill is half. Sweep at 0.005 and 0.02 was run; the pictures look nearly the same as the default, so the value is NOT tuned.
4. Gamma check: capture source SCS_FinalColorLDR, post-processing off (STATIC, DDCreatePreview.cpp lines 145 and 282). Left unchanged, since the brief asks for this check before touching lights again and no value fixed it.
5. Test run: EXECUTED, work/unreal_logs/test_t008_sw_preview_test_20261227T124256Z.log, EXIT=0; results in work/unreal_logs/shots/test_t008_sw_preview_test_20261227T124256Z/. Pictures: sw_human, sw_human_again, sw_yeti, sw_human_ls_0005, sw_human_ls_002, sw_human_ls_default (Saved/Screenshots/T008/ and the shots folder).
6. Viewed (STATIC): the human is grey-brown and desaturated. The highlighted skin square is the palest, and the figure does not match it. Clothes look grey, not coloured. Brief requirement NOT MET.
7. Yeti (sw_yeti): white with grey shading; reads as lit. No colour spec was given to judge it against.
8. Darkest skin (#573822): NOT RUN. DDMenu.h has no Python-callable skin setter, and dd.click cannot press the unlabelled swatches.
9. Editor log: one warning only, the TSR 16-bit VALU driver warning (unrelated). No new errors.
10. Open: colour is still wrong after Fixes 1 and 3, so the cause is not yet found (candidates: material or tint path, or the capture's display gamma). Not tested; QA tests.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-preview-7.md; Saved/Screenshots/T008/sw_human.png, sw_human_again.png, sw_yeti.png, sw_human_ls_0005.png, sw_human_ls_002.png, sw_human_ls_default.png; work/unreal_logs/shots/test_t008_sw_preview_test_20261227T124256Z/; Source/DelveDeeperTest/DDCreatePreview.cpp/.h, DDBodies.cpp, DDViewArms.cpp; Tests/t008_sw_preview_test.py
ISSUES:
- FACT-FINDERS: research - Why does the human stay grey (not the palest skin, clothes uncoloured) after linear-light tint ratios and distance-squared lights? Check UE 5.8 SceneCapture2D FinalColorLDR into an RGBA8 render target: sRGB encoding, and whether the material's base colour is applied as expected.
- Producer: a Python-callable skin setter (e.g. a UFUNCTION PressSkinTone(int32) on UDDMenu) is needed to test the darkest skin. This touches DDMenu.h and DDMenuCreate.cpp, which are outside this brief; decision needed.
- Producer: DDCreatePreviewProbe.cpp is empty but still in place; it should be deleted (this engineer has no delete tool).
- Software Engineer (next run): pick the light value only after the colour cause is found; sweep wider (below 0.005) if the picture then shows the cause is light level.
