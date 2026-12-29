version: 1
task: T008
job: sw-hand-5 (piece: hands)
author role: development-software-engineer (Software Engineer, Process B)
status: needs-revision (cap removed and blade roughness changed; the light hero's hand still reads cooler than the shopkeeper's skin in town; the code-only mend is not complete, see section 6)
inputs read: work/T008/briefs/T008-sw-hand-5.md; work/T008/reviews/style-hands-2.md; temp notes for T008 (debug readout, giant chests, Hobb, job, one editor, own report, small jobs, test scripts, town daylight, walls, write once); Source/DelveDeeperTest/DDViewArms.cpp (lines found by Grep); Tests/T008_hand_read.py results file; the three picture runs' results files; build and test logs listed in section 7.
evidence labels used: EXECUTED (run, log path given), STATIC (read or grepped in source), SIMULATED (reasoned, not run).

# 1. What was asked, and what was done

| Step | Asked | Done | Evidence |
|---|---|---|---|
| 1 | List the light hero's hand material and the shopkeeper's skin material in a running game, side by side | Done. Read-only test. | EXECUTED: `Saved/Screenshots/T008/T008_hand_read_results.txt` (505 rows, end row "step 1 read done; nothing was changed"); test `Tests/T008_hand_read.py`, run bqxonield, EXIT=0 |
| 2 | Mend the difference so a hero and a townsperson with the same skin come out the same in the same light; remove the 0.96 cap if not needed; leave the town's light alone | Cap removed. The town's light is unchanged. The residual gap is NOT closed in code (see section 6). | STATIC: `DDViewArms.cpp` line 341 (comment), 343 (`SkinOut`); test pictures section 4 |
| 3 | If the blade has roughness or metal settings, make the steel duller | Blade metal and metal_edge: metallic 0.0 (kept, written explicitly), roughness 0.7 -> 0.9. | STATIC: `DDViewArms.cpp` lines 86-87 (constants), 369-370 (writes). Picture check: section 4. The bright edge line is reduced in the numbers but NOT gone in picture 1 (see section 5). |
| 4 | Three pictures, each from a fresh start, with times | Taken: `beside_shopkeeper_light_hero.png`, `beside_shopkeeper_dark_hero.png`, `mine_light_hero.png`. | EXECUTED: section 4 |

No assets were made. Dirt, scars and worn cuffs were not touched (they wait for textures).

# 2. Step 1: the side-by-side read (EXECUTED, town, in a running game)

Source: `Saved/Screenshots/T008/T008_hand_read_results.txt`. The light hero is Ada (thief, skin tone 0). The shopkeeper is `DDTalker_1` at (-1750, 1250, 0).

| Item | Light hero's hand (`DDRightHand`) | Shopkeeper's skin (`SkeletalMeshComponent_1`) |
|---|---|---|
| Mesh | `/Game/T007/hand_wpn_knife/hand_wpn_knife/StaticMeshes/hand_wpn_knife` (static) | `/Game/T006/shopkeeper/shopkeeper/SkeletalMeshes/shopkeeper` (skeletal) |
| Skin slot material | `MID_skin_3` (MaterialInstanceDynamic, made at tint) | `skin.skin` (MaterialInstanceConstant) |
| Parent chain | `skin` (`/Game/T007/hand_wpn_knife/.../Materials/skin.skin`) -> `MI_Default_Opaque` -> `M_Default` | `skin.skin` (`/Game/T006/shopkeeper/.../Materials/skin.skin`) -> `MI_Default_Opaque_DS` -> `M_Default` |
| BaseColorFactor | (0.7828, 0.5073, 0.3409, 1.0) | (1.0, 1.0, 1.0, 1.0) |
| BaseColorTexture | `T_White_srgb` (FLAT WHITE, no painting) | `shopkeeper_texture_0` (painted skin texture) |
| MetallicFactor | 0.0 | 0.0 |
| RoughnessFactor | 0.8 | 0.9 |
| NormalScale / OcclusionStrength | 1.0 / 1.0 | 1.0 / 1.0 |
| IOR / SpecularFactor | 1.5 / 1.0 | 1.5 / 1.0 |
| EmissiveStrength / EmissiveFactor | 1.0 / (0,0,0,1) | 1.0 / not recorded in the read |
| Normal texture | T_Generic_N | T_Generic_N |
| MetallicRoughness / Occlusion | T_White_Linear / T_White_Linear | T_White_Linear / T_White_Linear |
| Specular, Emissive, Iridescence textures | T_White_srgb | T_White_srgb |
| Anisotropy texture | T_Anisotropy_Direction_Linear | T_Anisotropy_Direction_Linear |
| IridescenceFactor / Thickness / IOR | 0.0 / 100-400 / 1.3 | not recorded in the read / 1.3 |
| AnisotropyStrength | 0.0 | not recorded in the read |
| Visible | True | True |
| Hidden in game | False | False |
| Cast shadow | **False** (deliberate first-person convention, `DDViewArms.cpp` line ~183, same as `DDDemoCharacter.cpp:74`; not changed) | True |
| Cast dynamic / static / contact shadow | True / True / True | True / True / True |
| Affect distance-field / dynamic indirect lighting | True / True | True / True |
| Lighting channels | channel0 only | channel0 only |
| Use as occluder | True | True |
| Render custom depth | False | False |
| Bounds scale | 1.0 | 1.0 |

Other hand slots (light hero, all `MID_*_3`, all MaterialInstanceDynamic, metallic 0.0): sleeve BaseColorFactor (0.1485, 0.1395, 0.1215) roughness 0.9; leather (0.1260, 0.0765, 0.0405) roughness 0.9; wood_dark (0.1125, 0.0720, 0.0360) roughness 0.85; metal (0.1890, 0.1980, 0.2115) roughness 0.7; metal_edge (0.2925, 0.3015, 0.3150) roughness 0.7. Shopkeeper's other slots (braid, veil, dress, apron, boots, eye, brass) were named only, not read.

`DDLeftHand`: no mesh; not visible; same light flags.

## 2a. What the numbers say (STATIC and EXECUTED, reasoned)

- The hand's skin value (0.7828, 0.5073, 0.3409) equals the sRGB-decoded skin base (#DBAD8C) multiplied per channel by the tone-0 ratio (242/219 = 1.105, 210/173 = 1.214, 182/140 = 1.300). So the code multiplies. The Producer's hypothesis ("the ratio was written in place of the base") is REFUTED: the value is not 0.96 in all three channels, and it is not the ratio alone.
- The 0.96 cap is already out of the source (section 3).
- The main measured difference is not the colour number. The hand's skin is a flat factor on a plain white texture. The shopkeeper's skin is a painted texture at factor 1.0. A flat white texture cannot carry the painted colour variation that the shopkeeper has, so a code-only change to the factor cannot make the hand match the face.
- Roughness 0.8 (hand) versus 0.9 (shopkeeper) and the hand's cast_shadow False are smaller differences. Neither is proven to cause the cool look (SIMULATED; section 4 shows the cool look is still there).
- The true colour of `shopkeeper_texture_0` is NOT known: the `.uasset` is binary and its pixels could not be read. The shopkeeper's face in picture 1 is the only colour evidence for it.

# 3. Step 2 and step 3: what the code now does (STATIC)

`Source/DelveDeeperTest/DDViewArms.cpp`, as found by Grep this session:
- Lines 86-87: `BladeMetallic = 0.f`, `BladeRoughness = 0.9f` (was 0.7). Comment: the imported metal and metal_edge carry metallic 0.0 and roughness 0.7; 0.9 spreads the specular so the edge has no bright white line.
- Line 90: `SetSkinColour(UStaticMeshComponent*, const FLinearColor&)`: for the "skin" slot it creates a dynamic material instance and writes `BaseColorFactor` as an absolute value (not multiplied by the imported value). Used in town only.
- Line 336-337: `SkinDimValue = bTownHand ? 1.0 : HandBrightness (0.45)`. The dungeon keeps the dim torchlit rule; the town does not dim.
- Line 341: comment. The 0.96 cap of sw-hand-cold-4 is removed. (Removed; no 0.96 remains in the file: the Grep for 0.96 found only this comment.)
- Line 343: `SkinOut = bTownHand ? FLinearColor(SkinBase()) * SkinTint : SkinWrite`. Town: the skin is the base times the tone ratio, with no cap and no dim.
- Lines 349 / 353: town writes via `SetSkinColour`; dungeon writes via `DDAssets::Tint` with the dimmed value.
- Lines 369-370: for slots "metal" and "metal_edge", MetallicFactor = BladeMetallic, RoughnessFactor = BladeRoughness.

The town's light is unchanged (lead's ruling). No file outside `DDViewArms.cpp` was edited by me in this job. Shared files: none touched.

Code is written once, in `Source/DelveDeeperTest/`. There is no copy in `work/T008/code/`.

# 4. Step 4: the three pictures (EXECUTED; each from a fresh start, each its own editor run)

Times: UTC from the run names; local wall-clock time (US Eastern) from the shot name, which matches (UTC - 5 h).

| Picture | Run and log | Start (UTC / Eastern) | Shot time (Eastern) | Picture path | Results |
|---|---|---|---|---|---|
| `beside_shopkeeper_light_hero.png` (Ada, skin tone 0; town; pawn at (-1450, 1250) facing 180, shopkeeper at -1750) | b0w4klkc6; `work/unreal_logs/test_t008_sw5_light_town_20261227T012505Z.log`; script `Tests/t008_sw5_light_town.py`; shots `work/unreal_logs/shots/test_t008_sw5_light_town_20261227T012505Z/` (shot_20-25-32.png) | 2026-12-27 01:25:05Z / Dec 26 20:25 | 20:25:32 | `Saved/Screenshots/T008/beside_shopkeeper_light_hero.png` (1280x720) | start_hero PASS (Ada, thief, id c1); place_view PASS; PIC PASS; END PASS. EXIT=0 |
| `beside_shopkeeper_dark_hero.png` (Dara, skin tone 4; town; same placement) | b6c64dgi0 (after the killed queued run bv2upaaut, see section 8); `work/unreal_logs/test_t008_sw5_dark_town_20261227T014746Z.log`; script `Tests/t008_sw5_dark_town.py`; shots `work/unreal_logs/shots/test_t008_sw5_dark_town_20261227T014746Z/` (shot_20-48-11.png) | 2026-12-27 01:47:46Z / Dec 26 20:47 | 20:48:11 | `Saved/Screenshots/T008/beside_shopkeeper_dark_hero.png` | start_hero PASS (Dara, thief, id c1); place_view PASS; PIC PASS; END PASS. EXIT=0 |
| `mine_light_hero.png` (Ada, skin tone 0; the mine, after walking through the doorway) | blvhdgat0; `work/unreal_logs/test_t008_sw5_light_mine_20261227T015633Z.log`; script `Tests/t008_sw5_light_mine.py`; shots `work/unreal_logs/shots/test_t008_sw5_light_mine_20261227T015633Z/` | 2026-12-27 01:56:33Z / Dec 26 20:56 | (see that folder) | `Saved/Screenshots/T008/mine_light_hero.png` | start_hero PASS; go_down PASS (start TOWN, then DUNGEON); go_down PASS (walked into the mine); PIC PASS; END PASS. EXIT=0 |

All three pictures were taken after the 10:10 AM Eastern (Dec 25) giant-chest fix (temp note), so they are valid for judgment. Each run was started fresh (new level load, new hero). Pictures were viewed by me and sampled with Pillow (EXECUTED: pixel boxes; the box coordinates are in pixels of the 1280x720 frame).

Pixel averages (RGB, 0-255):

| Box (x,y)-(x,y) | Light town (Ada) | Dark town (Dara) | Light mine (Ada) |
|---|---|---|---|
| Hand knuckles (830,520)-(870,560) | (129,130,141) cool blue-grey | (67,60,60) brown-grey | (253,201,125) warm, bright |
| Hand back (880,540)-(920,570) | (97,93,96) | (67,58,55) | (231,156,82) warm orange |
| Blade box (790,300)-(800,380) | (66,90,125) | (66,90,125) | (236,186,125) |
| Shopkeeper face (625,355)-(650,385) | (146,130,130) warm | not sampled | not in frame |
| Shopkeeper arm (600,470)-(630,500) | (106,120,138) | not sampled | not in frame |

Notes on the measurements:
- The blade box gave identical numbers in the two town pictures. CORRECTED (sw-hand-6, from the analyst's PROPOSAL 2): the box (790,300)-(800,380) sits on the blade, not the background. The blade does measure blue (66,90,125); that blue is the light falling on the steel (the sky fill), not a bright edge line. The blade figures still do not show the edge line is gone, because the edge line was not picked out separately.
- The light town knuckles are the cool outlier: the same hand, in the same town light as the shopkeeper's warm face, reads cooler and bluer. The dark hero's hand is warm brown and reads right (viewed).
- The mine picture is over-bright and orange (torchlight). It is the dungeon rule (dim torchlit), not a town rule. The hand reads warm peach. Viewed, the hand is not white, so the cold-glove defect does not show in the dungeon.

Viewed pictures (my own judgment, not QA):
- Light town: the hero's hand is a cold white / blue-grey glove; the knife's edge has a pale bright line. The shopkeeper (blue dress, apron, red hair) and background look normal. The defect the style review named (P5, M5) is still visible.
- Dark town: the hand is warm brown and reads right.
- Light mine: the hand is warm peach under torchlight; the minimap, the "Debug Notes" lines (not judged, temp note a) and torches are visible.

# 5. Blade (step 3)

Roughness raised from 0.7 to 0.9 on metal and metal_edge; metallic kept at 0.0. The style review (M3) said the edge has a bright specular line. In picture 1 the edge still reads as a pale line. I did not measure the edge pixels directly. CORRECTED (sw-hand-6): the blade box does sit on the blade (see section 4 note); it reads blue, not pale. So the change is made and the look is NOT confirmed fixed. The honest state: "changed, not verified to remove the line".

# 6. Step 2: the gap that is NOT closed in code

The light hero's hand and the shopkeeper's face do not come out the same in town under the same light. The code now writes the hand's skin as `SkinBase * tone ratio` with no cap, which is the intended colour. The remaining cool look comes from what is on the hand, not from the factor:
1. The hand's skin is a flat factor on a plain white texture (`T_White_srgb`). The shopkeeper's is a painted texture. CORRECTED (sw-hand-6, from the analyst's PROPOSAL 2): a flat factor on a white texture DOES carry hue: the skin colour (0.7828, 0.5073, 0.3409) is the warm tone itself. What it cannot add is the painted variation (texture detail) of the shopkeeper's skin. The cool cast is not explained by the factor's hue; it is most likely the light (see sw-hand-6 report).
2. Possible (not isolated) contributors: hand roughness 0.8 against the shopkeeper's 0.9 (sky reflection on the specular); the hand's cast_shadow False. Neither was tested alone. (SIMULATED.)

Options for the Producer and the Systems Analyst (I did not pick one):
- (a) Give the hero's hand the body skin texture of the same skin tone. This is an asset and assembly decision (UV layout and texture ownership), not mine to invent. Needs the Asset Curator / World Designer.
- (b) One cheap code test: set the skin slot's roughness to 0.9 to match the shopkeeper, and take one more picture. This is a guess; it would cost one editor run.
- (c) Accept the cool look for now and report it.

# 7. Build and test logs (EXECUTED)

- `work/unreal_logs/build_20261227T020357Z.log`: this session's build, "Target is up to date", "Result: Succeeded", EXIT=0. (Taken as the current source being built: STATIC inference, since the builder rebuilds any newer source.)
- `work/unreal_logs/build_20261227T011806Z.log`: "Target is up to date", Succeeded, EXIT=0.
- `work/unreal_logs/build_20261227T000531Z.log`: compiled `DDViewArms.cpp`, Succeeded, EXIT=0.
- `work/unreal_logs/build_20261227T003205Z.log`: "Succeeded", but compiled 14 files and NOT `DDViewArms.cpp`. Not used as evidence for the blade or cap edit.
- Test logs with EXIT=0: `test_t008_sw5_light_town_20261227T012505Z.log`, `test_t008_sw5_dark_town_20261227T014746Z.log`, `test_t008_sw5_light_mine_20261227T015633Z.log`; step 1 read (bqxonield, EXIT=0; earlier runs boppy1rce, b8t67fk9p, bu3nx2pwm failed in the script and are not evidence).
- Editor log: each run showed only the existing "TSR 16-bit VALU is disabled on NVIDIA..." warning. The mine run also showed two new LogTemp warnings (see section 8).

NOT RUN:
- No test that the 0.9 roughness edit is in the running binary, beyond "Target is up to date" (the binary timestamp was not checked). The build log at 000531Z proves the file compiled once; the later edit is inferred.
- No roughness or texture experiment for the cool hand (options a-c).
- No picture of the blade edge up close.
- The shopkeeper's texture colour was not read (the `.uasset` is binary).
- No QA. Nothing is marked "tested".

# 8. Issues (owner in brackets)

1. Light and dark naming: confirmed by the run: "light" = Ada (thief, skin tone 0), "dark" = Dara (thief, skin tone 4). These are skin variants, not lighting. [Producer, to confirm]
2. Timestamps: each picture's start (UTC) and shot time (Eastern) are in section 4. The Producer asked for the times to be confirmed. [Producer]
3. "knife": the held model is `hand_wpn_knife`. The Producer's note said "knife" is right; a sword-length model is not held. [Producer, no action]
4. Hand texture decision (section 6, options a-c): a flat white hand texture against a painted shopkeeper texture. [Producer; Asset Curator / World Designer for option a; Systems Analyst to weigh]
5. The town's cast_shadow False on the hand is kept (deliberate first-person convention). If the Systems Analyst wants it changed, that is a separate decision. [Producer]
6. Blade edge: roughness changed to 0.9; the bright line is not confirmed gone; need a close picture of the edge or a measured edge pixel. [Producer; me on request]
7. The mine picture shows two NEW editor warnings: "DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)" and "DDEVENT minimap footprints overlap at 6,4 (smelter_hall, puzzle_controls_site)". These are not in my area. [World Designer, via Producer]
8. A background run (bv2upaaut) waited in the editor queue behind other agents' runs and was killed by its 600000 ms background limit before it started. It left no log and nothing to count. The dark picture comes from the rerun (b6c64dgi0). [me, closed]
9. A picture in `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T011810Z/` (manual_beside_shopkeeper_light_hero_20-19-25.png) was saved by my `unreal_shot.sh` call while another agent's test window was open. It is NOT my evidence and is not used here. [Producer: please mark it as another run's]
10. Shared files: none touched by this job.

FACT-FINDERS: Systems Analyst - The light hero's hand (flat white texture times a factor) still reads cool beside the shopkeeper's painted skin in the same town light, after the 0.96 cap was removed and the code writes the correct colour. Please weigh the three options in section 6 (give the hand the body skin texture, try roughness 0.9 on the skin, or accept) before anyone builds one. Evidence: section 2 table and section 4 pixel boxes.

# 9. Ledger

Ledger rows to look at: `agent_design/tests/run_ledger.csv`, label prefix `T008` (the sw5 runs and the step 1 read).

Stop: step 2 is not closed; the job waits for the Producer's choice on section 6. I did not start a second editor run while another agent's run was active.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-hand-5.md; Saved/Screenshots/T008/beside_shopkeeper_light_hero.png; Saved/Screenshots/T008/beside_shopkeeper_dark_hero.png; Saved/Screenshots/T008/mine_light_hero.png (project folder `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`); Saved/Screenshots/T008/T008_hand_read_results.txt; Tests/T008_hand_read.py, Tests/t008_sw5_light_town.py, Tests/t008_sw5_dark_town.py, Tests/t008_sw5_light_mine.py; Source/DelveDeeperTest/DDViewArms.cpp (edited: cap removed, blade roughness 0.9, SetSkinColour); logs under work/unreal_logs/ (section 7)
ISSUES: see section 8 (owners named there). Open for the Producer: option choice for the hand's skin texture (section 6); naming and timestamp confirmation; the two new minimap warnings for the World Designer.
