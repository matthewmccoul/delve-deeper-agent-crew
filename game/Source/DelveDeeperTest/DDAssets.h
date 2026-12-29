// DDAssets.h
// T007 (sw-assets): finds the imported models where the importer really put them. See DDAssets.cpp.
// Version 0.1 | task T007 | author development-software-engineer (sw-assets) | status: written, not built
// Inputs read: work/T007/briefs/T007-sw-assets.md; the Content/T007 folder layout (Glob); the /Game/T007 lines
//              in DDBodies, DDCreatePreview, DDLoot, DDSearch, DDSpell, DDTraps, DDViewArms.
// Evidence: STATIC (inspection only; not built, not run).

#pragma once

#include "CoreMinimal.h"

class UAnimSequence;
class USkeletalMesh;
class USkeletalMeshComponent;
class UStaticMesh;
class UStaticMeshComponent;

namespace DDAssets
{
		// Tints the named materials of a skeletal mesh component (T007 sw-tints). A material is named by its asset name,
		// e.g. skin, hair, cloth, sleeve. Each named slot gets a fresh dynamic instance of the imported material whose
		// BaseColorFactor (the value it has as imported) is multiplied by Colour. The value is always taken from the
		// imported material, never from the previous instance, so a second call does not multiply twice. Other slots are left as they are.
		void Tint(USkeletalMeshComponent* Mesh, const TArray<FName>& Materials, const FLinearColor& Colour);
		// Static-mesh overload for the first-person hand parts (T007): same rule, slots "skin" and "sleeve".
		void Tint(UStaticMeshComponent* Mesh, const TArray<FName>& Materials, const FLinearColor& Colour);

	// A static mesh for an item, loot, trap or stone id. Tries /Game/T007/<Id>/<Id>/StaticMeshes/<Id>, then the
	// _PLACEHOLDER folder. nullptr when neither is there (logs DDEVENT missing_asset once).
	UStaticMesh* Mesh(FName Id);

		// A static mesh at an exact package path, such as /Game/T007/search_stone/search_stone/StaticMeshes/hole.
		// nullptr when that package is not there (no fallback).
		UStaticMesh* MeshAtPath(const FString& Package);

	// A body or arms part. Folder is /Game/T007/body_m or /Game/T007/arms_m; Part is face_2, hair_1, arms_m, body...
	// Tries <Folder>/<Part>/<Part>/SkeletalMeshes/<Part>, then <Folder>/<Part>/SkeletalMeshes/<Part>.
	USkeletalMesh* Skeletal(const FString& Folder, FName Part);

	// A clip that sits beside the part's mesh in its SkeletalMeshes folder, e.g. arms_mIdle or body_Anim.
	// Same folder rules as Skeletal.
	UAnimSequence* Clip(const FString& Folder, FName Part, FName ClipName);
}
