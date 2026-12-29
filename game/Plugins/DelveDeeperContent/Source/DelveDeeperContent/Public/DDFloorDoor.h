// T004 door part B (PROPOSAL, NOT RUN - Unreal missing until the build runs).
// A floor door: hinged leaf (door_<kind> model) in a door_frame surround, stone infill beside the frame, and collision that moves with the leaf.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "dd/ddfloor_doors.h"

#include "DDFloorDoor.generated.h"

class UBoxComponent;
class UMaterialInstanceDynamic;
class UProceduralMeshComponent;
class USceneComponent;
class UStaticMeshComponent;

UCLASS()
class DELVEDEEPERCONTENT_API ADDFloorDoor : public AActor
{
    GENERATED_BODY()

public:
    ADDFloorDoor();

    // Builds the model for the kind. Called once by DDSpawnFloorDoor.
    void Init(const FString& InId, dd_doors::EKind InKind);

    // The E toggle. Returns false when the door refuses: a locked door not yet unlocked, a secret door not yet
    // found, or a stuck door (only Break opens it). Closing waits while a pawn stands in the opening.
    UFUNCTION(BlueprintCallable)
    bool ToggleDoor();

    // A secret door is found by searching: it takes the wood look and can be toggled from now on.
    UFUNCTION(BlueprintCallable)
    void Reveal();

    // A locked door opened through the puzzle or a bypass route (see ADDDemoDirector::HandleDoorOpened).
    UFUNCTION(BlueprintCallable)
    void OpenFromUnlock();

    // A stuck door broken open. It stays open.
    UFUNCTION(BlueprintCallable)
    void Break();

    // T006 door/action brief: a door forced open for good (the third blow of a Break). It is unlocked, broken and
    // revealed, it stays open, ToggleDoor refuses it and its prompt is empty.
    UFUNCTION(BlueprintCallable)
    void ForceOpen();

    // T006 door/action brief: a blow that did not open the door. The leaf swings 3 degrees and back in a quarter second.
    UFUNCTION(BlueprintCallable)
    void Shake();

    // True while the door is open or opening (the target state).
    UFUNCTION(BlueprintPure)
    bool IsOpenTarget() const { return bTargetOpen; }

    // Door state for the action list (read-only).
    UFUNCTION(BlueprintPure)
    bool IsUnlocked() const { return bUnlocked; }
    UFUNCTION(BlueprintPure)
    bool IsBroken() const { return bBroken; }
    UFUNCTION(BlueprintPure)
    bool IsRevealed() const { return bRevealed; }
    UFUNCTION(BlueprintPure)
    bool IsForced() const { return bForced; }
    // T006: true when the door is set to open (its leaf is or is going to be open).
    UFUNCTION(BlueprintPure)
    bool IsTargetOpen() const { return bTargetOpen; }

    UFUNCTION(BlueprintPure)
    FString GetDoorId() const { return DoorId; }

    // Not a UFUNCTION: the enum is not reflected.
    dd_doors::EKind GetKind() const { return Kind; }

    // T006 tests: the kind as text, "secret", "locked", "stuck" or "plain".
    UFUNCTION(BlueprintPure)
    FString GetKindText() const
    {
        switch (Kind)
        {
        case dd_doors::EKind::Secret: return TEXT("secret");
        case dd_doors::EKind::Locked: return TEXT("locked");
        case dd_doors::EKind::Stuck:  return TEXT("stuck");
        default:                      return TEXT("plain");
        }
    }

    // Prompt for the E key. Empty when the door has no prompt (an unfound secret door).
    UFUNCTION(BlueprintPure)
    FString GetInteractPrompt() const;

    // Real door state, read-only to Blueprints and to Python (not a test hook). Public because UHT
    // rejects BlueprintReadOnly on private members.
    // The target state: true while the door is open or opening.
    UPROPERTY(BlueprintReadOnly, VisibleAnywhere)
    bool bTargetOpen = false;
    // Swing position from 0 (closed) to 1 (open); the swing uses an ease in and out of it.
    UPROPERTY(BlueprintReadOnly, VisibleAnywhere)
    float Progress = 0.f;

    virtual void Tick(float DeltaSeconds) override;

private:
    // True while a pawn stands in the doorway footprint (the closing check).
    bool PawnInDoorway() const;
    void ApplyColours();
    // Stone infill between the frame and the wall edge (procedural, collides).
    void BuildFill();
    // Sets the leaf model for the kind (door_secret until revealed, then door_plain).
    void ApplyLeafModel();

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<USceneComponent> Hinge;

    // The door_frame surround, fixed in the wall.
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UStaticMeshComponent> Frame;

    // The hinged leaf (door_plain, door_locked, door_stuck or door_secret).
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UStaticMeshComponent> Leaf;

    // Stone infill beside the frame.
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UProceduralMeshComponent> WoodMesh;

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UBoxComponent> Blocker;

    UPROPERTY()
    TObjectPtr<UMaterialInstanceDynamic> WoodMat;

    // +1 when the swing goes toward the walk axis's -X (the pawn was on +X), -1 the other way.
    float SwingSign = 1.f;

    FString DoorId;
    dd_doors::EKind Kind = dd_doors::EKind::Plain;

    bool bRevealed = false;  // secret only
    bool bUnlocked = false;  // locked only
    bool bBroken = false;    // stuck only
    bool bForced = false;    // T006: forced open for good by ForceOpen

    // T006: seconds into the shake (-1 when not shaking).
    float ShakeAge = -1.f;
};
