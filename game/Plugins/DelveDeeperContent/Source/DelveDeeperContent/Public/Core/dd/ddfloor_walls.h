// Wall spawner for the T003 room-and-hall shell (contracts sections 2, 3, 5, 6).
// Units: centimetres, world space.

#ifndef DDFLOOR_WALLS_H
#define DDFLOOR_WALLS_H

#include "CoreMinimal.h"
#include "dd/ddfloor_geom.h"

class UWorld;
class AActor;

// Returns true when every wall piece was spawned and attached to Owner.
// TownEntrance (nullable) is the town_entrance room rect; its -Y side is not built, as in the reference.
bool DDSpawnWalls(UWorld* World, AActor* Owner, const TArray<FDDRect>& Rooms, const TArray<FDDGap>& Gaps, const FDDRect* TownEntrance);

#endif // DDFLOOR_WALLS_H
