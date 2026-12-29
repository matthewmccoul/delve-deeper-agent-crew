# Report: how the 35% fire opacity is driven in UE 5.8, and is there a canary?

## Answer

Nothing in our files or the official docs shows the 35% being driven by a float curve, a sequence track, or the sidecar JSON in UE 5.8. Our own import script sets the fire material instance's Opacity parameter to 0.35 once, at import, as a static default. The sidecar route is a design idea that is "not tested in Unreal" and, per our handoff note, "has no Unreal import path yet." No canary for opacity has been run. The 12:15 UTC test run explicitly does not read opacity.

## Notes check

All four notes (n1.md to n4.md) are present. None is missing.

## Findings, with sources

- The import script made the fire material "translucent, Opacity parameter default 0.35" and set fire slots 7 and 8 "at 35% opacity" at import. Result: PASS. Source: `work/unreal_logs/shots/test_t008_dragon_import_20261228T115537Z/t008_dragon_import_result.txt`, lines 3–5 (I read this myself). The import log lists no sidecar read.
- The 12:15 UTC test does not read opacity: "not read by this test: the fire picture is the only evidence for 35 percent." Source: `work/unreal_logs/shots/test_t008_dragon_test_20261228T121534Z/t008_dragon_test_results.txt`, line 14 (read myself). Fire timing was also off: picture at 4.55 s against a 2.6 s target (line 12).
- The sidecar is `<name>_rigged_opacity.json`, holding per-clip alpha curves. It is the default for the unreal profile. Source: `agent_design/3d_model_pipeline/05_rigging.md` line 35; `11_engine_notes.md` line 26 ("Not tested in Unreal").
- Export rule: translucent materials become `alphaMode BLEND`, and animated opacity goes to the sidecar because "Unreal's importer does not read glTF opacity animation." Source: `08_clips.md` lines 136–137. The stated reason is an assumption; the note says no engine was tested.
- Handoff: "Opacity sidecar JSON has no Unreal import path yet." Source: `agent_design/3d_model_pipeline/engine_tests/unreal_canary/HANDOFF_FOR_LOCAL_AGENT.md` line 63. This was seen by grep only; the file was not read in full.
- Official Epic docs, labelled "UE 5.9" (not 5.8): Sequencer Material Parameter tracks can key a scalar parameter; Animation Curves drive a scalar parameter when the curve name matches and the type is Material; Instanced Materials say constants are "only calculated prior to runtime," and a runtime MID needs a Scalar Parameter. Sources: n1 and n3 cite these URLs (`dev.epicgames.com/documentation/...animate-materials-in-unreal-engine-cinematic`, `...animation-curves-in-unreal-engine`, `...instanced-materials-in-unreal-engine`). I did not open them myself.
- Official glTF exporter docs: opacity shares a texture slot with Base Color, and arbitrary material expressions are not supported (n2; URL `dev.epicgames.com/documentation/unreal-engine/how-the-gltf-exporter-handles-unreal-engine-content`). Not opened by me.

## Where the notes disagreed

- n1–n3 treat the question as a choice of driver (Sequencer track, Animation Curve, MID, Material Parameter Collection). n4 instead found that the 35% is a static import default and that the sidecar path is "probably not exercised in the current build." I checked n4's key claim against the import result file and it holds. n4's "probably not exercised" is its own inference.
- n2 says Masked blend mode would hard-cut the 35% value. n1 and n3 do not address blend mode. Our files only say "translucent." Blend mode is unverified.
- n4 reports it went over the 12-call limit (about 14 calls). This report used 10 calls.

## Thrown out

- n1's 5.3 forum report on Sequencer recording (seen only in a search snippet).
- n2's forum claim that an Epic staffer declined animation-pointer support (forum, not verified).
- n2's Dec 2026 forum thread on dithered masks, and the 2020 forum and UE-12322 notes on Material Parameter Collections in packaged builds (not opened).
- n3's MID setter details (its reference page returned no text).

## Not found

- Any UE 5.8 release-note or doc text on glTF opacity, Sequencer, or Interchange. n1 and n3 found the docs labelled 5.9 only.
- Any UE 5.8 log showing a float curve, sequence track, or sidecar being read.
- Any opacity canary result. The canary pack (`engine_tests/unreal_canary/`) exists, but its session instructions (`LOCAL_SESSION_INSTRUCTIONS.md`, line 60 or 62) were not read in full by any note or by me. The only opacity-related item is c5_static_translucent_material ("ball 40% see-through"), which tests a static alpha, not a driven one.
- The Unreal import script (`Tests/t008_dragon_import.py`) was not found.
- Game source: n4 found no dragon or fire opacity code. I did not check this.

## Unsure (my conclusions, not stated by any source)

- Whether the 0.35 MI default renders as 35% see-through depends on blend mode and wiring to the opacity output. Nothing in our files confirms either.
- A canary would set the scalar to 0, 0.35 and 1 in a test scene, read it back, and check the rendered alpha. This is a suggestion only; no source describes it.
- The brief should ask for a read-back of the material's Opacity value and a picture of the fire, because the current test does neither.
