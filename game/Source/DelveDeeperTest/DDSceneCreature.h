// T006 monsters move: a dungeon creature that stands, plays a flavor clip now and then, and wanders a little.
// T007 creatures that fight: a hostile creature that sees the player with a clear line notices, runs to them,
// winds up, strikes (UDDGameStore::ResolveMonsterAttack) and dies at zero hit points (ResolveMonsterKill).
// Bandits and the boss are not hostile: they stand Ready when the player is close, and fight once one of them is struck.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Math/Box.h"
#include "DDSceneCreature.generated.h"

class APawn;
class UAnimSequence;
class UCapsuleComponent;
class USkeletalMesh;
class USkeletalMeshComponent;

UCLASS()
class ADDSceneCreature : public AActor
{
    GENERATED_BODY()

public:
    ADDSceneCreature();

    // Called once by the layout right after spawning. Idle, Walk and Flavor may be null (then that clip is skipped).
    // Lift raises the mesh above the floor (mon_2 stands 0.9 cm into the floor, so Lift = 0.9).
    // bWander false: the creature keeps its place and only plays Flavor on its stand cycle.
    // T007: call SetIdentity before this, and SetFightClips after it. A spot already recorded dead is hidden here.
    void Setup(USkeletalMesh* SkelMesh, const FString& Model, bool bWander, float SpeedCmPerSec,
               UAnimSequence* Idle, UAnimSequence* Walk, UAnimSequence* Flavor, float LiftCm);

    // T007: the monster group (monsters.json "id") and its map spot (the layout piece id). Hit points and the
    // rules come from FDDRules::FindMonster.
    void SetIdentity(FName MonsterId, FName SpotId);

    // T007: the fight clips, found by name by the layout ("attack", "hurt", "die", "ready"). Any may be null.
    void SetFightClips(UAnimSequence* Attack, UAnimSequence* Hurt, UAnimSequence* Die, UAnimSequence* Ready);

    // T007 test aids: readable from Python.
    UFUNCTION(BlueprintPure, Category="DD")
    FName GetMonsterId() const { return MonsterIdName; }
    UFUNCTION(BlueprintPure, Category="DD")
    FName GetSpotId() const { return SpotIdName; }
    UFUNCTION(BlueprintPure, Category="DD")
    bool IsDead() const { return State == EState::Dying || State == EState::Dead; }
    // T008 rest check: a live creature that is noticing, chasing, winding up or striking the player.
    UFUNCTION(BlueprintPure, Category="DD")
    bool IsHunting() const { return !IsDead() && (State == EState::Notice || State == EState::Chase || State == EState::WindUp || State == EState::Strike); }
    UFUNCTION(BlueprintPure, Category="DD")
    bool IsHostile() const { return bHostile; }
    // T008 liked-gift stop: a liked gift given at hostile, before any blow, stops this creature while the hero stays in sight.
    UFUNCTION(BlueprintPure, Category="DD")
    bool IsTalkStopped() const { return bTalkStopped; }
    void StopForTalk() { bTalkStopped = true; }
    // T008 (talk-rules.md section 3): the hero's own blow on this creature, not a neighbour's alert or an ambush.
    bool WasStruck() const { return bHeroStruck; }
    float HealthShare() const { return MaxHp > 0 ? FMath::Clamp(static_cast<float>(Hp) / static_cast<float>(MaxHp), 0.f, 1.f) : 0.f; }

    // T007: a blow from the player's character. Damage comes off this creature's own hit points. bFrost applies the
    // slow in spells.json (spell_frost). A blow alerts every creature within AlertCm. At zero: Die, ResolveMonsterKill.
    void TakeBlow(const FString& CharacterId, int32 Damage, bool bFrost);

    // A talk with this creature (E): it stands still for Seconds. Walking stops at once.
    void HoldStill(float Seconds);

    // T008 ambush: this awake creature starts hunting the adventurer at once (the same path as a blow alerting it).
    void StartAmbush() { bAlerted = true; }

    // T008 fight (flee-rules section 1): the no-reach fail-safe sends a hunting creature home, and reads its melee reach.
    void SendHome() { StartReturn(); }
    float ReachCm() const { return MeleeReachCm; }
    // T008 flee (flee-rules section 2): this hunting creature lets the adventurer go. It goes home (Return) and ignores
    // the hero for IgnoreSec: no sight roll and no boss sight. A blow on it still starts the fight at once.
    void FleeHome(float IgnoreSec) { bAlerted = false; IgnoreLeft = IgnoreSec; StartReturn(); }

    // The figure's skeletal mesh; the talker attaches to it.
    USkeletalMeshComponent* GetFigureMesh() const { return Mesh; }

    // T008 fight view (sw-fight-view-2): the figure's world box from its posed bones, padded 20 cm each side. A figure
    // with no bones falls back to its capsule box. Used to frame the creature and to aim the fight-start tilt.
    FBox PosedBodyBox() const;

    // Test hook: start this creature's Flavor clip now. The wander test calls it only for a model that did not
    // play Flavor on its own during the window (out-of-range creatures do not tick).
    UFUNCTION(BlueprintCallable, Category = "DD")
    void TestPlayFlavor();

    // The name of the clip this creature last asked its mesh to play (e.g. "mon_1Flavor"); "" when none.
    // The test reads this; it is the creature's own record, not a read-back from the animation instance.
    UFUNCTION(BlueprintPure, Category = "DD")
    FString CurrentClipName() const { return PlayingClip; }

    static constexpr float TickRangeCm = 4000.f;   // no ticking beyond 40 m from the player
    static constexpr float WalkMinCm = 100.f;      // walk target distance from home
    static constexpr float WalkMaxCm = 250.f;
    static constexpr float DoorClearCm = 150.f;    // never within this of a door or opening
    static constexpr float PlayerClearCm = 150.f;  // target clearance from the player
    static constexpr float CreatureClearCm = 120.f;
    static constexpr float PlayerStopCm = 100.f;   // stop 1 m before the player
    static constexpr float BodyRadiusCm = 35.f;
    static constexpr float HomeLimitCm = 250.f;    // stands in for the room boundary (room data is not reachable here)
    static constexpr int32 MaxTargetTries = 4;

    // T007 fight tuning. NoticeSec, LeashCm and SwingShare are PROPOSAL values (not in the GDD or the data files).
    static constexpr float NoticeSec = 0.6f;       // pause after noticing the player, before the chase
    static constexpr float LeashCm = 1500.f;       // beyond this from home the chase ends and the creature walks back
    static constexpr float AlertCm = 1200.f;       // a blow alerts every creature within 12 m
    static constexpr float CorpseSec = 20.f;       // lies this long after death, then vanishes
    static constexpr float EyeCm = 20.f;           // sight starts this high above the actor origin (origin 90 + 20 = eye at 110 cm)
    static constexpr float SwingShare = 0.5f;      // share of attack_s spent winding up; the rest is the strike's recovery

protected:
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

private:
    // Stand, Flavor, Walk: wandering (T006). Notice..Dead: T007 fight.
    enum class EState : uint8 { Stand, Flavor, Walk, Notice, Chase, WindUp, Strike, Return, Dying, Dead };

    void PlayClip(UAnimSequence* Clip, bool bLoop);
    void StartStand();
    void StartFlavor();
    bool PickTarget(FVector& OutTarget) const;
    bool PathClear(const FVector& From, const FVector& To) const;
    bool FloorAt(const FVector& P, float& OutZ) const;
    bool FloorAhead(const FVector& From, const FVector& To) const;
    bool FarFromDoors(const FVector& From, const FVector& To) const;
    bool FarFromCreatures(const FVector& Point) const;
    void StopWalking();

    // T007 fight
    void TickWander(float DeltaSeconds);
    void TickFight(float DeltaSeconds, const APawn* Player);
    void StartReady();
    void StartNotice();
    void StartChase();
    void StartWindUp();
    void StartStrike();
    void StartReturn();
    void StartDying(const FString& CharacterId);
    void Vanish();
    void ResumeClip();
    void AlertNearby();
    void MarkDeadIfRecorded();
    bool SeesPlayer(const APawn* Player, FString* WhyBlocked = nullptr) const;
    bool SteerStep(const FVector& Goal, float Step, FVector& OutNext, FVector& OutDir) const;
    void TurnToward(const FVector& Dir, float DeltaSeconds);
    float SlowedSpeed(float Base) const;

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UCapsuleComponent> Body;

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<USkeletalMeshComponent> Mesh;

    UPROPERTY()
    TObjectPtr<UAnimSequence> IdleClip;

    UPROPERTY()
    TObjectPtr<UAnimSequence> WalkClip;

    UPROPERTY()
    TObjectPtr<UAnimSequence> FlavorClip;

    UPROPERTY()
    TObjectPtr<UAnimSequence> AttackClip;

    UPROPERTY()
    TObjectPtr<UAnimSequence> HurtClip;

    UPROPERTY()
    TObjectPtr<UAnimSequence> DieClip;

    UPROPERTY()
    TObjectPtr<UAnimSequence> ReadyClip;

    FString ModelName;
    FString PlayingClip;
    bool bWander = false;
    float Speed = 0.f;
    float Lift = 0.f;
    bool bSetup = false;

    FVector Home = FVector::ZeroVector;
    FVector Target = FVector::ZeroVector;
    EState State = EState::Stand;
    float StandLeft = 0.f;
    float FlavorLeft = 0.f;
    float HoldLeft = 0.f;

    // T007 identity and stats (from FDDRules::FindMonster)
    FName MonsterIdName = NAME_None;
    FName SpotIdName = NAME_None;
    bool bHostile = true;
    bool bReady = false;           // a threatening creature stands Ready while the player is near
    bool bAlerted = false;         // a blow reached it (or a blow near it): it notices at once
    bool bTalkStopped = false;     // T008: a liked gift at hostile, before any blow, stopped it while the hero stays in sight
    bool bHeroStruck = false;      // T008: the hero's own blow reached this creature (cleared when it gets home)
    int32 MaxHp = 1;
    int32 Hp = 1;
    float MeleeReachCm = 150.f;
    float ChaseCms = 200.f;        // monsters.json walk_cms, used for the chase and the walk home
    float AttackSeconds = 1.f;
    float SightRangeCm = 0.f;
    FString LastAttackerId;
    bool bAttackNoted = false;   // T008 judges: this bandit's first blow was told to the crew

    // T007 timers
    float NoticeLeft = 0.f;
    // rules-2: a hostile creature that sees the hero rolls once a second; these are the timer and the roll (from Mod(WIS) at setup).
    float SightRollSec = 0.f;
    // T007 switch-2: once a second log of a hostile creature's state, sight and notice roll (test logging only).
    float DbgLogSec = 0.f;
    int32 SightNoticePct = 25;
    float UnseenLeft = 0.f;        // seconds since the player was last in sight during a chase
    float IgnoreLeft = 0.f;        // T008 flee: seconds left in which this creature ignores the hero (set by FleeHome)
    float WindLeft = 0.f;
    float StrikeLeft = 0.f;
    float HurtLeft = 0.f;
    float DieLeft = 0.f;
    float DieTotal = 0.f;            // T007 join-a: length of the whole dying time (wraith: hold + squash)
    bool bSquash = false;            // T007 join-a: mon_3 only; its death clip holds, then the body squashes flat
    FVector DieBaseScale = FVector::OneVector;
    float CorpseLeft = 0.f;
    float SlowLeft = 0.f;
    float SlowFactor = 1.f;
};
