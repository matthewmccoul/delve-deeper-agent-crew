// T007 sw-core (PROPOSAL, not yet compiled: Unreal missing).
// The Game store: the one current Game and its active character, every rule action on them (items, gold, combat
// results, XP, the inn rest and the day, death, Wait and Switch, the shop, flags for the floor) and the save files.
// Names: work/T007/design/api.md. Functions that act on a character take its FDDCharacter::Id.
#pragma once

#include "CoreMinimal.h"
#include "Async/Future.h"
#include "HAL/CriticalSection.h"
#include "Math/RandomStream.h"
#include "Engine/TimerHandle.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DDGameTypes.h"
#include "DDWatchers.h"
#include "DDTalk.h"
#include "DDGameStore.generated.h"

// Fired when anything in the Game or a character changed (after every action).
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FDDChangedSignature);
// Fired when a character takes damage: who, and how much (after armour and block).
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FDDHurtSignature, FString, CharacterId, int32, Amount);
// Fired when a character dies (after ApplyDeath has run).
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FDDDiedSignature, FString, CharacterId);
// Fired when a class gains a level at a successful rest: who, which class, the new level.
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FDDLevelledSignature, FString, CharacterId, FName, ClassId, int32, Level);
// Fired with one line of player-facing text (a words.json line with its blanks filled).
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FDDMessageSignature, FString, Line);
// T008 message-log-clear: a new, loaded or restored game empties the message log shown on screen.
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FDDLogClearedSignature);

// The game-instance store. Get it with UDDGameStore::Get(World). It survives map changes; it owns the save files.
UCLASS(BlueprintType)
class DELVEDEEPERTEST_API UDDGameStore : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	// The store of the world's game instance, or null when there is none.
	static UDDGameStore* Get(const UWorld* World);

	// Starts the store: loads the rules and starts the 20 second autosave timer.
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	// Stops the autosave timer and writes any pending change.
	virtual void Deinitialize() override;

	// Fired when anything in the Game or a character changed.
	UPROPERTY(BlueprintAssignable) FDDChangedSignature OnChanged;
	// Fired when a character takes damage.
	UPROPERTY(BlueprintAssignable) FDDHurtSignature OnHurt;
	// Fired when a character dies.
	UPROPERTY(BlueprintAssignable) FDDDiedSignature OnDied;
	// Fired when a class gains a level.
	UPROPERTY(BlueprintAssignable) FDDLevelledSignature OnLevelled;
	// Fired with one line of player-facing text.
	UPROPERTY(BlueprintAssignable) FDDMessageSignature OnMessage;
	// T008: fired when a new, loaded or restored game drops the running one, so the message log empties.
	UPROPERTY(BlueprintAssignable) FDDLogClearedSignature OnLogCleared;

	// ---- Games and saves ----

	// Makes a new Game with a new folder id, day 1, the stock from shop_stock.json and no characters; it becomes current.
	UFUNCTION(BlueprintCallable, Category = "DD") bool NewGame(const FString& Name, FString& OutGameId);
	// Loads a Game's autosave (the previous one when the autosave is broken, with a message) and makes it current.
	UFUNCTION(BlueprintCallable, Category = "DD") bool LoadGame(const FString& GameId, FString& OutMessage);
	// Writes the current Game to its autosave now (temp file, then rename; the old one is kept as autosave_previous).
	UFUNCTION(BlueprintCallable, Category = "DD") bool AutosaveNow();
	// T008 sw-night-resume-2: TEST ONLY. The next night stops after AfterJudgments watcher judgments, as if the game closed then.
		UFUNCTION(BlueprintCallable, Category = "DD") void DebugArmNightCut(int32 AfterJudgments);
		// Writes the current Game to debug_<n> in its folder (a test or debug save; play never uses it).
	UFUNCTION(BlueprintCallable, Category = "DD") bool DebugSave(int32 Number);
	// Loads debug_<n> of the given Game and makes that Game current (no fallback; a broken file is reported, not deleted).
	UFUNCTION(BlueprintCallable, Category = "DD") bool DebugLoad(const FString& GameId, int32 Number, FString& OutMessage);
	// Lists every Game folder: id, name, day, save time, character names, and whether its autosave can be read.
	UFUNCTION(BlueprintCallable, Category = "DD") TArray<FDDGameSummary> ListGames() const;
		// True when the Game's folder holds debug_<n> (a file check only; nothing is read or loaded). T007.
		UFUNCTION(BlueprintPure, Category = "DD") bool HasDebugSave(const FString& GameId, int32 Number) const;
		// T008 backups (GDD: create and restore; the world returns to the backup's state, dead bodies included as they were).
		// MakeBackup writes the current Game to the single file "backup" in its folder, replacing the previous backup.
		UFUNCTION(BlueprintCallable, Category = "DD") bool MakeBackup(FString& OutMessage);
		// True when the Game's folder holds "backup" (a file check only).
		UFUNCTION(BlueprintPure, Category = "DD") bool HasBackup(const FString& GameId) const;
		// Restores "backup" of the given Game, makes it current, then writes it to the autosave at once
		// (the state from before the restore is kept as autosave_previous). No fallback; a broken backup is reported, not deleted.
		UFUNCTION(BlueprintCallable, Category = "DD") bool RestoreBackup(const FString& GameId, FString& OutMessage);
	// True when a Game is loaded or made.
	UFUNCTION(BlueprintPure, Category = "DD") bool HasGame() const;
	// A copy of the current Game (empty when none).
	UFUNCTION(BlueprintPure, Category = "DD") FDDGame GetCurrentGame() const;
	// Sets the random stream's seed so the rolls repeat (for tests); the next NewGame keeps the seed too.
	UFUNCTION(BlueprintCallable, Category = "DD") void SetSeed(int32 Seed);
	// The whole current Game and its active character as JSON text (for tests and debugging).
	UFUNCTION(BlueprintCallable, Category = "DD") FString DumpState() const;
	// Sets the quest save text (opaque; made and read by DDQuestComponent through DDSceneCarry).
	UFUNCTION(BlueprintCallable, Category = "DD") void SetQuestText(const FString& Text);
	// The quest save text (opaque).
	UFUNCTION(BlueprintPure, Category = "DD") FString GetQuestText() const;
	// Sets the puzzle save text (opaque; made and read by DDPuzzleComponent through DDSceneCarry).
	UFUNCTION(BlueprintCallable, Category = "DD") void SetPuzzleText(const FString& Text);
	// The puzzle save text (opaque).
	UFUNCTION(BlueprintPure, Category = "DD") FString GetPuzzleText() const;
	// Sets the wall-torch save text (opaque; made and read by DDTorchBag).
	UFUNCTION(BlueprintCallable, Category = "DD") void SetTorchText(const FString& Text);
	// The wall-torch save text (opaque).
	UFUNCTION(BlueprintPure, Category = "DD") FString GetTorchText() const;
	// T007: sets the seconds left on the stack worn in a slot (torches burn down here). A torch at 0 or less leaves the
	// hand. Marks the Game changed without a broadcast; the timed autosave writes it.
	UFUNCTION(BlueprintCallable, Category = "DD") void SetWornSeconds(const FString& CharacterId, EDDSlot Slot, float Seconds);
	// T007: sets the seconds left on a pack stack that is a torch. A torch at 0 or less is removed from the pack.
	UFUNCTION(BlueprintCallable, Category = "DD") void SetPackSeconds(const FString& CharacterId, int32 PackIndex, float Seconds);
	// T007: the torch toggle. With a torch in the weapon hand, it goes into the pack unlit and the weapon held before
	// comes back (when it is still in the pack). Otherwise the dark torch with the least time left is lit in the hand
	// and the weapon goes into the pack. A full pack is made room for first. False when nothing changed.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ToggleTorch(const FString& CharacterId);

	// ---- Characters ----

	// Makes a new character in the current Game under the creation rules (point-buy, class requirement, alignment); it becomes active.
	UFUNCTION(BlueprintCallable, Category = "DD") bool NewCharacter(const FString& Name, FName Gender, const FDDAppearance& Looks, EDDAlign Alignment, FName ClassId, FDDStats Stats, FName RaceId, FString& OutCharacterId);
	// Makes another living character of the current Game the active one.
	UFUNCTION(BlueprintCallable, Category = "DD") bool SwitchCharacter(const FString& CharacterId);
	// The active character's id, or an empty string when none.
	UFUNCTION(BlueprintPure, Category = "DD") FString GetActiveCharacterId() const;
	// T008 day: true while the active hero is dead (bDead). A dead hero can do nothing in play until Wait or Switch:
	// no walk, blow, spell, use, chest, doorway or talk.
	bool ActiveHeroIsDown() const;
	// Copies one character of the current Game by id; false when it is not in the Game.
	UFUNCTION(BlueprintCallable, Category = "DD") bool GetCharacter(const FString& CharacterId, FDDCharacter& OutCharacter) const;
	// Every character of the current Game.
	UFUNCTION(BlueprintPure, Category = "DD") TArray<FDDCharacter> GetCharacters() const;
	// Puts a character on a place (town or dungeon), a spot and a position with a yaw.
	UFUNCTION(BlueprintCallable, Category = "DD") bool MoveCharacter(const FString& CharacterId, EDDPlace Place, FName SpotId, FVector Position, float Yaw);
	// Sets which of the character's classes earns XP at the next successful rest.
	UFUNCTION(BlueprintCallable, Category = "DD") bool SetSelectedClass(const FString& CharacterId, FName ClassId);
	// Adds a second (or later) class to an existing character at level 1 with 0 XP: race must allow it, stats and alignment must meet its requirements, not already held. Does not change the selected class.
	UFUNCTION(BlueprintCallable, Category = "DD") bool AddClass(const FString& CharacterId, FName ClassId);
	// True when one of the character's held classes is proficient with the item (any held class counts).
	bool ProficientInAnyClass(const FDDCharacter& Character, FName ItemId) const;

	// ---- Items and gold ----

	// Puts items in the pack: each torch its own stack with full seconds; false (nothing added) when they do not fit.
	UFUNCTION(BlueprintCallable, Category = "DD") bool AddItem(const FString& CharacterId, FName ItemId, int32 Count);
	// Removes items of one id from the pack, first stacks first; false (nothing removed) when there are not enough.
	UFUNCTION(BlueprintCallable, Category = "DD") bool RemoveItem(const FString& CharacterId, FName ItemId, int32 Count);
	// Moves the pack item at this index into its slot after the proficiency, class and torch rules; the old item goes to the pack.
	UFUNCTION(BlueprintCallable, Category = "DD") bool EquipItem(const FString& CharacterId, int32 PackIndex);
	// Moves the item in a slot back to the pack; false when the slot is empty or the pack is full.
	UFUNCTION(BlueprintCallable, Category = "DD") bool UnequipItem(const FString& CharacterId, EDDSlot Slot);
	// Uses a consumable from the pack: a healing potion heals and a mana crystal restores mana; a key is used on a door instead.
	UFUNCTION(BlueprintCallable, Category = "DD") bool UseItem(const FString& CharacterId, int32 PackIndex);
	// Adds gold, or takes it away with a negative amount; false (nothing changed) when there is not enough.
	UFUNCTION(BlueprintCallable, Category = "DD") bool AddGold(const FString& CharacterId, int32 Amount);
	// T007 seer: keeps the last three seer readings on the character (shown when talked to again).
	void AddSeerHint(const FString& CharacterId, const FString& Line);
	// T007 seer: records one paid reading for the day (deed "seer_read"; one per hero per day).
	void MarkSeerRead(const FString& CharacterId);

	// ---- Stats, XP and levels ----

	// Spends one skill point on a stat key (str, dex, con, int, wis, cha), up to the race's final maximum.
	UFUNCTION(BlueprintCallable, Category = "DD") bool SpendSkillPoint(const FString& CharacterId, FName StatKey);
	// Adds XP to the selected class, cut at its cap (the pending-level rule); returns the XP granted.
	UFUNCTION(BlueprintCallable, Category = "DD") int32 AddXp(const FString& CharacterId, int32 Amount);
	// Awards the XP of a named event (rules.json xp_events, e.g. flee, door_picked) to the selected class; returns the XP granted.
	UFUNCTION(BlueprintCallable, Category = "DD") int32 AwardEvent(const FString& CharacterId, FName EventId);
	// Takes damage from the character's hit points; returns true when the character died (ApplyDeath has then run).
	UFUNCTION(BlueprintCallable, Category = "DD") bool DamageCharacter(const FString& CharacterId, int32 Amount);
	// Restores hit points up to the maximum; returns the amount restored.
	UFUNCTION(BlueprintCallable, Category = "DD") int32 HealCharacter(const FString& CharacterId, int32 Amount);
	// Restores mana up to the maximum; returns the amount restored.
	UFUNCTION(BlueprintCallable, Category = "DD") int32 RestoreMana(const FString& CharacterId, int32 Amount);
	// Spends mana from the character's pool; false (nothing spent) when the character is dead or has too little.
	UFUNCTION(BlueprintCallable, Category = "DD") bool SpendMana(const FString& CharacterId, int32 Amount);
	// The total XP at which the selected class reaches its next level (rules xp_need); -1 at the top level or for an unknown character.
	UFUNCTION(BlueprintPure, Category = "DD") int32 XpForNextLevel(const FString& CharacterId) const;
	// Takes Count of a pack stack out of the pack and puts it on the floor at the character's feet as a pile; a worn item is refused.
	UFUNCTION(BlueprintCallable, Category = "DD") bool DropItem(const FString& CharacterId, int32 PackIndex, int32 Count);

	// ---- Combat results (rolls by DDRules; each logs DDEVENT hit or miss) ----

	// One real-time swing of the equipped weapon at a monster group: hit roll, damage roll; true on a hit.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ResolvePlayerSwing(const FString& CharacterId, FName MonsterId, int32& OutDamage);
	// One monster attack on the character: hit roll, armour, then a shield block or the player's own block (bPlayerBlocking); damages the character; true on a hit.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ResolveMonsterAttack(const FString& CharacterId, FName MonsterId, int32& OutDamage, bool bPlayerBlocking = false);
	// A bolt spell at a monster group: hit roll, damage roll (takes no mana; SpendMana does) (armour not subtracted); true on a hit.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ResolveSpellBolt(const FString& CharacterId, FName SpellId, FName MonsterId, int32& OutDamage);
	// A self-heal spell: spends mana and heals; false (nothing spent) when the character lacks the spell or the mana.
	UFUNCTION(BlueprintCallable, Category = "DD") bool CastSelfHeal(const FString& CharacterId, FName SpellId, int32& OutHealed);
	// A monster group is killed by the character: its XP, a dead-monster record at its spot, and its drops on the ground.
	UFUNCTION(BlueprintCallable, Category = "DD") void ResolveMonsterKill(const FString& CharacterId, FName SpotId, FName MonsterId, FVector Position);
	// The character dies: a body lies at the place with gear and gold on the record; the player then chooses Wait or Switch.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ApplyDeath(const FString& CharacterId);

	// ---- The day ----

	// The one path that moves the calendar: adds Days, writes the day log with Reason, brings due bodies home, and rolls monster respawns; returns how many came back.
	UFUNCTION(BlueprintCallable, Category = "DD") int32 AdvanceDay(int32 Days, const FString& Reason);
	// The monster groups that came back at the latest AdvanceDay, for the dungeon to place again.
	UFUNCTION(BlueprintPure, Category = "DD") TArray<FDDDeadMonster> GetLastRespawns() const;
	// The line about the latest Wait: how many days passed, and whether the body was revived, waits for gold, or is gone. Empty until a Wait.
	UFUNCTION(BlueprintPure, Category = "DD") FString GetLastWaitNote() const;
	// T008 fatigue (design/fatigue-rules.md): add to a character's fatigue, clamped 0..max. Returns true when this
	// add took the character across the Weary line (the caller logs it once).
	bool AddFatigue(FDDCharacter& C, int32 Amount);
	// T008 fatigue: AddFatigue on the active character, for callers outside the store. Returns true on crossing the Weary line.
	bool AddActiveFatigue(int32 Amount);
	// T008 fatigue: the dungeon clock. Call every frame; +1 per per_seconds_in_dungeon real seconds while bFree and the active
	// character is alive in the dungeon. Returns true when this tick crossed the Weary line.
	bool TickDungeonFatigue(float DeltaSeconds, bool bFree);
	// T008 fatigue: true while the character is Weary (fatigue at or above weary_at).
	static bool IsWeary(const FDDCharacter& C);
	// T008 fatigue: the rules' weary_timer_mult while the active character is Weary, else 1.
	float WearyTimerMult();
	float FatigueClockSec = 0.f;   // T008 fatigue: real seconds toward the next +1 (not saved)

	// ---- T008 afflictions (design/afflictions.md): Stunned and Poisoned. The stun timers are real seconds and are not saved.
	// True while this character is stunned (only the active hero can be stunned).
	bool IsStunned(const FString& CharacterId) const;
	// Rolls one affliction on a character: chance Percent, a stun lasts StunSeconds. Logs DDEVENT afflict. True when applied.
	bool RollAffliction(const FString& CharacterId, FName Kind, FName SourceId, int32 ChancePct, float StunSeconds);
	// Chance for a monster or trap affliction: base minus the character's Con modifier times con_resist_per_mod_pct, clamped to min..max.
	int32 AfflictChancePct(const FString& CharacterId, int32 BasePct, int32 MinPct, int32 MaxPct, bool bNoConRoll) const;
	// Real-seconds clock for the stun and its immunity, and the poison tick. Call every frame from the character.
	void TickStun(float DeltaSeconds);
	void TickPoison(float DeltaSeconds, bool bFree);
	// Healer cure: clears poison and stun, HP to max. Logs nothing itself.
	void ClearAfflictions(FDDCharacter& C);
	// Clears any stun now (death, revival).
	void ClearStun();
	FString StunnedId;                 // T008 afflictions: the hero the stun is on (not saved)
	float StunLeftSec = 0.f;           // T008 afflictions: real seconds of stun left (not saved)
	float StunImmuneLeftSec = 0.f;     // T008 afflictions: real seconds of immunity after a stun (not saved)
	float PoisonClockSec = 0.f;        // T008 afflictions: real seconds toward the next poison tick (not saved)
	bool bPoisonWeakSaid = false;      // T008 afflictions: the "left you weak" line was said for this poison (not saved)
	// Poison countdown for the days that just passed (AdvanceDay): each poisoned character loses that many days.
	void PoisonDaysPass(int32 Days);
	// An inn rest in town: free, full heal, pending levels applied, XP cap lifted, one day through AdvanceDay; false in the dungeon.
	UFUNCTION(BlueprintCallable, Category = "DD") bool InnRest(const FString& CharacterId);
	// A rest in the dungeon (dungeon_rest): refused in town or while something hunts the adventurer; otherwise one day through AdvanceDay.
	// Rested: heals 10 + Constitution, restores mana, applies pending levels. Ambushed: nothing gained, the day still passes; the caller starts the fight.
	UFUNCTION(BlueprintCallable, Category = "DD") EDDRestOutcome DungeonRest(const FString& CharacterId, bool bHunted);
	// Choose Wait after death: rolls the wait (6 plus a d6), marks the body waiting, and runs one day update for the whole wait; OutDays is the wait.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ChooseWait(const FString& DeadCharacterId, int32& OutDays);
	// Choose Switch after death: another living character becomes the retriever of the body; no day passes.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ChooseSwitch(const FString& DeadCharacterId, const FString& RetrieverId);
	// The body reaches town (the retriever arrives, or the wait ends); it can then be revived.
	UFUNCTION(BlueprintCallable, Category = "DD") bool BringBodyHome(const FString& DeadCharacterId);
		// T008 qa-look-3: a second hero carries the body home; the line names the dead hero. Same effect as BringBodyHome.
		bool BringBodyHomeCarried(const FString& DeadCharacterId);
	// Revives a body in town for the fee (paid from the active character's gold), with a CON-loss roll and a permanent-death roll; OutResult says what happened.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ReviveCharacter(const FString& DeadCharacterId, FString& OutResult);
		// T008 paid healing (healer-rules.md): the active hero, alive, pays base 5 + 3 x highest held class level and is healed to full.
		// Nothing to heal: no charge. Short of gold: nothing paid, nothing healed. No day passes and no deed is recorded.
		UFUNCTION(BlueprintCallable, Category = "DD") bool HealAtHealer(const FString& CharacterId, FString& OutResult);

	// ---- Shop (the Game's stock) ----

	// Buys one item from the Game's stock: the price is paid, the stock line drops by one, the item goes to the pack; logs DDEVENT purchase.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ShopBuy(const FString& CharacterId, FName ItemId);
	// Sells the pack item at this index: the sell value is paid, the item joins the stock at its capped price; logs DDEVENT sale.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ShopSell(const FString& CharacterId, int32 PackIndex);
	// T008 haggle (DDGameStore_Haggle.cpp): once a day per hero, in town. Returns -1 not allowed (haggled today,
	// dead, not in town, or the shopkeeper hostile), 0 lost, 1 won. A won haggle makes buying 10% cheaper and selling
	// 10% dearer for the rest of that day. The day tried and the result are saved; deeds haggle:won / haggle:lost.
	UFUNCTION(BlueprintCallable, Category = "DD") int32 ShopHaggle(const FString& CharacterId);
	// T008 sw-gods-act-5: the haggle win chance (percent) for a hero now. Used by ShopHaggle and the test readout.
	int32 HaggleChancePct(const FString& CharacterId);
	// False when the hero may not haggle now (the shop page greys the button and shows the reason).
	UFUNCTION(BlueprintPure, Category = "DD") bool CanHaggle(const FString& CharacterId);
	// The shopkeeper's stage for this hero: -2 hostile .. +2 allied (0 when no record yet).
	int32 ShopkeeperStage(const FString& CharacterId);
	// The price the hero pays (bSell false) or receives (bSell true) after a won haggle today; otherwise Price.
	int32 HagglePriceFor(const FString& CharacterId, int32 Price, bool bSell);
	// True when a won haggle is in force for this hero today.
	bool HaggleWonToday(const FString& CharacterId);

	// T008 errands (DDGameStore_Errand.cpp): the Mysterious Figure's errand turns: ore lift (kind 2), slay (0), bring (1). Rough, but the rule runs.
	// The figure's stage for this hero: -2 hostile .. +2 allied (0 when no record yet).
	int32 FigureStage(const FString& CharacterId);
	// The in-game day now (the figure uses it for its quest calls).
	int32 CurrentDay();
	// The errand phase for this hero: 0 none, 1 offered, 2 accepted (kill owed).
	UFUNCTION(BlueprintCallable, Category = "DD") int32 ErrandPhase(const FString& CharacterId);
	// The errand round for this hero (0 is the first slay; the round goes up at each report).
	UFUNCTION(BlueprintCallable, Category = "DD") int32 ErrandRound(const FString& CharacterId);
	// The monster the current slay errand names (mon_1, mon_3 or mon_2 by round), or NAME_None.
	UFUNCTION(BlueprintCallable, Category = "DD") FName ErrandTarget(const FString& CharacterId);
	// Kills of the errand's target since it was accepted (0 when no errand is accepted).
	UFUNCTION(BlueprintCallable, Category = "DD") int32 ErrandKills(const FString& CharacterId);
	// True when a new slay or bring may be offered now: after the previous report, on a later day than that report, and not hostile.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ErrandMayOffer(const FString& CharacterId);
	// True when this hero's ore lift may be offered now: at once for a first ore lift, on a later day than the bring report for a later round.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ErrandMayOfferOreLift(const FString& CharacterId);
	// An offer was made (phase 0 -> 1).
	UFUNCTION(BlueprintCallable, Category = "DD") void ErrandOffered(const FString& CharacterId);
	// Accept (phase 1 -> 2): counts errand:accepted and sets the kill baseline.
	UFUNCTION(BlueprintCallable, Category = "DD") void ErrandAccept(const FString& CharacterId);
	// Decline: the errand stays on offer; counts errand:refused.
	void ErrandDecline(const FString& CharacterId);
	// The ore lift report is done: offers may start on a later day. On the ore-lift step it moves the turn to the slay.
	UFUNCTION(BlueprintCallable, Category = "DD") void ErrandNoteOreLift(const FString& CharacterId);
	// The core quest key for this hero's ore lift. The world's first hero keeps the plain "hero" key in round 0; every other hero uses their character id. From round 1 the key is "<base>#r<round>".
	UFUNCTION(BlueprintCallable, Category = "DD") FString ErrandOreLiftKey(const FString& CharacterId);
	// The errand step: 0 slay, 1 bring, 2 ore lift (a new character starts on 2).
	UFUNCTION(BlueprintCallable, Category = "DD") int32 ErrandKind(const FString& CharacterId);
	// Migration for saves from before the errand layer: an ore lift already completed moves the turn to the slay. The slay waits for a later day (ready day is set to today).
	UFUNCTION(BlueprintCallable, Category = "DD") void ErrandMigrateOreLift(const FString& CharacterId);
	// Withdraws an accepted errand that has no progress after ten days from acceptance (errand:dropped), moves the turn on and sets the notice. Progress (a counted kill, or the bring item in the bag) keeps it. A dead hero's errand is kept, and their wait days do not count. True when it withdrew.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ErrandDropIfIdle(const FString& CharacterId);
	// Called by AdvanceDay for every hero after the days pass: withdraws idle errands (see ErrandDropIfIdle).
	void ErrandWithdrawIdleAll();
	// The item the current bring errand asks for (wpn_knife, con_crystal or hlm_iron by round), or NAME_None when the errand is not a bring.
	UFUNCTION(BlueprintCallable, Category = "DD") FName ErrandBringItem(const FString& CharacterId);
	// Bring hand-in check: 1 an unequipped copy is in the bag, 2 only equipped or torch-held copies, 0 none.
	UFUNCTION(BlueprintCallable, Category = "DD") int32 ErrandBringStatus(const FString& CharacterId);
	// True once when a withdrawal notice is waiting (the figure says the withdraw line, then it clears).
	UFUNCTION(BlueprintCallable, Category = "DD") bool ErrandTakeWithdrawNotice(const FString& CharacterId);
	// Reports a finished errand: a slay with at least one kill, or a bring with a spare copy (which is taken). True when reported. OutItem is the rare item given, or NAME_None.
	UFUNCTION(BlueprintCallable, Category = "DD") bool ErrandReport(const FString& CharacterId, FName& OutItem);
	// Shared finish for both kinds: phase 0, the turn moves on, errand:done +3, one rare-item roll (10%, equal odds among three).
	UFUNCTION(BlueprintCallable, Category = "DD") void ErrandFinish(const FString& CharacterId, FName& OutItem);
	// The chance per finished errand of one rare item (rules §3: 0.10). A tunable; a test can set it to force the roll.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DD") float ErrandRareChance = 0.10f;
	// The shop's quantity of an item (0 when none).
	UFUNCTION(BlueprintPure, Category = "DD") int32 StockQuantityOf(FName ItemId) const;
	// The shop's stock lines of the current Game.
	UFUNCTION(BlueprintPure, Category = "DD") TArray<FDDStockLine> GetStock() const;

	// ---- Floor flags and the ground ----

	// Tries one door by a method (pick, break, magic or key); success opens the door; logs DDEVENT door.
	UFUNCTION(BlueprintCallable, Category = "DD") bool AttemptDoor(const FString& CharacterId, const FString& DoorId, FName Method);
	// True when the door is open in the current Game.
	UFUNCTION(BlueprintPure, Category = "DD") bool IsDoorOpen(const FString& DoorId) const;
	// Records a door as open without a roll (the storeroom puzzle's levers open e08 this way). Idempotent.
	void MarkDoorOpen(const FString& DoorId);
		// T008 minimap: replaces the shared mine-map fog kept in the Game (map_fog). Marks the game changed only when it differs.
		void SetMapFog(const TArray<FString>& Fog);
	// T007 chests: copies one chest's saved state; false when the chest has no entry yet.
	bool GetChest(const FString& ChestId, FDDChestState& OutState) const;
	// T007 chests: stores a chest's state; a change marks the Game dirty and autosaves, an unchanged state does nothing.
	void SetChest(const FDDChestState& State);
	// T007 chests: the pick bonus of the character's selected class at its current level (the class table's PickBonus).
	int32 PickBonus(const FString& CharacterId) const;
	// T008: true only when the character's selected class has can_pick (the Thief). Unknown character: false.
	bool CanPick(const FString& CharacterId) const;
	// Searches a hidden spot by its difficulty; a find marks it found and gives the search XP once. It pays out nothing; see TakeHidden. True when found.
	UFUNCTION(BlueprintCallable, Category = "DD") bool SearchHidden(const FString& CharacterId, const FString& HiddenId);
		// T008 shared find path: marks a hidden spot found, gives search_found XP once, and says its line. Used by SearchHidden and NoticeHidden. True when it was found now.
		bool FindHidden(const FString& CharacterId, const FString& HiddenId);
		// T008: a passive notice roll (walking by) for one hidden spot; a success is a find through FindHidden. True when found now.
		UFUNCTION(BlueprintCallable, Category = "DD") bool NoticeHidden(const FString& CharacterId, const FString& HiddenId);
		// T008: one roll against a hidden place's chance (percent); logs DDEVENT search hidden=<id> chance=<n> roll=<r> (tests only). True on a hit.
		bool RollHiddenPlace(const FString& CharacterId, const FString& HiddenId, int32 Chance, const TCHAR* Via);
	// Gives what is in a found hidden spot (gold and item), once per Game. A full pack says shop_pack_full and leaves it untaken. True when taken.
	UFUNCTION(BlueprintCallable, Category = "DD") bool TakeHidden(const FString& CharacterId, FName HiddenId);
	// True when the hidden spot is already found in the current Game.
	UFUNCTION(BlueprintPure, Category = "DD") bool IsHiddenFound(const FString& HiddenId) const;
	// True when a found hidden spot's contents were already taken (TakeHidden gives them once).
	UFUNCTION(BlueprintPure, Category = "DD") bool IsHiddenTaken(const FString& HiddenId) const;
		// T008 sw-purse-taken: true once a gold purse (by its id) has been taken; the director does not spawn it again.
		UFUNCTION(BlueprintPure, Category = "DD") bool IsPurseTaken(const FString& PurseId) const;
		// Records that a gold purse was taken, and autosaves.
		UFUNCTION(BlueprintCallable, Category = "DD") void MarkPurseTaken(const FString& PurseId);
	// Records a secret door found by searching; true the first time only. A new find awards the secret_found XP to the finder.
	UFUNCTION(BlueprintCallable, Category = "DD") bool MarkSecretDoorFound(const FString& CharacterId, const FString& DoorId);
	// One search roll for a secret door in reach (store search chance). True when it is found now; a found door is remembered.
	UFUNCTION(BlueprintCallable, Category = "DD") bool RollSecretDoor(const FString& CharacterId, const FString& DoorId);
	// True when a secret door was found by searching in the current Game.
	UFUNCTION(BlueprintPure, Category = "DD") bool IsSecretDoorFound(const FString& DoorId) const;
	// Shows a words.json line by key with no blanks, through OnMessage (search and door messages).
	void SayLine(FName Key);
	// Passive notice of a concealed thing at a difficulty (rules.md notice formula); true when the character notices it.
	UFUNCTION(BlueprintCallable, Category = "DD") bool RollNotice(const FString& CharacterId, int32 Difficulty);
	// T008: a search (F) near a trap rolls the search formula, as it does for hidden places and secret doors.
	UFUNCTION(BlueprintCallable, Category = "DD") bool RollTrapSearch(const FString& CharacterId, int32 Difficulty);
	// T008 sw-gods-act-5: the trap-search chance (percent) at a difficulty for a hero now; 0 when no living hero. Used by RollTrapSearch and the test readout.
	int32 TrapSearchChancePct(const FString& CharacterId, int32 Difficulty) const;
	// Tries to disarm a trap plate with its difficulty; true when disarmed (the plate is then marked disarmed).
	UFUNCTION(BlueprintCallable, Category = "DD") bool TryDisarmTrap(const FString& CharacterId, const FString& TrapId);
	// Tries to resist a trap that is going off; true when resisted.
	UFUNCTION(BlueprintCallable, Category = "DD") bool TryResistTrap(const FString& CharacterId, const FString& TrapId);
	// Springs a trap on the character (gust: damage from rules, effect text) and marks the plate sprung.
	// T008: bResisted = the hero caught a pit's edge: the pit goes off with no fall and no harm.
	UFUNCTION(BlueprintCallable, Category = "DD") void SpringTrap(const FString& CharacterId, const FString& TrapId, bool bResisted);
	// True when the trap plate was sprung in the current Game.
	UFUNCTION(BlueprintPure, Category = "DD") bool IsTrapSprung(const FString& TrapId) const;
	// True when the trap plate was disarmed in the current Game.
	UFUNCTION(BlueprintPure, Category = "DD") bool IsTrapDisarmed(const FString& TrapId) const;
	// T008: goes up by one each time a game is started or loaded (NewGame, LoadGame, DebugLoad). A trap plate that sees
	// a different number from the one it last saw clears its noticed state, so a new game starts with every trap unseen.
	int32 GetGameSerial() const { return GameSerial; }
	int32 GameSerial = 0;
	// Marks a monster group dead at its spot so it does not stand there until it respawns.
	UFUNCTION(BlueprintCallable, Category = "DD") void MarkMonsterDead(FName SpotId, FName MonsterId, FVector Position, FName Area);
	// True when the monster group at this spot is dead and not yet respawned.
	UFUNCTION(BlueprintPure, Category = "DD") bool IsMonsterDead(FName SpotId) const;
	// Puts gold or one item on the ground at a spot; OutGroundId names the pile; logs DDEVENT drop.
	UFUNCTION(BlueprintCallable, Category = "DD") void DropOnGround(FName SpotId, FVector Position, const FDDItemStack& Item, int32 Gold, FString& OutGroundId);
	// Picks a ground pile up into the character's gold and pack; false (pile stays) when the pack is full.
	UFUNCTION(BlueprintCallable, Category = "DD") bool PickUpGround(const FString& CharacterId, const FString& GroundId);
	// The piles lying at a spot.
	UFUNCTION(BlueprintPure, Category = "DD") TArray<FDDGroundItem> GroundAt(FName SpotId) const;
	// Every pile in the world, town and dungeon alike (T007 sw-parts-build-2: the loot display uses it).
	UFUNCTION(BlueprintPure, Category = "DD") TArray<FDDGroundItem> GroundAll() const;

private:
	// The folder of a Game's save files: Saved/SaveGames/DD/<game id>.
	FString GameFolder(const FString& GameId) const;
	// A new Game id (a folder name), not used by another Game folder.
	FString MakeGameId() const;
	// Reads one save file into a Game; false with a message when it is missing or cannot be read.
	static bool ReadSaveFile(const FString& Path, FDDGame& OutGame, FString& OutError);
	// Converts a Game to JSON text with every field.
	FString GameToJson(const FDDGame& Game) const;
	// Reads JSON text into a Game: unknown fields ignored, missing fields defaulted; false when the text is not a JSON object.
	static bool GameFromJson(const FString& Text, FDDGame& OutGame, FString& OutError);
	// Writes text to one save file of a Game: temp file, then rename; the broken previous file is never deleted.
	static bool WriteSaveFile(const FString& GameId, const FString& FileName, const FString& Text, FString& OutError);
	// Writes the autosave off the game thread (temp file, then rename), keeping the last good one as autosave_previous.
	void StartAutosaveWrite(const FString& GameId, const FString& Text);
	// Timer handler: writes the autosave when a change is waiting for it.
	void OnAutosaveTimer();
	// Records a change; an important change is written at once, others at the next autosave timer.
	void MarkChanged(bool bImportant);
	// The character with this id in the current Game, or null.
	FDDCharacter* FindCharacter(const FString& CharacterId);
	// The character with this id in the current Game (const), or null.
	const FDDCharacter* FindCharacterConst(const FString& CharacterId) const;
	// The active character, or null when none.
	FDDCharacter* ActiveCharacter();
	public:
		// rules-2: Mod(CHA) of the active character (0 when there is none); used by shop, toll and talk.
		int32 ActiveCharismaMod();
	private:
	// The body record of a character, or null.
	FDDBody* FindBody(const FString& CharacterId);
	// The progress entry of the character's selected class, or null.
	FDDClassProgress* SelectedProgress(FDDCharacter& Character);
	// The level of the character's selected class (1 when none).
	int32 SelectedLevel(const FDDCharacter& Character) const;
public:
	// The highest hit points any of the character's classes gives at its level, with the CON mod.
	// The highest level any of the character's held classes has (1 when none). For formulas that take the hero's level.
		int32 BestHeldLevel(const FDDCharacter& Character) const;
		int32 MaxHpOf(const FDDCharacter& Character) const;
	// The highest maximum mana any of the character's classes gives at its level, with the mana stat's mod.
	int32 MaxManaOf(const FDDCharacter& Character) const;
		// T008: the Character page's melee miss chance (100 minus the best held-class hit chance vs DEX 0, armour 0).
		int32 MeleeMissPctOf(const FDDCharacter& Character) const;
		// T008 sw-gods-act-5: the hit chance (percent) of the hero's swing against a monster kind now; 0 when none.
		int32 MeleeHitPctAgainst(const FString& CharacterId, FName MonsterId) const;
	// The in-game day (Game.Day); 1 when no game is loaded.
	int32 GetDay() const;
	// T007 Hobb Teague: count a once-a-day deed for the active hero. False if it already counted today.
	bool NoteDailyDeed(FName DeedId);
	// T008 judges: counts a deed of the active hero each time it happens (watchers.json holds the nightly limits).
	void NoteDeed(FName DeedId);
		// T008 encounter rates: the cut (percent points, 0 to 100) on spawn odds of one kind in one area; 0 when none.
		UFUNCTION(BlueprintCallable, Category = "DD") double GetSuppressionPct(FName Kind, FName Area) const;
	// T008 talking to creatures (DDTalk.cpp). Group: a monster id; bandit and bandit_boss are both the crew.
	UFUNCTION(BlueprintCallable, Category = "DD") void DebugSetWatcherScore(const FString& CharacterId, FName WatcherId, int32 Score);
	// T008 sw-small-gaps TEST ONLY (not in Shipping): sets one god's loot bias (the nightly act's value, clamped -10..10) for one hero. Changes no rule.
	UFUNCTION(BlueprintCallable, Category = "DD") void DebugSetLootBias(const FString& CharacterId, FName WatcherId, int32 Bias);
		// T008 sw-gods-act-5 TEST ONLY (not in Shipping): the numbers now in force for one hero, as key=value lines, each from the game's own function. Gives nothing.
		UFUNCTION(BlueprintCallable, Category = "DD") FString DebugHeroNumbers(const FString& CharacterId);
		// T008 sw-gods-act-5 TEST ONLY (not in Shipping): rolls one monster kind's drops Times times by RollDrops / RollDropsBiased, with a stream of its own; gives the hero nothing.
		UFUNCTION(BlueprintCallable, Category = "DD") FString DebugRollDrops(const FString& CharacterId, FName MonsterId, int32 Times, int32 BiasPts, int32 Seed);
	// TEST ONLY (T008 trade test): sets one monster group's standing for one hero. Changes no rule; never shown in play.
	UFUNCTION(BlueprintCallable, Category = "DD") void DebugSetTalkScore(const FString& CharacterId, FName Group, int32 Score);
		UFUNCTION(BlueprintCallable, Category = "DD") int32 TalkScore(const FString& CharacterId, FName Group);
	UFUNCTION(BlueprintCallable, Category = "DD") int32 TalkStage(const FString& CharacterId, FName Group);
	UFUNCTION(BlueprintCallable, Category = "DD") bool TalkOffer(const FString& CharacterId, FName Group, FName& OutItem, int32& OutPrice);
		// T008 pick list: the gold a gift must reach for the group's current stage (talk-rules gift_bar_gold_by_stage).
		UFUNCTION(BlueprintCallable, Category = "DD") int32 TalkGiftBar(const FString& CharacterId, FName Group);
	UFUNCTION(BlueprintCallable, Category = "DD") FDDTalkResult TalkCan(const FString& CharacterId, FName Group, EDDTalkChoice Choice);
	UFUNCTION(BlueprintCallable, Category = "DD") FDDTalkResult TalkDo(const FString& CharacterId, FName Group, EDDTalkChoice Choice, FName GiftItem, int32 GiftGold);
	// Trade (negotiate-rules section 4): the pack item goes to the group for the group's offer; the hero pays any shortfall.
	UFUNCTION(BlueprintCallable, Category = "DD") FDDTalkResult TalkTrade(const FString& CharacterId, FName Group, FName PackItem);
	UFUNCTION(BlueprintCallable, Category = "DD") void TalkStruck(const FString& CharacterId, FName Group);
	UFUNCTION(BlueprintCallable, Category = "DD") bool TalkLootTaken(const FString& CharacterId, FName Group);
		// T008 talk (sloppy stand-in): the first item in the character's pack, for a gift. NAME_None when the pack is empty.
		FName FirstPackItem(const FString& CharacterId)
		{
			const FDDCharacter* Hero = FindCharacter(CharacterId);
			if (Hero)
			{
				for (const FDDItemStack& Stack : Hero->Pack)
				{
					if (!Stack.IsEmpty())
					{
						return Stack.Id;
					}
				}
			}
			return NAME_None;
		}
	// T007 Hobb's talk steps (defined in DDWatchers.cpp). Returns the line to say, or "" when there is none.
	FString HobbStep(EDDHobbStep Step);
private:
	// The armour total of the character's worn helmet and armour.
	int32 ArmourOf(const FDDCharacter& Character) const;
	// The block percent of the worn shield (0 when none).
	int32 BlockOf(const FDDCharacter& Character) const;
	// Puts items in the pack (torches one per stack); false when they do not fit.
	bool PutInPack(FDDCharacter& Character, FName ItemId, int32 Count);
	// Adds to a deed counter of the character (count and the current day).
	void AddDeed(FDDCharacter& Character, const FString& DeedId, int32 Count, FName Area = NAME_None);
	// Applies the selected class's pending levels at a successful rest; logs DDEVENT level and fires OnLevelled.
	void ApplyPendingLevels(FDDCharacter& Character);
	// Logs one line DDEVENT <Kind> <Details> to the log.
	void LogEvent(const TCHAR* Kind, const FString& Details) const;
	// Shows a words.json line with its blanks filled through OnMessage.
	void Say(FName Key, const TMap<FString, FString>& Blanks);
	// Sets the shop's quantity and price for an item, adding the stock line when it is missing.
	void SetStock(FName ItemId, int32 Qty, int32 Price);
	// Builds a new Game record with the start stock and no characters.
	void BuildNewGame(FDDGame& OutGame, const FString& Name, const FString& Id) const;

	// The one current Game (valid when bHasGame).
	FDDGame Game;
	bool bHasGame = false;
	// True when a change is waiting for the autosave timer.
	bool bDirty = false;
	// The random stream for every roll; SetSeed replaces it.
	FRandomStream Rng;
	// The monster groups that came back at the latest AdvanceDay.
	TArray<FDDDeadMonster> LastRespawns;
	// T008 encounter rates: ApplyKillCuts runs once at the start of AdvanceDay; it turns the kills not yet applied (Pending) into cuts, then clears Pending.
	// (Each day of the advance also recovers the cuts; see RecoverSuppression.)
	void ApplyKillCuts();
	// RecoverSuppression runs at the end of each day of the advance: every cut keeps (1 - recovery_pct) of what remains.
	void RecoverSuppression();
	// T008: the area of a monster spot (its figure's room in the floor map); NAME_None when unknown.
	FName AreaOfSpot(FName SpotId) const;
	// The line about the latest Wait (GetLastWaitNote); set by ChooseWait.
	FString LastWaitNote;
	// The autosave writes still running off the game thread; Deinitialize waits for them.
	TArray<TFuture<void>> AutosaveWrites;
	// T008 sw-night-resume: true while RunNight is judging (the watchers' night). RestoreBackup refuses while it is set.
	bool bNightRunning = false;
	// T008 sw-night-resume: runs (or finishes) the night of watcher judgments for Hero. Each judgment that finishes is
	// saved, so a night cut short resumes where it stopped and completed judgments are never rerun. Ends with a save.
	void RunNight(FDDCharacter& Hero, int32 NightDay, int32 DaysAdvanced);
	// T008 sw-night-resume: called after a game is loaded (LoadGame, DebugLoad, RestoreBackup). Restores the morning lines,
	// and if a night was open when the game was saved, finishes it for the active character.
	void ResumeLoaded();
	// T008 new-game: clears what belonged to the game that was running (the scene carry, the torch bag, and the store's
	// own last-respawn, wait-note and hand-memory fields). Called on NewGame, LoadGame, the debug load and RestoreBackup,
	// before the new game is read.
	void ForgetRunningGame();
	// T008 sw-night-resume-2: the healer's part of a Wait (bring home if due, revive or refuse, note). Runs after the day
	// update, and again on load if the game closed before it finished (Game.WaitCharacterId).
	bool FinishWait(const FString& DeadCharacterId, int32 OutDays);
	// T008 sw-night-resume-2: the open night of a loaded game (split from ResumeLoaded so the Wait finishes after it).
	void ResumeNight();
	// Shared body-home step: sets the body Home in town and says LineKey (body_found or body_carried) with the dead hero's name.
	bool BringBodyHomeWithLine(const FString& DeadCharacterId, const TCHAR* LineKey);
	// The 20 second autosave timer.
	FTimerHandle AutosaveTimer;
	// T007: the weapon each character's hand held before a torch was lit, by character id. Not saved; ToggleTorch uses it.
	TMap<FString, FDDItemStack> HandMemory;
};
