The brief misses one thing, and it matters more than the other two. The skin colour is worked out in the wrong colour space. Even with perfect lights and a fully loaded picture, the darkest skin will come out much paler than its square and the lightest slightly darker than its square. If sw-preview-6 tunes the lights to make one tone match, it will be adjusting for a maths error.

---

version: 1 | task: T008 | piece: preview | author: development-systems-analyst (inquiry run) | inputs read: `briefs/T008-inquiry-systems-sw-preview-5-1.md`, `briefs/T008-sw-preview-6.md`, `software_report_sw-preview-5.md`, `DDCreatePreview.cpp/.h`, `DDAssets.cpp` lines 82–139, `work/T007/assets/looks.json` lines 115–141 | evidence: STATIC (reading the code) and SIMULATED (my own arithmetic). I did not open any of the pictures.

## Summary
The Producer has the two visible faults right: the first picture is drawn too early, and the lights are too strong. But a third fault sits under both. `Ratio()` in `DDCreatePreview.cpp` (lines 49–56) divides each skin tone by the base colour using the 0–255 numbers you see on screen. The result is written to `BaseColorFactor`, which works on the engine's internal light values, where that division gives a different answer. So every tone is pulled toward the base colour #DBAD8C. The best question is whether we should fix the colour maths before anyone tunes the lights against the squares. My answer is yes. Otherwise the lights get set to cover for the error, and no setting can make both ends of the scale match.

## What I noticed
- **The tint maths (STATIC on the code, SIMULATED on the numbers).** `Ratio(value, base)` gives `value/base` per channel in screen numbers. `DDAssets::Tint` then writes `Base * Colour` into `BaseColorFactor` (line 136). In imported glTF-style materials that factor works on internal light values, where screen numbers are raised to roughly the power 2.2. I have not checked this inside our project. Worked through:
  - **Darkest tone #573822:** red comes out at about 0.40 where it should be about 0.135. The face would show at about 146 on screen instead of 87, a mid-tan instead of deep brown.
  - **Lightest tone #F2D2B6:** the multipliers come out at about 1.10/1.21/1.30 where they should be 1.25/1.54/1.79, so it looks a little darker and greyer than its square.
  - **The fix is one line:** `FLinearColor::FromSRGBColor(Value) / FLinearColor::FromSRGBColor(Base)` per channel. The same fault applies to hair (`HairBase`) and cloth, and the hand twin in `DDAssets.cpp` uses the same ratios.
- **"Before textures are in" is probably shaders, not textures (inferred).** A texture that is still loading shows blurry, not grey. Grey on skin and clothes at once looks like the engine's stand-in material, which it shows while a material's shaders are still being prepared. That happens in the editor and test runs, not in a finished build. So of the brief's two options, `IsCompiling` is the one that fits. Streaming textures in fully will not cure it.
- **Three seconds may be too short (inferred).** Preparing shaders in the editor can take longer than that. If the brief's "stop after three seconds" comes before "go on until it says so", the grey can come back on a slow run. The engine check should win, with a longer safety limit (around 30 s).
- **The current one-shot redraw has to go.** `Redraw` (lines 290–314) queues one extra draw, guarded by `bRedrawQueued`. The new repeating ticker must replace that guard, not sit beside it. It also has to be cancelled in `Remove` (line 175) and restarted on each `SetLooks`. If not, a drag during the three seconds could leave two tickers running.
- **Lights (SIMULATED).** Light falls off with the square of distance. At the yeti's camera distance it is roughly half as bright as on the human, yet the yeti is still washed white. So 3000/1500 is many times too strong, not a little. The brief already asks to scale the lights with distance, which is right; scaling with distance squared keeps every race lit alike.
- **Possible miss: brightness control is off (inferred, not checked).** With post-processing off (line 255), there is no auto-exposure and no tone mapping. What comes out depends on the raw light strength and on whether the picture's render target treats its numbers as screen or internal values (`InitAutoFormat`, line 152). If the human still looks too dark or too contrasty after the maths fix and new lights, check that target's gamma setting before changing the lights again.
- **What works.** The magenta fix (line 350) holds. The framing maths is sound. sw-preview-5's report says clearly what it could not see. That honesty is why this question got asked at all.

## Questions I asked
- *What would have to be true for "match the square" to be possible?* The colour maths and the brightness both have to be right. The brief covers brightness only. This question found the main miss.
- *Is this one fault or several that look alike?* Several: grey-at-first is timing, white-out is light strength, tones pulled toward the base is maths. Each needs its own fix.
- *What happens downstream?* The same `Ratio` is used for hair and cloth, and probably the first-person hands (`DDAssets.cpp` lines 141–170). I did not trace who calls the hand version.

## Questions for the developer
- None that block this. One for the team: should the square itself be the test, or a colour reading taken off the picture? A colour reading would settle it where the screenshot is too small to judge by eye.

## Proposals
- PROPOSAL (no change to constraints or authority): add a step 0 to sw-preview-6, or to the brief after it. Change `Ratio()` to divide internal light values (`FromSRGBColor` on both). Check that `Tint`'s static-mesh twin uses ratios built the same way. Fix the maths first, then tune the lights, then check the darkest and lightest skin against their squares.
- PROPOSAL: in step 1, make the engine's "ready" check the main rule and the three seconds only a fallback, with a longer safety limit. Replace the one-shot `bRedrawQueued` guard rather than adding a second ticker beside it.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer / Software Engineer (sw-preview-6 or the next run): the skin, hair and cloth ratios in `DDCreatePreview.cpp` lines 49–56 are worked out in the wrong colour space. Matching the square needs `FromSRGBColor` on both colours. The brief does not mention this.
- Software Engineer: if colours still look off after the maths and light fixes, check the render target's gamma, because post-processing is off. Not checked.
- QA: test the darkest skin on purpose; that is where the colour-space fault shows most. It also affects the first-person hands through `DDAssets::Tint`, which I did not trace.
- No pictures were opened in this run, so everything above comes from the code.
