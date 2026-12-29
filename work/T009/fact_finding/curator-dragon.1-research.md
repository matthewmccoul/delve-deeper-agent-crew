What it means, from the Systems Analyst:
The report found one real bug, and I checked it myself (STATIC): the import script only looks for the word "fire" in slot and material names (`t009_dragon_import.py:74`), but the dragon's materials are called `flame` and `flame_core`. As written, the import will report "no fire slot found" and the fire will not be see-through. The fix is to add "flame" to the name check on line 74 before the Software Engineer runs the import. That costs one line and needs no further research.

The other question, whether the 1e-3 joint scale keeps the fire hidden during Idle, can't be answered by reading. No Epic source says, and forum posts disagree by version. The way to find out is to run the import with that one-line fix, look at the "T009 fire:" lines it prints, then play Idle in `walk_up_test`. Only if the fire shows should we turn to `HideBoneByName` or a separate fire mesh. Researching this further would cost more than one test run, and the lead's time matters more here.

NEED: more research on Interchange alphaMode or joint scale | Producer | No. One import run will answer it. The report's own test order (a)–(d) is the plan.

STATUS: done
OUTPUTS: none
ISSUES: Before the dragon is imported, the Software Engineer should add "flame" to the name check at `Tests/t009_dragon_import.py:74` (owner: Producer to route).

# Report: Unreal glTF import of the dragon (curator-dragon, Dec 29)

## Answer

Nobody has run this in Unreal 5.8. No Epic page we found says how the glTF importer handles skinned bind pose, joint scale, or alphaMode BLEND. Our own notes expect the following, but none of it is tested:

- **Fire hidden during Idle:** only if Unreal imports the scale channel that hides the flame. Unknown.
- **Fire see-through after the import script:** probably not. The script looks for the word "fire" in slot or material names, but our flame materials are named "flame" and "flame_core". So the fire slot is probably never found, and the see-through step is skipped.
- **Simplest fix for the second case:** add "flame" to the name check in the import script, re-run the import, and read the "T009 fire:" lines it prints. Renaming the materials in `dragon.py` would also work.

## Findings (with sources)

- The script looks only for "fire" in the slot name or material name: `Tests/t009_dragon_import.py:66-76`. It sets the fire material (opacity 0.35, translucent) only if a slot matches: lines 139-147. If none matches, it prints "no fire slot found" (line 142).
- Our flame materials are `flame` and `flame_core`: `work/T009/assets/dragon/dragon.py:33-34`, `dragon.mtl:37,43`. The fire node is called "Flame" (`dragon.py:92`). No "fire" name appears in the dragon assets. The .glb was not opened, so its slot names are unconfirmed.
- The script does not read the file's alphaMode: `t009_dragon_import.py:15-16`, n4 (which says it does not read alphaMode; I confirmed the line 15-17 constants, not the absence of a read).
- The fire starts at 2.0 s and is fully out at 3.85 s: `dragon.py:181`. This matches the producer's "waits 2 seconds."
- Our design hides the flame with a constant 1e-3 scale in the Idle, and the rest scale is 1 in the default "unreal" profile: `3d_model_pipeline/11_engine_notes.md:15-16`; `05_rigging.md:35`. The rest-scale 1e-3 is only in the older "gltf" profile: `02_modeling.md:54`. `11_engine_notes.md:16` says a viewer or Unreal preview with no animation shows hidden parts at full size.
- Interchange keeps a joint's scale, but it had a problem with micro-scale joints fixed by "Preserve Local Transform": `11_engine_notes.md:15, 23`. One user report, not Epic.
- Forum report (not Epic), UE 5.8.4, Dec 1 2026: skinned glTF gets Import Offset applied twice to the mesh and once to the bones. https://forums.unrealengine.com/t/interchange-gltf-skinned-mesh-gets-import-offset-applied-twice-bones-only-once/2875623
- Interchange glTF materials (UE 5.6 forum, Epic staff reply, not docs): Interchange builds its own opaque instance, so Unreal's translucent setting is lost. https://forums.unrealengine.com/t/ue5-6-interchange-gltf-how-interchangegltfpipeline-is-supposed-to-replace-customize-imported-materials/2597367
- Epic docs (UE 5.9 labels, no date) on blend modes and the glTF workflow say nothing on skins or alphaMode. https://dev.epicgames.com/documentation/en-us/unreal-engine/material-blend-modes-in-unreal-engine
- Fallbacks (Epic 5.9 API doc, not 5.8): `USkinnedMeshComponent::HideBoneByName` "enforces a scale of 0" for hidden bones. https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/USkinnedMeshComponent/HideBoneByName

## Where the notes disagreed

1. **Zero scale.** n3 presents HideBoneByName as a clean fallback (Epic doc). n2 reports a forum claim that zero scale is poorly supported in the physics path (snippet only). Our own notes avoid scale 0 entirely (`02_modeling.md:54`, NaN normals). Not resolved.
2. **Default blend mode.** n1 cites a third-party UE 5.7 guide saying BLEND maps to MI_Default_Blend (unverified). n2 cites the UE 5.6 staff reply saying Interchange uses an opaque default, and a snippet saying the default was Translucent in 5.4-5.5. These conflict and depend on version. Not resolved.
3. **Static GLB.** `08_clips.md:127` says the rest-scale hiding applies at build, so the static model shows the part hidden. That conflicts with the "unreal" profile in `05_rigging.md:35` (bind scale 1). The 08 note may predate the profile change. Not checked.

## Not found

- Any Epic statement on glTF skin bind pose, joint scale, or the alphaMode-to-material mapping for Interchange, in 5.8.
- Any report of a near-zero joint scale used to hide a mesh in Unreal.
- The glb's actual slot and material names. The .glb was not opened.
- Whether 0.35 alpha on baseColorFactor imports as Translucent in 5.8.
- The UE 5.8 release notes page was unreadable in n1.

## Unsure (our inference, not stated by any source)

- Unreal may read a 1e-3 joint scale as a real scale in the rest pose, and the Import Offset bug could shift the skinned fire relative to its joint. Test both.
- The Idle hides the fire only if the scale channel imports. The canary test in `3d_model_pipeline/engine_tests/unreal_canary/` (c5 for BLEND, plus scale-channel checks) is the planned way to settle this.
- Test order: (a) run the import with "flame" added to the match and read the printed lines; (b) check the imported material's blend mode in the editor; (c) play the Idle and check the fire is hidden; (d) only then consider HideBoneByName or a separate fire mesh.
