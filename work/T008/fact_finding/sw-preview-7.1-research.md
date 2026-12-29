# Report: why the preview human stays grey (sw-preview-7)

## Answer

Not settled. No source I could open says why the human stays grey. Three things are now clear from our own code and UE 5.8 source: the preview lights are point lights set by our code, not the level's sun; our code never sets lighting channels; and the capture uses SCS_FinalColorLDR, which skips scene-colour capture. Whether any of this causes the grey is still unverified. The base-colour path was not read.

## Notes read

All four notes exist: n1.md, n2.md, n3.md, n4.md. None is missing.

## Findings (verified by me unless marked)

- The preview's key and fill are two point lights, spawned in the constructor (DDCreatePreview.cpp:129, :137). Brightness is set in ApplyLights (DDCreatePreview.cpp:436, :440) as key and fill intensities. Source: our code, `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDCreatePreview.cpp`. (n3 gave lines 125-137 and 425-437; the file's lines differ slightly.)
- The level's DirectionalLight (the sun) is set to intensity 0 and hidden in BeginPlay of the non-town world (DDDemoGameMode.cpp:76-101, sun at :91-100). I did not confirm that the preview runs in that world, so the sun's role in the grey is unknown. This goes against the Producer's view that the sun is the light.
- Our code never sets lighting channels. Grep of the game source finds no ViewLightingChannels. The engine copies the capture's channels into the view (SceneCaptureRendering.cpp:826). So the Producer's idea that channels keep the sun off is not in place. Whether the default channel mask still lets the sun light the capture is not verified.
- Post-processing is off on the capture: SetPostProcessing(false) and SetBloom(false) (DDCreatePreview.cpp:284, :287). Whether this keeps exposure fixed was not verified; I did not read the tonemapper or auto-exposure code.
- The capture source is SCS_FinalColorLDR (DDCreatePreview.cpp:151). In UE 5.8, CaptureNeedsSceneColor returns false for SCS_FinalColorLDR, HDR and tone-curve sources (SceneCaptureRendering.cpp:230-232). So this path does not capture scene colour.
- The target is made with InitAutoFormat (DDCreatePreview.cpp:184; n3 gave line 178). I did not confirm which pixel format this chooses, so whether it is sRGB-encoded is unknown.
- The tint ratio converts colours to linear with FromSRGBColor, then divides (DDCreatePreview.cpp:73-82, and the same idea in DDBodies.cpp:64-70). This was read in n3 only; I did not re-check it.
- Official Epic docs (labelled UE 5.9, not 5.8; n1, n4): the ESceneCaptureSource enum lists SCS_FinalColorLDR but gives no remarks on encoding. The working-colour-space page says the sRGB checkbox sets the stored encoding of a texture, and does not cover render targets or capture output.
- Forum evidence (not official, mostly older UE versions): Final Colour output into RGBA8 and RGBA8_sRGB was still dark or washed out for some users (n2, n4). Render-target gamma helps only with Final Colour, per one forum reply (n2). A 2015 thread says HDR output is not gamma-corrected and suggests a 2.2 or 1.3 power curve; a community reply calls this a workaround (n1, n2).
- Closest match, not official: a Sept 2026 Japanese thread on UE 5.8 with RTF_RGBA8 and SCS_FinalColorLDR reports darker output than 5.7. Epic staff could not reproduce it and suggested the 5.8 tone-mapping change and sg.GlobalIlluminationQuality (Lumen Lite) may matter (n2). The thread reports darkening, not grey, so its match to our symptom is weak.

## Where the notes disagreed

- Sun or point lights: the Producer thinks the sun lights the model. The code says the preview uses point lights and turns the sun off at play start in the dungeon world. Both can't be fully right; the code is the stronger source.
- Encoding of RGBA8 vs sRGB targets: n1 and n4 found only mixed forum reports. n2 reports RGBA8 and RGBA8_sRGB gave the same result. n4 cites an R32F case where sRGB values were written even with sRGB off. None is official.
- Darkening vs greyness: n2 says the 5.8 thread is about darkening. n2 links it to a 2018 "blacks are grey" report, but this link is an inference.
- Line numbers: n3's citations for the target format and post-processing are a few lines off from the file as it stands. I used the current lines above.

## Not found

- Any official UE 5.8 page or release note on FinalColorLDR encoding, or on how base colour is applied in SceneCapture2D.
- Whether the preview runs in the dungeon world (the sun-off code), and what its default channels do.
- The format chosen by InitAutoFormat.
- DDAssets::Tint (DDAssets.cpp:107-170), so the base-colour path is unchecked.
- The 7:43 AM picture, the sw-preview-7 report and the brief (not in my notes or reads).
- Whether SetPostProcessing(false) fixes exposure.
- The UDK gamma page and a 2018 forum thread (n1, n2): only seen in search snippets.

## Unsure (my conclusions, not stated by any source)

- The grey could come from a light other than the sun, such as the DDFill post-process volume (DDDemoGameMode.cpp:102-104), if it still reaches the capture. Post-processing is off, so this is a guess.
- The fastest test is a flat known colour through the same capture path, compared with the viewport, with the sun and point lights set to zero one at a time.
