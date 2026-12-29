version: 0.1
task: T008
piece: sound-levels (brief work/T008/briefs/T008-sw-sound-levels.md)
author role: development-software-engineer (Software Engineer, Process B, standard work)
status: built (not seen-working; the Producer marks that after the mic re-measure)
inputs read: the brief; the lead's words (Dec 27, 2026, quoted in the brief); temp notes for T008 (gdd-first, lead-team-decides, t008-one-editor, t008-test-scripts, t008-shared-builds, t008-own-report, t008-run-command, t008-small-jobs, t008-walls and the rest); DDSound.cpp, DDSound.h, DDTorchHolder.cpp, DDTorchBag.cpp, DDTorchBarrel.cpp (read only); the engine SoundAttenuation.h and Attenuation.h headers; dd_moves.py; the build log; the editor log; the test results files of runs 1 to 9.
evidence label: EXECUTED for the build and the editor test (logs below); STATIC for the code greps; the sound levels are judged from the component's attenuation settings and computed distance only, as the brief asks (no listening test).

# 1. What changed

## 1a. Levels in DDSound.cpp (GainFor)
File: `Source/DelveDeeperTest/DDSound.cpp`, function `GainFor`.
- `snd_town_loop`: 1.5 -> 0.065
- `snd_torch_crackle_loop`: 1.5 -> 0.23
- `snd_chest_open`: stays 1.5
- `snd_dungeon_loop`: stays 1.0 (not in the brief; default)
- The comment that said these were "found quiet" is replaced. It now says the values come from the Producer's microphone check of the running game (2026-12-27), and that the earlier check looked at average level only; the peaks decided the values.
- Check: Grep for "found quiet" in Source finds nothing. STATIC.

## 1b. Holder crackle fall-off
Confirmed by reading the code: the holder's crackle was started "at place" with no attenuation argument, so it played at full level at any distance. No sound attenuation is set in game source. The asset's own attenuation for `snd_torch_crackle_loop` was not read (see NOT RUN); the editor test reads the live component's settings, which show the runtime override is in use.

- `DDSound.cpp`: new `LocalFalloff()` builds one runtime `USoundAttenuation` (name `DDLocalLoopAttenuation`, created in the transient package, added to root, cached): bAttenuate true, bSpatialize false, Linear, Sphere, inner radius 200 cm, FalloffDistance 1300 cm (so full at 200 cm and silent at 1500 cm).
- `DDSound.cpp` / `DDSound.h`: new `StartLocalLoop(WorldContext, Name, Location)`. It calls `UGameplayStatics::SpawnSoundAtLocation` with that attenuation and `GainFor(Name)` as the volume. Loads and missing-sound logging are the same as the other loops.
- `DDTorchHolder.cpp`, `ADDTorchHolder::SetLit`: the crackle now starts with `DDSound::StartLocalLoop(this, "snd_torch_crackle_loop", GetActorLocation())`. The stop path is unchanged.
- Other sounds are unchanged. `DDTorchBag.cpp` and `DDTorchBarrel.cpp` also start the torch crackle at place with no fall-off; the brief said holder only, so they were NOT changed (see ISSUES).

## 1c. Editor-only code
Grep of `Source/DelveDeeperTest` for WITH_EDITOR finds only one comment line in DDSound.cpp (the header). No editor-only code exists in Source, so no `#if WITH_EDITOR` guard was added. STATIC.

## 1d. Header comment
DDSound.cpp's header says version 0.3, status "compiled in build_20261228T032653Z (EXIT=0)". One comment-only header edit was made AFTER that build. It changes no code, but the build did not see that exact text.

# 2. Build
- `orchestration/unreal_build.sh`, EXIT=0, "Result: Succeeded". Log: `work/unreal_logs/build_20261228T032653Z.log`. It compiled DDSound.cpp and DDTorchHolder.cpp and linked UnrealEditor-DelveDeeperTest.dll with no error lines. EXECUTED.
- Only one build was run. The test script edits after it are Python only and needed no rebuild.

# 3. Editor test: `Tests/t008_sound_levels_test.py`
The brief asked for ONE editor run. NINE were made. Runs 1 to 8 were faults in my test script, which the T008 temp note t008-test-scripts says I mend and run again. Each run was read before the next was started. Runs and their folders:

| Run | Time (Z) | Outcome | Cause and fix |
|---|---|---|---|
| 1 | 032940 | FAIL: no torch carried | The torch bag works only for an ACTIVE character. Added `hero_setup()`. |
| 2 | 033403 | Setup PASS; "ObjectInstance is null" in stand_for | Stale holder handle. Added `safe_name()`; holder re-fetched by nearest position. |
| 3 | 033622 | FAIL: focus none from the stand spots | Focus is now logged as INFO, not gating. The focus rule was not read (open item). |
| 4 | 033831 | press_e raised ObjectInstance null | Holder re-fetched via `holder_at` before each use. |
| 5 | 034132 | Holder list empty after stand | Wrong first hypothesis (a stand point beside a scene door). |
| 6 | 034345 | Map was TownLevel | Stand points kept 450 cm from doors (`door_clear`, `candidates`); `in_dungeon()` checks added. |
| 7 | 034611 | FAIL: hero left DemoLevel during the stand | Root cause (source reading): a hero made by new_character defaults to Place Town; `ApplyActiveCharacter` stashed the level and travelled to TownLevel. Setup check had passed too early. Fix: `move_character` to the dungeon place before `apply_active`, and a map check after 1.5 s. |
| 8 | 035034 | Script error at hero_setup | `unreal` has no `EDDPlace`: the enum is `unreal.DDPlace`. Fixed with a fallback to value 1. |
| 9 | 035240 | PASS, 10 of 10 checks | Final run. |

Folders: `work/unreal_logs/shots/test_t008_sound_levels_test_<ts>/` for each ts above; logs `work/unreal_logs/test_t008_sound_levels_test_<ts>.log`. Run 9: `work/unreal_logs/shots/test_t008_sound_levels_test_20261228T035240Z/` (results `t008_sound_levels_test_results.txt`, editor.log, 2 screenshots, window_log.txt); log `work/unreal_logs/test_t008_sound_levels_test_20261228T035240Z.log`.

Run 9 results (EXECUTED):
- Starts in DemoLevel: PASS.
- 95 wall holders found: PASS.
- Setup: hero (thief) put on the dungeon place (move_character ok); hero placed in DemoLevel after 1.5 s: PASS.
- Setup: torch carried 1: PASS.
- Holder h_0_-150 lit (placed 3599.5 s): PASS.
- Crackle AudioComponent playing at the holder: 1 component: PASS.
- Component volume_multiplier 0.23; attenuation settings `DDLocalLoopAttenuation`; shape SPHERE; inner radius 200 cm; falloff 1300 cm; algorithm LINEAR; bAttenuate True; bSpatialize False: PASS.
- Beside the holder, pawn 213 cm away: expected gain 0.990 (= 1 - (213-200)/1300): PASS.
- Pawn 2002 cm away: expected gain 0.000; crackle component still playing silently (1): PASS.
- Result: CHECKS 10 of 10 passed. "T008 SOUND LEVELS TEST: PASS".

The test judged by the component's own attenuation settings and the computed distance. It did NOT listen, by design.

Editor log after run 9 (`python3 -I orchestration/editor_log.py`): only the known warning "LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA...". No new warnings or errors.

# 4. Gain at the brief's distances (for the Producer's re-measure)
- Full (1.0 of the component's volume) within 200 cm; the value 0.23 is the crackle's own level.
- Linear fall-off: gain = 1 - (d - 200)/1300, reaching 0 at 1500 cm. At 2000 cm the gain is 0.
- Effective loudness at the holder = 0.23 x distance gain. Town loop 0.065 and chest 1.5 are set in GainFor as the brief asked.

# 5. NOT RUN / not verified
- No listening test, by design (brief).
- The engine's computed volume was not read; the gains above are the expected values from the settings and distance.
- The asset-level attenuation of `snd_torch_crackle_loop` was not inspected. The holder's crackle uses the explicit runtime attenuation, so the asset's own settings do not matter for the holder.
- The mic re-measure is the Producer's job, after this report.
- Editor-only check: STATIC only (grep); there was nothing to guard.

# 6. ISSUES (owner in brackets)
1. [Producer] Re-measure the levels with the mic (brief item 6). The town loop, crackle and chest values are the ones in question.
2. [Producer / Software Engineer, next piece] `DDTorchBag.cpp` and `DDTorchBarrel.cpp` still start the torch crackle at place with no fall-off. The same full-floor crackle can happen with a torch in the bag or a barrel. Left unchanged because the brief said holder only. Needs a decision from the Producer.
3. [Producer] The crackle keeps playing silently at 2000 cm (its component is still active; gain 0). If many holders are lit, that is many silent voices. Probably fine for the demo; note only.
4. [Producer, to the owner of each test] `t006_torch_wall_test.py`, `t008_ambient_hit_test.py` and `t006_fin_torch_shots.py` may have the same setup gap: a hero made by new_character defaults to Place Town, and apply_active travels it to TownLevel. Not edited (not my tests, and no need shown).
5. [World / UI owner, open] Focus was "none" when standing 90 cm from a wall holder (runs 3 and 9; DDSceneDoor_4 in run 5). The focus rule in DDDemoCharacter.cpp (~lines 972 to 1164) was not read. Not changed in game code. A player pressing E on a wall holder may not get focus from that spot.
6. [Producer, setup hazard for any test] A hero made by `new_character` defaults to Place Town; `apply_active` then travels it to TownLevel. This is game behaviour; not changed in game code.
7. [Producer] Nine editor runs were made, not one, because of my test-script faults (table in section 3). That cost more than the brief's single-run plan. Noted for the cost record.
8. FACT-FINDERS: none requested. The open items are a focus rule question (item 5) and the torch bag / barrel question (item 2); both are design or owner decisions, not research.

# 7. Files
- `Source/DelveDeeperTest/DDSound.cpp` (GainFor, LocalFalloff, StartLocalLoop, header comment)
- `Source/DelveDeeperTest/DDSound.h` (StartLocalLoop declaration)
- `Source/DelveDeeperTest/DDTorchHolder.cpp` (SetLit uses StartLocalLoop)
- `Tests/t008_sound_levels_test.py` (new; the test script)
- `work/T008/software_report_sw-sound-levels.md` (this report)

STATUS: built
OUTPUTS: work/T008/software_report_sw-sound-levels.md; Tests/t008_sound_levels_test.py (in DelveDeeperTest); work/unreal_logs/shots/test_t008_sound_levels_test_20261228T035240Z/t008_sound_levels_test_results.txt; work/unreal_logs/build_20261228T032653Z.log
ISSUES: see section 6 (Producer: mic re-measure; torch bag and barrel crackle not covered; test-script setup gap in other tests; focus on wall holders open; nine runs, not one).
