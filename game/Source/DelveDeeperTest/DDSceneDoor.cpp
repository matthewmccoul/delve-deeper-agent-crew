// T006: hinged door for a town building (see DDSceneDoor.h).
#include "DDSceneDoor.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

ADDSceneDoor::ADDSceneDoor()
{
    // Tick stays on: the base class turns the (empty) label to face the camera, and the swing needs it.
    PrimaryActorTick.bCanEverTick = true;

    Leaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Leaf"));
    Leaf->SetupAttachment(GetRootComponent());
    static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
    if (CubeFinder.Succeeded())
    {
        Leaf->SetStaticMesh(CubeFinder.Object);
    }
    // Hinge is at the leaf's left edge; the leaf is 110 x 12 x 210 cm.
    Leaf->SetRelativeLocation(FVector(55.f, 0.f, 105.f));
    Leaf->SetRelativeScale3D(FVector(1.1f, 0.12f, 2.1f));
    Leaf->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

FString ADDSceneDoor::GetPrompt() const
{
    return bOpen ? TEXT("Close") : TEXT("Open");
}

void ADDSceneDoor::Interact(bool bAlt)
{
    if (bAlt)
    {
        return;
    }
    ToggleFromPlayer();
}

bool ADDSceneDoor::ToggleFromPlayer()
{
    APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
    return Toggle(Player);
}

void ADDSceneDoor::SetLeafMesh(UStaticMesh* LeafMesh)
{
    if (!LeafMesh)
    {
        return;
    }
    bCustomLeaf = true;
    Leaf->SetStaticMesh(LeafMesh);
    Leaf->SetRelativeLocation(FVector::ZeroVector);
    Leaf->SetRelativeScale3D(FVector::OneVector);
    Leaf->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

void ADDSceneDoor::BeginPlay()
{
    Super::BeginPlay();
    BaseYaw = GetActorRotation().Yaw;
    // The dyed wood colour is for the cube stand-in only; the real door keeps its own materials.
    if (!bCustomLeaf)
    {
        if (UMaterialInstanceDynamic* Mat = Leaf->CreateAndSetMaterialInstanceDynamic(0))
        {
            Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.35f, 0.22f, 0.12f));
        }
    }
}

bool ADDSceneDoor::Toggle(const APawn* User)
{
    if (bSwinging)
    {
        return false;
    }

    const float A = FMath::DegreesToRadians(BaseYaw);
    const FVector Front(-FMath::Sin(A), FMath::Cos(A), 0.f);
    const FVector Hinge = GetActorLocation();

    if (!bOpen)
    {
        // A user standing in front pushes the leaf back, inside; otherwise it swings out.
        const float Side = User ? FVector::DotProduct(User->GetActorLocation() - Hinge, Front) : 1.f;
        TargetAngle = Side > 0.f ? -OpenAngle : OpenAngle;
        bOpen = true;
    }
    else
    {
        if (User && FVector::Dist2D(User->GetActorLocation(), Leaf->GetComponentLocation()) < 120.f)
        {
            return false; // would close on the user
        }
        TargetAngle = 0.f;
        bOpen = false;
    }

    // No collision while the leaf is moving; it becomes solid again when shut.
    Leaf->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    StartAngle = Angle;
    Elapsed = 0.f;
    bSwinging = true;
    return true;
}

void ADDSceneDoor::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!bSwinging)
    {
        return;
    }

    Elapsed += DeltaSeconds;
    const float T = FMath::Clamp(Elapsed / SwingSeconds, 0.f, 1.f);
    const float Eased = T * T * (3.f - 2.f * T);
    Angle = FMath::Lerp(StartAngle, TargetAngle, Eased);
    SetActorRotation(FRotator(0.f, BaseYaw + Angle, 0.f));

    if (T >= 1.f)
    {
        bSwinging = false;
        if (!bOpen)
        {
            Leaf->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
        }
    }
}
