// T006 torch walls: a wall torch holder placed by the floor (DDFindHolderPlaces). Empty, it shows the holder parts and
// waits for a torch. With a torch in it, the rest of the torch parts show and a flame burns, lit and flickering as the
// wall torches do. What burns comes from UDDTorchBag::Placed under this holder's Id, read every frame.
#pragma once

#include "CoreMinimal.h"
#include "DDDemoInteractable.h"
#include "dd/ddfloor_torches.h"

#include "DDTorchHolder.generated.h"

class UStaticMeshComponent;
class UAudioComponent; // T008 sound

UCLASS()
class ADDTorchHolder : public ADDDemoInteractable
{
    GENERATED_BODY()

public:
    ADDTorchHolder();

    // Called once, right after the holder is spawned at its place. Id is the floor's place id (h_<x>_<y>); the caller
    // sets the actor's location and yaw. Loads the part meshes.
    void SetPlace(const FString& InId);

    virtual FString GetPrompt() const override;
    virtual void Interact(bool bAlt) override;
    // The holder offers no action list (R does nothing here).
    virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override;
    // Holders are found from closer than other things: a holder's prompt shows within 170 cm, not 280.
    virtual float FocusReach() const override { return 170.f; }
    virtual void Tick(float DeltaSeconds) override;
    // T008 look: the aim point is the flame, which sits out from the wall. The holder's root has no mesh of its own.
    virtual bool GetOwnAimPoint(FVector& OutAim) const override;

    // True while a torch burns in this holder.
    bool IsLit() const { return bLit; }

private:
    // Shows or hides the torch parts and turns the flame on or off.
    void SetLit(bool bOn);

    // Always shown: the plate, arm, cup and soot of the holder.
    UPROPERTY(VisibleAnywhere)
    TArray<TObjectPtr<UStaticMeshComponent>> HolderParts;

    // Shown only while a torch burns: the shaft, its soot, the five head bands and the head soot.
    UPROPERTY(VisibleAnywhere)
    TArray<TObjectPtr<UStaticMeshComponent>> TorchParts;

    // The flame and light, made the first time a torch is lit, then shown or hidden (DDUpdateTorchFlicker).
    TArray<FDDTorchFlicker> Fire;

    bool bLit = false;
    float FlickerClock = 0.f;

    // T008 sound: the crackle loop, played at this holder while its torch burns; stopped when it goes out.
    UPROPERTY(Transient)
    TObjectPtr<UAudioComponent> Crackle;
};
