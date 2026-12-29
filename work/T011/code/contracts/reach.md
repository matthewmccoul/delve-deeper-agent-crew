T011 reach contract (v1, development-software-engineer). Game source: /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/

What the player sees: E works on a thing when you stand within 280 cm of the nearest side of its box (not its middle),
and the dot counts when it rests on the box (11 degrees of forgiveness kept). Torch holders keep the old rule (170 cm
from their anchor, old aim point). Walls still block.

## New free functions, declared in DDDemoInteractable.h (next to DDLookAimOf), defined in DDDemoInteractable.cpp

```cpp
// T011 reach: the box that counts for reaching and aiming at a thing. False when the thing has no solid box, or is a
// torch holder (they keep the old point rule).
bool DDReachBoxOf(AActor* Thing, FBox& OutBox);

// T011 reach: OutFlat = flat (XY) distance in cm from From to the nearest side of the reach box (0 inside its footprint);
// OutHeight = vertical gap from From.Z to the box's Z span (0 inside it). Without a reach box: Dist2D and |dZ| to
// Thing->GetActorLocation() (the old measure).
void DDReachGapOf(AActor* Thing, const FVector& From, float& OutFlat, float& OutHeight);

// T011 reach: true when the ray from Eye along unit Dir enters Box within MaxDist. OutHit = entry point (Eye itself
// when Eye is inside Box). Slab method; no engine helpers needed.
bool DDRayHitsBox(const FBox& Box, const FVector& Eye, const FVector& Dir, float MaxDist, FVector& OutHit);

// T011 reach: sight test from the viewer's camera to Point (instead of the aim point). Same rules as DDTargetInSight,
// plus: a hit on the thing's body component (see below) counts as seeing the thing.
bool DDPointInSight(UWorld* World, APawn* Viewer, AActor* Thing, const FVector& Point);
```

### DDReachBoxOf rules
1. If Thing is an ADDTorchHolder: return false.
2. Goal = DDSightTargetOf(Thing).
3. If Goal is an ADDTalker and Goal->GetRootComponent()->GetAttachParent() is non-null (the figure it hangs on):
   Box = AttachParent->Bounds.GetBox(). This is the figure's box, never the figure's owner actor's box (for town people
   the owner may be the whole layout).
4. Otherwise: Box = Goal->GetComponentsBoundingBox(false); if !DDSolidBox(Box) then Box = Goal->GetComponentsBoundingBox(true).
5. Return DDSolidBox(Box) (OutBox = Box).

### Body component (for DDPointInSight)
For an ADDTalker Goal with an attach parent: the attach parent component. A trace hit with Hit.GetComponent() == that
component counts as in sight. All existing DDTargetInSight acceptances stay (HitActor == Goal, attached to Goal, the
talker's own ADDSceneCreature ignored, DDSightPiece tags).

DDTargetInSight keeps its signature and becomes: DDLookAimOf(Goal) then DDPointInSight(World, Viewer, Target, Aim).

## Callers
- DDDemoCharacter.cpp UpdateFocusLook (piece B): reach, height, angle and sight from the box.
- DDDoors.cpp (line 240) and DDTraps.cpp (line 690) (piece A): reach from DDReachGapOf, constants 280 unchanged.
- UpdateFocusLegacy and GetLookAimPoint: unchanged.
