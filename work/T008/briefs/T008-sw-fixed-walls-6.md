piece: fixed-walls

The view of round 5 worked, and the eight speed tests are done (`work/T008/fact_finding/speed-tests-8.md`). Then the Producer packaged the game, and the Shipping build failed at 8:44 PM Eastern on one line of yours. Everything else that was compiled gave no error.

    DDFloorMapActor.cpp(1170,51): error C2440: '<function-style-cast>': cannot convert from 'initializer list' to 'FStaticMaterial'
    Mesh->GetStaticMaterials().Add(FStaticMaterial(UMaterial::GetDefaultMaterial(MD_Surface), SlotName, SlotName));

The cause: in the engine's `Classes/Engine/StaticMesh.h` (about line 492) the constructor's `InImportedMaterialSlotName` is there only in editor builds, so in a finished game the third argument is a material. The editor build can't show this.

Do this:
1. Build the slot with the first two arguments, and set `ImportedMaterialSlotName` only inside `#if WITH_EDITORONLY_DATA`. Check in the engine source that `BuildFromMeshDescriptions` finds the right material slot by its name in a build without the editor, so the walls keep their stone.
2. Read the rest of your new code from rounds 1 to 5 (`DDFloorMapActor.cpp/.h`, `ddfloor_*.cpp`, `DDPerfView.cpp/.h`, `DelveDeeperContent.Build.cs`) for anything else that exists only in the editor: members under `WITH_EDITOR` or `WITH_EDITORONLY_DATA`, editor-only modules, and calls that only work there. Mend what you find in your own new lines and list it. Change nothing else.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`. Add a "Round 6" section to `work/T008/software_report_sw-fixed-walls.md`. Build the editor target once. The Producer packages again when you report "built", and that is the Shipping proof. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
