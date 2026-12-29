version: 0.3 (final for this run)
task: T008
piece: hands
job: hand cold, run 2
author role: development-software-engineer
status: blocked on measurement. No game source changed, no build run, no hand_town_*.png taken (the brief takes them only if the warmth is on the hand, and that is not established).
inputs read: work/T008/briefs/T008-sw-hand-cold-2.md; work/T008/briefs/T008-sw-hand-cold.md; temp notes for T008 (debug readout, giant chests, Hobb, job); Tests/t008_town_sky.py; Tests/dd_moves.py; Source/DelveDeeperTest/DDViewArms.cpp (lines 1-60, 80, 284-333, 445-612 by grep); DDAssets.cpp (lines 66-157); probe results `Saved/Screenshots/T008/t008_hand_colour_results.txt`; probe pictures (run 2 viewed; run 3 measured)
evidence labels: EXECUTED for both probe runs (logs below); STATIC for the code reading; SIMULATED for the reading of what the numbers mean.

## Answer to the brief
Not decided. The brief asks which one change takes the warmth away, measured on the same patch of the hand. The probe I wrote can change one thing at a time on the hand's materials and take pictures, but the fixed patch on the hand moves too much between pictures of the same state for the differences to be read safely. So no single change is named as the cause. The hand is not changed, the dungeon is not touched, and the four `hand_town_*.png` pictures are not taken.

## Measured (fixed box (840,530)-(860,550) on the 1280x720 picture, the back of the right fist, sky_square view)
Run 3 (EXECUTED, log `work/unreal_logs/test_t008_hand_colour_20261225T180333Z.log`, results `Saved/Screenshots/T008/t008_hand_colour_results.txt`), three pictures per state, mean R G B:

| state | sample 1 | sample 2 | sample 3 | median | spread (R,G,B) |
|---|---|---|---|---|---|
| base (no change) | 136 132 140 | 118 119 131 | 139 134 142 | 136 132 140 | 21 15 11 |
| dim removed (÷0.45, 14 slots) | 185 182 188 | 190 186 190 | 173 173 182 | 185 182 188 | 17 13 8 |
| skin and sleeve untinted (4 slots) | 184 176 177 | 176 169 172 | 157 155 163 | 176 169 172 | 27 21 14 |
| specular set to 0 (see the caveat below) | 139 135 142 | 120 120 132 | 114 116 129 | 120 120 132 | 25 19 13 |
| restored | 112 114 128 | 127 125 136 | 141 136 143 | 127 125 136 | 29 22 15 |

Run 2 (EXECUTED, log `work/unreal_logs/test_t008_hand_colour_20261225T175009Z.log`), one picture per state: base 136 132 140; dim removed 164 166 178; skin/sleeve untinted 163 159 166; restored 113 115 128.

Control patches (mountains, path, gate post, sky, same pixels in each picture) do not change across states, so the lighting did not change within a run. The sky patch moves by a few units in one run, which is a cloud change, not a light change.

## What the numbers show, and what they do not
- The spread inside one state (15 to 29 units per channel) is as large as the gaps between states. A single fixed box is not a valid measurement of the hand here.
- Cause of the spread: the hand breathes 0.4 cm up and down over a 3.5-second cycle, and has a walk figure-of-eight (`DDViewArms.cpp` lines 55-56, 500-503). Each picture catches the hand at a different point in that cycle, so the fixed box sees different skin each time. Freezing the cycle would need a change to the hand's animation code, which is outside this job.
- The specular test is void. The "before" value of Specular reads 0.000 on every slot, so the change set nothing that was not already zero, and it does not test the brief's hypothesis. Either the parameter does not exist on these instances (the read returns 0 by default) or the specular term is already off. Not resolved; I did not claim either.
- Removing the dim makes the fist lighter and close to neutral (B/R 1.02, from 1.03 base); it does not make it warmer. The dim is therefore not what puts the warmth in or takes it out. It is a brightness lever.
- Skin and sleeve untinted leaves the fist slightly warmer than the base (median R-B +4 against -4 in base), which is the one hint of warmth. It is within noise, so it is not a finding.
- The imported skin colour is warm (parent 0.74, 0.52, 0.38). The rendered fist is cool (B above R in the base). The cool cast therefore arises after the material colour, in the light on the hand (sky and fill terms), or in the hand's material setup, which this probe did not separate. This is SIMULATED reasoning, not measured, and it is the strongest reading so far.

## Decision under the brief
- The warmth has not been shown to be on the hand. The brief says: if it is not on the hand, change nothing, write down what it is and what mending it would do to the town, and the Producer decides. That is what this run does.
- Best current reading (SIMULATED): the cool cast on the hand comes from the light on it, not from the hand's colour. Mending the hand's dim would change only brightness; it would not warm the hand.
- What mending the light would do to the town: it would change the lighting of every surface in the town, including the sky, the mountains and the path. Not assessed; needs a light test of its own, and the Producer decides.

## What would finish this (for the Producer to decide)
1. A stable hand measurement: freeze the idle breath and walk for the picture (a change to the hand's animation time, a decision for the Software Engineer on the hand code), or measure a colour-selected mask over a larger area of the hand so the breath does not matter.
2. A light test: change the sky or sun term once, keep the hand, and measure the same patch. This tests the SIMULATED reading directly.
3. Confirm whether the Specular parameter exists on the hand's instances (a one-line read of the material's parameters).

## Not run
- The four `hand_town_*.png` pictures (not taken: not on the hand, per the brief).
- A build (not run: no change to make).
- A light test (not in this brief's scope; it changes lighting outside the hand).

## Editor log (EXECUTED, `python3 -I orchestration/editor_log.py`)
- TSR 16-bit VALU disabled on NVIDIA (driver note, not related to the hand).
- Failed to find object `Texture2D /DelveDeeperContent/Icons/icon_torch_dark` (a missing icon reference, not on the hand, not touched by me). Left to the owner of the icons.

## Evidence files
- The wrapper's own logs `work/unreal_logs/test_t008_hand_colour_20261225T175009Z.log` (run 2) and `work/unreal_logs/test_t008_hand_colour_20261225T180333Z.log` (run 3) are 0 bytes. The run evidence is the window log and the results file below.
- Run 2: pictures `Saved/Screenshots/T008/hand_probe_base.png`, `hand_probe_dim_off.png`, `hand_probe_skin_sleeve_untinted.png`, `hand_probe_restored.png`; screenshots `work/unreal_logs/shots/test_t008_hand_colour_20261225T175009Z/`.
- Run 3: window log `work/unreal_logs/shots/test_t008_hand_colour_20261225T180333Z/window_log.txt` (editor started 13:03:35, loop ended exited True, window seen True); screenshots in the same folder; pictures `Saved/Screenshots/T008/hand_probe_*_s1..s3.png`; results `Saved/Screenshots/T008/t008_hand_colour_results.txt` (END PASS, 37 rows).

## Open items and owners
- The probe's fixed box cannot read the hand reliably (breath and walk). Owner: Producer, to decide whether to freeze the cycle or to use a colour mask.
- The Specular read returned 0.000 everywhere. Owner: Software Engineer, to confirm the parameter exists.
- The Producer's 148/94 numbers have an unknown box, so they cannot be matched exactly to my box.
- The warm-base premise conflicts with the cool rendered hand. Owner: Producer, through the Systems Analyst.
