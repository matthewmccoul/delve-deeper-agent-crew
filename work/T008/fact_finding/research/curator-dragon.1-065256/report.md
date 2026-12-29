# Report: will UE 5.8's glTF importer keep the dragon fire's three properties?

## Answer

Unknown. No source we could read tests Unreal Engine 5.8 with any of the three: a 0.001 node scale in the rest pose, keyed scale-up on a joint, or a BLEND material at 0.35 opacity. Nothing official says how the importer handles them. Our own guide claims an end-to-end test, but only with a validator and three.js, not Unreal. Treat all three as untested.

## Findings and sources

- **Our guide's default export avoids the 0.001 rest pose.** With the default `profile="unreal"`, every node's bind scale stays at 1, and hidden parts are hidden by scale channels in the animation. The `gltf` profile writes node scale = rest_scale. (`agent_design/3d_model_pipeline/05_rigging.md:35`.) The modeling step still says to set the flame leaf's `rest_scale` to 1e-3 (`02_modeling.md:54`), so the guide disagrees with itself on this point.
- **A user report on micro-scale joints.** After Interchange import, micro-scale joints misbehaved; "Preserve Local Transform" fixed it for that user. One report, not verified (`11_engine_notes.md:15`, and the setting suggestion at `11_engine_notes.md:23`).
- **Preview risk.** With no animation assigned, Unreal's skeletal preview would show a hidden part at full size (`11_engine_notes.md:16`, our inference).
- **Keyed scale.** The guide says the fire-breath clip was "tested end to end" (`08_clips.md:69`), but the checks were the validator and three.js. A forum thread on UE 5.5 and earlier reports animation importing as one frame when each bone has two nodes (`https://forums.unrealengine.com/t/gltf-animation-is-not-being-imported-correctly/2296067`). I saw the search snippet only; this is not a 5.8 result.
- **Opacity goes to a sidecar, not the glTF.** The guide puts animated opacity in `<name>_rigged_opacity.json` (`08_clips.md:136`, `11_engine_notes.md:26`). The stated reason is that the KHR_animation_pointer channels have no target node, and Epic said in 2025 they were not working on that extension (`11_engine_notes.md:17`). Our handoff file says the sidecar "has no Unreal import path yet" (`engine_tests/unreal_canary/HANDOFF_FOR_LOCAL_AGENT.md:63`). This matters for the brief's fire, which fades to 35% during the clip (`work/T008/briefs/T008-curator-dragon.md`, line 9).
- **Curator's own reply.** The curator log says the flame is hidden by scale 0.001 and grows only during the clip, and lists "Whether it imports into Unreal" as not tested (`agent_design/tests/logs/T008-curator-dragon__20261228T113819Z.json`, found by grep; I did not read the full reply).
- **Forum reports on 5.8 (snippets only, not read in full).** Skinned glTF may split into several skeletal meshes, a regression reported on 5.8.0 and 5.8.1 (`https://forums.unrealengine.com/t/ue-5-8-gltf-skinned-gltf-splits-into-several-skeletal-meshes-the-shipped-gltf-pipeline-preset-ships-do-not-combine-regression-from-5-7/2740512`). Import offset is reportedly applied twice to skinned meshes in 5.8.4 (`https://forums.unrealengine.com/t/interchange-gltf-skinned-mesh-gets-import-offset-applied-twice-bones-only-once/2875623`). Neither reports the three properties.
- **Official docs.** The Epic glTF import page covers the import workflow only, not node scale, animation keys or blend modes (`https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-gltf-files-into-unreal-engine`). The 5.8 release notes returned no text to the researchers.

## Where the notes disagreed

- **Source of the BLEND rule.** One note cites a third-party guide (`https://timeless-tower.github.io/blender-interchange-docs/Material%20Import`) that says BLEND uses alpha. Another note cites our own guide, `11_engine_notes.md:18`, as "third-party". Our guide's own rule is at `08_clips.md:136`: a material translucent at bind or in any clip is `alphaMode BLEND`. I did not find `11_engine_notes.md:18` in my searches, so I cannot confirm its wording.
- **Why opacity is a sidecar.** One note says Unreal "does not read glTF opacity animation". The guide only says an importer "may mishandle node-less channels" (`11_engine_notes.md:17`). The first claim is stronger than the source supports.
- **Separate fire mesh.** One note suggests importing the fire as its own mesh. The brief requires the fire to be part of the model and the `FireBreath` clip, so that option conflicts with the brief.

## Not found

- Any UE 5.8 test, log or screenshot of the three properties.
- Any statement, official or community, on 0.001 node scale in a rest pose, or on keyed scale-up on a joint, in 5.8.
- Any 5.8 statement on BLEND at 0.35 opacity.
- The game source: one note says no glTF or Flame handling exists in `DelveDeeperTest/Source`. I did not check this myself.
- The `dragon.glb` file itself. I did not check which profile produced it.

## Unsure (my conclusions, not stated by any source)

- The 0.001 rest-pose node is only produced by the `gltf` profile. The default profile does not produce it, so the brief's exact condition depends on which profile is used.
- Keyed scale-up is the most likely of the three to work. It is the path the guide uses for the hidden puffs and the one the canary test was built to check (`engine_tests/unreal_canary/LOCAL_SESSION_INSTRUCTIONS.md:60`).
- The 35% fade is the biggest open risk. In the default profile it lives in a sidecar that Unreal has no path to import yet.
- Next step: run the existing canary files (c4a, c4b, c6a, c6b) through the 5.8 importer, one setting at a time, as the guide's own instructions ask.
