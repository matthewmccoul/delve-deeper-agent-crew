# Report: palest-skin 60% in the creation preview (sw-preview-8)

## Answer
Not settled. What the engine source shows: the preview target is a float target with no hardware sRGB flag, so the sRGB encode/decode question has to be answered by the capture's output, which I did not read. Our tint maths is linear-light. The 60% figure is about 0.61 in encoded (sRGB) values and about 0.33 in linear light. No official or forum source explains it. The Producer's lead, too little light (only 0.05 was tried), is still the strongest candidate; nothing I read rules it in or out.

## Findings (with sources)
- The target is made with `InitAutoFormat`, which sets only size and calls `UpdateResource()`. It does not set a format. (`Engine/Private/TextureRenderTarget2D.cpp:161-175`, engine at `/mnt/c/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Engine/`.) Game call: `DDCreatePreview.cpp:184`.
- With no `OverrideFormat`, `IsSRGB()` returns `RenderTargetFormat == RTF_RGBA8_SRGB` (`TextureRenderTarget2D.cpp:79-82`). The class default is `RTF_RGBA16f` (`TextureRenderTarget2D.cpp:42`, `bForceLinearGamma = true` at `:48`). So the target is a float target with no sRGB flag, and the game does not set a format. Unless the constructor header differs from what I saw (I saw lines 42 and 48 only via grep), this means no sRGB hardware encode on write.
- Capture source is `SCS_FinalColorLDR` (`DDCreatePreview.cpp:151`). Background clear is converted with `FromSRGBColor` (`:187`).
- Tint maths: `Ratio()` converts both colours with `FromSRGBColor` before dividing, so it is linear-light (`DDCreatePreview.cpp:73-82`, comment at `:72`). The comment says the material multiplies in linear light. I did not read the material graph (`DDAssets.cpp:107-170`) to confirm.
- Arithmetic (mine, from sw-preview-8 numbers): face (148,129,113) over swatch (242,210,182) is 0.61/0.61/0.62 in encoded values; in linear light it is about 0.30 over 0.89, about 0.33. The Producer's "about a third" matches the linear figure.
- Light: `dd.preview.lightscale` is 0.05 (`DDCreatePreview.cpp:63`). The comment at `:60` says 0.05 was the only sweep value that kept pale skin coloured. Values above 0.05 are untested in the notes.
- Forum (not official, not verified by me): 5.8 Japanese thread reports darker `SCS_FinalColorLDR` capture; Epic staff could not reproduce it; they point to Lumen Lite at GI Mid; one user fixed it by pinning GI and reflections in the capture's post-process (https://forums.unrealengine.com/t/ue5-8-scenecapture2d-ue5-7/2838786). Older threads give mixed fixes (gamma 2.2 or 1.3, Blendable before tonemapping, RGBA8 sRGB) and report that gamma hacks did not work consistently (https://forums.unrealengine.com/t/scene-capture-2d-texture-is-too-dark/408965).
- Official: `ESceneCaptureSource` lists `SCS_FinalColorLDR` with no gamma remarks (https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/ESceneCaptureSource).

## Correction to note n4
n4 says an RTF_RGBA8 target would have no sRGB flag because of line 85. Line 85 only applies when `OverrideFormat` is set. The correct branch is line 81. Also, n4 assumes RTF_RGBA8, but the default is RTF_RGBA16f and I found no code that sets RGBA8 for this target.

## Where the notes disagree
- n1 says the uniform 0.61 ratio in encoded values suggests a multiply after encoding (tint or exposure). n4 says the linear 0.33 is the real loss. Both are arithmetic on the same numbers. Neither is decisive without the material graph and the capture output.
- n1 treats the 5.8 darkening thread as a different symptom. n3 says it is unclear whether it is the same. I agree it is unclear.
- n2 suggests gamma hacks tuned on older engines may double-correct on 5.8, citing a 5.3 fix by a poster whose role is unverified. Not verified.

## Not found
- Renderer/Slate source for how `SCS_FinalColorLDR` writes into a float target, and whether UMG or Slate decodes or encodes it (not read; the Renderer folder was not opened).
- The material base-colour graph and `DDAssets.cpp:107-170`.
- Whether the tonemapper or auto-exposure changes the capture output.
- `DDBodies.cpp:64-70` (cited in n4, not read).
- UE-93427 (returned 403).
- Conflict: sw-preview-7.1 says the sun is set to 0 (`DDDemoGameMode.cpp:76-101`); not resolved.

## Unsure (my own conclusions)
- The face loss is probably a real loss of light, not only a space mismatch, as the linear figure suggests. This is inferred, not stated by any source.
- The next job at light 0.1 to 0.2, as the Producer proposes, is the cheapest test. It would also show whether the loss is linear.

## Notes checked
- n1, n2, n3, n4 all present; none missing.
