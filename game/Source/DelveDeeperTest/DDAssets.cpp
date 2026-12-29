// DDAssets.cpp
// T007 (sw-assets): the importer writes each model deeper than the first guess, e.g.
// /Game/T007/wpn_sword/wpn_sword_PLACEHOLDER/StaticMeshes/wpn_sword and
// /Game/T007/body_m/face_2/face_2/SkeletalMeshes/face_2 with its clip face_2_Anim beside it.
// This file tries those places in turn and keeps the first that loads.
// Version 0.3 | task T007 (0.3: T008 sw-package-look) | author development-software-engineer | status: compiled (EXECUTED, log work/unreal_logs/build_20261227T092848Z.log); not run in a packaged build (see work/T008/software_report_sw-package-look.md)
// 0.2: a candidate whose package does not exist is skipped before LoadObject, so no engine load error is logged for it.
// 0.3: the existence check asks the Asset Registry (RegistryHas) instead of FPackageName::DoesPackageExist, which checks the disk and
//      so reports every cooked (pak) asset missing in a packaged build. Applies to LoadFirst and MeshAtPath.
// Inputs read: work/T007/briefs/T007-sw-assets.md; the Content/T007 folder layout (Glob); DDGameStore.cpp (DDEVENT line).
// Evidence: STATIC (inspection); 0.3 compile EXECUTED (work/unreal_logs/build_20261227T092848Z.log); not run in game.

#include "DDAssets.h"

#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstance.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Modules/ModuleManager.h"
#include "UObject/UObjectGlobals.h"

namespace
{
	// T008 sw-package-look: asks the Asset Registry whether the object exists. FPackageName::DoesPackageExist checks the
	// disk, and a cooked (packaged) build keeps its assets inside .pak files, so it reported every asset missing there.
	bool RegistryHas(const FString& Package)
	{
		int32 Slash = INDEX_NONE;
		Package.FindLastChar(TEXT('/'), Slash);
		const FString Leaf = Package.Mid(Slash + 1);
		FAssetRegistryModule& ARM = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry"));
		const FSoftObjectPath ObjectPath(Package + TEXT(".") + Leaf);
		return ARM.Get().GetAssetByObjectPath(ObjectPath).IsValid();
	}

	// Names already logged as missing, so each one logs once per run.
	TSet<FString>& LoggedMissing()
	{
		static TSet<FString> Logged;
		return Logged;
	}

	void LogMissing(const FString& Name)
	{
		if (!LoggedMissing().Contains(Name))
		{
			LoggedMissing().Add(Name);
			UE_LOG(LogTemp, Log, TEXT("DDEVENT missing_asset %s"), *Name);
		}
	}

	// Tries each package path in turn (package.object form built from its last part) and keeps the first that loads.
	template <typename T>
	T* LoadFirst(const TArray<FString>& Packages, const FString& Name)
	{
		for (const FString& Package : Packages)
		{
			int32 Slash = INDEX_NONE;
			Package.FindLastChar(TEXT('/'), Slash);
			const FString Leaf = Package.Mid(Slash + 1);
			// A place the importer did not write is skipped quietly: only a package that exists is loaded.
				if (!RegistryHas(Package))
				{
					continue;
				}
				if (T* Found = LoadObject<T>(nullptr, *(Package + TEXT(".") + Leaf)))
			{
				return Found;
			}
		}
		LogMissing(Name);
		return nullptr;
	}
}

// T007 sw-tints: the colour is the material parameter BaseColorFactor. The starting value is read from the imported
// material of the mesh asset (not from the component's slot, which may hold an instance from an earlier click), so
// the colour is never multiplied twice. Each call makes a fresh instance from the imported parent.
namespace
{
	// T007 sw-arms-color: reads BaseColorFactor from an imported material. The imported instance's own value is tried
	// first, then each parent down the chain (the Interchange instance's parent is MI_Default_Opaque_DS). Returns false
	// when no level holds the parameter; the caller then writes no colour.
	bool ReadBaseColour(const UMaterialInterface* Start, FLinearColor& Out)
	{
		const FHashedMaterialParameterInfo Info(FName(TEXT("BaseColorFactor")));
		const UMaterialInterface* Current = Start;
		for (int32 Depth = 0; Current && Depth < 8; ++Depth)
		{
			if (Current->GetVectorParameterValue(Info, Out, false))
			{
				return true;
			}
			const UMaterialInstance* Inst = Cast<UMaterialInstance>(Current);
			Current = Inst ? Inst->Parent.Get() : nullptr;
		}
		return false;
	}
}

void DDAssets::Tint(USkeletalMeshComponent* Mesh, const TArray<FName>& Materials, const FLinearColor& Colour)
{
	if (!Mesh || Materials.Num() == 0)
	{
		return;
	}
	USkeletalMesh* Asset = Mesh->GetSkeletalMeshAsset();
	if (!Asset)
	{
		return;
	}
	const TArray<FSkeletalMaterial>& Slots = Asset->GetMaterials();
	for (int32 Index = 0; Index < Slots.Num(); ++Index)
	{
		UMaterialInterface* Imported = Slots[Index].MaterialInterface;
		if (!Imported || !Materials.Contains(Imported->GetFName()))
		{
			continue;
		}
		FLinearColor Base = FLinearColor::White;
		// The read is checked: a failed read writes nothing, so the slot keeps the imported material's own colour.
		if (!ReadBaseColour(Imported, Base))
		{
			UE_LOG(LogTemp, Warning, TEXT("DDEVENT tint_unread %s slot %d: BaseColorFactor not found; colour not written"), *Imported->GetName(), Index);
			continue;
		}
		UE_LOG(LogTemp, Log, TEXT("DDEVENT tint_read %s slot %d base %.3f %.3f %.3f"), *Imported->GetName(), Index, Base.R, Base.G, Base.B);
		if (UMaterialInstanceDynamic* Dyn = Mesh->CreateAndSetMaterialInstanceDynamicFromMaterial(Index, Imported))
		{
			Dyn->SetVectorParameterValue(TEXT("BaseColorFactor"), Base * Colour);
		}
	}
}

// Static-mesh twin of the skeletal Tint above, for the first-person hand parts (slots "skin" and "sleeve").
void DDAssets::Tint(UStaticMeshComponent* Mesh, const TArray<FName>& Materials, const FLinearColor& Colour)
{
	if (!Mesh || Materials.Num() == 0)
	{
		return;
	}
	UStaticMesh* Asset = Mesh->GetStaticMesh();
	if (!Asset)
	{
		return;
	}
	const int32 SlotCount = Mesh->GetNumMaterials();
	for (int32 Index = 0; Index < SlotCount; ++Index)
	{
		UMaterialInterface* Imported = Mesh->GetMaterial(Index);
		if (!Imported || !Materials.Contains(Imported->GetFName()))
		{
			continue;
		}
		FLinearColor Base = FLinearColor::White;
		if (!ReadBaseColour(Imported, Base))
		{
			UE_LOG(LogTemp, Warning, TEXT("DDEVENT tint_unread %s slot %d: BaseColorFactor not found; colour not written"), *Imported->GetName(), Index);
			continue;
		}
		UE_LOG(LogTemp, Log, TEXT("DDEVENT tint_read %s slot %d base %.3f %.3f %.3f"), *Imported->GetName(), Index, Base.R, Base.G, Base.B);
		if (UMaterialInstanceDynamic* Dyn = Mesh->CreateAndSetMaterialInstanceDynamic(Index))
		{
			Dyn->SetVectorParameterValue(TEXT("BaseColorFactor"), Base * Colour);
		}
	}
}

UStaticMesh* DDAssets::Mesh(FName Id)
{
	if (Id.IsNone())
	{
		return nullptr;
	}
	const FString Name = Id.ToString();
	const TArray<FString> Packages = {
		FString::Printf(TEXT("/Game/T007/%s/%s/StaticMeshes/%s"), *Name, *Name, *Name),
		FString::Printf(TEXT("/Game/T007/%s/%s_PLACEHOLDER/StaticMeshes/%s"), *Name, *Name, *Name),
	};
	return LoadFirst<UStaticMesh>(Packages, Name);
}

// T007 search stone: the import writes stone and hole under /Game/T007/search_stone/search_stone/StaticMeshes/.
// The object name is the last part of the package path, as in LoadFirst.
UStaticMesh* DDAssets::MeshAtPath(const FString& Package)
{
	if (!RegistryHas(Package))
	{
		return nullptr;
	}
	int32 Slash = INDEX_NONE;
	Package.FindLastChar(TEXT('/'), Slash);
	const FString Leaf = Package.Mid(Slash + 1);
	return LoadObject<UStaticMesh>(nullptr, *(Package + TEXT(".") + Leaf));
}

USkeletalMesh* DDAssets::Skeletal(const FString& Folder, FName Part)
{
	if (Part.IsNone())
	{
		return nullptr;
	}
	const FString Dir = Folder.EndsWith(TEXT("/")) ? Folder.LeftChop(1) : Folder;
	const FString P = Part.ToString();
	const TArray<FString> Packages = {
		FString::Printf(TEXT("%s/%s/%s/SkeletalMeshes/%s"), *Dir, *P, *P, *P),
		FString::Printf(TEXT("%s/%s/SkeletalMeshes/%s"), *Dir, *P, *P),
	};
	return LoadFirst<USkeletalMesh>(Packages, Dir + TEXT("/") + P);
}

UAnimSequence* DDAssets::Clip(const FString& Folder, FName Part, FName ClipName)
{
	if (Part.IsNone() || ClipName.IsNone())
	{
		return nullptr;
	}
	const FString Dir = Folder.EndsWith(TEXT("/")) ? Folder.LeftChop(1) : Folder;
	const FString P = Part.ToString();
	const FString C = ClipName.ToString();
	const TArray<FString> Packages = {
		FString::Printf(TEXT("%s/%s/%s/SkeletalMeshes/%s"), *Dir, *P, *P, *C),
		FString::Printf(TEXT("%s/%s/SkeletalMeshes/%s"), *Dir, *P, *C),
	};
	return LoadFirst<UAnimSequence>(Packages, C);
}
