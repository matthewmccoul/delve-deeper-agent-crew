# Report: UE 5.8 render target in Slate, and the backdrop (sw-preview-2.1)

Notes: n1 to n4 are all present, so none is missing. Other files in this folder (q1.web.md, q2.web.md, q3.web.md, q4.data.md, review.md, review_full.md) are not in my list, so I did not read them.

## Answer first

- How Slate draws a render-target brush, and which channel it could drop: nobody found this. No file or page I read says it. The engine source is not in our files and I did not check it.
- Our code sets only the resource object, image size and image on the brush (DDCreatePreview.cpp:321-325). It sets no tint. So brush tint is probably not the cause, but I did not check other places that set the image's colour.
- The reply says the green is present in the capture and lost on the page. That rests on its own probe, which I did not open.
- Backdrop: the code already sets ClearColor (line 145) and turns atmosphere off (line 234), and the capture is still black. Forum threads say sky or atmosphere paints over ClearColor. That fits the black, but no source confirms it here.
- True colours in a UI: not settled. One 2024 forum post (UE 5.4) copied the target to a UTexture2D and got a black image, with no accepted answer. The reply lists the UTexture2D copy as the next thing to try. Nothing I read shows a UI material route working.

## Findings with sources

1. FSlateBrush: SetResourceObject takes a texture, a material or an atlas; Tint is a colour multiplier. The page is labelled UE 5.9 and says nothing about dropping channels. https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/SlateCore/FSlateBrush (n1 line 3)
2. UTextureRenderTarget2D: InitAutoFormat derives the format from the deprecated bHDR; ClearColor is "the color the texture is cleared to". (n1 line 4)
3. USceneCaptureComponent2D has no background or ClearColor property. (n1 line 5)
4. Code, DDCreatePreview.cpp: capture source SCS_FinalColorLDR (109); target InitAutoFormat (142); ClearColor #2A2624 (145); atmosphere off (234). Brush code at 307-325, no tint. I read these lines.
5. Reply, log T008-sw-preview-2__20261227T103156Z.json: runs 3 and 4 (shot_06-12-49.png, shot_06-32-59.png) show a magenta figure with no green; "The backdrop is not lighter. ClearColor was changed..." and the picture is still black. I read these lines in the reply's result text.
6. UE 5.8, Sept 2026, Japanese Epic forum thread: SceneCapture2D FinalColorLDR with RTF_RGBA8 came out darker than in 5.7. Epic could not reproduce it. Overriding GI and reflections in the capture's post-process fixed it. Epic suggested Lumen Lite at sg.GlobalIlluminationQuality Mid. https://forums.unrealengine.com/t/ue5-8-scenecapture2d-ue5-7/2838786 (I read this page; not official.)
7. Forum, not official, not checked by me: Final Color (LDR) RGB gives no alpha; SceneColor with inverted opacity gives transparency but loses lighting (n1 lines 6, 9; n3 line 14).
8. Forum, not official, not checked by me: an RG8 target showed a discoloured picture with no blue (UE 5.6 thread, n2 line 5).

## Where the notes disagreed

- Magenta or grey: the reply calls the figure magenta; the brief says grey with green at 0. Magenta is red and blue with no green, which is the same pixel pattern as the brief describes. Probably one picture in two wordings. Unsure.
- Backdrop forum thread 379340: n1 says ClearColor is overpainted, not verified; n3 says a runtime Transparent setting worked in C++ but the editor value did not. They do not contradict each other, and neither is verified.
- Alpha default: n2 says alpha output defaults on in 5.6; n3 says 5.1 and 5.6 were both reported. Not checked.
- Probe: n4 says the probe read green in every format. I did not open the probe log, so this is unverified.

## Not found

- How Slate handles channels, premultiplied alpha, or the brush's colour path for render targets: not in our files, not in the reply, and the engine source was not checked.
- A UI material or a UTexture2D copy that is verified to keep colours true in 5.8.
- Any official Epic guidance on a plain background for a capture.

## Unsure

- Our code and the reply point to the page, not the capture, but only the reply's probe shows this.
- The black backdrop may be the atmosphere-off result rather than a ClearColor fault. The 5.8 Lumen Lite change may also play a part. Both are untested.
- Checks to run in a plain level: read the target's pixels and the picture's pixels at one point; check the image's ColorAndOpacity; try default scalability.
