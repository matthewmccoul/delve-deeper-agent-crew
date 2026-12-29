// Torch spawner for the room-and-hall shell (reference DDDemoDirector.cpp AddTorch and Pillars, lines 1044-1161).

#ifndef DDFLOOR_TORCHES_H
#define DDFLOOR_TORCHES_H

#include "CoreMinimal.h"
#include "dd/ddfloor_geom.h"

class UWorld;
class AActor;
class UPointLightComponent;
class UMaterialInstanceDynamic;
class USceneComponent;

// One torch's live parts, kept so the floor actor can flicker it each frame (reference FTorch, DDDemoDirector.h 132-153).
struct FDDTorchFlicker
{
	TWeakObjectPtr<UPointLightComponent> Light;
	TWeakObjectPtr<UMaterialInstanceDynamic> Glow;
	TWeakObjectPtr<USceneComponent> GlowMesh;
	float BaseIntensity = 0.6f;
	float Phase = 0.0f;   // TorchCount * 1.37 at spawn (reference AddTorch)
};

// Spawns two torches per face of every room, slid clear of gap openings. OutTorches counts torches (one holder with
// shaft, head and flame each); OutLights counts point lights; OutFlicker gets one record per torch for the per-frame flicker.
// TownEntrance, when set, is the room whose -Y side is not built (reference rule).
// Returns true when every torch piece was spawned and attached to Owner.
bool DDSpawnTorches(UWorld* World, AActor* Owner, const TArray<FDDRect>& Rooms, const TArray<FDDGap>& Gaps,
	const FDDRect* TownEntrance, int32& OutTorches, int32& OutLights, TArray<FDDTorchFlicker>& OutFlicker);

// T006 holder place: where an empty wall holder stands. Location is the foot of the wall plate on the wall face (as a
// torch's origin); Yaw is the same yaw SpawnTorch gives a torch on that face. Id is h_<x>_<y>, whole centimetres.
struct FDDTorchPlace
{
	FString Id;
	FVector Location = FVector::ZeroVector;
	float Yaw = 0.0f;
};

// T006 holders: finds where empty wall holders go, using the same lit-torch faces as DDSpawnTorches. LitRooms is the list
// DDSpawnTorches gets; DarkRooms are the corridor squares with no lit torch. Each dark square gets one place on a face with
// no opening if one fits, else on any face that fits clear of openings. Each lit room gets one place on a face with no lit
// torch; when every face has one, a quarter-face spot at least 150 cm from that face's lit torch. Lit corridor squares get
// none. Places never sit at an opening (door swings included). The town entrance room's -Y side is skipped (not built).
// Returns true when every room was looked at.
bool DDFindHolderPlaces(const FVector& Origin, const TArray<FDDRect>& LitRooms, const TArray<FDDRect>& DarkRooms,
	const TArray<FDDGap>& Gaps, const FDDRect* TownEntrance, TArray<FDDTorchPlace>& Out);

// One frame of the reference flicker (DDDemoDirector.cpp lines 1460-1472). Clock is the seconds since the floor started.
// bOn false hides the lights and glows; Scale is the reference TorchScale (1 by default).
DELVEDEEPERCONTENT_API void DDUpdateTorchFlicker(TArray<FDDTorchFlicker>& Torches, float Clock, bool bOn, float Scale);

// T006 hand torch: puts one flame and one dim light on any parent. The flame base sits at Offset from Parent; the light sits
// just above it. The new components are owned by Owner. OutRecord is filled for DDUpdateTorchFlicker. Returns true when both
// the flame and the light were made. SpawnTorch is unchanged.
DELVEDEEPERCONTENT_API bool DDAttachTorchFire(AActor* Owner, USceneComponent* Parent, const FVector& Offset, FDDTorchFlicker& OutRecord);

#endif // DDFLOOR_TORCHES_H
