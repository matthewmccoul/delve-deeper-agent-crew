// Floor slab and ceiling spawner for the T003 room-and-hall shell (contracts sections 2 and 11).
// Units: centimetres, world space.

#ifndef DDFLOOR_FLOORS_H
#define DDFLOOR_FLOORS_H

#include "CoreMinimal.h"
#include "dd/ddfloor_geom.h"

class UWorld;
class AActor;

// Returns true when every floor and ceiling piece was spawned and attached to Owner.
bool DDSpawnFloorSlabs(UWorld* World, AActor* Owner, const TArray<FDDRect>& Floors, const TArray<FDDRect>& Ceilings);

#endif // DDFLOOR_FLOORS_H
