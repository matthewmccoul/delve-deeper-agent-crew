#include "DDDemoHUD.h"

#include "DDCombat.h"
#include "DDDebugNotes.h"
#include "DDDemoCharacter.h"
#include "DDDemoDirector.h"
#include "DDDemoInteractable.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDMenuStyle.h"
#include "DDRules.h"
#include "DDSceneCreature.h"
#include "DDTraps.h"
#include "DDTalker.h"
#include "DDTorchBag.h"
#include "DDTownFigure.h"

#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "Components/MeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"

namespace
{
const FLinearColor PanelFill(0.f, 0.f, 0.f, 0.45f);
const FLinearColor BarBack(0.f, 0.f, 0.f, 0.6f);
const FLinearColor GoldText(1.f, 0.85f, 0.3f);
const FLinearColor HpFill(0.8f, 0.15f, 0.15f);
const FLinearColor ManaFill(0.25f, 0.45f, 0.95f);
const FLinearColor XpFill(0.85f, 0.7f, 0.2f);
const FLinearColor ShapeFill(0.55f, 0.5f, 0.45f);
const FLinearColor BoneText(0.9f, 0.88f, 0.8f);

// PROPOSAL thresholds for the target's health word; the Systems Designer sets the real ones.
FString HealthWord(float Share)
{
    if (Share >= 0.8f) return TEXT("Unhurt");
    if (Share >= 0.5f) return TEXT("Bruised");
    if (Share >= 0.2f) return TEXT("Bloodied");
    return TEXT("Nearly dead");
}

// Shows an id such as "hobgoblin_scout" as "Hobgoblin scout" until words.json gives the display name.
FString TidyId(FName Id)
{
    FString S = Id.ToString().Replace(TEXT("_"), TEXT(" "));
    if (S.Len() > 0)
    {
        S[0] = FChar::ToUpper(S[0]);
    }
    return S;
}
}  // namespace

void ADDDemoHUD::BindStore(UDDGameStore* Store)
{
    if (BoundStore.IsValid())
    {
        BoundStore->OnMessage.RemoveDynamic(this, &ADDDemoHUD::OnStoreMessage);
        BoundStore->OnLogCleared.RemoveDynamic(this, &ADDDemoHUD::OnStoreLogCleared);
    }
    BoundStore = Store;
    if (Store)
    {
        Store->OnMessage.AddDynamic(this, &ADDDemoHUD::OnStoreMessage);
        Store->OnLogCleared.AddDynamic(this, &ADDDemoHUD::OnStoreLogCleared);
    }
}

// T008: a new, loaded or restored game drops the old game's lines from the message log.
void ADDDemoHUD::OnStoreLogCleared()
{
    LogLines.Empty();
}

void ADDDemoHUD::OnStoreMessage(FString Line)
{
    // Store lines are newer than the feed rows of the same frame, so they are kept at the end of the list.
    LogLines.Add(FDDHudLine{Line, FLinearColor(0.75f, 0.75f, 0.75f)});
    const int32 MaxStored = 50;
    if (LogLines.Num() > MaxStored)
    {
        LogLines.RemoveAt(0, LogLines.Num() - MaxStored);
    }
}

TArray<FString> ADDDemoHUD::WrapPx(const FString& Text, float MaxPx, UFont* Font, float Scale)
{
    TArray<FString> Out;
    TArray<FString> Words;
    Text.ParseIntoArray(Words, TEXT(" "));
    FString Line;
    for (const FString& W : Words)
    {
        const FString Try = Line.IsEmpty() ? W : Line + TEXT(" ") + W;
        float TW = 0.f, TH = 0.f;
        GetTextSize(Try, TW, TH, Font, Scale);
        if (!Line.IsEmpty() && TW > MaxPx)
        {
            Out.Add(Line);
            Line = W;
        }
        else
        {
            Line = Try;
        }
    }
    if (!Line.IsEmpty())
    {
        Out.Add(Line);
    }
    return Out;
}

void ADDDemoHUD::DrawBar(float X, float Y, float W, float H, float Fraction, const FLinearColor& Fill)
{
    DrawRect(BarBack, X, Y, W, H);
    DrawRect(Fill, X, Y, W * FMath::Clamp(Fraction, 0.f, 1.f), H);
}

UTexture2D* ADDDemoHUD::IconFor(FName ItemId)
{
    if (ItemId.IsNone())
    {
        return nullptr;
    }
    if (!IconCache.Contains(ItemId))
    {
        // Missing icons are cached as null, so the plain shape is drawn without retrying every frame.
        const FString Name = ItemId.ToString();
        const FString Path = FString::Printf(TEXT("/Game/T007/Icons/icon_%s.icon_%s"), *Name, *Name);
        IconCache.Add(ItemId, Cast<UTexture2D>(StaticLoadObject(UTexture2D::StaticClass(), nullptr, *Path)));
    }
    return IconCache[ItemId];
}

void ADDDemoHUD::DrawIconOrShape(FName ItemId, float X, float Y, float Size)
{
    if (UTexture2D* Tex = IconFor(ItemId))
    {
        DrawTexture(Tex, X, Y, Size, Size, 0.f, 0.f, 1.f, 1.f, FLinearColor::White);
    }
    else
    {
        DrawRect(ShapeFill, X + Size * 0.2f, Y + Size * 0.2f, Size * 0.6f, Size * 0.6f);
    }
}

// The display name words.json gives an item or spell ("items.<id>.name" or "spells.<id>.name"). Rules.Word returns the key
// itself when the file has no such entry; then the tidied id is shown.
static FString NameOf(const TCHAR* Section, FName Id)
{
    const FString Key = FString::Printf(TEXT("%s.%s.name"), Section, *Id.ToString());
    const FString Name = FDDRules::Get().Word(FName(*Key));
    return Name == Key ? TidyId(Id) : Name;
}

// The total XP the level after Level needs (150 for level 1 in rules.json). XpCap(L) is that threshold less one point,
// so the threshold is XpCap(Level - 1) + 1. -1 at the top level, where there is no next level.
static int32 NextLevelXp(int32 Level)
{
    if (FDDRules::Get().XpCap(Level) < 0)
    {
        return -1;
    }
    return FDDRules::Get().XpCap(Level - 1) + 1;
}

void ADDDemoHUD::DrawStatPanel(const FDDCharacter& Hero, UFont* Font, float Scale, float LineH, float& OutBottom)
{
    // Level and XP come from the selected class's own entry; the XP bar fills toward the next level's threshold.
    int32 Level = 1;
    int32 Xp = 0;
    FName ClassId = Hero.SelectedClass;
    for (const FDDClassProgress& P : Hero.Classes)
    {
        if (P.ClassId == Hero.SelectedClass)
        {
            Level = P.Level;
            Xp = P.Xp;
        }
    }
    const int32 XpMark = NextLevelXp(Level);
    // MaxHpOf and MaxManaOf are the store's facts; they must be made public (sw-join).
    const UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    const int32 MaxHp = Store ? FMath::Max(1, Store->MaxHpOf(Hero)) : 1;
    const int32 MaxMana = Store ? FMath::Max(0, Store->MaxManaOf(Hero)) : 0;

    const float X = 8.f * Scale;
    const float Y = 8.f * Scale;
    const float PanelW = 330.f * Scale;
    const float BarH = 18.f * Scale;
    const float Gap = 6.f * Scale;
    // T008 afflictions: "Stunned" and "Poisoned" get their own row inside the panel, under the XP bar, in bright amber.
    // Nothing is drawn, and the panel does not grow, when neither applies.
    FString AffWords;
    if (Store && Store->IsStunned(Hero.Id))
    {
        AffWords += TEXT("Stunned");
    }
    if (Hero.PoisonDaysLeft > 0)
    {
        AffWords += AffWords.IsEmpty() ? TEXT("Poisoned") : TEXT("   Poisoned");
    }
    const float AffRowH = AffWords.IsEmpty() ? 0.f : LineH;
    const float PanelH = 16.f * Scale + LineH + 3.f * (BarH + Gap) + AffRowH;
    DrawRect(PanelFill, X, Y, PanelW, PanelH);

    float Row = Y + 8.f * Scale;
    DrawText(FString::Printf(TEXT("%s   Lv %d %s   Fatigue %d"), *Hero.Name, Level, *TidyId(ClassId), Hero.Fatigue), BoneText, X + 8.f * Scale, Row, Font, Scale); // T008 fatigue readout
    Row += LineH;

    const float BarX = X + 8.f * Scale;
    const float BarW = PanelW - 16.f * Scale;
    DrawBar(BarX, Row, BarW, BarH, static_cast<float>(Hero.HitPoints) / MaxHp, HpFill);
    DrawText(FString::Printf(TEXT("HP %d / %d%s"), Hero.HitPoints, MaxHp, UDDGameStore::IsWeary(Hero) ? TEXT("   Weary") : TEXT("")), FLinearColor::White, BarX + 6.f * Scale, Row, Font, Scale);
    Row += BarH + Gap;

    const float ManaFrac = MaxMana > 0 ? static_cast<float>(Hero.Mana) / MaxMana : 0.f;
    DrawBar(BarX, Row, BarW, BarH, ManaFrac, ManaFill);
    DrawText(FString::Printf(TEXT("Mana %d / %d"), Hero.Mana, MaxMana), FLinearColor::White, BarX + 6.f * Scale, Row, Font, Scale);
    Row += BarH + Gap;

    DrawBar(BarX, Row, BarW, BarH, XpMark > 0 ? static_cast<float>(Xp) / XpMark : 0.f, XpFill);
    DrawText(FString::Printf(TEXT("XP %d / %d"), Xp, XpMark), FLinearColor::White, BarX + 6.f * Scale, Row, Font, Scale);
    Row += BarH + Gap;

    // T008 afflictions row: bright amber, so a stun or poison reads at a glance.
    if (!AffWords.IsEmpty())
    {
        DrawText(AffWords, FLinearColor(1.f, 0.85f, 0.2f), BarX, Row, Font, Scale);
    }

    OutBottom = Y + PanelH;
}

void ADDDemoHUD::DrawGearBlock(const FDDCharacter& Hero, UFont* Font, float Scale, float LineH, float X, float Y)
{
    // Worn weapon (a lit torch sits in the weapon slot too) and shield, labelled.
    const float Size = 48.f * Scale;
    const float Pad = 8.f * Scale;
    const float Width = 300.f * Scale;
    // T007 sw-arms-color: each name gets its own column (weapon: up to the shield box; shield: to the panel's edge).
    // A name is wrapped to at most two lines at a space; see FitName below for the shrink and "..." rules.
    const float SmallScale = Scale * 0.8f;
    const float NameRow = LineH * 0.8f;
    const float WeaponCol = Size + 6.f * Scale;
    const float ShieldX = X + Pad + Size + 12.f * Scale;
    const float ShieldCol = X + Width - Pad - ShieldX;
    DrawRect(PanelFill, X, Y, Width, Size + 2.f * Pad + 2.f * NameRow);
    DrawIconOrShape(Hero.Equipment.Weapon.Id, X + Pad, Y + Pad, Size);
    DrawIconOrShape(Hero.Equipment.Shield.Id, ShieldX, Y + Pad, Size);

    // T007 mend-4: a name is first tried at the small size; if it does not fit in two lines of the box, it is made
    // smaller (in steps, down to 60% of the panel scale). Only when even that is too wide is it cut with "...".
    const float MinScale = Scale * 0.6f;
    const float ScaleStep = Scale * 0.05f;
    auto WidthAt = [this, Font](const FString& S, float Sc) -> float
    {
        float W = 0.f, H = 0.f;
        GetTextSize(S, W, H, Font, Sc);
        return W;
    };
    // Splits Text into at most two lines that each fit MaxWidth at scale Sc, breaking at spaces. False if it cannot.
    auto SplitAt = [&WidthAt](const FString& Text, float Sc, float MaxWidth, TArray<FString>& Out) -> bool
    {
        Out.Reset();
        FString Rest = Text.TrimStartAndEnd();
        for (;;)
        {
            if (Rest.IsEmpty())
            {
                return true;
            }
            if (WidthAt(Rest, Sc) <= MaxWidth)
            {
                if (Out.Num() >= 2)
                {
                    return false;
                }
                Out.Add(Rest);
                return true;
            }
            if (Out.Num() >= 1)
            {
                return false;
            }
            int32 Cut = Rest.Len();
            while (Cut > 1 && WidthAt(Rest.Left(Cut), Sc) > MaxWidth)
            {
                --Cut;
            }
            const int32 Space = Rest.Left(Cut).Find(TEXT(" "), ESearchCase::IgnoreCase, ESearchDir::FromEnd);
            if (Space <= 0)
            {
                return false;
            }
            Out.Add(Rest.Left(Space).TrimStartAndEnd());
            Rest = Rest.Mid(Space).TrimStartAndEnd();
        }
    };
    // Returns the scale the name was fitted at; Out holds its lines.
    auto FitName = [&WidthAt, &SplitAt, SmallScale, MinScale, ScaleStep](const FString& Text, float MaxWidth, TArray<FString>& Out) -> float
    {
        for (float Sc = SmallScale; Sc >= MinScale - 0.001f; Sc -= ScaleStep)
        {
            if (SplitAt(Text, Sc, MaxWidth, Out))
            {
                return Sc;
            }
        }
        // Still too wide at the smallest size: one line, cut with "..." (a last resort, logged).
        UE_LOG(LogTemp, Warning, TEXT("DDDemoHUD: name '%s' is cut to fit its box even at the smallest size"), *Text);
        FString Part = Text;
        while (Part.Len() > 1 && WidthAt(Part + TEXT("..."), MinScale) > MaxWidth)
        {
            Part.RemoveAt(Part.Len() - 1, 1);
        }
        Out.Reset();
        Out.Add(Part + TEXT("..."));
        return MinScale;
    };

    const FString WeaponName = Hero.Equipment.Weapon.Id.IsNone() ? TEXT("Hand empty") : NameOf(TEXT("items"), Hero.Equipment.Weapon.Id);
    const FString ShieldName = Hero.Equipment.Shield.Id.IsNone() ? TEXT("No shield") : NameOf(TEXT("items"), Hero.Equipment.Shield.Id);
    // T007 mend-4: each name is drawn at the scale FitName chose for it (smaller only for a long word).
    TArray<FString> WeaponLines;
    TArray<FString> ShieldLines;
    const float WeaponScale = FitName(WeaponName, WeaponCol, WeaponLines);
    const float ShieldScale = FitName(ShieldName, ShieldCol, ShieldLines);
    for (int32 I = 0; I < WeaponLines.Num(); ++I)
    {
        DrawText(WeaponLines[I], BoneText, X + Pad, Y + Pad + Size + 2.f * Scale + I * NameRow, Font, WeaponScale);
    }
    for (int32 I = 0; I < ShieldLines.Num(); ++I)
    {
        DrawText(ShieldLines[I], BoneText, ShieldX, Y + Pad + Size + 2.f * Scale + I * NameRow, Font, ShieldScale);
    }
    (void)LineH;
}

void ADDDemoHUD::DrawQuickBar(const FDDCharacter& Hero, UFont* Font, float Scale, float X, float Y, float SlotSize)
{
    // Six quick places, keys 1 to 6: spells first, then consumables from the pack, in pack order.
    struct FQuick { FName Id; bool bSpell; int32 Count; };
    TArray<FQuick> Quick;
    for (const FName& Spell : Hero.Spells)
    {
        Quick.Add(FQuick{Spell, true, 0});
    }
    for (const FDDItemStack& Stack : Hero.Pack)
    {
        const FDDItem* Item = FDDRules::Get().FindItem(Stack.Id);
        if (Item && Item->Slot == EDDSlot::Consumable)
        {
            Quick.Add(FQuick{Stack.Id, false, Stack.Count});
        }
    }

    const float Gap = 6.f * Scale;
    // T007 hands-d: the held weapon and the shield are the two small pictures in this same row, to the left of slot 1,
    // so the hands stay free and no panel lies over the right hand.
    const FName EquipIds[2] = { Hero.Equipment.Weapon.Id, Hero.Equipment.Shield.Id };
    const FString EquipCaps[2] = { TEXT("Hand"), TEXT("Shield") };
    for (int32 E = 0; E < 2; ++E)
    {
        const float EX = X - (2 - E) * (SlotSize + Gap);
        DrawRect(PanelFill, EX, Y, SlotSize, SlotSize);
        DrawText(EquipCaps[E], BoneText, EX + 4.f * Scale, Y + 2.f * Scale, Font, Scale * 0.6f);
        DrawIconOrShape(EquipIds[E], EX + 6.f * Scale, Y + 6.f * Scale, SlotSize - 12.f * Scale);
    }
    for (int32 Slot = 0; Slot < 6; ++Slot)
    {
        const float SX = X + Slot * (SlotSize + Gap);
        DrawRect(PanelFill, SX, Y, SlotSize, SlotSize);
        DrawText(FString::FromInt(Slot + 1), BoneText, SX + 4.f * Scale, Y + 2.f * Scale, Font, Scale * 0.8f);
        if (Quick.IsValidIndex(Slot))
        {
            const FQuick& Q = Quick[Slot];
            DrawIconOrShape(Q.Id, SX + 6.f * Scale, Y + 6.f * Scale, SlotSize - 12.f * Scale);
            const FString Label = Q.bSpell ? NameOf(TEXT("spells"), Q.Id) : FString::Printf(TEXT("%s x%d"), *NameOf(TEXT("items"), Q.Id), Q.Count);
            DrawText(Label, BoneText, SX + 2.f * Scale, Y + SlotSize + 2.f * Scale, Font, Scale * 0.7f);
        }
    }
}

// T008 fix (D-A2-3, sloppy PROPOSAL, tune later): the creature the hero faces now. The view is traced forward; a wall
// (full height, as in the rules) that blocks sight ends it, and only a living creature closer than that counts.
// Values are placeholders: kFaceRangeCm is the look distance, kFaceRadiusCm the sweep thickness, kFightKeepCm the
// distance within which the creature still being fought keeps the box while the hero looks away.
namespace DDTargetPanel
{
    constexpr float kFaceRangeCm = 300.f;
    constexpr float kFaceRadiusCm = 25.f;
    constexpr float kFightKeepCm = 250.f;

    const ADDSceneCreature* FacedCreature(UWorld* World, const FVector& Eye, const FVector& Fwd, const AActor* Hero)
    {
        if (!World)
        {
            return nullptr;
        }
        const FVector End = Eye + Fwd * kFaceRangeCm;
        const FCollisionShape Shape = FCollisionShape::MakeSphere(kFaceRadiusCm);
        FCollisionQueryParams Params(SCENE_QUERY_STAT(DDTargetPanelFaced), false);
        Params.AddIgnoredActor(Hero);

        // Nearest thing that blocks sight and is not a creature: the view stops there.
        float WallDist = kFaceRangeCm;
        TArray<FHitResult> Walls;
        if (World->SweepMultiByChannel(Walls, Eye, End, FQuat::Identity, ECC_Visibility, Shape, Params))
        {
            for (const FHitResult& H : Walls)
            {
                if (H.GetActor() && !H.GetActor()->IsA<ADDSceneCreature>())
                {
                    WallDist = FMath::Min(WallDist, H.Distance);
                }
            }
        }

        // Nearest living creature that is closer than the wall.
        const ADDSceneCreature* Best = nullptr;
        float BestDist = WallDist;
        TArray<FHitResult> Hits;
        if (World->SweepMultiByChannel(Hits, Eye, End, FQuat::Identity, ECC_Pawn, Shape, Params))
        {
            for (const FHitResult& H : Hits)
            {
                const ADDSceneCreature* C = Cast<ADDSceneCreature>(H.GetActor());
                if (C && !C->IsDead() && H.Distance < BestDist)
                {
                    Best = C;
                    BestDist = H.Distance;
                }
            }
        }
        return Best;
    }
}

void ADDDemoHUD::DrawTargetPanel(UFont* Font, float Scale, float LineH, float X, float Y)
{
    // T008 fix (D-A2-3): the creature the hero faces now, or the one still fought within a few steps. Nothing else:
    // when there is none, the box is not drawn.
    const ADDDemoCharacter* Player = Cast<ADDDemoCharacter>(GetOwningPawn());
    APlayerController* PC = GetOwningPlayerController();
    if (!Player || !PC)
    {
        return;
    }
    FVector Eye = FVector::ZeroVector;
    FRotator ViewRot = FRotator::ZeroRotator;
    PC->GetPlayerViewPoint(Eye, ViewRot);
    const ADDSceneCreature* Target = DDTargetPanel::FacedCreature(GetWorld(), Eye, ViewRot.Vector(), Player);
    if (!Target && Player->FightOn())
    {
        const UDDCombatComponent* Combat = Player->FindComponentByClass<UDDCombatComponent>();
        const ADDSceneCreature* Last = Combat ? Combat->LastTarget() : nullptr;
        if (Last && !Last->IsDead() && FVector::Dist(Last->GetActorLocation(), Player->GetActorLocation()) <= DDTargetPanel::kFightKeepCm)
        {
            Target = Last;
        }
    }
    if (!Target || Target->IsDead())
    {
        return;
    }
    const float Width = 0.18f * Canvas->ClipX;
    DrawRect(PanelFill, X, Y, Width, LineH * 2.f + 16.f * Scale);
    DrawText(NameOf(TEXT("monsters"), Target->GetMonsterId()), BoneText, X + 8.f * Scale, Y + 8.f * Scale, Font, Scale);
    DrawText(HealthWord(Target->HealthShare()), FLinearColor(1.f, 0.6f, 0.5f), X + 8.f * Scale, Y + 8.f * Scale + LineH, Font, Scale);
}

// T008 outline (sw-outline-3): the box the frame goes round is the box of the VISIBLE mesh parts of the target. A noticing
// sphere, a name sign or a solid blocker that is not seen does not stretch it. A target with no visible mesh falls back to
// its solid parts, then to all its parts.
// A mesh part that is registered, visible and has a size. An empty mesh slot (a bare root with no asset) has no size and
// is skipped: it would only add a point at the actor's location, which made Hobb's frame come out as a zero-size box.
static bool DDIsDrawnPart(const UPrimitiveComponent* Part)
{
    return Part && Part->IsRegistered() && Part->IsVisible() && !Part->bHiddenInGame && !Part->Bounds.BoxExtent.IsNearlyZero();
}

// Visible mesh parts of one actor only (no fallback). Used for the target and for the actor it is attached to.
static FBox DDVisibleMeshBounds(const AActor* Actor)
{
    FBox Box(ForceInit);
    if (!Actor)
    {
        return Box;
    }
    TArray<UMeshComponent*> Meshes;
    Actor->GetComponents<UMeshComponent>(Meshes);
    for (const UMeshComponent* Mesh : Meshes)
    {
        if (DDIsDrawnPart(Mesh))
        {
            Box += Mesh->Bounds.GetBox();
        }
    }
    return Box;
}

// A door's leaf: the static mesh part named Leaf (DDSceneDoor and DDFloorDoor both make one). The frame, the wall piece
// the door hangs in and the blocker are not the door, so the outline goes round the leaf alone.
static const UStaticMeshComponent* DDDoorLeafOf(const AActor* Door)
{
    TArray<UStaticMeshComponent*> Parts;
    Door->GetComponents<UStaticMeshComponent>(Parts);
    for (const UStaticMeshComponent* Part : Parts)
    {
        if (Part && Part->GetFName() == FName(TEXT("Leaf")))
        {
            return Part;
        }
    }
    return nullptr;
}

// T008 outline (sw-outline-5): a talker has no mesh of its own. The figure it is attached to draws him (DDSceneLayout
// AddTalker attaches the talker to the figure). The figure's own bounds take in his props (crate, crutch, sack), so the
// frame is built from the person alone: 60 cm square on the pelvis bone, from the floor up to the head bone plus 15 cm.
// Returns an invalid box when the figure or its bones are missing.
static FBox DDTalkerBodyBox(const AActor* Talker)
{
    FBox Box(ForceInit);
    const USceneComponent* Root = Talker->GetRootComponent();
    const USkeletalMeshComponent* Figure = Root ? Cast<USkeletalMeshComponent>(Root->GetAttachParent()) : nullptr;
    if (!Figure || !Figure->IsRegistered())
    {
        return Box;
    }
    const int32 PelvisIdx = Figure->GetBoneIndex(FName(TEXT("pelvis")));
    const int32 HeadIdx = Figure->GetBoneIndex(FName(TEXT("head")));
    if (PelvisIdx < 0 || HeadIdx < 0)
    {
        return Box;
    }
    const FVector Pelvis = Figure->GetBoneLocation(FName(TEXT("pelvis")));
    const FVector Head = Figure->GetBoneLocation(FName(TEXT("head")));
    const float Floor = Talker->GetActorLocation().Z;
    Box = FBox(FVector(Pelvis.X - 30.f, Pelvis.Y - 30.f, Floor), FVector(Pelvis.X + 30.f, Pelvis.Y + 30.f, Head.Z + 15.f));
    return Box;
}

// The talker's frame box must be a person's size on every side: a side under 20 cm or over 120 cm means the bones gave a
// wrong box, so the fallback person stands in its place.
static bool DDPersonSized(const FBox& Box)
{
    if (!Box.IsValid)
    {
        return false;
    }
    const FVector Size = Box.GetSize();
    return Size.GetMin() >= 20.f && Size.GetMax() <= 120.f;
}

// When a talker's body box is not person-sized (DDPersonSized), a person stands at that spot instead:
// 60 cm wide and deep, 180 cm high, standing on the spot's floor level.
static FBox DDPersonBoxAt(const FVector& Spot)
{
    return FBox(Spot - FVector(30.f, 30.f, 0.f), Spot + FVector(30.f, 30.f, 180.f));
}

static FBox DDOutlineBounds(const AActor* Target)
{
    // A door is outlined round its leaf alone.
    if (const UStaticMeshComponent* Leaf = DDDoorLeafOf(Target))
    {
        if (DDIsDrawnPart(Leaf))
        {
            return Leaf->Bounds.GetBox();
        }
    }

    // T008 outline (sw-outline-5): a talker is framed round the person alone, from his bones, and a person-sized check
    // guards it on both sides. No attach-parent step: for a talker that is the whole town layout.
    if (Target->IsA<ADDTalker>())
    {
        const FBox Body = DDTalkerBodyBox(Target);
        if (DDPersonSized(Body))
        {
            return Body;
        }
        return DDPersonBoxAt(Target->GetActorLocation());
    }

    // T008 fight view (sw-fight-view-2): a creature is framed round its posed bones, not its mesh bounds (those ran far past it).
    if (const ADDSceneCreature* Creature = Cast<ADDSceneCreature>(Target))
    {
        return Creature->PosedBodyBox();
    }

    FBox Box = DDVisibleMeshBounds(Target);
    if (!Box.IsValid)
    {
        Box = DDVisibleMeshBounds(Target->GetAttachParentActor());
    }
    if (!Box.IsValid)
    {
        Box = Target->GetComponentsBoundingBox(false);
    }
    if (!Box.IsValid)
    {
        Box = Target->GetComponentsBoundingBox(true);
    }
    return Box;
}

// T008 outline (sw-outline-3): the screen box of the 12 edges of a world box, in canvas pixels (the same space DrawRect
// uses, from AHUD::Project). A point behind the eye is never projected; an edge that crosses the plane just in front of
// the eye is cut there first. So one corner behind the hero no longer hides the whole frame. The box is then clamped to
// the canvas, and the caller draws the frame closed. Returns false when nothing of the box is in front of the eye, or
// when the box lies wholly off the canvas.
static bool DDOutlineScreenBox(const AHUD* Hud, const FVector& Eye, const FVector& Forward, const FBox& Box,
                               float ClipW, float ClipH, float& MinX, float& MinY, float& MaxX, float& MaxY)
{
    constexpr float NearCm = 5.f;
    FVector Corners[8];
    for (int32 C = 0; C < 8; ++C)
    {
        Corners[C] = FVector((C & 1) ? Box.Max.X : Box.Min.X, (C & 2) ? Box.Max.Y : Box.Min.Y, (C & 4) ? Box.Max.Z : Box.Min.Z);
    }

    bool bAny = false;
    auto Add = [&](const FVector& World)
    {
        const FVector S = Hud->Project(World, false);
        if (!bAny)
        {
            MinX = MaxX = S.X;
            MinY = MaxY = S.Y;
            bAny = true;
            return;
        }
        MinX = FMath::Min(MinX, S.X);
        MaxX = FMath::Max(MaxX, S.X);
        MinY = FMath::Min(MinY, S.Y);
        MaxY = FMath::Max(MaxY, S.Y);
    };

    for (int32 A = 0; A < 8; ++A)
    {
        for (int32 Axis = 0; Axis < 3; ++Axis)
        {
            const int32 Bit = 1 << Axis;
            if (A & Bit)
            {
                continue;
            }
            const FVector P0 = Corners[A];
            const FVector P1 = Corners[A | Bit];
            const float D0 = FVector::DotProduct(P0 - Eye, Forward);
            const float D1 = FVector::DotProduct(P1 - Eye, Forward);
            const bool bIn0 = D0 >= NearCm;
            const bool bIn1 = D1 >= NearCm;
            if (!bIn0 && !bIn1)
            {
                continue;
            }
            if (bIn0 && bIn1)
            {
                Add(P0);
                Add(P1);
                continue;
            }
            // Cut the edge where it crosses the near plane (D0 and D1 differ here, so the divisor is not zero).
            const float T = (NearCm - D0) / (D1 - D0);
            const FVector Cut = FMath::Lerp(P0, P1, T);
            if (bIn0)
            {
                Add(P0);
                Add(Cut);
            }
            else
            {
                Add(Cut);
                Add(P1);
            }
        }
    }
    if (!bAny)
    {
        return false;
    }
    if (MaxX < 0.f || MinX > ClipW || MaxY < 0.f || MinY > ClipH)
    {
        return false;
    }
    // T008 outline fit (brief item 3, sw-fight-view-1): a box with a corner at or behind the near plane has cut points
    // that project far off the canvas; the clamp below would then draw a frame from top to bottom of the screen.
    // When such a box fills most of the canvas, draw no frame rather than a frame that is not the target's.
    bool bNearPlane = false;
    for (int32 C = 0; C < 8; ++C)
    {
        if (FVector::DotProduct(Corners[C] - Eye, Forward) < NearCm)
        {
            bNearPlane = true;
            break;
        }
    }
    if (bNearPlane && ((MaxY - MinY) > 0.9f * ClipH || (MaxX - MinX) > 0.9f * ClipW))
    {
        return false;
    }
    MinX = FMath::Clamp(MinX, 0.f, ClipW);
    MaxX = FMath::Clamp(MaxX, 0.f, ClipW);
    MinY = FMath::Clamp(MinY, 0.f, ClipH);
    MaxY = FMath::Clamp(MaxY, 0.f, ClipH);
    return true;
}

void ADDDemoHUD::DrawHUD()
{
    Super::DrawHUD();
    if (!Canvas)
    {
        return;
    }
    UFont* Font = GEngine->GetMediumFont();
    const float Scale = FMath::Max(1.f, Canvas->ClipY / 900.f);
    const float LineH = 22.f * Scale;
    const float ClipW = Canvas->ClipX;
    const float ClipH = Canvas->ClipY;

    ADDDemoDirector* Director = nullptr;
    for (TActorIterator<ADDDemoDirector> It(GetWorld()); It; ++It)
    {
        Director = *It;
        break;
    }

    // The store: bind its OnMessage once, then read the active adventurer from it.
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (Store && BoundStore.Get() != Store)
    {
        BindStore(Store);
    }
    FDDCharacter Hero;
    const bool bHero = Store && Store->GetCharacter(Store->GetActiveCharacterId(), Hero);

    // Stat panel, top left.
    float Y = 8.f;
    if (bHero)
    {
        DrawStatPanel(Hero, Font, Scale, LineH, Y);
        Y += 8.f * Scale;
    }

    // Day and gold, top right.
    if (Store)
    {
        const FString DayGold = FString::Printf(TEXT("Day %d   %d gold"), Store->GetDay(), bHero ? Hero.Gold : 0);
        float TW = 0.f, TH = 0.f;
        GetTextSize(DayGold, TW, TH, Font, Scale);
        DrawRect(PanelFill, ClipW - TW - 24.f * Scale, 8.f * Scale, TW + 16.f * Scale, TH + 12.f * Scale);
        DrawText(DayGold, GoldText, ClipW - TW - 16.f * Scale, 14.f * Scale, Font, Scale);
    }

    // Status box, under the stat panel.
    TArray<FString> Status;
    if (Director)
    {
        Status = Director->GetStatusLines();
    }
    Status.Add(TEXT("WASD move   Mouse look   Space jump   E interact   Q alternate   R other ways   T torch   N map"));
    // T008 sw-small-gaps item 5: the key line also names F search, M magic, Z rest and X flee, on its own line.
    // The box is widened only if its widest line would not fit the 760 px box (1600 by 900 keeps it at 760).
    Status.Add(TEXT("F search   M magic   Z rest   X flee"));
    float StatusW = 760.f * Scale;
    for (const FString& S : Status)
    {
        float SW = 0.f, SH = 0.f;
        GetTextSize(S, SW, SH, Font, Scale);
        StatusW = FMath::Max(StatusW, SW + 32.f * Scale);
    }
    const float StatusTop = Y;
    DrawRect(PanelFill, 8.f, StatusTop, StatusW, (Status.Num() * LineH) + 16.f);
    float SY = StatusTop + 8.f;
    for (const FString& S : Status)
    {
        DrawText(S, FLinearColor(0.85f, 0.9f, 1.f), 16.f, SY, Font, Scale);
        SY += LineH;
    }
    Y = StatusTop + (Status.Num() * LineH) + 16.f;
    // T008 sw-float-1: the lowest pixel of the top-left boxes; floats are kept below it.
    float FloatTopBand = Y;

    // Debug Notes, a named box under the status box (DDDebugNotes.h). Hidden when its SetVisible is false.
    if (const UDDDebugNotes* Notes = Director ? UDDDebugNotes::Find(Director) : nullptr)
    {
        if (Notes->IsVisible())
        {
            const TArray<FDDDebugNoteLine>& Lines = Notes->GetLines();
            const float BoxY = Y + 8.f;
            DrawRect(PanelFill, 8.f, BoxY, 760.f * Scale, ((Lines.Num() + 1) * LineH) + 16.f);
            FloatTopBand = FMath::Max(FloatTopBand, BoxY + ((Lines.Num() + 1) * LineH) + 16.f); // T008 sw-float-1
            float NY = BoxY + 8.f;
            DrawText(UDDDebugNotes::Title, FLinearColor(0.6f, 0.65f, 0.75f), 16.f, NY, Font, Scale);
            NY += LineH;
            for (const FDDDebugNoteLine& Line : Lines)
            {
                DrawText(Line.Text, Line.Colour, 16.f, NY, Font, Scale);
                NY += LineH;
            }
        }
    }

    // Target panel, top right of centre: the creature last targeted, its name and health word.
    DrawTargetPanel(Font, Scale, LineH, 0.61f * ClipW, 8.f * Scale);

    // Mine map (T007): small map upper right, under the day and gold panel; hidden in town.
    const bool bTownMap = GetWorld() && GetWorld()->GetMapName().Contains(TEXT("TownLevel"));
    if (!bTownMap && MapSource && MapSource->HasFloor())
    {
        MapSource->DrawSmall(this, Scale, MapHeroCell, MapHeroDeg, ClipW - (190.f + 8.f) * Scale, 48.f * Scale);
        FloatTopBand = FMath::Max(FloatTopBand, (48.f + 190.f) * Scale); // T008 sw-float-1: the map's lowest pixel
    }
    DDCombat::SetFloatTopBand(FloatTopBand + 8.f * Scale); // T008 sw-float-1: one band for the full width (conservative)

    // Crosshair and prompt, centre. (The "X: Flee" prompt is drawn after the message feed, see below.)
    const float CX = ClipW * 0.5f;
    const float CY = ClipH * 0.5f;
    DrawRect(FLinearColor::White, CX - 2.f, CY - 2.f, 4.f, 4.f);
    // T008 outline: the one target the hero can use (the one the prompt names) gets a 2 px Torch amber frame.
    // Style guide U2: nothing else uses that outline. It is drawn only when no page is open (see below).
    AActor* Outlined = nullptr;
    const ADDDemoCharacter* Player = Cast<ADDDemoCharacter>(GetOwningPawn());
    if (Player)
    {
        if (ADDDemoInteractable* Focus = Player->GetFocus())
        {
            // T008 outline: a door marker's frame goes round its door (a door is its own target).
            Outlined = DDSightTargetOf(Focus);
            // T008 fight view (sw-fight-view-4): a creature's talker is the focus, so the frame goes round the creature itself.
            if (ADDSceneCreature* FocusCreature = Cast<ADDSceneCreature>(Focus->GetAttachParentActor()))
            {
                Outlined = FocusCreature;
            }
            const FString Prompt = Focus->GetPrompt();
            float W = 0.f, H = 0.f;
            GetTextSize(Prompt, W, H, Font, Scale * 1.2f);
            DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.6f), CX - W * 0.5f - 12.f, CY + 60.f, W + 24.f, H + 12.f);
            DrawText(Prompt, GoldText, CX - W * 0.5f, CY + 66.f, Font, Scale * 1.2f);
        }
        else
        {
            // T007 sw-doors: a noticed pressure plate with nothing else in focus can be disarmed with E.
            if (ADDTrapPlate* Plate = DDTraps::NoticedPlateActorNear(GetWorld()))
            {
                Outlined = Plate;
                const FString Prompt = TEXT("E  Disarm the plate");
                float W = 0.f, H = 0.f;
                GetTextSize(Prompt, W, H, Font, Scale * 1.2f);
                DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.6f), CX - W * 0.5f - 12.f, CY + 60.f, W + 24.f, H + 12.f);
                DrawText(Prompt, GoldText, CX - W * 0.5f, CY + 66.f, Font, Scale * 1.2f);
            }
        }
    }

    // T008 outline: four 2 px bars round the screen box of the target's bounds. Not drawn while a page is open.
    // A corner behind the eye is cut at the near plane (DDOutlineScreenBox), so a close target still gets its frame.
    if (Outlined && Player)
    {
        APlayerController* PC = GetOwningPlayerController();
        const bool bOpen = Player->NoPageOpen();
        const FBox Box = DDOutlineBounds(Outlined);
        FVector Eye = FVector::ZeroVector;
        FRotator ViewRot = FRotator::ZeroRotator;
        if (PC)
        {
            PC->GetPlayerViewPoint(Eye, ViewRot);
        }
        float MinX = 0.f, MinY = 0.f, MaxX = 0.f, MaxY = 0.f;
        bool bFrame = PC && Box.IsValid && bOpen
            && DDOutlineScreenBox(this, Eye, ViewRot.Vector(), Box, ClipW, ClipH, MinX, MinY, MaxX, MaxY);
        if (bFrame && Cast<ADDSceneCreature>(Outlined))
        {
            // T008 fight view (sw-fight-view-2, mended sw-fight-view-3): only a creature's frame is cut to the free band,
            // from below the status, debug and map boxes (FloatTopBand) down to the hotbar's top edge (BarY, same formula
            // as below). A creature always keeps a frame, cut to the free space, even when it fills that space.
            // Doors, plates, chests, talkers and the rest keep the frame they had before sw-fight-view-2 (no cut).
            const float FreeBottom = ClipH - 40.f * Scale - 56.f * Scale;
            MinY = FMath::Max(MinY, FloatTopBand);
            MaxY = FMath::Min(MaxY, FreeBottom);
            if (MaxY <= MinY)
            {
                bFrame = false;
            }
        }

        if (bFrame)
        {
            const FLinearColor Amber = DDMenuStyle::TorchAmber();
            const float T = 2.f;
            const float W = FMath::Max(MaxX - MinX, T);
            const float H = FMath::Max(MaxY - MinY, T);
            DrawRect(Amber, MinX, MinY, W, T);                 // top
            DrawRect(Amber, MinX, MinY + H - T, W, T);         // bottom
            DrawRect(Amber, MinX, MinY, T, H);                 // left
            DrawRect(Amber, MinX + W - T, MinY, T, H);         // right
        }
    }

    // Win page, stays up once the demo is over (DD-DESC-01; T008 sw-toll). The lines come from the director:
    // the hero's name, the day, how the boss was passed, and the press-E return to the town.
    if (Director && Director->IsDemoOver())
    {
        DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.88f), 0.f, 0.f, ClipW, ClipH);
        const TArray<FString> Page = Director->WinPageLines();
        const FLinearColor BodyText(0.92f, 0.9f, 0.84f, 1.f);
        float PageY = CY - 130.f * Scale;
        for (int32 i = 0; i < Page.Num(); ++i)
        {
            const bool bTitle = (i == 0);
            const float TextScale = bTitle ? Scale * 2.f : Scale * 1.2f;
            float PageW = 0.f, PageH = 0.f;
            GetTextSize(Page[i], PageW, PageH, Font, TextScale);
            DrawText(Page[i], bTitle ? GoldText : BodyText, CX - PageW * 0.5f, PageY, Font, TextScale);
            PageY += PageH + (bTitle ? 28.f : 14.f) * Scale;
        }
    }

    // Quick places (bottom right, keys 1 to 6), with the worn weapon and shield to their left (T007 hands-d).
    const float SlotSize = 56.f * Scale;
    const float BarW = 6.f * SlotSize + 5.f * 6.f * Scale;
    const float BarX = ClipW - 16.f * Scale - BarW;
    const float BarY = ClipH - 40.f * Scale - SlotSize;
    if (bHero)
    {
        // T007 hands-d: the worn weapon and shield now sit in the quick row (DrawQuickBar); no gear panel above it.
        DrawQuickBar(Hero, Font, Scale, BarX, BarY, SlotSize);
    }

    // T006 torch carry, bottom left, the lowest block. It reads the bag from the game instance, so it also shows in town.
    // The bag's last line shows for 4 seconds, above the count.
    TArray<FString> TorchRows;
    if (const UDDTorchBag* Bag = UDDTorchBag::Get(GetWorld()))
    {
        if (Bag->LineAge() < 4.f)
        {
            TorchRows.Add(Bag->LastLine());
        }
        // T007: three torches in all, the one lit in hand included (Carried() counts it), so the count reads out of 3.
        const bool bHandTorch = Bag->HasLitHand();
        FString CountText = FString::Printf(TEXT("Torches %d of %d"), Bag->Carried(), UDDTorchBag::MaxCarried);
        if (bHandTorch)
        {
            // The burn time left on the torch in hand, as minutes and seconds (m:ss).
            const int32 LeftSeconds = FMath::CeilToInt(Bag->HandSeconds());
            const FString Time = FString::Printf(TEXT(", one lit, %d:%02d left"), LeftSeconds / 60, LeftSeconds % 60);
            CountText += Time;
        }
        TorchRows.Add(CountText);
    }
    const float TorchTop = ClipH - 16.f - TorchRows.Num() * LineH;
    if (TorchRows.Num() > 0)
    {
        DrawRect(PanelFill, 8.f, TorchTop - 8.f, 420.f * Scale, TorchRows.Num() * LineH + 16.f);
        float TY = TorchTop;
        for (const FString& Row : TorchRows)
        {
            DrawText(Row, GoldText, 16.f, TY, Font, Scale);
            TY += LineH;
        }
    }

    // Recent lines, above the torch block (newest at the bottom). The Director feed, or the Mysterious Figure's list
    // in town, comes first; the store's OnMessage lines follow it.
    TArray<FDDHudLine> Feed;
    const TArray<FDDDemoMessage>* Messages = Director ? &Director->GetMessages() : nullptr;
    if (!Messages)
    {
        for (TActorIterator<ADDTownFigure> It(GetWorld()); It; ++It)
        {
            Messages = &It->GetMessages();
            break;
        }
    }
    if (Messages)
    {
        for (const FDDDemoMessage& M : *Messages)
        {
            // T008: "Demo", "Log" and "Info" are internal speaker tags; a player never sees them in front of a message.
            const bool bHiddenTag = M.Speaker.IsEmpty() || M.Speaker == TEXT("Demo") || M.Speaker == TEXT("Log") || M.Speaker == TEXT("Info");
            const FString Full = bHiddenTag ? M.Text : M.Speaker + TEXT(": ") + M.Text;
            const FLinearColor Color = M.Speaker == TEXT("Figure") ? FLinearColor(0.55f, 1.f, 0.55f)
                                     : M.Speaker == TEXT("Log")    ? FLinearColor(0.75f, 0.75f, 0.75f)
                                     : M.Speaker == TEXT("Error")  ? FLinearColor(1.f, 0.3f, 0.3f)
                                                                   : FLinearColor::White;
            Feed.Add(FDDHudLine{Full, Color});
        }
    }
    Feed.Append(LogLines);

    // Wrap by pixels to 56% of the screen width, so the list clears the quick places on the right.
    const float FeedW = 0.56f * ClipW;
    TArray<FDDHudLine> Rows;
    int32 NewestFrom = 0;
    for (const FDDHudLine& Entry : Feed)
    {
        NewestFrom = Rows.Num();
        for (const FString& L : WrapPx(Entry.Text, FeedW, Font, Scale))
        {
            Rows.Add(FDDHudLine{L, Entry.Colour});
        }
    }
    // T006 point 6: the newest message is full brightness; older rows are dimmed.
    for (int32 i = 0; i < NewestFrom; ++i)
    {
        Rows[i].Colour = FLinearColor(Rows[i].Colour.R * 0.55f, Rows[i].Colour.G * 0.55f, Rows[i].Colour.B * 0.55f, 1.f);
    }
    const int32 MaxRows = 12;
    const int32 First = FMath::Max(0, Rows.Num() - MaxRows);
    const int32 Count = Rows.Num() - First;
    float BY = TorchTop - 16.f - Count * LineH;
    if (Count > 0)
    {
        DrawRect(PanelFill, 8.f, BY - 8.f, FeedW, Count * LineH + 16.f);
    }

    // T008 sw-menu-tidy-2 item 4: "X: Flee" sits at top centre, clear of the floating hit words over the creatures.
    if (const ADDDemoCharacter* FleePlayer = Cast<ADDDemoCharacter>(GetOwningPawn()))
    {
        if (FleePlayer->FightOn() && FleePlayer->NoPageOpen())
        {
            const FString FleePrompt = TEXT("X: Flee");
            float FleeW = 0.f, FleeH = 0.f;
            GetTextSize(FleePrompt, FleeW, FleeH, Font, Scale * 1.2f);
            const float FleeBoxH = FleeH + 12.f;
            const float FleeBoxY = 12.f * Scale;
            DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.6f), ClipW * 0.5f - FleeW * 0.5f - 12.f, FleeBoxY, FleeW + 24.f, FleeBoxH);
            DrawText(FleePrompt, GoldText, ClipW * 0.5f - FleeW * 0.5f, FleeBoxY + 6.f, Font, Scale * 1.2f);
        }
    }

    for (int32 i = First; i < Rows.Num(); ++i)
    {
        DrawText(Rows[i].Text, Rows[i].Colour, 16.f, BY, Font, Scale);
        BY += LineH;
    }

    // Mine map (T007): the large map, drawn over everything; the game keeps running underneath.
    if (bLargeMapOpen && !bTownMap && MapSource && MapSource->HasFloor())
    {
        MapSource->DrawLarge(this, Font, Scale, ClipW, ClipH, MapHeroCell, MapHeroDeg);
    }
}
