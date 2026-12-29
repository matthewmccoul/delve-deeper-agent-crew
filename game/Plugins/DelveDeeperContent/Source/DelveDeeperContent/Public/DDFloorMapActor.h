// Hand-written. Reads the floor map through the core and spawns simple placeholder actors
// (engine basic shapes) so the floor can be seen and walked in the editor. No game rules, no content ids.
// PROPOSAL, NOT RUN - Unreal missing.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "dd/ddfloor_torches.h"

#include "DDFloorMapActor.generated.h"

class UMeshComponent;
class UMaterialInterface;

UCLASS(BlueprintType)
class DELVEDEEPERCONTENT_API ADDFloorMapActor : public AActor
{
    GENERATED_BODY()

public:
    ADDFloorMapActor();

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DelveDeeper")
    FString MapFile;

    // Unreal units per minimap grid cell.
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DelveDeeper", meta = (ClampMin = "100"))
    float CellSize = 0.f;  // set in the constructor from ddsq::Pitch (one source for the pitch)

    // Spawns placeholder actors for nodes, doors (edges), and encounter / trap / loot slots.
    // Each spawned actor carries tags "DDId:<id>", "DDType:<type>" (or "DDDoor:<door>") for Blueprints.
    UFUNCTION(BlueprintCallable, CallInEditor, Category = "DelveDeeper")
    void BuildFloor();

    UFUNCTION(BlueprintCallable, CallInEditor, Category = "DelveDeeper")
    void ClearFloor();

    // Shows again the hidden pieces of one room or hall (ui-shell.md v0.3 sections 1a, 2a), by its map id,
    // for example "new_room". Not CallInEditor: it takes a parameter. Not yet wired to a trigger (no minimap reveal in the game copy).
    UFUNCTION(BlueprintCallable, Category = "DelveDeeper")
    void RevealPieces(FName RevealId);

    // Fired for every problem found (load, parse or validation). Building continues on validation problems.
    UFUNCTION(BlueprintImplementableEvent, Category = "DelveDeeper")
    void OnFloorProblem(const FString& Code, const FString& Detail);

    UFUNCTION(BlueprintImplementableEvent, Category = "DelveDeeper")
    void OnFloorBuilt(int32 NodeCount, int32 EdgeCount);

    // T004 round 4 (PROPOSAL), T004 floor stone, T004 wall stone: one switch for the whole theme. Room floors, hall strips
    // and walls, wall bands and ceilings swap between their default stone (M_FloorStone / M_WallStone) and their M_TintedGrid
    // checker. Returns the new bStoneTheme (see ApplySurfaceLook
    // for what it means on each kind of surface).
    // T004 floor stone round 2: a UFUNCTION so the QA test script can press the toggle in play (same name, same signature).
    UFUNCTION(BlueprintCallable, Category = "DelveDeeper")
    bool ToggleSurfaceTheme();

    // Number of surfaces registered for the theme switch by the last BuildFloor.
    int32 GetThemedSurfaceCount() const { return ThemePatterns.Num(); }

    // T006 point 1: the empty holder places (foot of the wall plate, yaw, id), filled by the last BuildFloor.
    const TArray<FDDTorchPlace>& GetHolderPlaces() const { return HolderPlaces; }

    // T004 round 2 (torch flicker, reference DDDemoDirector.cpp 1460-1472): runs only in play.
    virtual void Tick(float DeltaSeconds) override;

    // T004 round 2: torch on/off and brightness, reference DDDemoDirector.cpp 1222-1253 (key bindings not wired here).
    void ToggleTorches();
    void ScaleTorchBrightness(bool bBrighter);

private:
    // LOCAL TEST FIX: visible feedback. Logs to LogDDFloor and, in the editor, shows a corner notification.
    void ReportProblem(const FString& Code, const FString& Detail);
    void ReportMessage(const FString& Message, bool bProblem);

    // T003 piece 5 / T004 round 4 / T004 grid fix 1 / T004 floor stone / T004 wall stone: the theme registry. Parallel arrays,
    // one entry per themed surface: the pattern component (a procedural box with world-distance UVs laid over the cube) and
    // the cube it covers, the checker instance on the pattern, and the default stone material (or none). The cube keeps its
    // stone material and collision. Surfaces with a default stone (room floors and hall strips: M_FloorStone; walls:
    // M_WallStone; wall bands and ceilings: M_WallStone too, T006): the pattern always shows, carrying the default stone or
    // the checker. A surface with no default stone (only if the stone material is missing): the cube shows in stone mode
    // and the pattern in checker mode.
    void RegisterThemedSurfaces(UWorld* World);
    void ClearThemedSurfaces();
    // Sets the look of registered surface Index from bStoneTheme (see the comment above).
    void ApplySurfaceLook(int32 Index);

    UPROPERTY(Transient)
    TArray<TObjectPtr<UMeshComponent>> ThemePatterns;

    UPROPERTY(Transient)
    TArray<TObjectPtr<UMeshComponent>> ThemeCubes;

    // T004 floor stone: the M_FloorStone material (default look of room floors and hall strips). T004 wall stone: the
    // M_WallStone material (default look of walls). Null when the material is missing.
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInterface> ThemeFloorStone;

    UPROPERTY(Transient)
    TObjectPtr<UMaterialInterface> ThemeWallStone;

    // The checker instance on each pattern, parallel to ThemePatterns.
    UPROPERTY(Transient)
    TArray<TObjectPtr<UMaterialInterface>> ThemeCheckers;

    // The default stone of each registered surface, parallel to ThemePatterns: M_FloorStone for room floors and hall strips,
    // M_WallStone for walls, wall bands and ceilings (T006), null only when the stone material is missing.
    UPROPERTY(Transient)
    TArray<TObjectPtr<UMaterialInterface>> ThemeDefaultStones;

    // The starting state is bStoneTheme false, as the reference (DDDemoDirector.h bStoneTheme = false). With bStoneTheme false,
    // surfaces with a default stone show it (all registered surfaces, T006); a surface without one shows its checker. The T key
    // flips it (ApplySurfaceLook says what each value shows).
    bool bStoneTheme = false;

    // T004 round 2: one record per torch (light, glow instance, glow mesh, base intensity, phase), filled by DDSpawnTorches.
    // Not a UPROPERTY: weak pointers only; the actors are owned by the floor actor's attachment.
    TArray<FDDTorchFlicker> TorchFlicker;
    // T006 point 1: the empty holder places from the last BuildFloor. Plain array, no UPROPERTY: values only.
    TArray<FDDTorchPlace> HolderPlaces;
    float TorchClock = 0.f;
    bool bTorchesOn = true;
    float TorchScale = 1.f;
};
