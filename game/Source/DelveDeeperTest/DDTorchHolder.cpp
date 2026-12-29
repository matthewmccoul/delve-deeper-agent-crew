// T006 torch walls: a wall torch holder. See DDTorchHolder.h.
#include "DDTorchHolder.h"

#include "DDTorchBag.h"
#include "DDSound.h" // T008 sound
#include "Components/AudioComponent.h" // T008 sound

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"

namespace
{
    // The holder's parts, by the names of the imported torch model (the same files the wall torches load).
    const TCHAR* const HolderPartNames[] = { TEXT("wall_plate"), TEXT("arm"), TEXT("holder_cup"), TEXT("holder_soot") };
    const TCHAR* const TorchPartNames[] = {
        TEXT("shaft"), TEXT("shaft_soot"), TEXT("head_band_1"), TEXT("head_band_2"), TEXT("head_band_3"),
        TEXT("head_band_4"), TEXT("head_band_5"), TEXT("head_soot")
    };

    // The flame base and light, as the wall torches use them (ddfloor_torches.cpp: TorchFlameSocket less TorchFlameSink,
    // and the TorchLight* constants). Copied here because those are private to the plugin; keep them in step.
    const FVector HolderFlameOffset(0.0, 10.0, 53.4);
    constexpr float HolderLightIntensity = 14.0f;
    constexpr float HolderLightRadius = 900.0f;
    constexpr float HolderLightSpecularScale = 0.3f;
    constexpr float HolderLightFalloffExponent = 2.0f;
    const FLinearColor HolderLightColour(1.0f, 0.34f, 0.12f);

    UStaticMesh* LoadHolderPart(const TCHAR* Name)
    {
        const FString Path = FString::Printf(TEXT("/Game/Props/Torch/torch_simple_r3/torch_simple_r3_PLACEHOLDER/StaticMeshes/%s.%s"), Name, Name);
        UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *Path);
        if (!Mesh)
        {
            UE_LOG(LogTemp, Warning, TEXT("[DDTorchHolder] missing part %s"), Name);
        }
        return Mesh;
    }
}

ADDTorchHolder::ADDTorchHolder()
{
    DisplayName = TEXT("Wall torch holder");

    // The base class made its root component; the parts hang off it at the root's origin, as the wall torches' parts do.
    USceneComponent* Root = GetRootComponent();
    for (const TCHAR* Name : HolderPartNames)
    {
        UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(FName(*FString::Printf(TEXT("HolderPart_%s"), Name)));
        Part->SetupAttachment(Root);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        HolderParts.Add(Part);
    }
    for (const TCHAR* Name : TorchPartNames)
    {
        UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(FName(*FString::Printf(TEXT("TorchPart_%s"), Name)));
        Part->SetupAttachment(Root);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        TorchParts.Add(Part);
    }
}

void ADDTorchHolder::SetPlace(const FString& InId)
{
    Id = InId;
    // The part arrays were made in the constructor from the name arrays above, so the indices match.
    for (int32 I = 0; I < HolderParts.Num(); ++I)
    {
        HolderParts[I]->SetStaticMesh(LoadHolderPart(HolderPartNames[I]));
    }
    for (int32 I = 0; I < TorchParts.Num(); ++I)
    {
        TorchParts[I]->SetStaticMesh(LoadHolderPart(TorchPartNames[I]));
    }
    // Empty until the bag says a torch is in this holder.
    for (UStaticMeshComponent* Part : TorchParts)
    {
        if (Part)
        {
            Part->SetVisibility(false);
        }
    }
}

FString ADDTorchHolder::GetPrompt() const
{
    const UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld());
    const int32 Carried = Bag ? Bag->Carried() : 0;
    const float* Left = Bag ? Bag->Placed.Find(Id) : nullptr;
    if (Left && *Left > 0.f)
    {
        const int32 Minutes = FMath::Max(1, FMath::CeilToInt(*Left / 60.f));
        if (Carried >= UDDTorchBag::MaxCarried)
        {
            // T007 mend-4: the whole sentence, with its full stop.
            return FString::Printf(TEXT("Your torch, %d min left. You can carry no more torches."), Minutes);
        }
        return FString::Printf(TEXT("E  Take the torch (%d min left)"), Minutes);
    }
    if (Carried > 0)
    {
        return TEXT("E  Put a torch here");
    }
    return TEXT("A torch would fit here");
}

void ADDTorchHolder::Interact(bool bAlt)
{
    if (bAlt)
    {
        return;
    }
    UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld());
    if (!Bag)
    {
        return;
    }
    if (Bag->Placed.Contains(Id))
    {
        Bag->TakeFrom(Id);
    }
    else
    {
        Bag->PlaceAt(Id);
    }
    // The light and parts follow on the next Tick, from the bag.
}

void ADDTorchHolder::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
    Out.Reset();
}

bool ADDTorchHolder::GetOwnAimPoint(FVector& OutAim) const
{
    // T008 look: the flame base, in world space (the root is on the wall; the flame is 10 cm out from it).
    OutAim = GetActorTransform().TransformPosition(HolderFlameOffset);
    return true;
}

void ADDTorchHolder::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    FlickerClock += DeltaSeconds;

    // What burns is read from the bag every frame: a torch in Placed under this Id is lit, and it goes out when Advance
    // removes it at zero.
    const UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld());
    const float* Left = Bag ? Bag->Placed.Find(Id) : nullptr;
    const bool bBurning = Left && *Left > 0.f;
    if (bBurning != bLit)
    {
        SetLit(bBurning);
    }
    if (bLit)
    {
        DDUpdateTorchFlicker(Fire, FlickerClock, true, 1.0f);
    }
}

void ADDTorchHolder::SetLit(bool bOn)
{
    bLit = bOn;
    // T008 sound: the crackle loop plays at this holder while its torch burns, and stops when it goes out.
    if (bOn && !Crackle)
    {
        Crackle = DDSound::StartLoop(this, FName(TEXT("snd_torch_crackle_loop")), true, GetActorLocation());
    }
    else if (!bOn && Crackle)
    {
        UAudioComponent* Loop = Crackle;
        DDSound::StopLoop(Loop);
        Crackle = nullptr;
    }
    for (UStaticMeshComponent* Part : TorchParts)
    {
        if (Part)
        {
            Part->SetVisibility(bOn);
        }
    }
    if (bOn)
    {
        // The flame and light are made the first time a torch is lit; after that they are shown and hidden.
        if (Fire.IsEmpty())
        {
            FDDTorchFlicker Record;
            if (!DDAttachTorchFire(this, GetRootComponent(), HolderFlameOffset, Record))
            {
                UE_LOG(LogTemp, Warning, TEXT("[DDTorchHolder] flame for %s not made"), *Id);
            }
            // The hand-torch light is dimmer than a wall torch's; set it to the wall torch's values.
            if (UPointLightComponent* Light = Record.Light.Get())
            {
                Light->SetMobility(EComponentMobility::Movable);
                Light->IntensityUnits = ELightUnits::Candelas;
                Light->SetIntensity(HolderLightIntensity);
                Light->SetLightColor(HolderLightColour);
                Light->SetAttenuationRadius(HolderLightRadius);
                Light->SetSpecularScale(HolderLightSpecularScale);
                Light->SetCastShadows(false);
                Light->SetUseInverseSquaredFalloff(false);
                Light->SetLightFalloffExponent(HolderLightFalloffExponent);
            }
            Record.BaseIntensity = HolderLightIntensity;
            Fire.Add(Record);
        }
    }
    else if (!Fire.IsEmpty())
    {
        // Hides the flame and light once, when the torch goes out.
        DDUpdateTorchFlicker(Fire, FlickerClock, false, 1.0f);
    }
}
