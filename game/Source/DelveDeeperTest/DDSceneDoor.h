// T006: hinged door for a town building. Swings about 100 degrees in about 0.6 s.
// Opened and shut with E (ADDDemoCharacter::Interact). Solid when shut.
#pragma once

#include "CoreMinimal.h"
#include "DDDemoInteractable.h"
#include "DDSceneDoor.generated.h"

class APawn;
class UStaticMesh;
class UStaticMeshComponent;

UCLASS()
class ADDSceneDoor : public ADDDemoInteractable
{
    GENERATED_BODY()

public:
    ADDSceneDoor();

    // Focus prompt: "Open" or "Close".
    virtual FString GetPrompt() const override;

    // E opens or shuts the door. Q (bAlt) does nothing.
    virtual void Interact(bool bAlt) override;

    // T006 point 2: a town building door has no action list; E uses Interact as before.
    virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override { Out.Reset(); }

    // Starts a swing. Returns false while still swinging, or when shutting
    // would close on the user (never trap the player).
    bool Toggle(const APawn* User);

    bool IsOpen() const { return bOpen; }

    // T006: the same action as E for the player pawn, callable from Blueprints and editor scripts (tests).
    UFUNCTION(BlueprintCallable, Category = "Scene")
    bool ToggleFromPlayer();

    // T006: replaces the cube leaf with a model (door_town). Call before FinishSpawning.
    // The model's origin is at the hinge, leaf along +X, as the layout places it.
    void SetLeafMesh(UStaticMesh* LeafMesh);

    static constexpr float SwingSeconds = 0.6f;
    static constexpr float OpenAngle = 100.f;

protected:
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

private:
    // The leaf hangs from the actor origin (the hinge), attached to the base root.
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UStaticMeshComponent> Leaf;

    float BaseYaw = 0.f;
    float Angle = 0.f;
    float StartAngle = 0.f;
    float TargetAngle = 0.f;
    float Elapsed = 0.f;
    bool bSwinging = false;
    bool bOpen = false;
    bool bCustomLeaf = false;
};
