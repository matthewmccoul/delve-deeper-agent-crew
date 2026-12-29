// Demo-only first-person character: WASD, mouse look, Space jump, E interact, Q alternate interact.
// Input actions and mapping are created in code (no input assets needed).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "dd/ddfloor_torches.h"

#include "DDDemoCharacter.generated.h"

class ADDDemoInteractable;
class UCameraComponent;
class UInputAction;
class UInputMappingContext;
class UStaticMeshComponent;
class UDDViewArmsComponent;
class UAudioComponent; // T008 sound
struct FInputActionValue;

UCLASS()
class ADDDemoCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    ADDDemoCharacter();

    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
    virtual void PawnClientRestart() override;
    virtual void Tick(float DeltaSeconds) override;

    // T006 tests: the thing the player is focused on (R and E act on it). Null when none.
    UFUNCTION(BlueprintPure)
    ADDDemoInteractable* GetFocus() const { return Focus.Get(); }

    // T008 look (PROPOSAL, look-rules.md section 2): the 3D aim point the focus uses for a thing (its sight target).
    // Tests aim the camera here. Zero when Target is null.
    UFUNCTION(BlueprintPure)
    FVector GetLookAimPoint(AActor* Target) const;

private:
    void EnsureInput();
    void Move(const FInputActionValue& Value);
    void Look(const FInputActionValue& Value);
    void Interact();
    void AltInteract();
    void MagicInteract();
    // T003 piece 5 (PROPOSAL): F7 key (T006 moved it from T). Flips the themed floor surfaces through the director.
    void ToggleTheme();
    // T006 point 2: R key. Cycles the focused thing's action list (Other ways).
    void CycleAction();
    // T006 torch carry: T key. Puts the least-burnt torch in the hand, or puts the lit one away.
    void ToggleHand();
    // T006 torch carry: makes the hand flame and light once, on the first tick.
    void EnsureHandFire();
    // T006 torch carry: sways the hand with walking and flickers the flame while lit.
    void UpdateHand(float DeltaSeconds, bool bLit);
    // T008 sound: the torch crackle loop while the hand torch is lit (UpdateHand starts and stops it).
    UPROPERTY(Transient) TObjectPtr<UAudioComponent> TorchLoop;
    // T007 keys: left mouse swings. Play keys do nothing while a page is open (see NoPageOpen).
    void SwingKey();
    // T007 keys: right mouse holds a block (press starts, release ends; release always ends it).
    void BlockKeyDown();
    void BlockKeyUp();
    // T007 keys: F searches the room or object.
    void SearchKey();
    // T007 keys: Tab opens the pack page, when no page is open.
    void PackKey();
    // T007 keys: Esc closes the open page, or opens the pause page when none is open.
    void EscapeKey();
    // T008 mine map: N toggles the large map (not in town).
    void MapKey();
    // T008 dungeon rest: Z asks to rest; a hunted adventurer is refused.
    void RestKey();
    // T008 flee (flee-rules section 2): X during a fight tries to flee. Free attacks, small XP, or refused when the hero cannot act.
    void FleeKey();
    // T007 keys: keys 1 to 6 use the quick slot at Slot (0 to 5): spells first, then consumables, as the hotbar draws them.
    void QuickKey(int32 Slot);
    // T007 keys: true when no page is open, so play keys may act.
public: // T008 outline: the HUD asks this too
    bool NoPageOpen() const;
    // T008 fight (sw-flee-2): true while a creature is in the fight; the HUD shows "X: Flee" then.
    bool FightOn() const { return bFightOn; }
private:
    // T008 day: true while the active hero is dead (until Wait or Switch). A dead hero can do nothing in play.
    bool HeroDown() const;
    // T008 fight (flee-rules section 1): true while any live creature is hunting the hero. Walking and jumping do nothing then.
    bool InFight() const;
    // T008 fight: logs the start and end of a fight and runs the no-reach fail-safe (fight.no_reach_failsafe_s = 15).
    void UpdateFight(float DeltaSeconds);
    // T008 afflictions: true when the hero can act: not dead and not stunned. A stunned hero cannot move, swing, block, cast,
    // use potions, talk, search, rest, disarm, open doors or flee (GDD lines 268-269). Mouse look and Esc still work.
    bool CanAct() const;
    bool bFightOn = false;
    float NoReachSec = 0.f;
    // T008 look: the focus rule. UpdateFocusLegacy is the old 35-degree yaw cone, kept behind dd.Look.Legacy 1.
    // UpdateFocusLook is the new aim rule (look-rules.md section 2) with its short hold.
    void UpdateFocusLegacy();
    void UpdateFocusLook(float DeltaSeconds);

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UCameraComponent> Camera;

    // T006 torch carry: the hand torch, attached to the camera. Hidden unless a torch is lit in the hand.
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UStaticMeshComponent> HandMesh;

    UPROPERTY()
    TObjectPtr<UInputMappingContext> Context;

    UPROPERTY()
    TObjectPtr<UInputAction> MoveAction;

    UPROPERTY()
    TObjectPtr<UInputAction> LookAction;

    UPROPERTY()
    TObjectPtr<UInputAction> JumpAction;

    UPROPERTY()
    TObjectPtr<UInputAction> InteractAction;

    UPROPERTY()
    TObjectPtr<UInputAction> AltAction;

    // T003 D6 (PROPOSAL CD-122): M = magic route.
    UPROPERTY()
    TObjectPtr<UInputAction> MagicAction;

    // T003 piece 5 (PROPOSAL): F7 = toggle the surface theme (stone or checker). T006 moved it from T.
    UPROPERTY()
    TObjectPtr<UInputAction> ThemeAction;

    // T006 point 2: R = cycle the other ways of the focused thing.
    UPROPERTY()
    TObjectPtr<UInputAction> CycleActionInput;

    // T006 torch carry: T = take a torch into the hand, or put the lit one away.
    UPROPERTY()
    TObjectPtr<UInputAction> TorchAction;

    // T007 keys: left mouse = swing, right mouse = block (held), F = search, Tab = pack, Esc = pause or close page.
    UPROPERTY()
    TObjectPtr<UInputAction> SwingAction;

    UPROPERTY()
    TObjectPtr<UInputAction> BlockAction;

    UPROPERTY()
    TObjectPtr<UInputAction> SearchAction;

    UPROPERTY()
    TObjectPtr<UInputAction> PackAction;

    UPROPERTY()
    TObjectPtr<UInputAction> EscapeAction;

    // T008 mine map: N opens and closes the large map (M is the magic key).
    UPROPERTY()
    TObjectPtr<UInputAction> MapAction;

    // T008 dungeon rest: the Z key.
    UPROPERTY()
    TObjectPtr<UInputAction> RestAction;

    // T008 flee: the X key.
    UPROPERTY()
    TObjectPtr<UInputAction> FleeAction;

    // T007 keys: keys 1 to 6, one action per quick slot (index 0 = key 1).
    UPROPERTY()
    TArray<TObjectPtr<UInputAction>> QuickActions;

    // T007 arms: the view arms, found once the pawn is possessed. While they are there, the hand torch is hidden.
    TWeakObjectPtr<UDDViewArmsComponent> Arms;

    TWeakObjectPtr<ADDDemoInteractable> Focus;
    float InteractRange = 280.f;

    // T008 look hold: the best thing that is not yet the focus, and how long it has stayed best (seconds).
    TWeakObjectPtr<ADDDemoInteractable> LookHoldCandidate;
    float LookHoldTime = 0.f;

    // T006 torch carry: the hand torch's flame and light records for DDUpdateTorchFlicker. One entry, made once.
    TArray<FDDTorchFlicker> HandFlicker;
    bool bHandFireMade = false;
    float HandClock = 0.f;
};
