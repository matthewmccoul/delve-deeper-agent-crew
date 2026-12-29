## Summary

Yes, the brief is the right next step. It is the first job on this piece that measures at the moment the fault shows and has a control to compare against, and the last three runs had neither. The most useful finding today needs no build: in the 6:32 AM window shot (`work/unreal_logs/shots/test_t008_sw_preview_test_20261227T113202Z/shot_06-32-59.png`) everything else on the page keeps its green. The amber "Points left: 27", the tan skin squares and the brown panels all show it. So the screenshot path and Slate as a whole do not lose green. Only the preview's own brush, or what it reads, does. The best question for sw-preview-3 is this: is the target still grey at the moment `dd.shot` fires, while the screen shows magenta?

## What I noticed

- **Observed (STATIC, the picture above):** the figure is lit and shaded, with a brighter top, darker trousers and visible folds, and it has no green. That fits your reading: a grey figure with its green taken out. It does not look like a flat stand-in colour. The backdrop is pure black, not the #2A2624 clear colour.
- **Observed (STATIC, the code):** the brush in `DDCreatePreview.cpp` lines 314–325 sets the render target once, when the widget is built, and uses the default tint. Nothing above it in `DDMenuCreate.cpp` lines 743–748 tints the widget. So no colour setting of ours explains the lost green. Something about the target itself as a brush resource is more likely. That is inferred.
- **A premise in your note to correct (STATIC, `DDAssets.cpp` lines 87–136):** a "tint 1.000" is the glTF `BaseColorFactor` read from the imported material. That number is a multiplier, and it is normally white when the colour comes from a texture. So 1.000 is expected and is not evidence that the figure has no colour. This is inferred: I did not open the material. The stronger evidence for your second fault is the probe's base colour of 0.2158, the same for skin and cloth.
- **The process (observed in the reports):** sw-preview tried taking out post-processing and the haze. sw-preview-2 tried a probe and the 8-bit target. Each run tested one guess, and nothing in any run showed what "right" looks like. The probe also read on frame 1, at a different moment from the magenta pictures (`software_report_sw-preview-2.md` items 1–3). That is why three runs settled nothing. It was not bad luck.

## Questions I asked

- *What would change our minds?* A reading of the target taken in the same tick as the magenta screenshot. No run has made one.
- *What is this being compared to?* Until now, nothing. The known-colour patch in your item 2 is the first control.
- *Is this one problem or two?* Two, as you say: the brush loses green, and the figure may be drawing with the default grey. The town copy tests the second one. Keep it.

## What I looked into

- One web search, Dec 27, standard mode. None of the results describes a scene capture drawn through an `FSlateBrush` turning magenta or losing its green. The closest are timing threads where the target stays one colour until the scene renders ([319109](https://forums.unrealengine.com/t/2d-scene-captures-rendering-in-green/319109)) and colour mismatch threads ([1247952](https://forums.unrealengine.com/t/color-issues-with-scenecapturecomponent2d-and-rendertargets/1247952/2), [375016](https://forums.unrealengine.com/t/render-target-outputting-wrong-colours/375016.md)). One SImage thread got a correct picture with `SCS_FinalColorLDR` ([465016](https://forums.unrealengine.com/t/using-simage-with-screencapture/465016)), which we already use. Confidence that no public answer exists: medium. This agrees with `fact_finding/sw-preview.1-research.md`.
- I could not find what the 91,184 pixels in your count cover. A full window shot is much larger, so I take it as a crop of the figure. If it was the whole window, the swatches contradict it.

## Proposals

PROPOSAL, changes to the sw-preview-3 brief (none of them changes a constraint or anyone's authority):

1. **Read the target when each picture is taken, not only at 1, 5 and 10 s.** Have `dd.shot` log one read of the target (head, chest, clothes) in the same tick, under the shot's name. Then the reading and the picture describe the same moment, which is what sw-preview-2 lacked.
2. **Use two patches, not one.** Patch (a) is a small target made the same way as the preview's (`InitAutoFormat`) and cleared to 218 172 139. Patch (b) is a plain `UTexture2D` of the same colour, in an identical brush. If (a) is wrong and (b) is right, the fault is in drawing a render target as a brush. If both are wrong, it is this widget. If both are right, the preview target's contents change after frame 1.
3. **Keep the town copy.** It tests the second fault: whether the body shows its skin texture anywhere at all.
4. **Add a fallback for the first fault too.** The brief's fallback, an engine lit material per slot, fixes only the grey figure. If the brush is the fault, the fallback is to copy the target into a texture after each capture (`ConstructTexture2D`, which sw-preview-2 already found, item 4) and brush that texture instead.
5. **A stop rule.** If sw-preview-3's readings do not name the cause, apply both fallbacks in the same job. Do not start a fourth diagnostic run. This follows the lead's "sloppy if you have to" (temp note gdd-first).
6. **No Slate-level check instead of screenshots.** The window shot is what the player sees and should stay the judge. The other widgets in that same shot already serve as the Slate-level control. What was missing was same-moment readings and a known-good patch, and items 1 and 2 add those.

Separate and minor: the black backdrop does not block the colour work. Keep it out of the critical path for this job.

## Questions for the developer

None. This one is for the team to decide.

STATUS: done
OUTPUTS: none
ISSUES:
- Owner: Producer. Put proposals 1–5 into `work/T008/briefs/T008-sw-preview-3.md` before it runs. Correct the brief's premise that "tints of 1.000" mean the figure has no colours: they are `BaseColorFactor` multipliers, normally white. The 0.2158 base colour is the real evidence.
- Owner: Producer. Say what the 91,184 pixel count covered (a crop or the whole window). The swatches in `shot_06-32-59.png` show the rest of the page keeps its green.
- Owner: user (by hand). `DDCreatePreviewProbe.cpp` still needs deleting, per sw-preview-2 item 7.
