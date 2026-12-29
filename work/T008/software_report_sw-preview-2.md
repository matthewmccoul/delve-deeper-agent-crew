VERSION 1 | TASK T008 | AUTHOR development-software-engineer (piece: whole-game, job sw-preview-2) | STATUS needs-revision | INPUTS: work/T008/briefs/T008-sw-preview-2.md, temp_notes/t008-*.md, work/unreal_logs/shots/test_t008_sw_preview_test_20261227T1{0,1}*Z | EVIDENCE: EXECUTED (logs and shots cited below)

1. Green is NOT lost in the capture or the render target. Probe run work/unreal_logs/test_t008_sw_preview_test_20261227T110104Z.log (editor.log ~2167-2188): head pixel green 0.53 (A, FinalColorLDR), 197 193 196 (B, RGBA8 sRGB), 0.53 (C, SceneColorHDR); E gray clothes 0.24 on all. Green is present in every source and format tested, so the loss is on the page.
2. Magenta is still on the page: work/unreal_logs/shots/test_t008_sw_preview_test_20261227T111151Z/shot_06-12-49.png (run 3, probe removed) and .../T113202Z/shot_06-32-59.png (run 4, 8-bit trial) both show a solid magenta figure with no green.
3. The 8-bit render target (RTF_RGBA8_SRGB) trial did NOT change the colour. The trial line is REVERTED in DDCreatePreview.cpp Ensure(); the picture comes from the automatic float target as before.
4. Cause in the page path is UNRESOLVED. Suspect: SDDTurnView (DDCreatePreview.cpp ~309-368) draws the render target directly through FSlateBrush SetResourceObject. Candidate fix, not yet tried: copy the target into a UTexture2D (UTextureRenderTarget2D::ConstructTexture2D, declared in the engine header for all builds, line 200) after each capture and brush that texture.
5. Background: ClearColor was set to #2A2624 (DDCreatePreview.cpp Ensure), but the captured picture is pure black (capture readback corner 0 0 0 in run 2; shot_06-12-49.png). The lighter backdrop is NOT achieved; needs a capture-side fix (e.g., a backdrop plane or post-process setting). Open.
6. Tint reads show 1.000 (white) for skin, hair and cloth (editor.log DDEVENT tint_read, run 4): the slot tint may not be applied as chosen. Not investigated (DDAssets.cpp ReadBaseColour). Open.
7. Probe removed from DDCreatePreview.h/.cpp; DDCreatePreviewProbe.cpp is a one-line comment and must be DELETED BY HAND (the crew cannot delete it from this session).
8. Build: work/unreal_logs/build_20261227T114509Z.log, EXIT=0, Succeeded (EXECUTED, build only; not tested). Test: run 4 exit 0; PIC-UI-sw_human, sw_yeti, sw_yeti_arrow PASS; END PASS 8 rows; the only editor warning is the D3D12 TSR 16-bit notice. NOT RUN: hair arrow picture, skin tone picture (dd.click has no targets for swatches).
9. Pictures so far: human and yeti (run folders above; the figure is magenta in each, so they are NOT valid for colour). Hair-arrow and skin-tone pictures NOT RUN.
10. Not my file: DDTalker.cpp (lines 910/916/923, 'ItemText' identifier) failed on the first two build attempts of the trial and passed on the third; "UnifiedErrorTest" lines in run 4 editor.log come from another engineer's code. Not tested: whether the level's directional light reaches the preview, FacingYaw sign (-90, unconfirmed).

ISSUES:
- Owner: development-software-engineer (next job). Magenta on the page: find the cause in the Slate draw path; try the UTexture2D copy first; one change per build; test with the shot after each.
- Owner: Producer/user. Delete /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDCreatePreviewProbe.cpp by hand (it is a one-line comment now).
- Owner: Producer. Not mine: DDTalker.cpp compile errors (other engineer), UnifiedErrorTest log lines (other engineer).
- FACT-FINDERS: research - How does UE 5.8 Slate draw a UTextureRenderTarget2D set as an FSlateBrush resource, and why would the green channel be zero on the page while the render target reads green (our probe, EXECUTED)? Check channel swizzle, brush tint, premultiplied alpha, and the UTexture2D copy route (ConstructTexture2D). Matters: the lead's bright-and-clear, true-colour requirement for the character creator.
- FACT-FINDERS: systems-analyst - Is the magenta one fix or a process problem? Three runs have each been one guess (format, probe, trial) and each left the picture magenta; do we need a Slate-level check instead of screenshots? Ask before the next build.
- FACT-FINDERS: research - Preview backdrop: the capture ignores the render target ClearColor and returns black. What is the usual way to get a lighter backdrop in a SceneCapture2D picture in UE 5.8?

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-preview-2.md; work/unreal_logs/build_20261227T114509Z.log; work/unreal_logs/shots/test_t008_sw_preview_test_20261227T113202Z/
ISSUES: see the list above (magenta open; backdrop open; tint 1.000 open; DDCreatePreviewProbe.cpp delete by hand; FACT-FINDERS x4).
