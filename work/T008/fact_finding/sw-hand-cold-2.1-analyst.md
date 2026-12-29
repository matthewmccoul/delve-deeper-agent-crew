version: 1 · task: T008 · author role: development-development-systems-analyst (helper: T008-inquiry-systems-sw-hand-cold-2-1) · piece: hands
inputs read: work/T008/briefs/T008-inquiry-systems-sw-hand-cold-2-1.md; work/T008/briefs/T008-sw-hand-cold-2.md; agent_design/tests/logs/T008-sw-hand-cold-2__20261225T165011Z.json; agent_design/tests/logs/T008-sw-hand-cold__20261225T155133Z.json; DDViewArms.cpp; DDAssets.cpp; DDDemoGameMode.cpp (lines 24–98); work/T007/assets/looks.json (by Grep); temporary notes for T008
evidence label: STATIC (code and logs read), SIMULATED (reasoned, not run). No EXECUTED test was run by me, and no WEB search was run in this reply.

## Summary

From the records I cannot yet tell whether the cool cast comes from the hand's material or from the light on it, and the probe run that was meant to answer this could not separate the two. The code shows the imported skin and tone values are warm, and the dim only scales brightness, so my best guess is that the light and a neutral specular term make the hand look grey, not the tint maths (SIMULATED). The sampling is the weak point: a fixed box on a breathing, walking hand moved by 15 to 29 units per channel within one state, which is more than the differences between states. The question that would teach us most is whether the cast follows the sky and sun when the hand's tint is held still.

## What I noticed

- **The imported skin is warm (STATIC).** `DDRules.h` line ~290 sets `SkinBaseColour = (219,173,140)`, and `looks.json` gives base `#DBAD8C` with tones from `#F2D2B6` to `#573822`. Every tone is warm (red above blue). The tint is applied as `Base × Colour` on `BaseColorFactor` (`DDAssets.cpp` lines 91–157), so it changes albedo only, and it cannot by itself make a warm albedo cool.
- **The dim is a brightness scale, not a colour change (STATIC + SIMULATED).** `HandBrightness = 0.45f` multiplies every material slot in `TintPart` (`DDViewArms.cpp` ~lines 284–325). Scaling diffuse albedo darkens the warm diffuse term evenly across channels. Any neutral specular or sky reflection is not scaled the same way, so after the dim the hand's warm share goes down and its white share goes up. That moves the hand towards grey. This is the mechanism I would test first.
- **Town lighting is untouched by the dim code (STATIC).** `DDDemoGameMode.cpp` dims the SkyLight to 0.6 and warms it to (1.0, 0.85, 0.7), and switches the sun off, only when `!IsTownWorld()` (lines 75–98). So in town the hand is lit by the level's own SkyLight, which captures a blue sky, and by the sun, which is on. The town therefore supplies cool fill by design, and a cool cast on the hand is what we would expect from that light.
- **The earlier skin-ratio estimate probably is not the cause of grey (SIMULATED).** The engineer's estimate that the tone ratio is computed byte over byte and applied in linear space gives about 2.3 against 1.9 wanted for red-to-blue. If real, that error would push the skin warmer and more saturated, not grey. The measured town result was neutral, so the ratio error does not explain it. This is an estimate and has not been measured.
- **The probe run's readings are not usable as they stand (EXECUTED log, sw-hand-cold-2; the readings themselves are as the engineer reported).** The back-of-fist box read base 136/132/140, dim removed 185/182/188, skin and sleeve untinted 176/169/172, restored 127/125/136. The "specular 0" read was 120/120/132 on a "before" read the engineer says was 0.000 everywhere, so that step did not measure what it claims and is void. Within one state the spread was 15–29 per channel, which is larger than most gaps between states. Control patches (mountains, path, gate, sky) did not move, so the change is real, but the fixed box is sampling different skin each frame.
- **The timestamps are valid (STATIC).** The probe window log (`work/unreal_logs/shots/test_t008_hand_colour_20261225T180333Z/window_log.txt`) is after the 10:10 AM chest fix. The earlier sky_square reading at 10:11 AM is only just after the fix, so it is borderline. Retaking it is cheap and would settle it.

## Patterns

- Every reading so far samples a moving object with a fixed screen box. The idle breath (0.4 cm, 3.5 s period) and walk figure-of-eight (0.6 × 0.4 cm, stride 100 cm) change which skin pixels fall in the box. This explains the spread more than any colour effect does (SIMULATED, consistent with the numbers).
- Each probe changed several things at once (dim, tint, specular) and read one number. The pattern is that the cause could not be isolated, so each result pointed in a different direction.

## Questions I asked

- *Where does the change come from?* Light, material or the measurement itself. The code points to light plus a neutral specular term on a dimmed albedo; the measurement noise is large enough to hide any of the three. Result: no single cause can be named yet.
- *Is this one thing or several?* It looks like three overlapping things: the warm/cool balance of the light, the specular share after the dim, and the sampling noise. Result: test them separately.
- *What does the dim do besides darkening?* It was presumably chosen to stop blown-out highlights (per the engineer's question). If so, it is also the thing that greys the hand. Result: a question for the developer, below.

## What I looked into

- My own inspection only (STATIC), as above.
- No helper inquiries were sent, and no WebSearch was run in this reply. The evidence gap is therefore the general literature on skin under coloured ambient light and specular on dimmed albedo in Unreal; I have not checked that and have no web evidence for it.

## Questions for the developer

- Should the hand match the town's daylight, or be a deliberate, slightly cooler "lit by sky" look? The temporary note says town is broad daylight, like the Claw of the Dragon cover. In that picture the people are warm, so a cool hand would read as wrong.
- Was the 0.45 dim chosen to stop blown highlights on the hand? If so, is a lower specular on the hand material acceptable instead, which would keep the albedo warm?
- Does the hand material expose a Specular parameter on the instances? I could not confirm this from the records, and the void specular test suggests it was never read.

## Proposals

- **PROPOSAL (process, no change to constraints):** Split light from material before any mend. Freeze the hand's idle and walk while the capture is taken, then take a median over a colour-masked skin region (or several captures averaged), and read the same frame for each state. Keep the fixed box only as a control.
- **PROPOSAL:** Run the light test first, with the hand's tint held still. Change only the town SkyLight colour or the sun's colour, read the hand, and see whether the cast moves with the light. This touches the whole town, so it needs the Producer's and developer's agreement before it is run; it is not a hand-only change.
- **PROPOSAL:** Then test the specular term on its own (read the value first, so a 0.000 "before" is not accepted), with the dim held constant.
- **PROPOSAL:** Do not change the tint maths on the evidence so far. The ratio error is at most a warm bias and is not the grey cast.

Summary of what is known, likely and unknown:
- **Known (STATIC):** the imported skin is warm; the tint changes albedo only; the dim is a brightness scale; town light is not dimmed by the dungeon code; the probe window log is after the 10:10 fix.
- **Likely (SIMULATED):** the grey cast comes from the blue sky light and a neutral specular term that the dim leaves relatively stronger; the tint ratio error is not the cause.
- **Unknown:** whether a Specular parameter exists on the hand instances; the size of any linear-versus-byte error; the original purpose of the 0.45 dim; the actual specular and sky contribution on the hand (no test has isolated it).

STATUS: done
OUTPUTS: none
ISSUES: (1) Next brief for piece hands should freeze hand motion and use a masked median before any colour reading, and run the light-only test before a mend; the light test touches the whole town, so the Producer and developer must agree to it (owner: Producer). (2) Developer to say whether the hand should match town daylight, and whether the 0.45 dim was meant to stop blown highlights (owner: developer, via Producer). (3) Engineer to confirm whether the hand material exposes a Specular parameter (owner: Software Engineer). (4) Retake the 10:11 AM sky_square reading, which is borderline against the 10:10 fix (owner: Software Engineer).
