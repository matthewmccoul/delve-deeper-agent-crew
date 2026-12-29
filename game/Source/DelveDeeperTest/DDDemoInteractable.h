// Demo-only: something the player can walk up to and press E (or Q) on. Logic lives in ADDDemoDirector.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"

#include "DDDemoInteractable.generated.h"

class ADDDemoDirector;
class APawn;
class UStaticMesh;
class UStaticMeshComponent;
class UTextRenderComponent;
class UWorld;

UENUM()
enum class EDDDemoKind : uint8
{
    Carving,
    Control,
    Figure,
    StoreroomDoor,
    Purse,
    Boss,
    Descent,
    // T003 doors D4/D5 (appended last so existing values keep their numbers).
    SecretDoor,
    StuckDoor,
    // T004 part B: a marker for one floor door (ADDFloorDoor). Its E key toggles the linked door.
    Door,
    // T007 chests: one chest (ADDChest). Appended last so existing values keep their numbers.
    Chest
};

// T006 door/action brief: what R cycles through and what E then does. Order in each list matters (see ActionsFor).
enum class EDDDemoAction : uint8
{
    Use,     // the plain E action (open/close, speak, accept)
    Alt,     // the second choice (pay the toll, decline); runs the old Q route
    Pick,    // pick a lock: 2 s of work
    Break,   // break a door down
    Magic,   // use the magic key
    Search   // search a wall for a secret door
};

struct FDDDemoActionEntry
{
    EDDDemoAction Action = EDDDemoAction::Use;
    FString Label;
};

UCLASS()
class ADDDemoInteractable : public AActor
{
    GENERATED_BODY()

public:
    ADDDemoInteractable();

    void Setup(ADDDemoDirector* InDirector, EDDDemoKind InKind, const FString& InId, const FString& InName,
               UStaticMesh* MeshAsset, const FVector& Scale, const FLinearColor& Color);

    // T006: virtual so the scene door (ADDSceneDoor) can answer E and the focus prompt itself.
    virtual FString GetPrompt() const;
    // T006 torch walls: how far (cm, on the ground) this thing can take focus. Holders answer 170; the rest 280.
    virtual float FocusReach() const { return 280.f; }
    virtual void Interact(bool bAlt);
    // T003 D6 (PROPOSAL CD-122): the M key. Forwards to the director's magic route handler.
    void InteractMagic();

    // T006 door/action brief: the actions this thing offers now (empty = no list). Default asks the director.
    virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const;
    // The action E performs now (ActionIndex into GetActions). False when there is no list.
    bool GetCurrentAction(FDDDemoActionEntry& Out) const;
    // R: move to the next action in the list (wraps), or do nothing when there is only one.
    UFUNCTION(BlueprintCallable)
    void CycleAction();
    // E on a non-Use, non-Alt action: forwards to the director's PerformAction.
    virtual void RunAction(EDDDemoAction Action);
    // "E  <label>", plus "R  Other ways (k of n)" when there is more than one action. Empty when there is no list.
    FString BuildActionPrompt() const;
    // T006 point 6: the words R shows before "(k of n)". A person overrides this to "Something else".
    virtual FString CycleLabel() const { return TEXT("Other ways"); }

    // T006 tests: Python-reachable openings (no behaviour of their own).
    UFUNCTION(BlueprintPure)
    FString GetDemoId() const { return Id; }
    UFUNCTION(BlueprintPure)
    FString GetPromptText() const { return GetPrompt(); }
    UFUNCTION(BlueprintPure)
    TArray<FString> GetActionNames() const
    {
        TArray<FDDDemoActionEntry> List;
        GetActions(List);
        TArray<FString> Names;
        for (const FDDDemoActionEntry& Entry : List)
        {
            Names.Add(Entry.Label);
        }
        return Names;
    }
    // The EDDDemoAction value of the current action (Use=0, Alt=1, Pick=2, Break=3, Magic=4, Search=5); -1 when none.
    UFUNCTION(BlueprintPure)
    int32 GetCurrentActionKind() const
    {
        FDDDemoActionEntry Entry;
        return GetCurrentAction(Entry) ? static_cast<int32>(Entry.Action) : -1;
    }
    UFUNCTION(BlueprintPure)
    int32 GetActionIndex() const { return ActionIndex; }
    // E on the current action, as the player's E key does it: Use/Alt through Interact, the rest through RunAction.
    UFUNCTION(BlueprintCallable)
    void PressCurrentAction()
    {
        FDDDemoActionEntry Entry;
        if (!GetCurrentAction(Entry))
        {
            return;
        }
        if (Entry.Action == EDDDemoAction::Use)
        {
            Interact(false);
        }
        else if (Entry.Action == EDDDemoAction::Alt)
        {
            Interact(true);
        }
        else
        {
            RunAction(Entry.Action);
        }
    }
    // E as the player's E key does it (no action list): the same as Interact(false).
    UFUNCTION(BlueprintCallable)
    void PressE(bool bAlt) { Interact(bAlt); }

    // Which entry of GetActions E performs (R changes it; a new focus resets it to 0).
    int32 ActionIndex = 0;

    virtual void Tick(float DeltaSeconds) override;

    // T006 point 1: a plain cube/cylinder stand-in that a real imported model replaces. Hides the shape only; the
    // floating name (where the kind keeps one) and the actor stay, so its E / M prompt (found by distance) still works.
    void HideStandIn();

    // T008 look: a class may give its own aim point in world space (the look and the sight test use it). False = use bounds.
    virtual bool GetOwnAimPoint(FVector& OutAim) const { return false; }

    EDDDemoKind Kind = EDDDemoKind::Control;
    FString Id;
    FString DisplayName;

    // T004 part B: the floor door this marker toggles (kind Door only).
    TWeakObjectPtr<class ADDFloorDoor> LinkedDoor;

private:
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UStaticMeshComponent> Mesh;

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UTextRenderComponent> Label;

    TWeakObjectPtr<ADDDemoDirector> Director;
};

// T008 outline and sight: the actor a look, the E key and the amber outline are about. A door marker (kind Door)
// answers with its floor door, because the door is its own target; anything else answers with itself.
AActor* DDSightTargetOf(AActor* Thing);

// T008 outline and sight: one trace from the viewer's eye to the target (its door, for a marker). True when nothing
// solid lies between them except the target itself or things attached to it. The viewer and the viewer's own
// attachments (the hand, the arms) are ignored. No hit at all also counts as in sight.
bool DDTargetInSight(UWorld* World, APawn* Viewer, AActor* Target);

// T008 look: the aim point of a resolved sight target (pass DDSightTargetOf(Thing)), and its sideways spread (half its
// widest horizontal extent, 0 when it has none). False only for a null target. Used by the focus and by DDTargetInSight.
bool DDLookAimOf(AActor* Goal, FVector& OutAim, float& OutSpread);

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
