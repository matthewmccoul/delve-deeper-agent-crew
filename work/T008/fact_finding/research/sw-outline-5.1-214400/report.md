# Report: UE 5.8 skeletal Bounds (physics bodies or mesh bounds, pose-following?)

## Answer
Not settled. Official 5.8 docs confirm that skeletal bounds can come from the Physics Asset, and that a flag can turn that off. No source I opened says whether those bounds follow the animated pose. The cause of the 166 cm width is not found. The likely candidates are the imported/extended mesh bounds or physics bodies flagged "Consider for Bounds". That is inference only.

## Findings
- UE 5.8 (Experimental) Python API, SkeletalMeshComponent, read this session: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SkeletalMeshComponent
  - component_use_fixed_skel_bounds: "When true, skip using the physics asset etc. and always use the fixed bounds defined in the SkeletalMesh."
  - consider_all_bodies_for_bounds: when updating bounds from a PhysicsAsset, consider all BodySetups, not just those flagged with bConsiderForBounds.
  - The page does not say whether physics-asset bounds follow the pose. I read only the first 100,000 of about 167,000 characters.
- GetBounds, labelled UE 5.9 (not 5.8): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/USkeletalMesh/GetBounds
  - "Get the extended bounds of this mesh (imported bounds plus bounds extension)." Silent on pose and per-frame updates.
- Epic bug UE-313532, Epic forum thread, Aug 2025: https://forums.unrealengine.com/t/skinned-mesh-includecomponentlocationintobounds-incorrect-bounds/2656490
  - CalcBounds with bIncludeComponentLocationIntoBounds uses the wrong matrix, so bounds grow with distance from origin and with animation offset.
  - Epic's Euan_Carmichael shelved fix CL 44837682 and wrote "I can't guarantee that the final fix will be the same". The thread names no release, so whether it is in 5.8 is unknown. It matters only if that flag is on.
- Forum workaround, not official: "computing the bounds from the PhysicsAsset" via CalcAABB, reported by brifsttar, 1 Oct 2021, after ImportedBounds were "way bigger" than the actual mesh: https://forums.unrealengine.com/t/how-to-get-skeletal-mesh-in-game-bounds/405517
- Game code, /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoHUD.cpp (grep-confirmed line numbers):
  - Non-talker targets use visible mesh Bounds (DDVisibleMeshBounds, line 391), with fallback to the attach-parent actor (lines 494-497).
  - The talker box is built from bones, not Bounds (DDTalkerBodyBox, line 430).
  - The name DDFigureBoundsOf, cited by the sw-outline-5 reply at lines 427-437, is not in the current file. The 166 cm figure does not appear in the source.

## Where the notes disagreed or were wrong
- n1's headline says a 5.8 forum thread "confirms the physics asset is in play". That is wrong. The thread (devgamesunreal5, 17 Jun 2026, 5.8 oversized foot capsules on Mixamo) never mentions bounds, and has no Epic replies. Discarded.
- n2 says forum sources report bounds come from a "worst-case pose". No source I opened says this. Discarded.
- n2 says "the same user" suggested GetImportedBounds and then called it too large. The GetImportedBounds suggestion came from Enginuity (2020). The "too big" report came from brifsttar (2021). These are different posters.
- n3 and n2 disagree on pose-following. Neither is backed by an official 5.8 source. Left open.
- n4 agrees with the code grep.
- No team notes are missing: n1 to n4 are all present.

## Not found
- Any official 5.8 statement on whether Physics Asset bounds follow the pose, or whether GetBounds updates per frame.
- Any 5.8 release note on bounds. Whether UE-313532 shipped in 5.8.
- Which physics bodies have "Consider for Bounds" on, and whether hobb_PhysicsAsset is assigned to the figure.
- The source of the 166 cm figure.
- Not opened: the 2014 "Consider for Bounds" thread, the 4.26 BoundsScale page, the UE-73089 bug, and the "skeletal mesh disappearing" thread. These came from search snippets or older versions only.

## Unsure (my inference, no source states it)
- The 166 cm width probably comes from mesh bounds that include props, or from physics bodies set to count for bounds. The code comment says the figure's bounds take in props. That is unverified.
- A box built from the bone transforms each tick would follow the pose, but it would be a game-side approximation, not engine bounds.
