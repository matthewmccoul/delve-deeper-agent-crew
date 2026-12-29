// T006 torch carry: the barrel of unlit torches beside the shopkeeper. E takes one torch (three carried at most).
// Placed by DDSceneLayout from town_layout.json (kind "torch_barrel"). No Director in town, so it answers on its own.
#pragma once

#include "CoreMinimal.h"
#include "DDDemoInteractable.h"

#include "DDTorchBarrel.generated.h"

class UStaticMesh;

UCLASS()
class ADDTorchBarrel : public ADDDemoInteractable
{
    GENERATED_BODY()

public:
    ADDTorchBarrel();

    // The layout gives the barrel its model. With no model yet (nullptr) a box of Size is drawn instead.
    void SetModel(UStaticMesh* Model, const FVector& Size);

    virtual FString GetPrompt() const override;
    virtual void Interact(bool bAlt) override;
    // The barrel offers no action list (R does nothing here).
    virtual void GetActions(TArray<FDDDemoActionEntry>& Out) const override;
};
