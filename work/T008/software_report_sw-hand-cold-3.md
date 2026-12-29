version: 1
task: T008
piece: hands (sw-hand-cold-3)
author role: development-software-engineer
status: needs-revision
inputs read: work/T008/briefs/T008-sw-hand-cold-3.md; work/T008/fact_finding/sw-hand-cold-2.1-analyst.md; DDBodies.cpp; DDAssets.cpp; DDViewArms.cpp; DDGameStore_Play.cpp; Tests/t008_hand_sw3_test.py; Saved/Screenshots/T008/t008_hand_sw3_results.txt; work/unreal_logs/test_t008_hand_sw3_test_20261225T203811Z.log; Saved/Logs/DelveDeeperTest-backup-2026.12.25-20.39.06.log; work/unreal_logs/shots/test_t008_hand_sw3_test_20261225T203811Z/shot_15-38-37.png
evidence label: STATIC (code), EXECUTED (build and test logs, editor log), SIMULATED (the light mechanism). Visual judgements are by eye.

# 1. The difference (step 1)

- Townspeople (DDBodies.cpp ~89, 110): skin tint is the tone ratio only, written with no dim, on skeletal meshes. Tone 4 ratio (0.397, 0.324, 0.243).
- Hand (DDViewArms.cpp TintPart): the same tone ratio, but the skin slot is also multiplied by HandBrightness 0.45 on every slot. Under the blue town light that dim reads greyer and bluer (SIMULATED).

# 2. The change (step 2, town only)

File: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDViewArms.cpp`, `TintPart` (~309–322).
- In TownLevel the skin slot is written with dim 1.0. The mine keeps 0.45 on skin.
- Sleeve and the other slots keep 0.45 everywhere.
- The town test uses the map name (`GetMapName().Contains("TownLevel")`), because `ADDDemoGameMode::IsTownWorld` is private. I did not edit `DDDemoGameMode.h`.
- Added log field `skin_dim=` and `town=` to `DDEVENT hand_tint`.

## Build
- First attempt failed: `build_20261225T190124Z.log`, C2248 on `IsTownWorld`, EXIT=6. Fixed with the map-name check and no include.
- `build_20261225T194822Z.log`: Succeeded, EXIT=0, "Target is up to date", 0 actions. The editor log shows the new code is live (see below).

## Test (one run)
- `unreal_test.sh t008_hand_sw3_test.py`, run `test_t008_hand_sw3_test_20261225T203811Z`: EXIT=0, 7 of 7 rows PASS (`Saved/Screenshots/T008/t008_hand_sw3_results.txt`).
- Pictures: `Saved/Screenshots/T008/beside_shopkeeper_dark_hero.png` (Dara, skin tone 4), `beside_shopkeeper_light_hero.png` (Ada, tone 0), `mine_light_hero.png`.

# 3. Looking at the pictures (by eye)

- **Light hero (Ada, tone 0), beside shopkeeper:** hand is pale, cool-white and bright. It is no longer blue-grey, but it still reads as a bright pale glove rather than matching the shopkeeper's warm beige. Not clean.
- **Dark hero (Dara, tone 4), beside shopkeeper:** hand is light beige-grey, not dark brown. The window shot `shot_15-38-37.png` (taken 20:38:37 UTC, during Dara's stretch, before Ada started) shows the same light tan hand. **This is wrong for tone 4 and is not explained.**
- **Mine (Ada), torchlit:** hand is warm beige-orange under the torch. Not worse than before by eye. The mine's log lines were read earlier in the session but are not re-checked here (see NOT RUN).

# 4. Log evidence

- Dara's writes, `Saved/Logs/DelveDeeperTest-backup-2026.12.25-20.39.06.log` lines 2141–2233, 20:38:33–34 UTC: `skin_write=(0.397 0.324 0.243) cloth_write=(0.450 0.450 0.450) dim=0.450 skin_dim=1.000 town=1` on DDRightHand and DDLeftHand. EXECUTED.
- `start_hero Dara | PASS` at line 2235 (20:38:35). Ada's writes, `skin_write=(1.105 1.214 1.300) ... skin_dim=1.000 town=1` from line 2240 (20:38:40). EXECUTED.
- So the code wrote the right values for the dark hero before its picture, and the picture does not show them. The write reaches the MID, but the visible colour does not follow it.
- Side observation (STATIC): `names_before` grows each refresh (`MID_skin_0` … `MID_skin_10`). TintPart creates new material instances on every refresh instead of reusing them. Not the cause of the look, but worth fixing.
- `python3 -I orchestration/editor_log.py`: one new line, `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` Unrelated driver notice. No new errors.

# 5. Why I stopped (one change allowed, not used)

The brief says change once more if the hand still looks like a glove. I did not, because:
- The light hero's hand is now bright and pale, not blue-grey. The dark hero's hand is wrong in a way that more tinting will not fix on evidence I have.
- Which parameter the visible hand skin multiplies (BaseColorFactor on the instance, or a texture times a different parameter, or a specular or shininess term) lives in the hand material asset. I cannot read the .uasset from code. A blind change would be a guess.

# 6. Mis-filed pictures (my error)

Two early `unreal_shot.sh sw3_check` pictures landed in another run's folder:
- `work/unreal_logs/shots/test_t008_rest_test_20261225T185658Z/manual_sw3_check_13-58-14.png`
- `work/unreal_logs/shots/test_t008_rest_test_20261225T185658Z/manual_sw3_check_13-58-19.png`

They were taken on the old DLL and are not evidence. I did not move them, because that is another run's record. The Producer should decide.

# 7. NOT RUN

- No specular or shininess check of the hand material (no asset reading).
- No light-only town test (needs Producer and developer agreement).
- The mine's `town=0` log lines were not re-checked in this session; mine is judged by eye only.
- No checks of other agents' runs.
- Nothing here is tested. QA tests.

# 8. Files

- Changed: `DelveDeeperTest/Source/DelveDeeperTest/DDViewArms.cpp`
- Test: `DelveDeeperTest/Tests/t008_hand_sw3_test.py` (created earlier)
- Results: `DelveDeeperTest/Saved/Screenshots/T008/t008_hand_sw3_results.txt`
- Pictures: `DelveDeeperTest/Saved/Screenshots/T008/beside_shopkeeper_dark_hero.png`, `beside_shopkeeper_light_hero.png`, `mine_light_hero.png`
- Build logs: `work/unreal_logs/build_20261225T190124Z.log` (failed), `work/unreal_logs/build_20261225T194822Z.log` (succeeded)
- Run log: `work/unreal_logs/test_t008_hand_sw3_test_20261225T203811Z.log`
- Editor log backup: `DelveDeeperTest/Saved/Logs/DelveDeeperTest-backup-2026.12.25-20.39.06.log`

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-hand-cold-3.md; DelveDeeperTest/Source/DelveDeeperTest/DDViewArms.cpp; DelveDeeperTest/Tests/t008_hand_sw3_test.py; DelveDeeperTest/Saved/Screenshots/T008/beside_shopkeeper_dark_hero.png; DelveDeeperTest/Saved/Screenshots/T008/beside_shopkeeper_light_hero.png; DelveDeeperTest/Saved/Screenshots/T008/mine_light_hero.png
ISSUES:
- Dark-skin hand (tone 4) written as (0.397 0.324 0.243) but shows light beige-grey in the picture. Owner: Software Engineer, with the developer to read the hand material (which parameter the visible skin uses).
- Light-skin hand is now pale and bright, not blue-grey, but still reads as a pale glove. Owner: Producer, to judge after the dark-skin question is settled.
- `IsTownWorld` is private in `DDDemoGameMode.h`; cleaner to make it public. Owner: development team.
- TintPart creates new material instances on every refresh (`MID_skin_N` keeps growing). Owner: Software Engineer.
- Two mis-filed pictures in `work/unreal_logs/shots/test_t008_rest_test_20261225T185658Z/`. Owner: Producer.
- FACT-FINDERS: Systems Analyst - Dara's hand (skin tone 4) is written correctly but renders light beige-grey in town. Need to know which material parameter the visible hand skin multiplies (BaseColorFactor, a texture times another parameter, or a specular term), and whether the hand's specular or shininess is driving the pale look. Why it matters: the brief's next change depends on it, and we cannot read the .uasset from code.
- FACT-FINDERS: Development Systems Analyst - should the hand match town daylight, or is the blue cast intended? Was the 0.45 dim meant to stop blown highlights? Both decide the target look and need a developer's answer before any further change.
- FACT-FINDERS: Critical Thinking Pipeline - a light-only town test (town light with no hand change) would touch the whole town's look. It needs the Producer and developer to agree before anyone runs it.
