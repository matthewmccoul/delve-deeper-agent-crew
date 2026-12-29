version: sw-hand-7 report v1
task: T008
author role: development-software-engineer (piece: hands, job sw-hand-7)
status: needs-revision
inputs read: work/T008/briefs/T008-sw-hand-7.md; work/T008/fact_finding/sw-hand-6.1-analyst.md; Tests/t008_sw6_sun_trace.py (before and after edit); Plugins/DelveDeeperContent/Content/Data/town_layout.json (shop, ore_shed, mine entries); Tests/dd_moves.py (generator convention, say, run, start_hero, take_picture); Source/DelveDeeperTest/DDViewArms.cpp (grep only); earlier editor logs (grep for TRACE_TYPE_QUERY1); both run results files below.
evidence label: EXECUTED (two editor runs, logs below); STATIC (code and picture reading); SIMULATED (the causes I suspect, marked as such).

# T008 sw-hand-7: shade question on the light hero's hand

## 1. What I did (script only)

No game code changed, no build run, no sun or SkyLight toggle (item d left out, as the brief says). The one file changed is `Tests/t008_sw6_sun_trace.py` (project copy, `C:\src\a8_freeform_unreal\DelveDeeperTest`).

- **(a) Controls, each with trace_complex False and True.** Ground below the hand (must be blocked); across the ore shed's west wall (must be blocked); up through the ore shed's roof from inside (must be blocked); open sky above the town (must be CLEAR, the PROPOSAL 2 negative control). Each control FAILs unless it answers the way it must. A complex-off miss with a complex-on hit prints a separate FAIL saying the mesh lacks simple collision and sw-hand-6 is void.
- **(b) Head.** `_head()` uses the shopkeeper's actor location plus a fixed 160 cm. The bounds lookup and its silent z=0 fallback are gone. No shopkeeper found is a FAIL row. The deprecated `TRACE_TYPE_QUERY1` is replaced by `ECC_VISIBILITY`; the editor log shows no deprecation warning in either run.
- **(c) Light readout (logs only).** Sun intensity, colour, temperature and use-temperature flag; SkyLight intensity and colour; each DDRightHand material slot, with BaseColorFactor for the MID slots.
- **PROPOSAL 2.** Presence and absence rows each have an opposite-answer control (sky must be clear; ground, roof and wall must be blocked). Unreadable values print FAIL or NOT READABLE; nothing defaults silently. Exception: the hit details are still not read (section 4, item 2).
- **Open-sun spot.** The candidate is accepted only if the hand's sun trace is clear in both modes and the shopkeeper is inside the view. Test placement only, not a fix.

## 2. Runs (budget: one run, plus one re-run for a test-script fault)

| Run | Log | Exit | What happened |
|---|---|---|---|
| 1, 20261227T031617Z | editor log work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T031617Z/editor.log; results in work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T031617Z/t008_sw6_sun_trace_results.txt | 0 | Every trace NOT RUN: this build's `line_trace_single` needs `draw_debug_type`. My fault in the script. Every control FAILed; no spot chosen (OPEN_SUN FAIL). Light readout and shade picture were fine. |
| 2, 20261227T032331Z (the re-run) | editor log work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T032331Z/editor.log; results in work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T032331Z/t008_sw6_sun_trace_results.txt | 0 | All traces ran. Results in section 3. |

Editor logs (both runs, checked by grep on editor.log): the only Unreal warning is `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00`. Not related to this work. No `TRACE_TYPE_QUERY1` deprecation, no Python traceback. Other lines in run 2: `Failed to load` for four optional DLLs (aqProf, VtuneApi, VtuneApi32e, WinPixGpuCapturer, Wintab32; GetLastError=126) and engine `LogTemp: Error test: UE::UnifiedErrorTest` lines and `MapCheck: 0 Error(s), 0 Warning(s)`. These are engine and tooling lines, not from this test; I did not investigate them.
The top-level files `work/unreal_logs/test_t008_sw6_sun_trace_<run>.log` are 0 bytes. The earlier report draft cited them as logs; that was wrong. Use the `editor.log` paths above.

Pictures (run 2; they overwrite run 1's files with the same names): `Saved/Screenshots/T008/sw5_1_shade_light_hero.png` and `Saved/Screenshots/T008/sw5_1_open_sun_light_hero.png`. Both taken after the 10:10 AM Dec 25 chest fix, so they are valid for light judgement.

## 3. Results (run 2), EXECUTED

Controls (complex off / complex on; must be):
- Ground below hand: blocked / blocked; must be blocked. **PASS**, but the hit is not identified.
- Ore shed west wall: **clear / clear; must be blocked. FAIL.**
- Ore shed roof from inside: blocked / blocked; must be blocked. **PASS**, hit not identified.
- Open sky above town: clear / clear; must be clear. **PASS** (negative control works: the trace can report clear).

Sun traces (both collision modes, hero ignored and counted for the head):
- Hand at (-1490, 1235, 141): clear / clear.
- Shopkeeper head at (-1750, 1250, 160) (his origin z=0, plus 160): clear / clear, both ways.
- Open-sun spot (200,0) chosen, shopkeeper 0 deg off centre, 500 cm away. Hand at (-1290, 1235, 141): clear / clear.

Light (run 2):
- DirectionalLight_0: intensity 10.0; colour white (255,255,255); temperature 6500; use_temperature True.
- SkyLight_0: intensity 4.5; colour white.
- Sun direction toward the sun (0.383, -0.663, 0.643), about 40 deg up.
- DDRightHand slot 0 MID_skin_3: BaseColorFactor (0.783, 0.507, 0.341), a warm skin colour. Slots 1 to 5 (sleeve, leather, wood_dark, metal, metal_edge) are dark or neutral.

## 4. Findings and what is still open

1. **The shade question is NOT closed.** The sun traces from the hand and the head are clear, but a trace cannot show "no shade" while a known wall control reads clear. The shed's west wall was clear in both modes, so either (i) the shed's pivot or footprint is not where I assumed (town_layout.json: pos [1000, 8000], yaw 90, size [900, 700, 500]), or (ii) its walls have no trace collision. The roof control did block from inside the shed, which suggests the shed is there, so (ii) is at least as likely as (i). Not decided. Until it is, the sw-hand-6 "clear" sun traces are unproven. (SIMULATED: the reasons; EXECUTED: the FAIL.)
2. **Hit details are not read.** The blocked rows have `res[1]` = None, so the hit actor is "unknown". The return shape of `line_trace_single` in this build is not confirmed. The next run should print `type(res)`, `len(res)` and `repr` of each element, and the shed's actor bounds, before it judges any wall.
3. **Sky fill vs sun.** Sun 10.0, sky 4.5. Sky light is about 45 percent of the sun's intensity, consistent with the analyst's theory that the hand gets a large share of sky fill. Consistent, not proof. The sun is white (temperature 6500), so the sun itself adds no warm tint.
4. **Pale hand.** In both pictures the hand reads white or pale grey, not the warm skin the MID's BaseColorFactor (0.78, 0.51, 0.34) would give. The hand is about the same in both pictures. What reaches the screen is not what the base colour setting says: the material may be overridden, or the mesh texture may dominate. Not proven which. For the analyst.

## 5. Brief item (e): roof over the hand?

From the pictures (STATIC, my reading):
- Shade picture: the shop's roof sits above and to the right of the frame. A dark roof band runs across the top right, and the hand is below the eave line. The eave edge is above the top of the frame, so the picture cannot show whether the roof is directly over the hand. My answer: a roof is visible above the hero's side, but I cannot confirm it is over the hand.
- Open-sun picture: the same roof edge, the hand in the same place on the frame, and the shopkeeper and stall are lit. No visible change in the hand.
- Size check (giant-chest rule): the shopkeeper, the stall and the SHOP and HALL signs look a normal size in both pictures. No chest is in view, so the chest rule is not tested by these pictures.

## 6. NOT RUN

- Hit identity (actor and component) for each control and sun trace: NOT RUN in this build (the return value was not read). Hit details marked "unknown" in the results.
- The shed's actor bounds and pivot: NOT RUN (not logged).
- Lighting change test with a sun or SkyLight toggle: excluded by the brief (item d).
- Ledger rows (`agent_design/tests/run_ledger.csv`): NOT CHECKED by me.
- QA judgement of these results: not done (QA tests; I do not mark work tested).

## 7. ISSUES

- The shed wall control FAILED. Owner: next Software Engineer piece, after the next run reads the hit details and the shed's bounds. Needs the Producer's approval for another editor run (the budget here is used up).
- Whether the town building meshes have trace collision: unknown. Owner: Software Engineer (same next run).
- Pale hand vs warm base colour: owner: Development Systems Analyst (see below).
- Item (d) (a test-only sun or SkyLight toggle) is NOT done. The lead's ruling on the town's light is needed. Owner: Producer, to ask the lead.
- Pictures from run 1 are overwritten by run 2 (same names). Logs and results from both runs are kept.

FACT-FINDERS: Development Systems Analyst - sw-hand-7 results are in work/T008/software_report_sw-hand-7.md. Please say whether the failed shed-wall control (complex off and on both clear) means the shed's walls lack trace collision or the shed is not where the script expects, and whether the pale hand (warm base colour in the MID, white on screen in both pictures) points to material override or to the mesh texture.

FACT-FINDERS: research - check in our own files (ore_shed mesh asset and its collision settings, and the town building generator in DelveDeeperTest's Source/Content) whether town building meshes have simple collision for visibility traces, and what the ore_shed's pivot is. Needed to decide the shade question.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-hand-7.md; Tests/t008_sw6_sun_trace.py (project copy, C:\src\a8_freeform_unreal\DelveDeeperTest\Tests\); work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T031617Z/editor.log; work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T032331Z/editor.log; work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T032331Z/t008_sw6_sun_trace_results.txt; Saved/Screenshots/T008/sw5_1_shade_light_hero.png; Saved/Screenshots/T008/sw5_1_open_sun_light_hero.png
ISSUES: see section 7 above.
