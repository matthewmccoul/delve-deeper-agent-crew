// DDCombat.h
// Version: T007 sw-fight draft 1. Task: T007. Author: development-software-engineer.
// Status: STATIC (written, not built). Inputs read: work/T007/briefs/T007-sw-fight.md,
// work/T007/design/parts.md, DDGameStore.h, DDGameTypes.h, DDRules.h, DDSceneCreature.h, items.json.
//
// Player fight: swing (timed, alternating Swing / Swing2, sphere sweep at the blow),
// block (shield only, slows walking), cast (cooldown and mana check, Cast clip, release
// calls DDSpell::Cast), hurt feedback (view shake, Hurt clip, red screen edge), and
// floating world text ("hit", "miss", numbers).
// Only the combat component is on the player pawn. The world subsystem attaches it.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Subsystems/WorldSubsystem.h"
#include "TimerManager.h"
#include "DDCombat.generated.h"

class ADDSceneCreature;
class UCameraComponent;
class UDDCombatComponent;
class SWidget;
class UTextRenderComponent;

// World subsystem: owns the floating text, the red screen-edge flash, and attaches
// UDDCombatComponent to the player pawn (once per pawn).
UCLASS()
class UDDCombatSubsystem : public UTickableWorldSubsystem
{
    GENERATED_BODY()

public:
    virtual void Deinitialize() override;
    virtual void Tick(float DeltaTime) override;
    virtual TStatId GetStatId() const override;

    // Returns the component on the player pawn, attaching it first if needed.
    UDDCombatComponent* Combat();

    void AddFloatText(const FVector& Place, const FString& Text, FLinearColor Color);
    void FlashEdge();

private:
    void EnsureAttached();
    void BuildEdgeWidget();

    struct FFloatText
    {
        TWeakObjectPtr<AActor> Actor;
        TWeakObjectPtr<UTextRenderComponent> Text;
        FVector Start = FVector::ZeroVector;
        FLinearColor Color = FLinearColor::White;
        float Age = 0.f;
        // T008 fight view (sw-fight-view-2): eight black copies behind the word, the dark edge round the letters.
        TArray<TWeakObjectPtr<UTextRenderComponent>> Edges;
    };

    TArray<FFloatText> Texts;
    TWeakObjectPtr<UDDCombatComponent> CombatComp;
    TSharedPtr<SWidget> EdgeWidget;
    float EdgeLeft = 0.f;
};

// The player's fight component. Lives on the player pawn; created by UDDCombatSubsystem.
UCLASS(ClassGroup = (DD), meta = (BlueprintSpawnableComponent))
class UDDCombatComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UDDCombatComponent();

    // Starts a swing with the wielded weapon's swing time. No new swing while one runs.
    void Swing();

    // Raises the shield. Does nothing unless a shield is worn. Slows walking while held.
    void BlockStart();
    void BlockEnd();

    // Casts a known spell if its cooldown is over and mana is enough. The spell is released
    // at the end of its cast time through DDSpell::Cast.
    void CastSpell(FName SpellId);

    bool IsBlocking() const { return bBlocking; }
    ADDSceneCreature* LastTarget() const { return LastTargetCreature.Get(); }

    // Shakes the view for a moment. Strength is in centimetres of camera offset.
    void Shake(float Strength);

    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType,
                               FActorComponentTickFunction* ThisTickFunction) override;

    // Bound to UDDGameStore::OnHurt.
    UFUNCTION()
    void HandleHurt(FString CharacterId, int32 Amount);

private:
    FString ActiveId() const;
    UCameraComponent* ViewCamera() const;
    void SetSpeedFactor(float Factor);
    void FinishSwing();
    void DoBlow();
    void ReleaseSpell();
    // T008 sw-no-mana: shows the out_of_mana line, at most once every few seconds.
    void SayNoMana(UWorld* World);

    bool bSwinging = false;
    float SwingSeconds = 0.f;
    bool bSecondSwing = false;
    bool bBlocking = false;
    bool bCasting = false;
    bool bSpeedSaved = false;
    float BaseWalkSpeed = 0.f;
    FName PendingSpell = NAME_None;
    // The hero who pressed the cast key, kept until release (part 2 of T007).
    FString PendingCasterId;
    // The spell's cooldown mark before this cast (-1 = none), so a failed cast can give it back.
    double PendingPrevReadyAt = -1.0;
    FTimerHandle SwingTimer;
    FTimerHandle BlowTimer;
    FTimerHandle CastTimer;
    TMap<FName, double> SpellReadyAt;
    // T008 sw-no-mana: when the out_of_mana line was last shown (world seconds).
    double LastNoManaShownAt = -1000.0;
    TWeakObjectPtr<ADDSceneCreature> LastTargetCreature;

    bool bShaking = false;
    float ShakeLeft = 0.f;
    float ShakeTotal = 0.f;
    float ShakeStrength = 0.f;
    FVector ShakeBase = FVector::ZeroVector;
    TWeakObjectPtr<UCameraComponent> ShakeCam;
};

// Free functions the rest of the game calls. Every one takes the world it works in.
namespace DDCombat
{
    UDDCombatComponent* Get(const UWorld* World);
    void ShowText(const UWorld* World, const FVector& Place, const FString& Text, FLinearColor Color);
    void ShakeView(const UWorld* World, float Strength);
    // T008 sw-float-1: the HUD reports how far down the view its top-left and top-right boxes reach (pixels).
    // Floating text is never drawn above this line.
    void SetFloatTopBand(float BottomPx);
}
