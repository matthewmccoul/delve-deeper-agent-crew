// Demo-only: builds the floor at Play, places the puzzle and quest pieces on it, and routes player
// interactions to the real plugin components (UDDPuzzleComponent, UDDQuestComponent). Holds no game rules.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Math/Box2D.h"

#include "DDDemoInteractable.h"
#include "DDTypes.h"
#include "DDMinimap.h"

#include "DDDemoDirector.generated.h"

class ADDDemoInteractable;
class ADDFloorMapActor;
class ADDFloorDoor;
class UDDPuzzleComponent;
class UDDQuestComponent;
class UDDDebugNotes;

struct FDDDemoMessage
{
    FString Speaker;
    FString Text;
};

UCLASS()
class ADDDemoDirector : public AActor
{
    GENERATED_BODY()

public:
    ADDDemoDirector();

    virtual void Tick(float DeltaSeconds) override;

    FString PromptFor(const ADDDemoInteractable* Target) const;
    // T006 point 2: the action list for a target (empty = no list). Order matters: R cycles through it.
    void ActionsFor(const ADDDemoInteractable* Target, TArray<FDDDemoActionEntry>& Out) const;
    // T006 point 4: E performs the chosen action. Pick and break work on the target that was chosen.
    void PerformAction(ADDDemoInteractable* Target, EDDDemoAction Action);
    void HandleInteract(ADDDemoInteractable* Target, bool bAlt);
    // T003 D6 (PROPOSAL CD-122): M key. Only the storeroom door (e08) has a magic route (magic_key).
    void HandleMagicInteract(ADDDemoInteractable* Target);
    // T003 D4 (PROPOSAL CD-118): the find of secret door e09. FoundVia is "search" (E) or "magic" (no key bound).
    void FindSecretDoor(const FString& FoundVia);
    // T003 piece 5 (PROPOSAL): T key. Flips every themed floor surface between stone and checker, and posts the result.
    void ToggleSurfaceTheme();

    const TArray<FDDDemoMessage>& GetMessages() const { return Messages; }
    // T006 talk: a line said by a talker goes into the same feed as the director's own messages.
    void PostTalk(const FString& Speaker, const FString& Text) { AddMessage(Speaker, Text); }
    // T006 boss talk: the next line of the bandit boss after the toll is paid.
    int32 BossTalkCursor = 0;
    // Status lines for the HUD's status box: gold and location. The storeroom and quest lines are in the Debug Notes box.
    TArray<FString> GetStatusLines() const;
    // True once the player has gone down the open descent (GDD Win, lines 44-45); the HUD shows the win banner.
    bool IsDemoOver() const { return bDemoOver; }
    // The win page lines for the HUD (T008 sw-toll). Defined in DDDemoDirector.cpp.
    TArray<FString> WinPageLines() const;
    // T007 chests: the message log line (speaker and text). Chests post their results here.
    void AddMessage(const FString& Speaker, const FString& Text);
    // T008 ambush: the floor node (room or site) whose footprint holds this world point, or empty if none.
    FString NodeIdAt(const FVector& WorldPoint) const;
    // T008 gods act-2: public door to NodeLocation for the placed-enemy sync in DDSceneLayout.
    FVector NodeCenterFor(const FString& NodeId) const { return NodeLocation(NodeId); }

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UDDPuzzleComponent> Puzzle;

    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UDDQuestComponent> Quest;

    UPROPERTY()
    TObjectPtr<ADDFloorMapActor> Floor;

    UPROPERTY()
    TObjectPtr<ADDDemoInteractable> StoreroomDoor;

    UFUNCTION()
    void HandleDoorOpened(const FString& OpenedVia);

    // T003 D4/D5: secret door e09 (search reveals new_room) and stuck door e13 (break opens it once).
    UPROPERTY()
    TObjectPtr<ADDDemoInteractable> SecretDoor;

    UPROPERTY()
    TObjectPtr<ADDDemoInteractable> StuckDoor;

    void BreakStuckDoor();

    // T006 point 4: the floor door behind a marker or a special door (e08, e09, e13). Null if none.
    ADDFloorDoor* DoorOf(const ADDDemoInteractable* Target) const;
    // T007 sw-doors: pick, break and magic go to DDDoors; TickDoors runs four times a second from Tick.
    void StartPick(ADDDemoInteractable* Target);
    void BreakTarget(ADDDemoInteractable* Target);
    void MagicTarget(ADDDemoInteractable* Target);
    void TickDoors();
    float DoorCheckTimer = 0.f;
    // T004 part B: the floor's ADDFloorDoor for an edge id (DDType:door and DDId tags). Null if absent.
    ADDFloorDoor* FindFloorDoor(const FString& DoorId) const;
    // T004 part B: an E marker (kind Door) linked to one floor door. The marker's E toggles that door.
    void SpawnDoorMarker(ADDFloorDoor* Door);
    // T006 point 5 (was T004 part B): one marker per floor door at BeginPlay, except e08, e09 and e13, which have their own.
    void SpawnPlainDoorMarkers();

    // Debug Notes (DDDebugNotes.h): the storeroom puzzle and Mysterious Figure quest lines, refreshed every tick.
    void RefreshDebugNotes();

    void AddQuestStep(const FDDQuestStep& Step);
    FVector NodeLocation(const FString& NodeId) const;
    FString PuzzleString(const FString& Key) const;
    // Crew encounter data (DD-TOLL-01): strings from bandit_strings.csv, toll from faction_stages.json.
    void LoadBanditData();
    FString BossLine(const FString& StringId) const;
    ADDDemoInteractable* SpawnInteractable(EDDDemoKind Kind, const FString& Id, const FString& Name,
                                           const FVector& Location, const TCHAR* MeshPath, const FVector& Scale,
                                           const FLinearColor& Color);
    // T006 point 1: hides every layout piece tagged with PieceId (its imported model), e.g. a seal or a purse once taken.
    void HideLayoutPiece(const FString& PieceId);

    TArray<FDDDemoMessage> Messages;
    TMap<FString, FVector2D> NodeGrid;
    TMap<FString, FString> NodeNames;
    TMap<FString, FString> PuzzleStrings;
    TSet<FString> OccupiedNodes;
    float CellSize = 0.f;  // set in BeginPlay from Floor->CellSize, which is ddsq::Pitch
    // T008 minimap: the floor's grid, chest cells and the Game's shared fog. Built once at floor load; revealed from Tick.
    FDDMinimap Minimap;
    int32 Day = 1;
    bool bPlayerPlaced = false;
    bool bOfferHeard = false;
    FVector SafeLocation = FVector::ZeroVector;
    // Squares footprint per node (ddsq::RoomRect of the node, or of its inside_room host), in map units.
    TMap<FString, FBox2D> NodeRects;
    // span_x / span_y per node from the map JSON; absent reads as 1x1.
    TMap<FString, FIntPoint> NodeSpans;
    // Start platform (reference lines 528-641, cube actors with M_TintedGrid instead of a procedural mesh).
    bool bHasStartPlatform = false;
    FVector StartPlatformSpawn = FVector::ZeroVector;

    // Demo gold (GDD "Currency: Gold", line 319). Balance starts at 0.
    UPROPERTY()
    TObjectPtr<ADDDemoInteractable> GoldPurse;
    int32 Gold = 0;
    // T008 sw-purse-taken: the taken state lives in UDDGameStore (IsPurseTaken). This flag hides the purse piece on the first frame.
    bool bPurseHidePending = false;
    // Demo value: 100 is the crew's EXPERIMENTAL toll value (faction_stages.json), not approved design.
    static constexpr int32 PurseGold = 100;

    // Bandit boss (Boss Encounter, GDD lines 385-387). Starts at the threatening stage.
    UPROPERTY()
    TObjectPtr<ADDDemoInteractable> Boss;
    TMap<FString, FString> BanditStrings;
    // Toll by bandit stage band, read from faction_stages.json (crew EXPERIMENTAL demo values, not approved).
    // Index 0 hostile .. 4 allied. -1 = no toll is offered (hostile, or null in the file). 0 = free passage (allied).
    int32 TollByBand[5] = { -1, -1, -1, -1, -1 };
    // The toll the active character meets now: the bandit stage the crew holds them in (the score judged each night).
    // -1 when no toll is offered. Used for display and charge alike. Charisma does not move it (see ISSUES).
    int32 TollNow() const;
    // The bandit stage band the active character is in (0 hostile .. 4 allied), and the bandit_strings.csv id of the boss's line for it.
    int32 BanditBand() const;
    FString StageLineId() const;
    // The way past the boss, as the adventurer took it. Barred = no way yet.
    enum class EDDBossRoute : uint8 { Barred, Paid, Free, Fought };
    EDDBossRoute BossRoute() const;
    // Recorded at the win, for the win page: the hero's name, the route, and the in-game day.
    FString WinHeroName;
    EDDBossRoute WinRoute = EDDBossRoute::Barred;
    int32 WinDay = 0;
    float WinElapsed = 0.f;
    void ReturnFromWin();
    // True once the toll is paid for this run (crew rule TOLL-03). Read by the descent in DD-DESC-01.
    bool bTollPaid = false;

    // Descent at node "descent" (GDD Win lines 44-45, Winning line 390). Using it with the toll paid ends the demo.
    UPROPERTY()
    TObjectPtr<ADDDemoInteractable> Descent;

    // Debug Notes box, named DebugNotes, created at BeginPlay. Test and debug only.
    UPROPERTY()
    TObjectPtr<UDDDebugNotes> DebugNotes;
    bool bDemoOver = false;

    static constexpr const TCHAR* Hero = TEXT("hero");
};
