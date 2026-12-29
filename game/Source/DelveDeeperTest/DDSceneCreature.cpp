// T006 monsters move and T007 creatures that fight: see DDSceneCreature.h. Idle, Walk and Flavor clips come from the layout's FindClip.
// The actor origin is the capsule centre, 90 cm above the floor; the mesh hangs at -90 cm (plus Lift).
#include "DDSceneCreature.h"

#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "DDSound.h" // T008 sound
#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "DDFloorDoor.h"
#include "DDSceneDoor.h"
#include "DDSceneDoorway.h"
#include "DDCombat.h"
#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"

namespace
{
    constexpr float CapsuleHalfHeightCm = 90.f;
    constexpr float StandMinSec = 3.f;
    constexpr float StandMaxSec = 9.f;
    constexpr float FlavorChance = 1.f / 3.f;
    constexpr float TurnDegPerSec = 180.f;
    constexpr float TurnFirstDeg = 15.f;   // turns on the spot until within this of the target heading
    constexpr float ArriveCm = 2.f;
    constexpr float FloorStepCm = 25.f;    // the floor under the next place may differ this much in height (a step)
    constexpr float SweepLiftCm = 30.f;    // the wall sweep's bottom is this far above the floor (see PathClear)
    constexpr float LoseSightSec = 4.f;    // a chasing creature that has not seen the player this long goes home
    constexpr float ReturnArriveCm = 20.f;
    // T007 join-a: the wraith (mon_3) holds its death clip at WraithHoldSec, then squashes flat over WraithSquashSec.
    constexpr float WraithHoldSec = 1.f;
    constexpr float WraithSquashSec = 0.8f;
    constexpr float WraithFlatHeight = 0.12f;   // height scale at the end of the squash
    constexpr float WraithWidth = 1.3f;         // width (X and Y) scale at the end of the squash
    const FName WraithId(TEXT("mon_3"));
    const FName FrostSpellId(TEXT("spell_frost"));

    // True when the segment From..To (flat, at the creature's height) does not come within Clear of the opening
    // at Opening, or when it moves away from it. A creature already inside the clearance may walk out.
    bool SegmentClearOf(const FVector& From, const FVector& To, const FVector& Opening, float Clear)
    {
        FVector D = Opening;
        D.Z = From.Z;
        const float Closest = FMath::PointDistToSegment(D, From, To);
        const float Start = FVector::Dist(From, D);
        return !(Closest < Clear && Closest < Start);
    }
}

ADDSceneCreature::ADDSceneCreature()
{
    PrimaryActorTick.bCanEverTick = true;

    Body = CreateDefaultSubobject<UCapsuleComponent>(TEXT("Body"));
    RootComponent = Body;
    Body->InitCapsuleSize(BodyRadiusCm, CapsuleHalfHeightCm);
    Body->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
    Body->SetCollisionObjectType(ECC_Pawn);
    Body->SetCollisionResponseToAllChannels(ECR_Ignore);
    Body->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    Body->SetCollisionResponseToChannel(ECC_WorldStatic, ECR_Block);
    Body->SetCollisionResponseToChannel(ECC_WorldDynamic, ECR_Block);

    Mesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Mesh"));
    Mesh->SetupAttachment(Body);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

// ---- T007: the creature identity, its fight clips and the blow ----

void ADDSceneCreature::SetIdentity(FName MonsterId, FName SpotId)
{
    MonsterIdName = MonsterId;
    SpotIdName = SpotId;
    const FDDMonster* Monster = FDDRules::Get().FindMonster(MonsterId);
    if (!Monster)
    {
        UE_LOG(LogTemp, Warning, TEXT("T007 creature: no monster record for %s"), *MonsterId.ToString());
        return;
    }
    // rules-2: max HP = (hp_r2 if present else hp) + Mod(con). Hp already holds hp_r2 when present.
    MaxHp = FMath::Max(1, Monster->Hp + FDDRules::Mod(Monster->Con));
    Hp = MaxHp;
    // rules-2: notice roll per second while the hero is in sight = clamp(25 + 5*Mod(WIS), 5, 60).
    SightNoticePct = FMath::Clamp(25 + 5 * FDDRules::Mod(Monster->Wis), 5, 60);
    MeleeReachCm = static_cast<float>(Monster->ReachCm);
    ChaseCms = static_cast<float>(Monster->WalkCms);
    AttackSeconds = FMath::Max(0.2f, Monster->AttackSeconds);
    SightRangeCm = static_cast<float>(Monster->SightCm);
    bHostile = Monster->Mood == EDDMood::Hostile;
}

void ADDSceneCreature::SetFightClips(UAnimSequence* Attack, UAnimSequence* Hurt, UAnimSequence* Die, UAnimSequence* Ready)
{
    AttackClip = Attack;
    HurtClip = Hurt;
    DieClip = Die;
    ReadyClip = Ready;
}

void ADDSceneCreature::TakeBlow(const FString& CharacterId, int32 Damage, bool bFrost)
{
    if (IsDead())
    {
        return;
    }
    LastAttackerId = CharacterId;
    // T008 judges: the crew hears of it when one of theirs is attacked (once for each bandit).
    if (!bAttackNoted && MonsterIdName.ToString().StartsWith(TEXT("bandit")))
    {
        bAttackNoted = true;
        if (UDDGameStore* DeedStore = UDDGameStore::Get(GetWorld())) { DeedStore->NoteDeed(FName(TEXT("attacked:bandit"))); }
    }
    // T008 talk: a blow from the hero turns this creature's group hostile again (monsters only; the crew is handled by the deed above).
    if (UDDGameStore* TalkStore = UDDGameStore::Get(GetWorld())) { TalkStore->TalkStruck(CharacterId, MonsterIdName); }
    Hp = FMath::Max(0, Hp - FMath::Max(0, Damage));
    if (bFrost)
    {
        if (const FDDSpell* Frost = FDDRules::Get().FindSpell(FrostSpellId))
        {
            SlowFactor = FMath::Clamp(1.f - static_cast<float>(Frost->SlowPct) / 100.f, 0.05f, 1.f);
            SlowLeft = Frost->SlowSeconds;
        }
    }
    if (Hp <= 0)
    {
        StartDying(CharacterId);
        return;
    }

    bAlerted = true;
    bHeroStruck = true;   // T008 talk: the hero's own blow; no gifts for this encounter
    bTalkStopped = false; // T008 talk: a blow ends any calm from a liked gift
    bReady = false;
    IgnoreLeft = 0.f; // T008 flee: a blow ends any ignore at once
    if (State == EState::Return)
    {
        StartChase();
    }
    else if (State == EState::Stand || State == EState::Flavor || State == EState::Walk)
    {
        StartNotice();
    }
    // A flinch plays unless the creature is mid-swing (its swing is not cancelled by a blow).
    if (HurtClip && State != EState::WindUp && State != EState::Strike)
    {
        HurtLeft = HurtClip->GetPlayLength();
        PlayClip(HurtClip, false);
    }
    AlertNearby();
}

void ADDSceneCreature::StartDying(const FString& CharacterId)
{
    State = EState::Dying;
    bReady = false;
    DieLeft = DieClip ? DieClip->GetPlayLength() : 1.f;
    // T007 join-a: the wraith (mon_3) only holds its death clip and squashes; every other creature is unchanged.
    bSquash = MonsterIdName == WraithId;
    if (bSquash)
    {
        DieTotal = WraithHoldSec + WraithSquashSec;
        DieLeft = DieTotal;
        DieBaseScale = Mesh->GetRelativeScale3D();
    }
    PlayClip(DieClip, false);
    DDSound::PlayAt(GetWorld(), FName(TEXT("snd_creature_death")), GetActorLocation()); // T008 sound
    if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
    {
        Store->ResolveMonsterKill(CharacterId, SpotIdName, MonsterIdName, GetActorLocation());
    }
    UE_LOG(LogTemp, Log, TEXT("T007 creature %s dies to %s"), *SpotIdName.ToString(), *CharacterId);
}

void ADDSceneCreature::Vanish()
{
    SetActorHiddenInGame(true);
    SetActorEnableCollision(false);
    SetActorTickEnabled(false);
}

void ADDSceneCreature::MarkDeadIfRecorded()
{
    if (SpotIdName.IsNone())
    {
        return;
    }
    UDDGameStore* Store = UDDGameStore::Get(GetWorld());
    if (Store && Store->IsMonsterDead(SpotIdName))
    {
        State = EState::Dead;
        Vanish();
    }
}

void ADDSceneCreature::AlertNearby()
{
    if (bHostile)
    {
        return;
    }
    for (TActorIterator<ADDSceneCreature> It(GetWorld()); It; ++It)
    {
        ADDSceneCreature* Other = *It;
        if (!Other || Other == this || Other->IsDead() || Other->bHostile)
        {
            continue;
        }
        if (FVector::Dist2D(GetActorLocation(), Other->GetActorLocation()) > AlertCm)
        {
            continue;
        }
        Other->bAlerted = true;
        if (Other->State == EState::Stand || Other->State == EState::Flavor || Other->State == EState::Walk)
        {
            Other->StartNotice();
        }
    }
}

void ADDSceneCreature::ResumeClip()
{
    switch (State)
    {
    case EState::Stand:
        if (bReady && ReadyClip)
        {
            PlayClip(ReadyClip, true);
        }
        else
        {
            PlayClip(IdleClip, true);
        }
        break;
    case EState::Flavor:
        StartStand();
        break;
    case EState::Walk:
    case EState::Chase:
    case EState::Return:
        PlayClip(WalkClip, true);
        break;
    case EState::Notice:
        PlayClip(IdleClip, true);
        break;
    default:
        break;
    }
}

void ADDSceneCreature::StartReady()
{
    bReady = true;
    State = EState::Stand;
    StandLeft = StandMaxSec;
    PlayClip(ReadyClip ? ReadyClip : IdleClip, true);
}

void ADDSceneCreature::StartNotice()
{
    State = EState::Notice;
    bReady = false;
    DDSound::PlayAt(GetWorld(), FName(TEXT("snd_monster_growl")), GetActorLocation()); // T008 sound
    NoticeLeft = bAlerted ? 0.f : NoticeSec;
    PlayClip(IdleClip, true);
}

void ADDSceneCreature::StartChase()
{
    State = EState::Chase;
    bReady = false;
    UnseenLeft = 0.f;
    PlayClip(WalkClip, true);
}

void ADDSceneCreature::StartWindUp()
{
    State = EState::WindUp;
    WindLeft = AttackSeconds * SwingShare;
    PlayClip(AttackClip, false);
}

// T007: true when the active hero is dead (the body is on the floor, waiting for Wait or Switch).
static bool ActiveHeroIsDead(UWorld* World)
{
    UDDGameStore* Store = UDDGameStore::Get(World);
    if (!Store) return false;
    FDDCharacter Hero;
    return Store->GetCharacter(Store->GetActiveCharacterId(), Hero) && Hero.bDead;
}

void ADDSceneCreature::StartStrike()
{
    // T007: no blow at a dead hero; the monster goes back to its home instead.
    if (ActiveHeroIsDead(GetWorld()))
    {
        StartReturn();
        return;
    }
    State = EState::Strike;
    StrikeLeft = AttackSeconds * (1.f - SwingShare);
    if (UDDGameStore* Store = UDDGameStore::Get(GetWorld()))
    {
        const FString CharId = Store->GetActiveCharacterId();
        int32 Damage = 0;
        // T007: a block by the player (Combat component) halves the blow, as the rules say.
        UDDCombatComponent* Combat = DDCombat::Get(GetWorld());
        const bool bPlayerBlocking = Combat && Combat->IsBlocking();
        const bool bHit = Store->ResolveMonsterAttack(CharId, MonsterIdName, Damage, bPlayerBlocking);
        UE_LOG(LogTemp, Log, TEXT("T007 creature %s strikes %s: hit=%d damage=%d"), *SpotIdName.ToString(), *CharId, bHit ? 1 : 0, Damage);
    }
}

void ADDSceneCreature::StartReturn()
{
    State = EState::Return;
    bReady = false;
    UnseenLeft = 0.f;
    PlayClip(WalkClip, true);
}

bool ADDSceneCreature::SeesPlayer(const APawn* Player, FString* WhyBlocked) const
{
    if (!Player)
    {
        return false;
    }
    const UWorld* World = GetWorld();
    if (!World)
    {
        return false;
    }
    const FVector Eye = GetActorLocation() + FVector(0.f, 0.f, EyeCm);
    const FVector Seen = Player->GetActorLocation();
    if (FVector::Dist(Eye, Seen) > SightRangeCm)
    {
        return false;
    }
    FCollisionQueryParams Params(SCENE_QUERY_STAT(DDCreatureSight), false);
    Params.AddIgnoredActor(this);
    Params.AddIgnoredActor(Player);
    TArray<AActor*> Attached;
    GetAttachedActors(Attached);
    for (AActor* Actor : Attached)
    {
        Params.AddIgnoredActor(Actor);
    }
    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic);
    Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    FHitResult Hit;
    const bool bBlocked = World->LineTraceSingleByObjectType(Hit, Eye, Seen, Objects, Params);
    // T007 switch-2: name what blocked the sight line, for the test log.
    if (bBlocked && WhyBlocked)
    {
        *WhyBlocked = Hit.GetActor() ? Hit.GetActor()->GetName() : FString(TEXT("no actor"));
    }
    return !bBlocked;
}

bool ADDSceneCreature::SteerStep(const FVector& Goal, float Step, FVector& OutNext, FVector& OutDir) const
{
    const FVector Pos = GetActorLocation();
    FVector Forward(Goal.X - Pos.X, Goal.Y - Pos.Y, 0.f);
    const float Dist = Forward.Size();
    const float StepCm = FMath::Min(Step, Dist);
    if (Dist < 1.f || StepCm <= 0.f)
    {
        return false;
    }
    Forward /= Dist;
    // Feelers: straight ahead first, then wider and wider, to either side. The first clear one wins.
    static const float Angles[] = { 0.f, 20.f, -20.f, 40.f, -40.f, 60.f, -60.f, 90.f, -90.f, 120.f, -120.f, 150.f, -150.f };
    for (const float Angle : Angles)
    {
        const FVector Dir = Forward.RotateAngleAxis(Angle, FVector::UpVector);
        FVector Next = Pos + Dir * StepCm;
        Next.Z = Pos.Z;
        if (PathClear(Pos, Next) && FarFromDoors(Pos, Next) && FloorAhead(Pos, Next))
        {
            OutNext = Next;
            OutDir = Dir;
            return true;
        }
    }
    return false;
}

void ADDSceneCreature::TurnToward(const FVector& Dir, float DeltaSeconds)
{
    if (FMath::Abs(Dir.X) + FMath::Abs(Dir.Y) < 1.f)
    {
        return;
    }
    const float WantYaw = FMath::RadiansToDegrees(FMath::Atan2(-Dir.X, Dir.Y));
    const float CurYaw = GetActorRotation().Yaw;
    const float Diff = FMath::FindDeltaAngleDegrees(CurYaw, WantYaw);
    const float Turn = FMath::Clamp(Diff, -TurnDegPerSec * DeltaSeconds, TurnDegPerSec * DeltaSeconds);
    SetActorRotation(FRotator(0.f, CurYaw + Turn, 0.f));
}

float ADDSceneCreature::SlowedSpeed(float Base) const
{
    return SlowLeft > 0.f ? Base * SlowFactor : Base;
}

// T008 fight view (sw-fight-view-2): the posed-bone box, padded 20 cm; the capsule box when the figure has no bones.
FBox ADDSceneCreature::PosedBodyBox() const
{
    constexpr float PadCm = 20.f;
    FBox Result(ForceInit);
    const int32 BoneCount = Mesh ? Mesh->GetNumBones() : 0;
    for (int32 Index = 0; Index < BoneCount; ++Index)
    {
        Result += Mesh->GetBoneLocation(Mesh->GetBoneName(Index));
    }
    if (BoneCount < 2 || !Result.IsValid)
    {
        const FVector Centre = GetActorLocation();
        const FVector Half(BodyRadiusCm, BodyRadiusCm, CapsuleHalfHeightCm);
        return FBox(Centre - Half, Centre + Half);
    }
    return Result.ExpandBy(PadCm);
}

void ADDSceneCreature::Setup(USkeletalMesh* SkelMesh, const FString& Model, bool bWanderIn, float SpeedCmPerSec,
                             UAnimSequence* Idle, UAnimSequence* Walk, UAnimSequence* Flavor, float LiftCm)
{
    ModelName = Model;
    bWander = bWanderIn;
    Speed = SpeedCmPerSec;
    Lift = LiftCm;
    IdleClip = Idle;
    WalkClip = Walk;
    FlavorClip = Flavor;

    Mesh->SetSkeletalMesh(SkelMesh);
    Mesh->SetRelativeLocation(FVector(0.f, 0.f, -CapsuleHalfHeightCm + Lift));
    Mesh->SetRelativeRotation(FRotator::ZeroRotator);
    Mesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);

    Home = GetActorLocation();
    State = EState::Stand;
    StandLeft = FMath::FRandRange(0.f, StandMaxSec);   // each creature has its own random start
    HoldLeft = 0.f;
    bSetup = true;

    // A creature the store already records as dead hides at once (no spawn, no idle clip).
    MarkDeadIfRecorded();
    if (State == EState::Dead)
    {
        UE_LOG(LogTemp, Log, TEXT("T007 creature %s: recorded dead, hidden"), *ModelName);
        return;
    }

    PlayClip(IdleClip, true);
    UE_LOG(LogTemp, Log, TEXT("T006 creature %s: wander=%d speed=%.1f lift=%.1f"), *ModelName, bWander ? 1 : 0, Speed, Lift);
}

void ADDSceneCreature::TestPlayFlavor()
{
    if (!bSetup || !FlavorClip)
    {
        return;
    }
    StartFlavor();
}

void ADDSceneCreature::HoldStill(float Seconds)
{
    HoldLeft = FMath::Max(HoldLeft, Seconds);
    if (State == EState::Walk)
    {
        StartStand();
    }
}

void ADDSceneCreature::BeginPlay()
{
    Super::BeginPlay();
}

void ADDSceneCreature::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!bSetup)
    {
        return;
    }

    // A dying creature plays its death clip, then lies on the floor for CorpseSec and vanishes.
    if (State == EState::Dying)
    {
        DieLeft -= DeltaSeconds;
        if (bSquash)
        {
            // T007 join-a: hold the death clip, then squash: height to WraithFlatHeight, width to WraithWidth, eased.
            // The mesh hangs with its origin at the floor (see Setup), so scaling about that origin keeps the lowest point on the floor.
            const float Elapsed = FMath::Clamp(DieTotal - DieLeft, 0.f, DieTotal);
            if (Elapsed >= WraithHoldSec && Mesh->GlobalAnimRateScale != 0.f)
            {
                Mesh->GlobalAnimRateScale = 0.f;
            }
            const float T = FMath::Clamp((Elapsed - WraithHoldSec) / WraithSquashSec, 0.f, 1.f);
            const float Eased = T * T * (3.f - 2.f * T);
            const float Wide = FMath::Lerp(1.f, WraithWidth, Eased);
            const float Flat = FMath::Lerp(1.f, WraithFlatHeight, Eased);
            Mesh->SetRelativeScale3D(FVector(DieBaseScale.X * Wide, DieBaseScale.Y * Wide, DieBaseScale.Z * Flat));
        }
        if (DieLeft <= 0.f)
        {
            State = EState::Dead;
            CorpseLeft = CorpseSec;
        }
        return;
    }
    if (State == EState::Dead)
    {
        CorpseLeft -= DeltaSeconds;
        if (CorpseLeft <= 0.f)
        {
            Vanish();
        }
        return;
    }

    if (SlowLeft > 0.f)
    {
        SlowLeft -= DeltaSeconds;
        if (SlowLeft <= 0.f)
        {
            SlowLeft = 0.f;
            SlowFactor = 1.f;
        }
    }

    // No ticking beyond 40 m from the player: the timers simply wait.
    const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
    if (Player && FVector::Dist(Player->GetActorLocation(), GetActorLocation()) > TickRangeCm)
    {
        return;
    }

    // A blow makes the creature flinch and stop, except in the middle of a swing.
    if (HurtLeft > 0.f)
    {
        HurtLeft -= DeltaSeconds;
        if (HurtLeft <= 0.f)
        {
            HurtLeft = 0.f;
            ResumeClip();
        }
        if (State != EState::WindUp && State != EState::Strike)
        {
            return;
        }
    }

    // T007: once the active hero is dead, a monster that was after them stops chasing and striking and goes home.
    if ((State == EState::Notice || State == EState::Chase || State == EState::WindUp || State == EState::Strike)
        && ActiveHeroIsDead(GetWorld()))
    {
        StartReturn();
        return;
    }

    // T007 switch-2: once a second, a hostile creature logs its state, sight, notice chance and distance (test logging only).
    if (bHostile)
    {
        DbgLogSec -= DeltaSeconds;
        if (DbgLogSec <= 0.f)
        {
            DbgLogSec = 1.f;
            FString WhyBlocked;
            const bool bSeeNow = Player ? SeesPlayer(Player, &WhyBlocked) : false;
            const FVector HeroPos = Player ? Player->GetActorLocation() : GetActorLocation();
            UE_LOG(LogTemp, Log, TEXT("T007 sight %s: state=%d sees=%d blocker=%s notice=%d%% dist=%.0f origin=%s hero=%s"),
                *SpotIdName.ToString(), static_cast<int32>(State), bSeeNow ? 1 : 0, *WhyBlocked, SightNoticePct,
                FVector::Dist(GetActorLocation(), HeroPos), *GetActorLocation().ToString(), *HeroPos.ToString());
        }
    }

    // T008 flee: a creature the hero fled from ignores them for a while (no sight, no roll, no boss sight).
    if (IgnoreLeft > 0.f)
    {
        IgnoreLeft = FMath::Max(0.f, IgnoreLeft - DeltaSeconds);
    }

    const bool bWandering = State == EState::Stand || State == EState::Flavor || State == EState::Walk;
    if (bWandering)
    {
        const bool bSees = SeesPlayer(Player) && IgnoreLeft <= 0.f;
        // T008 liked-gift stop (PROPOSAL): the encounter ends when the hero is out of sight, so the stop is cleared then.
        if (!bSees)
        {
            bTalkStopped = false;
        }
        if (bAlerted)
        {
            // Struck: the fight starts.
            StartNotice();
            return;
        }
        // T008 talk: a monster's group at peace (stage threatening or better; BandOf 1+) does not attack on sight.
        // Only a hostile group (stage 0) keeps the sight roll below. Bandits (not hostile by data) are unchanged.
        bool bAggressive = bHostile;
        // T008 sw-toll: the bandit boss takes his stage from the crew. At hostile (stage 0) he attacks on sight, with no roll.
        if (MonsterIdName == FName(TEXT("bandit_boss")) && bSees)
        {
            UDDGameStore* BossStore = UDDGameStore::Get(GetWorld());
            if (!bTalkStopped && BossStore && BossStore->TalkStage(BossStore->GetActiveCharacterId(), FName(TEXT("bandits"))) == 0)
            {
                StartNotice();
                return;
            }
        }
        if (bHostile)
        {
            UDDGameStore* TalkStore = UDDGameStore::Get(GetWorld());
            if (bTalkStopped || (TalkStore && TalkStore->TalkStage(TalkStore->GetActiveCharacterId(), MonsterIdName) >= 1))
            {
                bAggressive = false;
            }
        }
        if (bAggressive && bSees)
        {
            // rules-2: once a second a hostile creature that sees the hero rolls SightNoticePct to notice; a miss is silent.
            SightRollSec += DeltaSeconds;
            if (SightRollSec >= 1.f)
            {
                SightRollSec -= 1.f;
                if (FMath::FRand() * 100.f < static_cast<float>(SightNoticePct))
                {
                    StartNotice();
                    return;
                }
            }
        }
        else
        {
            SightRollSec = 0.f;
        }
        if (!bAggressive)
        {
            // A bandit, the boss, or a monster group at peace stands Ready while the player is in sight; it fights only once struck.
            if (bReady && !bSees)
            {
                bReady = false;
                StartStand();
            }
            else if (!bReady && bSees)
            {
                StartReady();
            }
        }
        else if (bReady)
        {
            // The group turned hostile while this creature stood Ready (another member was struck): back to the sight roll.
            bReady = false;
            StartStand();
        }
        // T008 walk-faults 2: a stationary creature (bandit boss, toll bandit) turns to face a near player,
        // in Ready or otherwise, so the boss faces the hero in the doorway and beside him.
        if (!bWander && Player)
        {
            const FVector ToPlayer = Player->GetActorLocation() - GetActorLocation();
            if (ToPlayer.Size2D() <= 2500.f)
            {
                TurnToward(ToPlayer, DeltaSeconds);
            }
        }
        if (bReady)
        {
            return;
        }
        TickWander(DeltaSeconds);
        return;
    }
    TickFight(DeltaSeconds, Player);
}

void ADDSceneCreature::TickFight(float DeltaSeconds, const APawn* Player)
{
    const FVector Pos = GetActorLocation();
    const FVector PlayerPos = Player ? Player->GetActorLocation() : Pos;
    const float PlayerDist = FVector::Dist2D(Pos, PlayerPos);

    switch (State)
    {
    case EState::Notice:
        if (Player)
        {
            TurnToward(PlayerPos - Pos, DeltaSeconds);
        }
        NoticeLeft -= DeltaSeconds;
        if (NoticeLeft <= 0.f)
        {
            StartChase();
        }
        break;

    case EState::Chase:
    {
        if (!Player)
        {
            StartReturn();
            break;
        }
        if (SeesPlayer(Player))
        {
            UnseenLeft = 0.f;
        }
        else
        {
            UnseenLeft += DeltaSeconds;
        }
        if (UnseenLeft > LoseSightSec || FVector::Dist2D(Pos, Home) > LeashCm)
        {
            StartReturn();
            break;
        }
        if (PlayerDist <= MeleeReachCm)
        {
            StartWindUp();
            break;
        }
        FVector Next, Dir;
        if (SteerStep(PlayerPos, SlowedSpeed(ChaseCms) * DeltaSeconds, Next, Dir))
        {
            TurnToward(Dir, DeltaSeconds);
            SetActorLocation(Next, false);
        }
        else
        {
            StartReturn();
        }
        break;
    }

    case EState::WindUp:
        if (!Player || PlayerDist > MeleeReachCm * 1.5f)
        {
            StartChase();
            break;
        }
        TurnToward(PlayerPos - Pos, DeltaSeconds);
        WindLeft -= DeltaSeconds;
        if (WindLeft <= 0.f)
        {
            StartStrike();
        }
        break;

    case EState::Strike:
        if (Player)
        {
            TurnToward(PlayerPos - Pos, DeltaSeconds);
        }
        StrikeLeft -= DeltaSeconds;
        if (StrikeLeft <= 0.f)
        {
            if (FVector::Dist2D(Pos, Home) > LeashCm)
            {
                StartReturn();
            }
            else
            {
                StartChase();
            }
        }
        break;

    case EState::Return:
    {
        if (FVector::Dist2D(Pos, Home) < ReturnArriveCm)
        {
            bAlerted = false;
            bHeroStruck = false;
            bReady = false;
            StartStand();
            break;
        }
        FVector Next, Dir;
        if (SteerStep(Home, SlowedSpeed(ChaseCms) * DeltaSeconds, Next, Dir))
        {
            UnseenLeft = 0.f;
            TurnToward(Dir, DeltaSeconds);
            SetActorLocation(Next, false);
        }
        else
        {
            // No clear way on: a creature that cannot move for LoseSightSec stands where it is.
            UnseenLeft += DeltaSeconds;
            if (UnseenLeft > LoseSightSec)
            {
                bAlerted = false;
                bHeroStruck = false;
                StartStand();
            }
        }
        break;
    }

    default:
        break;
    }
}

void ADDSceneCreature::TickWander(float DeltaSeconds)
{
    const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);

    if (HoldLeft > 0.f)
    {
        HoldLeft -= DeltaSeconds;
    }

    switch (State)
    {
    case EState::Stand:
    {
        StandLeft -= DeltaSeconds;
        if (StandLeft > 0.f || HoldLeft > 0.f)
        {
            break;
        }
        if (!bWander)
        {
            // Bandit boss and the toll bandit keep their place and only play Flavor.
            if (FlavorClip)
            {
                StartFlavor();
            }
            else
            {
                StandLeft = FMath::FRandRange(StandMinSec, StandMaxSec);
            }
            break;
        }
        if (FlavorClip && FMath::FRand() < FlavorChance)
        {
            StartFlavor();
            break;
        }
        FVector NewTarget;
        if (PickTarget(NewTarget))
        {
            Target = NewTarget;
            State = EState::Walk;
            PlayClip(WalkClip, true);
        }
        else
        {
            // No clear point after MaxTargetTries: stand again.
            StandLeft = FMath::FRandRange(StandMinSec, StandMaxSec);
        }
        break;
    }

    case EState::Flavor:
    {
        FlavorLeft -= DeltaSeconds;
        if (FlavorLeft > 0.f)
        {
            break;
        }
        StartStand();
        break;
    }

    case EState::Walk:
    {
        const FVector Pos = GetActorLocation();
        const FVector ToTarget(Target.X - Pos.X, Target.Y - Pos.Y, 0.f);
        const float Dist = ToTarget.Size();
        if (Dist < ArriveCm)
        {
            StartStand();
            break;
        }

        // Turn smoothly toward the point. Yaw convention as the layout: yaw 0 faces +Y.
        const FVector Dir = ToTarget / Dist;
        const float WantYaw = FMath::RadiansToDegrees(FMath::Atan2(-Dir.X, Dir.Y));
        const float CurYaw = GetActorRotation().Yaw;
        const float Diff = FMath::FindDeltaAngleDegrees(CurYaw, WantYaw);
        const float Turn = FMath::Clamp(Diff, -TurnDegPerSec * DeltaSeconds, TurnDegPerSec * DeltaSeconds);
        SetActorRotation(FRotator(0.f, CurYaw + Turn, 0.f));
        if (FMath::Abs(Diff) > TurnFirstDeg)
        {
            break;   // still turning on the spot (the Walk clip plays)
        }

        // Stop one metre short of the player.
        if (Player && FVector::Dist2D(Pos, Player->GetActorLocation()) <= PlayerStopCm)
        {
            StartStand();
            break;
        }

        const float Step = FMath::Min(SlowedSpeed(Speed) * DeltaSeconds, Dist);
        FVector Next = Pos + Dir * Step;
        Next.Z = Pos.Z;
        if (!PathClear(Pos, Next) || !FarFromDoors(Pos, Next) || !FloorAhead(Pos, Next))
        {
            // A wall or door is in the way, or there is no floor at this height ahead: turn round and pick another goal.
            FVector NewTarget;
            if (PickTarget(NewTarget))
            {
                Target = NewTarget;
            }
            else
            {
                StartStand();
            }
            break;
        }
        SetActorLocation(Next, false);
        break;
    }
    }
}

void ADDSceneCreature::PlayClip(UAnimSequence* Clip, bool bLoop)
{
    if (!Clip || !Mesh)
    {
        PlayingClip.Empty();
        return;
    }
    PlayingClip = Clip->GetName();
    Mesh->PlayAnimation(Clip, bLoop);
}

void ADDSceneCreature::StartStand()
{
    State = EState::Stand;
    PlayClip(IdleClip, true);
    StandLeft = FMath::FRandRange(StandMinSec, StandMaxSec);
}

void ADDSceneCreature::StartFlavor()
{
    State = EState::Flavor;
    FlavorLeft = FlavorClip ? FlavorClip->GetPlayLength() : 0.f;
    PlayClip(FlavorClip, false);
}

bool ADDSceneCreature::PickTarget(FVector& OutTarget) const
{
    const FVector From = GetActorLocation();
    const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
    for (int32 Try = 0; Try < MaxTargetTries; ++Try)
    {
        const float Angle = FMath::FRandRange(0.f, 2.f * PI);
        const float Dist = FMath::FRandRange(WalkMinCm, WalkMaxCm);
        FVector Candidate = Home + FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0.f) * Dist;
        Candidate.Z = From.Z;

        if (Player && FVector::Dist2D(Candidate, Player->GetActorLocation()) < PlayerClearCm)
        {
            continue;
        }
        if (!FarFromCreatures(Candidate))
        {
            continue;
        }
        if (!PathClear(From, Candidate) || !FarFromDoors(From, Candidate) || !FloorAhead(From, Candidate))
        {
            continue;
        }
        OutTarget = Candidate;
        return true;
    }
    return false;
}

bool ADDSceneCreature::PathClear(const FVector& From, const FVector& To) const
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return false;
    }

    FCollisionQueryParams Params(SCENE_QUERY_STAT(DDCreatureSweep), false);
    Params.AddIgnoredActor(this);
    TArray<AActor*> Attached;
    GetAttachedActors(Attached, true, true);   // the talker rides on the mesh
    Params.AddIgnoredActors(Attached);

    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic);
    Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    Objects.AddObjectTypesToQuery(ECC_Pawn);
    Objects.AddObjectTypesToQuery(ECC_PhysicsBody);

    // The origin is 90 cm above the floor, so the full capsule would rest on the floor and touch it at the start of
    // every step. The sweep uses a capsule whose bottom is SweepLiftCm above the floor; walls at body height still block it.
    const FCollisionShape Shape = FCollisionShape::MakeCapsule(BodyRadiusCm, CapsuleHalfHeightCm - SweepLiftCm);
    FHitResult Hit;
    // A capsule that starts inside or touching a wall is blocked as well: it never steps into the wall.
    if (World->SweepSingleByObjectType(Hit, From, To, FQuat::Identity, Objects, Shape, Params)
        && Hit.bBlockingHit)
    {
        return false;
    }
    return true;
}

bool ADDSceneCreature::FloorAt(const FVector& P, float& OutZ) const
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return false;
    }

    FCollisionQueryParams Params(SCENE_QUERY_STAT(DDCreatureFloor), false);
    Params.AddIgnoredActor(this);
    TArray<AActor*> Attached;
    GetAttachedActors(Attached, true, true);
    Params.AddIgnoredActors(Attached);

    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic);
    Objects.AddObjectTypesToQuery(ECC_WorldDynamic);

    const FVector Top(P.X, P.Y, P.Z + CapsuleHalfHeightCm);
    const FVector Bottom(P.X, P.Y, P.Z - CapsuleHalfHeightCm - 100.f);
    FHitResult Hit;
    if (World->LineTraceSingleByObjectType(Hit, Top, Bottom, Objects, Params) && Hit.bBlockingHit)
    {
        OutZ = Hit.Location.Z;
        return true;
    }
    return false;
}

bool ADDSceneCreature::FloorAhead(const FVector& From, const FVector& To) const
{
    float FromZ = 0.f;
    float ToZ = 0.f;
    if (!FloorAt(From, FromZ))
    {
        return true;   // no floor is found under the creature itself: nothing to compare, so the other checks decide
    }
    if (!FloorAt(To, ToZ))
    {
        return false;  // no floor at all under the next place
    }
    return FMath::Abs(ToZ - FromZ) <= FloorStepCm;
}

bool ADDSceneCreature::FarFromDoors(const FVector& From, const FVector& To) const
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return false;
    }
    for (TActorIterator<ADDSceneDoor> It(World); It; ++It)
    {
        if (!SegmentClearOf(From, To, It->GetActorLocation(), DoorClearCm)) return false;
    }
    for (TActorIterator<ADDFloorDoor> It(World); It; ++It)
    {
        if (!SegmentClearOf(From, To, It->GetActorLocation(), DoorClearCm)) return false;
    }
    for (TActorIterator<ADDSceneDoorway> It(World); It; ++It)
    {
        if (!SegmentClearOf(From, To, It->GetActorLocation(), DoorClearCm)) return false;
    }
    return true;
}

bool ADDSceneCreature::FarFromCreatures(const FVector& Point) const
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return false;
    }
    for (TActorIterator<ADDSceneCreature> It(World); It; ++It)
    {
        ADDSceneCreature* Other = *It;
        if (Other == this || Other->IsDead())
        {
            continue;
        }
        if (FVector::Dist2D(Other->GetActorLocation(), Point) < CreatureClearCm)
        {
            return false;
        }
    }
    return true;
}

void ADDSceneCreature::StopWalking()
{
    StartStand();
}
