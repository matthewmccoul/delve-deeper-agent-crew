// T004 door part B (PROPOSAL, NOT RUN - Unreal missing until the build runs).
// Door kinds, door sizes, and the spawn helper for the floor's doors (one per hall).
#pragma once

#include "CoreMinimal.h"

class UWorld;
class AActor;
class ADDFloorDoor;

namespace dd_doors
{
// Door kinds from the map's "door" field. Any other text is read as plain.
enum class EKind : uint8
{
    Plain,
    Secret,
    Locked,
    Stuck
};

inline EKind KindFromText(const FString& Text)
{
    if (Text == TEXT("secret"))
    {
        return EKind::Secret;
    }
    if (Text == TEXT("locked"))
    {
        return EKind::Locked;
    }
    if (Text == TEXT("stuck"))
    {
        return EKind::Stuck;
    }
    return EKind::Plain;
}

// Door sizes in centimetres. The walls' opening is 200 wide (across the hall) and DOOR_HEIGHT tall above the floor.
constexpr double DOOR_WIDTH = 200.0;
constexpr double DOOR_THICKNESS = 15.0;
constexpr double DOOR_HEIGHT = 200.0;
// Same value as SLAB_TOP_Z in ddfloor_geom.h: the door stands on the floor top.
constexpr double DOOR_FLOOR_TOP_Z = 10.0;
// Slide time for open or close, in seconds; the slide eases in and out.
constexpr double DOOR_SLIDE_SECONDS = 0.7;
}

// Spawns the door for one hall. Centre: the hall centre (any Z). bWalkAlongX: the hall is short in X, so the walk runs along X.
// The door is attached to Owner (the floor actor) and tagged DDType:door, DDDoor:<DoorType>, DDId:<Id>.
ADDFloorDoor* DDSpawnFloorDoor(UWorld* World, AActor* Owner, const FVector& Centre, bool bWalkAlongX,
                               const FString& Id, const FString& DoorType);
