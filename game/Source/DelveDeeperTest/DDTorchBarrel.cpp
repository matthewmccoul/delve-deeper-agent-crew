// T006 torch carry: the barrel of unlit torches beside the shopkeeper.
#include "DDTorchBarrel.h"

#include "DDTorchBag.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"

ADDTorchBarrel::ADDTorchBarrel()
{
    DisplayName = TEXT("Torch barrel");
    // Solid: the pawn cannot walk through it (the base class ignores pawns for its markers).
    if (UStaticMeshComponent* Root = Cast<UStaticMeshComponent>(GetRootComponent()))
    {
        Root->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
        Root->SetCollisionResponseToAllChannels(ECR_Block);
    }
}

void ADDTorchBarrel::SetModel(UStaticMesh* Model, const FVector& Size)
{
    UStaticMeshComponent* Root = Cast<UStaticMeshComponent>(GetRootComponent());
    if (!Root)
    {
        return;
    }
    if (Model)
    {
        Root->SetStaticMesh(Model);
        Root->SetWorldScale3D(FVector::OneVector);
        return;
    }
    // No model yet: a box of the footprint size (the engine Cube is 100 cm on each side).
    if (UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")))
    {
        Root->SetStaticMesh(Cube);
    }
    Root->SetWorldScale3D(Size / 100.f);
}

FString ADDTorchBarrel::GetPrompt() const
{
    const UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld());
    if (Bag && Bag->Carried() >= UDDTorchBag::MaxCarried)
    {
        return TEXT("You can carry no more than 3 torches");
    }
    return TEXT("E  Take a torch");
}

void ADDTorchBarrel::Interact(bool bAlt)
{
    if (bAlt)
    {
        return;
    }
    if (UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld()))
    {
        Bag->TakeOne();
    }
}

void ADDTorchBarrel::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
    Out.Reset();
}
