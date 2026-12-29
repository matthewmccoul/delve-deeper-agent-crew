#include "DDDemoInteractable.h"

#include "DDDemoDirector.h"

#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

// T008 outline and sight (plugin door header; DDDoors.cpp includes it the same way).
#include "DDFloorDoor.h"
#include "DDSceneCreature.h"
#include "DDTalker.h" // T011 reach: body component of a talker
#include "DDTorchHolder.h" // T011 reach: torch holders keep the point rule
#include "DDTraps.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

AActor* DDSightTargetOf(AActor* Thing)
{
    if (const ADDDemoInteractable* Marker = Cast<ADDDemoInteractable>(Thing))
    {
        if (Marker->LinkedDoor.IsValid())
        {
            return Marker->LinkedDoor.Get();
        }
    }
    return Thing;
}

// T008 look: a box counts only when it has real size. An actor whose mesh is empty (a torch holder's root, say) still
// gives a valid zero-size box sitting on its root, which is on the wall face; that box must not decide the aim.
static bool DDSolidBox(const FBox& Box)
{
    return Box.IsValid && FMath::Max3(Box.GetSize().X, Box.GetSize().Y, Box.GetSize().Z) >= 2.f;
}

bool DDLookAimOf(AActor* Goal, FVector& OutAim, float& OutSpread)
{
    if (!Goal)
    {
        return false;
    }
    // T008 look: the one aim point of a thing. The middle of its solid bounds (or of all its parts when none is solid),
    // and never below 25 cm above its root, so a plate lying flush with the floor is not hit by the floor itself.
    // The spread is half its widest horizontal extent (0 when it has no bounds).
    FBox Box = Goal->GetComponentsBoundingBox(false);
    if (!DDSolidBox(Box))
    {
        Box = Goal->GetComponentsBoundingBox(true);
    }
    const bool bSolid = DDSolidBox(Box);
    const FVector Root = Goal->GetActorLocation();
    OutAim = bSolid ? Box.GetCenter() : Root;
    OutAim.Z = FMath::Max(OutAim.Z, Root.Z + 25.f);
    OutSpread = bSolid ? FMath::Max(Box.GetExtent().X, Box.GetExtent().Y) : 0.f;

    // A class may give its own aim point: a torch holder's flame, a wall-placed trap plate's mouth. The spread stays.
    FVector Own;
    if (const ADDDemoInteractable* Marker = Cast<ADDDemoInteractable>(Goal))
    {
        if (Marker->GetOwnAimPoint(Own))
        {
            OutAim = Own;
        }
    }
    else if (const ADDTrapPlate* Plate = Cast<ADDTrapPlate>(Goal))
    {
        if (Plate->GetWallAimPoint(Own))
        {
            OutAim = Own;
        }
    }
    return true;
}

// T011 reach: the box that counts for reaching and aiming at a thing. False when the thing has no solid box, or is a
// torch holder (they keep the old point rule).
bool DDReachBoxOf(AActor* Thing, FBox& OutBox)
{
    if (!Thing || Cast<ADDTorchHolder>(Thing))
    {
        return false;
    }
    AActor* Goal = DDSightTargetOf(Thing);
    if (!Goal)
    {
        return false;
    }
    // A talker's box is its figure's box, never the owner actor's (for town people the owner may be the whole layout).
    if (Cast<ADDTalker>(Goal))
    {
        USceneComponent* Root = Goal->GetRootComponent();
        if (Root && Root->GetAttachParent())
        {
            OutBox = Root->GetAttachParent()->Bounds.GetBox();
            return DDSolidBox(OutBox);
        }
    }
    OutBox = Goal->GetComponentsBoundingBox(false);
    if (!DDSolidBox(OutBox))
    {
        OutBox = Goal->GetComponentsBoundingBox(true);
    }
    return DDSolidBox(OutBox);
}

// T011 reach: OutFlat = flat (XY) distance in cm from From to the nearest side of the reach box (0 inside its footprint);
// OutHeight = vertical gap from From.Z to the box's Z span (0 inside it). Without a reach box: Dist2D and |dZ| to
// Thing->GetActorLocation() (the old measure).
void DDReachGapOf(AActor* Thing, const FVector& From, float& OutFlat, float& OutHeight)
{
    FBox Box;
    if (DDReachBoxOf(Thing, Box))
    {
        const float Dx = FMath::Max3(float(Box.Min.X - From.X), 0.f, float(From.X - Box.Max.X));
        const float Dy = FMath::Max3(float(Box.Min.Y - From.Y), 0.f, float(From.Y - Box.Max.Y));
        OutFlat = FMath::Sqrt(Dx * Dx + Dy * Dy);
        OutHeight = FMath::Max3(float(Box.Min.Z - From.Z), 0.f, float(From.Z - Box.Max.Z));
        return;
    }
    if (!Thing)
    {
        OutFlat = BIG_NUMBER;
        OutHeight = BIG_NUMBER;
        return;
    }
    const FVector Where = Thing->GetActorLocation();
    OutFlat = FVector::Dist2D(From, Where);
    OutHeight = FMath::Abs(From.Z - Where.Z);
}

// T011 reach: true when the ray from Eye along unit Dir enters Box within MaxDist. OutHit = entry point (Eye itself
// when Eye is inside Box). Slab method; no engine helpers needed.
bool DDRayHitsBox(const FBox& Box, const FVector& Eye, const FVector& Dir, float MaxDist, FVector& OutHit)
{
    if (Box.IsInside(Eye))
    {
        OutHit = Eye;
        return true;
    }
    float TEnter = -BIG_NUMBER;
    float TExit = BIG_NUMBER;
    for (int32 Axis = 0; Axis < 3; ++Axis)
    {
        const float Origin = Eye[Axis];
        const float Slope = Dir[Axis];
        const float Lo = Box.Min[Axis];
        const float Hi = Box.Max[Axis];
        if (FMath::Abs(Slope) < 1e-6f)
        {
            if (Origin < Lo || Origin > Hi)
            {
                return false;
            }
            continue;
        }
        float T1 = (Lo - Origin) / Slope;
        float T2 = (Hi - Origin) / Slope;
        if (T1 > T2)
        {
            const float Tmp = T1;
            T1 = T2;
            T2 = Tmp;
        }
        TEnter = FMath::Max(TEnter, T1);
        TExit = FMath::Min(TExit, T2);
    }
    if (TEnter <= TExit && TEnter >= 0.f && TEnter <= MaxDist)
    {
        OutHit = Eye + Dir * TEnter;
        return true;
    }
    return false;
}

// T011 reach: sight test from the viewer's camera to Point (instead of the aim point). Same rules as DDTargetInSight,
// plus: a hit on the thing's body component (see below) counts as seeing the thing.
bool DDPointInSight(UWorld* World, APawn* Viewer, AActor* Thing, const FVector& Point)
{
    AActor* Goal = DDSightTargetOf(Thing);
    if (!World || !Viewer || !Goal)
    {
        return false;
    }
    // The eye is the camera, as DDChest's sight test uses it.
    FVector Eye = Viewer->GetPawnViewLocation();
    if (const APlayerController* PC = Cast<APlayerController>(Viewer->GetController()))
    {
        FRotator ViewRot;
        PC->GetPlayerViewPoint(Eye, ViewRot);
    }
    FCollisionQueryParams Params(SCENE_QUERY_STAT(DDTargetSight), true);
    Params.AddIgnoredActor(Viewer);
    TArray<AActor*> Mine;
    Viewer->GetAttachedActors(Mine);
    Params.AddIgnoredActors(Mine);
    // T008 talk in a fight: a talker sits on its own creature's figure, and its aim point lies inside that body, so the
    // creature's own body would always hide its talker. Only the talker's own creature is ignored here; every other body still blocks the sight.
    if (const ADDSceneCreature* OwnBody = Cast<ADDSceneCreature>(Goal->GetAttachParentActor()))
    {
        Params.AddIgnoredActor(OwnBody);
    }

    FHitResult Hit;
    const bool bHit = World->LineTraceSingleByChannel(Hit, Eye, Point, ECC_Visibility, Params);
    if (!bHit)
    {
        return true;
    }
    AActor* HitActor = Hit.GetActor();
    if (HitActor == Goal || (HitActor && HitActor->IsAttachedTo(Goal)))
    {
        return true;
    }
    // T011 reach: a talker's body (the figure it hangs on) counts as the talker being seen.
    if (ADDTalker* Talker = Cast<ADDTalker>(Goal))
    {
        USceneComponent* Root = Talker->GetRootComponent();
        USceneComponent* BodyParent = Root ? Root->GetAttachParent() : nullptr;
        if (BodyParent && Hit.GetComponent() == BodyParent)
        {
            return true;
        }
    }
    // T008 sight pieces: a layout piece the goal lists as "DDSightPiece:<piece id>" is part of the goal for this test,
    // so the slab in front of a carving does not hide it. Walls and every other piece still block the sight.
    if (UPrimitiveComponent* HitComp = Hit.GetComponent())
    {
        static const FString SightPrefix(TEXT("DDSightPiece:"));
        for (const FName& Tag : Goal->Tags)
        {
            const FString TagText = Tag.ToString();
            if (TagText.StartsWith(SightPrefix) && HitComp->ComponentHasTag(FName(*TagText.RightChop(SightPrefix.Len()))))
            {
                return true;
            }
        }
    }
    return false;
}

bool DDTargetInSight(UWorld* World, APawn* Viewer, AActor* Target)
{
    AActor* Goal = DDSightTargetOf(Target);
    if (!World || !Viewer || !Goal)
    {
        return false;
    }
    FVector Aim;
    float Spread = 0.f;
    DDLookAimOf(Goal, Aim, Spread);
    // T011 reach: the sight test itself is DDPointInSight, traced to the aim point here.
    return DDPointInSight(World, Viewer, Target, Aim);
}

ADDDemoInteractable::ADDDemoInteractable()
{
    PrimaryActorTick.bCanEverTick = true;
    Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
    SetRootComponent(Mesh);
    Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Label"));
    Label->SetupAttachment(Mesh);
    Label->SetHorizontalAlignment(EHTA_Center);
    // T006 names: letters 10 cm high (brief: the names were far too large at 28).
    Label->SetWorldSize(10.f);
    Label->SetTextRenderColor(FColor::White);
    Label->SetAbsolute(false, false, true);
    // T006 stray letters: a subclass that never calls Setup (the scene doors) would show the engine's default "Text".
    // Its label starts empty and hidden; Setup sets the name and decides visibility.
    Label->SetText(FText::GetEmpty());
    Label->SetHiddenInGame(true);
}

void ADDDemoInteractable::Setup(ADDDemoDirector* InDirector, EDDDemoKind InKind, const FString& InId,
                                const FString& InName, UStaticMesh* MeshAsset, const FVector& Scale,
                                const FLinearColor& Color)
{
    Director = InDirector;
    Kind = InKind;
    Id = InId;
    DisplayName = InName;
    Mesh->SetStaticMesh(MeshAsset);
    Mesh->SetWorldScale3D(Scale);
    // T006: a marker is a pointer, not a wall. Its cube sat at a door's centre 110 cm up and stopped the pawn in the
    // doorway. Pawns pass through it; the E prompt is found by distance (DDDemoCharacter::Tick), not by a trace.
    Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
    // T006 point 1: only the plain engine shapes take the flat colour. Imported /Game/ models keep their own
    // materials (painting them would flatten the look).
    if (MeshAsset && MeshAsset->GetPathName().StartsWith(TEXT("/Engine/")))
    {
        if (UMaterialInterface* Base =
                LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")))
        {
            if (UMaterialInstanceDynamic* Mat = Mesh->CreateDynamicMaterialInstance(0, Base))
            {
                Mat->SetVectorParameterValue(TEXT("Color"), Color);
            }
        }
    }
    Label->SetText(FText::FromString(InName));
    // T006: the floor-door marker's name ("Door"), the carving's, the boss's and the Mysterious Figure's names are not
    // drawn in the played game. Their E-key prompts still work.
    // A marker with no name shows no label (T006: the scene doors pass no name).
    Label->SetHiddenInGame(InName.IsEmpty() || InKind == EDDDemoKind::Door || InKind == EDDDemoKind::Carving ||
                           InKind == EDDDemoKind::Boss || InKind == EDDDemoKind::Figure);
    // Label floats just above the mesh's top, independent of the mesh scale (T006 names: close above the thing, 10 cm).
    const float Top = Mesh->Bounds.BoxExtent.Z;
    Label->SetWorldLocation(GetActorLocation() + FVector(0.f, 0.f, Top + 10.f));
}

FString ADDDemoInteractable::GetPrompt() const
{
    return Director.IsValid() ? Director->PromptFor(this) : FString();
}

void ADDDemoInteractable::Interact(bool bAlt)
{
    if (Director.IsValid())
    {
        Director->HandleInteract(this, bAlt);
    }
}

void ADDDemoInteractable::InteractMagic()
{
    if (Director.IsValid())
    {
        Director->HandleMagicInteract(this);
    }
}

void ADDDemoInteractable::GetActions(TArray<FDDDemoActionEntry>& Out) const
{
    Out.Reset();
    if (Director.IsValid())
    {
        Director->ActionsFor(this, Out);
    }
}

bool ADDDemoInteractable::GetCurrentAction(FDDDemoActionEntry& Out) const
{
    TArray<FDDDemoActionEntry> Actions;
    GetActions(Actions);
    if (Actions.Num() == 0)
    {
        return false;
    }
    const int32 Index = (ActionIndex >= 0 && ActionIndex < Actions.Num()) ? ActionIndex : 0;
    Out = Actions[Index];
    return true;
}

void ADDDemoInteractable::CycleAction()
{
    TArray<FDDDemoActionEntry> Actions;
    GetActions(Actions);
    ActionIndex = Actions.Num() > 1 ? (ActionIndex + 1) % Actions.Num() : 0;
}

void ADDDemoInteractable::RunAction(EDDDemoAction Action)
{
    if (Director.IsValid())
    {
        Director->PerformAction(this, Action);
    }
}

FString ADDDemoInteractable::BuildActionPrompt() const
{
    TArray<FDDDemoActionEntry> Actions;
    GetActions(Actions);
    if (Actions.Num() == 0)
    {
        return FString();
    }
    const int32 Index = (ActionIndex >= 0 && ActionIndex < Actions.Num()) ? ActionIndex : 0;

    // A lock is shown as "Locked" when it can be picked, and as "Stuck" when it can only be broken.
    bool bCanPick = false;
    for (const FDDDemoActionEntry& Entry : Actions)
    {
        bCanPick = bCanPick || Entry.Action == EDDDemoAction::Pick;
    }
    FString Prompt;
    if (bCanPick)
    {
        Prompt = TEXT("Locked      ");
    }
    else if (Actions[0].Action == EDDDemoAction::Break)
    {
        Prompt = TEXT("Stuck      ");
    }
    Prompt += FString::Printf(TEXT("E  %s"), *Actions[Index].Label);
    if (Actions.Num() > 1)
    {
        Prompt += FString::Printf(TEXT("      R  %s (%d of %d)"), *CycleLabel(), Index + 1, Actions.Num());
    }
    return Prompt;
}

void ADDDemoInteractable::HideStandIn()
{
    Mesh->SetHiddenInGame(true);
    Mesh->SetVisibility(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ADDDemoInteractable::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    // Keep the label facing the player camera.
    if (APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
    {
        const FVector ToCam = Cam->GetCameraLocation() - Label->GetComponentLocation();
        Label->SetWorldRotation(FRotator(0.f, ToCam.Rotation().Yaw, 0.f));
    }
}
