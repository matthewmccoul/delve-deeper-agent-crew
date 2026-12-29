version: 1
task: T008
author role: development-software-engineer (Process B, standard work)
run label: T008-sw-hand-6
piece: hands
status: built (test run EXECUTED; no game code changed; not tested: QA tests)
inputs read: work/T008/briefs/T008-sw-hand-6.md; work/T008/fact_finding/sw-hand-5.1-analyst.md; work/T008/software_report_sw-hand-5.md; temp notes t008-* (all agents); Tests/dd_moves.py; Tests/t008_sw5_light_town.py; Tests/T008_hand_read.py; Tests/style_shots_test.py (trace precedent)
evidence label: EXECUTED for the run and pictures (log below); SIMULATED for what the trace means for shadow; STATIC for the code.

# 1. What the brief asked and what was done

PROPOSAL 1 only (sun trace from the hand, and a picture of the same hand in open sun). Done:
- New test script `Tests/t008_sw6_sun_trace.py` (project folder, not a copy in work/): fresh start, Ada (thief, skin tone 0, the light hero), placed beside the shopkeeper as in sw-hand-5 (pawn x=-1450, y=1250, facing 180; shopkeeper DDTalker at x=-1750, y=1250).
- Sun trace: a line from the hand's world position (DDRightHand) and from the shopkeeper's head, toward the sun (the reverse of the DirectionalLight's forward vector). Visibility channel, complex off. Logged clear or blocked, with the hit actor.
- Shade picture: `Saved/Screenshots/T008/sw5_1_shade_light_hero.png`.
- Open-sun picture: the pawn moved 200 cm east (x=-1250, same y, same facing), the hand traced again from its new position, then `Saved/Screenshots/T008/sw5_1_open_sun_light_hero.png`.
- The hand was NOT moved into the sun (the hand is the first-person arm; its position is the camera's). The town light was NOT changed. Options a, b and c were NOT built.

# 2. Results (EXECUTED)

Log: `work/unreal_logs/test_t008_sw6_sun_trace_20261227T022021Z.log`. Results: `work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T022021Z/t008_sw6_sun_trace_results.txt`. Editor log: `.../editor.log` in the same folder. Exit code 0.

| Row | Result |
|---|---|
| DirectionalLight_0, intensity 10.0 | the sun used |
| Toward the sun | (0.383, -0.663, 0.643): sun about 40 degrees up, from the +x, -y side |
| Shade spot: hand (-1490, 1235, 141) | clear: no hit on the way to the sun |
| Shade spot: shopkeeper head (-1750, 1250, 0) | clear (hero ignored and hero counted: both clear) |
| Open-sun spot: hand (-1290, 1235, 141) | clear |
| Open-sun spot: shopkeeper head | clear |

Answer to PROPOSAL 1's question "is it in shade?": by the trace, the hand is NOT blocked from the sun. The trace did not show the hand in shade. That is the opposite of the analyst's inference (sw-hand-5.1: the hand lit only by blue sky under a roof edge). BUT the trace has no positive control (see section 4), so this is SIMULATED-level until a control proves that the trace can be blocked by town geometry.

Pixel readings from the two pictures (mean RGB of boxes; EXECUTED from the PNGs, box positions as in sw-hand-5):

| Box | Shade spot | Open-sun spot |
|---|---|---|
| Knuckles (830,520)-(870,560) | (129, 130, 141) | (136, 135, 145) |
| Blade (790,300)-(800,380) | (66, 90, 125) | (64, 87, 122) |
| Shopkeeper face (630,360)-(660,385) | (153, 129, 127) | (121, 99, 101) (box may be off the face: he is smaller at 500 cm) |
| Dress (600,460)-(640,500) | (110, 122, 136) | (74, 87, 112) (box may be off the dress) |

Viewed (my own judgement, not QA): both pictures show the same size of hero's hand and of the shopkeeper (the shopkeeper is smaller in the open-sun picture because he is farther away, as expected). The hand is a cold white / blue-grey in both. The knife blade reads blue in both. The shopkeeper's face is warmer than the hand in both. In the open-sun picture the ground in front is lit. Moving the hero 2 m into open sun did not change the hand's colour: the hand's knuckles moved from (129,130,141) to (136,135,145), a small lift, not a warm shift.

What this means (SIMULATED): the cool cast on the hand does not go away when the hand is moved to the spot the trace calls sunlit. If the trace is right, the hand is in sun and still cool, so shade is not the cause, and the hand's cool look comes from the light's colour or the hand's material (roughness, the flat factor on the white texture), not from a roof shadow. If the trace is wrong (town geometry without visibility collision), both spots may be in shade, and the test cannot tell sun from shade. The picture comparison alone cannot decide between the two.

# 3. Review of the two statements in the sw-hand-5 report (PROPOSAL 2): corrected

Edited `work/T008/software_report_sw-hand-5.md` (each correction marked "CORRECTED (sw-hand-6)"):
1. Blade box: the report said it "most likely samples the background". Corrected: the box (790,300)-(800,380) sits on the blade. The blade does measure blue (66,90,125), and that blue is the light falling on the steel, not a bright edge line. Blade figures still do not show the edge line is gone (edge pixels not picked out separately).
2. Section 6: "a factor ... cannot add the ... warm tone" was wrong. Corrected: a flat factor on a white texture carries hue (the skin colour (0.7828, 0.5073, 0.3409) is the warm tone). What it cannot add is the painted variation of the shopkeeper's skin texture. The cool cast is not explained by the factor's hue.

# 4. Problems found in this run (not mended yet)

- No positive control. The trace found nothing between the hand and the sun, but never proved it could find something. The town's roofs and walls may have no visibility collision, so a clear trace could be a blind trace. One control trace would settle it: a trace from a point under the shop roof, or straight toward the shop wall, that must be blocked; and a trace straight down that must hit the ground. This is the one thing that would make the shade answer EXECUTED-quality. The brief allows one re-run only if the test script was wrong; the script is not wrong in its function, it is incomplete. Left for the Producer and the Systems Analyst to decide (see ISSUES).
- Deprecation warning (new, from my script): `LogPython: Warning: ... t008_sw6_sun_trace.py:102: DeprecationWarning: TraceTypeQuery: Enum entry 'TraceTypeQuery.TRACE_TYPE_QUERY1' is deprecated: Use 'TraceTypeQuery.ECC_VISIBILITY'`. Harmless for this run; to fix in the next script (the trace channel name). Not changed in this run's script so the log matches the script that ran.
- The shopkeeper-head traces: the line labelled "hero ignored" ignored the hero and the shopkeeper; the line labelled "hero counted" ignored only the shopkeeper. Both were clear, so the labels change nothing here. The shopkeeper was ignored in both because his own body must not block his own line.

# 5. Evidence and what is NOT RUN

- EXECUTED: the test ran in the visible editor (log path above); two pictures written; results file written; exit 0; editor log: the only new warning is the deprecation line above. NOT CHECKED: the automatic editor shot `shot_21-20-47.png` in the shots folder was not opened, so editor popups were not looked for.
- STATIC: the trace code (line_trace_single, Visibility channel) and the sun direction (reverse of the DirectionalLight forward vector, printed in the log).
- SIMULATED: the shade reading (what the trace means for the cool cast; see section 2).
- NOT RUN: a positive control trace (section 4). The sun colour (DirectionalLight colour) was not logged, so whether the sun itself is cool was NOT checked. The hand's roughness, the blade's roughness, and the cast_shadow setting were NOT changed or tested in this job (options b and c not built). The shopkeeper's skin texture was not examined.
- NOT RUN: `orchestration/unreal_build.sh` (no source change in this job, so no build was needed).
- NOT TESTED: nothing is marked tested. QA tests.

# 6. Final gap view for this piece

| Item | Status after sw-hand-6 |
|---|---|
| Hand in shade? (PROPOSAL 1) | Trace: not blocked toward the sun at either spot. Not yet controlled (SIMULATED). |
| Same hand in open sun (PROPOSAL 1) | Picture taken: `sw5_1_open_sun_light_hero.png`. The hand stays cool (136,135,145). |
| Report corrections (PROPOSAL 2) | Done (two statements corrected in sw-hand-5 report). |
| Cool hand vs shopkeeper's skin | Still open. The sun/shade explanation is not supported by the picture comparison. Options a, b, c not built (as the brief said). |

# 7. Ledger

Ledger rows to look at: `agent_design/tests/run_ledger.csv`, label prefix `T008-sw-hand-6`. Checked at the end of this job: no row with that prefix is in the file yet (STATIC, a grep of the file). The Producer or the launcher may write it after this run; I did not add one by hand.

ISSUES:
- Producer / lead: the lead's ruling "the town's light stays as it is" is respected: no light changed. The result (the hand is not in shade by the trace, yet still cool in the sun spot) points away from a shadow fix and toward light colour or the hand's material. This needs a decision on which of options a, b, c to build next, or whether the sun colour is checked first (cheap, one run, log the DirectionalLight colour).
- Producer / Systems Analyst: is one more run (a control trace: blocked under the roof or into the wall, hit on the ground straight down) allowed? It is outside this brief's one re-run unless the Producer accepts "the test is incomplete" as "the script was wrong". Without it the shade answer stays SIMULATED.
- Owner: me, next script: change the trace channel to ECC_VISIBILITY.

FACT-FINDERS: Development Systems Analyst - The sun trace says the light hero's hand has a clear line to the sun at the shade spot and at a spot 2 m east, but the hand stays cool in both, and the analyst's shade explanation (sw-hand-5.1) predicted otherwise. Is the trace trustworthy without a control (does town geometry have visibility collision)? If not, what one control run would settle it, and does the answer point at the sun's colour or the hand's material?

OUTPUTS:
- work/T008/software_report_sw-hand-6.md (this report)
- work/T008/software_report_sw-hand-5.md (two corrections, marked CORRECTED (sw-hand-6))
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_sw6_sun_trace.py (test script, project folder)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/sw5_1_shade_light_hero.png
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/sw5_1_open_sun_light_hero.png
- work/unreal_logs/test_t008_sw6_sun_trace_20261227T022021Z.log
- work/unreal_logs/shots/test_t008_sw6_sun_trace_20261227T022021Z/t008_sw6_sun_trace_results.txt

STATUS: built
