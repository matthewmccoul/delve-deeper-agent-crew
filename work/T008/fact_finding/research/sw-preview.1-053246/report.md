# Report: magenta body in the sw-preview capture

## Answer

Nothing I found establishes the cause of the magenta capture. The four team notes do not cover scene capture pixel formats, sRGB, gamma or alpha. The closest outside evidence is a UE 5.6 forum thread where a lost colour channel changed the output, but it does not mention magenta.

Likely, my inference and unproven: magenta (red and blue present, green missing) fits a render target that lost or never wrote the green channel. That is consistent with the Producer's guess. The checks are the target's pixel format, alpha output, and gamma.

## Findings

- Capture setup in our code (grep, checked by me): source SCS_FinalColorLDR (DDCreatePreview.cpp:109); capture on demand (:110, :282, :298); InitAutoFormat on the target (:142); target assigned (:145); post-processing off (:241). Matches n3.
- Body and tints (n3, citing DDCreatePreview.cpp:173, :177, :213-215): body loaded as part "body" and tinted with material "skin"; face uses "skin"; hair and beard use "hair" and "cloth"; clothes use "cloth". I did not open DDAssets.cpp to confirm the name matching.
- Tint writes BaseColorFactor on a dynamic instance (n3, DDAssets.cpp:134-136, :168-170). n3 argues a colour multiply alone cannot give magenta. I agree with the reasoning but did not verify it.
- Log (n3, citing the run file): no skin or hair tint line; all three pictures show a magenta body on black.
- Times (n3; I checked the arithmetic): 09:55:51Z is 4:55 AM Eastern; 10:31:05Z is 5:31 AM Eastern.
- UE 5.6 forum thread, RGBA16f changed to RGBA8 (https://forums.unrealengine.com/t/ue-5-6-scene-capture-2d-exports-black-png-despite-correct-render-target-preview/2615880.md): RG8 lost blue and looked discoloured. The poster suspected alpha output (said to default to true in 5.6) and gamma. Neither confirmed; no magenta.
- Forum thread 375016 (https://forums.unrealengine.com/t/render-target-outputting-wrong-colours/375016.md): colour shift traced to blendable placement relative to the tonemapper. "Target gamma 2.2" fixed one poster's case and failed another's with LDR. Not a confirmed cause.
- Search snippets only, not opened: LDR Final Color capture gives black when a post-process material reads it; the format must be set before InitAutoFormat. Unverified.
- n1: forum threads tie magenta to failed shader maps ("Failed to find shader map"). Forum only; no Epic page read.
- n2: 5.6 MetaHuman black-texture threads and Substrate advice; no magenta. The UE 5.8 MetaHuman known-issues page lists no magenta or tint issue (https://dev.epicgames.com/documentation/unreal-engine/metahuman-known-issues-5-8-in-unreal-engine).

## Where the notes disagreed

- n1 points to a failed material compile; n3 says the magenta has another cause than the tint. Neither is tested, and neither addresses the capture path the Producer asked about.
- n2 suggests Substrate may matter; its advice is from 5.6 and unconfirmed for 5.8. n1 and n3 suggest checking the log instead.
- n1 notes the 5.8 release-notes page is titled "5.9". Not resolved.
- n4 says the tint approach "most likely" uses dynamic material instances. That is an inference; no source in our code was checked. It does not bear on the magenta.

## Not found

- Any Epic doc or forum post on magenta from a scene capture, or a fix for magenta specifically.
- Pixel format, sRGB or alpha guidance for a 5.8 capture target.
- The body's material slot names. Our source does not state them, and n3 did not read the .uasset files, so "skin" as the body material name is unconfirmed.
- The run-time log for the body material.
- Notes n1 to n4: all four are present; none is missing.

## Unsure

- Possible mend: build the target with an explicit 8-bit format (InitCustomFormat rather than InitAutoFormat), turn off alpha output, and check gamma. Which one applies is unknown. A test: save one capture to PNG per format and compare the channels.
- Whether the magenta also shows in the game's own view: not checked. n3 suggests it as a next step.
- Slot names: do not guess. Check the skeletal mesh's Materials list in its asset editor.
