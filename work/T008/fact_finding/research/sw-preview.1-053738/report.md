# Report: magenta creation preview (T008 sw-preview)

## Answer
Nobody found a documented cause for every part of a scene-capture picture coming out magenta, or for green being lost. No Epic page, forum thread or bug report I saw describes this symptom with InitAutoFormat and SCS_FinalColorLDR. The "green lost" idea is still a guess. The closest matches (alpha output, gamma 2.2, capture timing) are about black or washed-out pictures, not magenta. The likely next step is in our own code and log, not in outside sources.

## Notes
- n1–n4 all exist. None is missing.

## Findings I checked in source
- DDCreatePreview.cpp lines 104–111: capture is SCS_FinalColorLDR, FOV 35, bCaptureEveryFrame and bCaptureOnMovement both false.
- Lines 141–142: the target is made at run time and set with InitAutoFormat.
- Lines 143–145: the clear colour is #2A2624 (FromSRGBColor). The comment on line 144 says it was #14110F before. The clear colour is dark, not magenta.
- Lines 116–117: the model stands at z = -50000, far below the level.
- Sw-preview reply (T008-sw-preview__20261227T095551Z.json, `result` text): body and skin are solid magenta on black in all three pictures. The tint code reads base colours correctly. The log has no skin or hair tint line and no missing-texture or material error. Build EXIT=0. The reply says the picture judgement is static: the pictures were not opened in that run.
- Not in notes, from the sources (n1, n2, n4 search results, not opened by me): forum reports of RGBA8 SRGB targets exporting black until alpha is off (forum thread 2615880, bug thread 2879980); viewport vs capture gamma mismatch fixed by target gamma 2.2 (threads 375016, 1247952); a 2015 timing issue where the target stayed green until the scene rendered (thread 319109). None of these mentions magenta or a missing green channel.

## Where the notes disagreed
- n1 cites a forum snippet where a magenta ClearColor shows when the capture never draws. This build's clear colour is dark, so that mechanism does not fit as is.
- n3 says the brief describes the figure as "shaded by the lights", but the sw-preview reply says solid magenta. I did not open the brief to check which is right.
- n3 says the sw-package-look reply blamed the empty purple background on meshes not loading in the packaged build, which conflicts with a visible magenta body. I did not open that reply; the conflict is unresolved.
- n1 and n4 cite 5.9 documentation pages, not 5.8. Version match is unchecked.
- n2 treats alpha settings as channel loss; n1 says none of the threads shows green specifically dropped. I agree with n1: none does.

## Not found
- Any source on magenta output, green-channel loss, or a published fix for scene captures in 5.8.
- The Epic issue tracker page UE-151834 (403 error).
- The Epic bug tracker and the 5.8 release notes (not checked).
- Results of the sRGB/base-colour probe (DDCreatePreviewProbe.cpp): not built or run.
- The screenshots (sw_human.png, sw_yeti.png) were not opened.
- Which material slot names the body uses, and whether the names "skin", "hair", "cloth" match them (DDAssets.cpp 107–172 not fully read).

## Unsure (my own reasoning, no source states this)
- Magenta means red and blue present, green zero. A format or alpha fault alone may not explain it. A failed material compile, or a fallback material, could produce a flat magenta. The log shows no such error, but I did not read the full log.
- The reply's guess that the body keeps its imported material because the tint never logs is plausible but unverified. It fits a slot-name mismatch.
- Tests that would separate causes: (1) set ClearColor to pure green and see whether the scene draws over it; (2) read back target pixels and check whether green is zero in the data or only in the Slate draw; (3) check the output log for shader or material compile messages; (4) check the body's material slot names against "skin", "hair", "cloth".
