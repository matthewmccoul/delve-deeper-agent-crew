// T007 sw-core (PROPOSAL, not yet compiled: Unreal missing).
// The shared structs of the game: data definitions read from the data files (items, spells, monsters, classes,
// looks, stock), and the saved state (characters, bodies, the ground, the Game). Every field a save keeps is a UPROPERTY.
// Names here are the contract: see work/T007/design/api.md. Save format version: FDDGame::Version (currently 1).
#pragma once

#include "CoreMinimal.h"
#include "DDGameTypes.generated.h"

// Which gear slot an item goes in. None for things that are not equipment.
UENUM(BlueprintType)
enum class EDDSlot : uint8
{
	None,
	Weapon,
	Shield,
	Helmet,
	Armor,
	Consumable,
	Ground
};

// Character alignment (creation and class requirements).
UENUM(BlueprintType)
enum class EDDAlign : uint8
{
	Good,
	Neutral,
	Evil
};

// How a monster group feels about the adventurer: hostile attacks on sight, threatening fights only when attacked.
UENUM(BlueprintType)
enum class EDDMood : uint8
{
	Hostile,
	Threatening
};

// Which map a character or thing is on.
UENUM(BlueprintType)
enum class EDDPlace : uint8
{
	Town,
	Dungeon
};

// What a rest in the dungeon came to (DungeonRest): refused, a safe rest, or a broken rest that starts a fight.
UENUM(BlueprintType)
enum class EDDRestOutcome : uint8
{
	Refused,
	Rested,
	Ambushed
};

// Where a dead character's body is.
UENUM(BlueprintType)
enum class EDDBodyState : uint8
{
	Lying,		// in the dungeon, nobody has come for it
	Waiting,	// the player chose Wait; it comes home when the wait ends
	Retrieving,	// another character of the Game is walking to fetch it
	Home		// in town, ready to be revived for gold
};

// ---------------------------------------------------------------------------------------------
// Data definitions (read from Plugins/DelveDeeperContent/Content/Data by DDRules)
// ---------------------------------------------------------------------------------------------

// A weighted pick from a monster's drop list.
USTRUCT(BlueprintType)
struct FDDWeighted
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName Id = NAME_None;
	UPROPERTY(BlueprintReadOnly) int32 Weight = 1;
};

// One item (items.json). Price is what the shop asks; Sell is what it pays (sell rate capped, see DDRules).
USTRUCT(BlueprintType)
struct FDDItem
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName Id = NAME_None;            // json "id", e.g. wpn_sword
	UPROPERTY(BlueprintReadOnly) EDDSlot Slot = EDDSlot::None;   // json "slot"
	UPROPERTY(BlueprintReadOnly) FString Name;                    // json "name" (the designers' name; words.json wins for display)
	UPROPERTY(BlueprintReadOnly) FString Material;                // json "material"
	UPROPERTY(BlueprintReadOnly) int32 Price = 0;                 // json "price"
	UPROPERTY(BlueprintReadOnly) int32 Sell = 0;                  // json "sell"
	UPROPERTY(BlueprintReadOnly) int32 DmgMin = 0;                // json "dmg_min"
	UPROPERTY(BlueprintReadOnly) int32 DmgMax = 0;                // json "dmg_max"
	UPROPERTY(BlueprintReadOnly) float SwingSeconds = 0.f;        // json "swing_s"
	UPROPERTY(BlueprintReadOnly) int32 ReachCm = 0;               // json "reach_cm"
	UPROPERTY(BlueprintReadOnly) FName Stat = NAME_None;          // json "stat": str, dex, ... the stat that adds to damage
	UPROPERTY(BlueprintReadOnly) int32 Armor = 0;                 // json "armor": adds to the armour total
	UPROPERTY(BlueprintReadOnly) int32 Block = 0;                 // json "block": shield block percent
	UPROPERTY(BlueprintReadOnly) int32 SpellBonus = 0;            // json "spell_bonus"
	UPROPERTY(BlueprintReadOnly) FName Needs = NAME_None;         // json "needs": the one class that may hold it; None = any proficient
	UPROPERTY(BlueprintReadOnly) float TorchSeconds = 0.f;        // json "torch_seconds": torches only (0 otherwise)
	UPROPERTY(BlueprintReadOnly) FName Effect = NAME_None;        // json "effect": heal, mana, open_lock_once, gold, carries_item
	UPROPERTY(BlueprintReadOnly) int32 Amount = 0;                // json "amount"
};

// A class's known spell and the level at which the class gains it (spells.json "learn").
USTRUCT(BlueprintType)
struct FDDLearn
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName ClassId = NAME_None;
	UPROPERTY(BlueprintReadOnly) int32 Level = 1;
};

// One spell (spells.json). Kind: bolt (damage at range), self_heal, door.
USTRUCT(BlueprintType)
struct FDDSpell
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FString Name;                    // json "name": the shown spell name, e.g. Firebolt

	UPROPERTY(BlueprintReadOnly) FName Id = NAME_None;
	UPROPERTY(BlueprintReadOnly) FName Kind = NAME_None;          // json "kind"
	UPROPERTY(BlueprintReadOnly) int32 Mana = 0;                  // json "mana"
	UPROPERTY(BlueprintReadOnly) float CastSeconds = 0.f;         // json "cast_s"
	UPROPERTY(BlueprintReadOnly) float CooldownSeconds = 0.f;     // json "cooldown_s"
	UPROPERTY(BlueprintReadOnly) int32 DmgMin = 0;                // json "dmg_min" (bolt)
	UPROPERTY(BlueprintReadOnly) int32 DmgMax = 0;                // json "dmg_max" (bolt)
	UPROPERTY(BlueprintReadOnly) int32 HealMin = 0;               // json "heal_min" (self_heal)
	UPROPERTY(BlueprintReadOnly) int32 HealMax = 0;               // json "heal_max" (self_heal)
	UPROPERTY(BlueprintReadOnly) FName Stat = NAME_None;          // json "stat"
	UPROPERTY(BlueprintReadOnly) int32 SlowPct = 0;               // json "slow_pct"
	UPROPERTY(BlueprintReadOnly) float SlowSeconds = 0.f;         // json "slow_s"
	UPROPERTY(BlueprintReadOnly) int32 RangeCm = 0;               // json "range_cm"
	UPROPERTY(BlueprintReadOnly) int32 SpeedCms = 0;              // json "speed_cms"
	UPROPERTY(BlueprintReadOnly) FName Effect = NAME_None;        // json "effect": the effect asset id
	UPROPERTY(BlueprintReadOnly) int32 OpenBasePct = 0;           // json "open_base_pct" (door)
	UPROPERTY(BlueprintReadOnly) int32 OpenPerIntMod = 0;         // json "open_per_int_mod" (door)
	UPROPERTY(BlueprintReadOnly) TArray<FName> Start;             // json "start": classes that have it from level 1
	UPROPERTY(BlueprintReadOnly) TArray<FDDLearn> Learn;          // json "learn"
};

// One monster group (monsters.json). Str and Dex are the only stats a monster has.
USTRUCT(BlueprintType)
struct FDDMonster
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName Id = NAME_None;            // json "id": mon_1, mon_2, mon_3, bandit, bandit_boss
	UPROPERTY(BlueprintReadOnly) int32 Hp = 1;                    // json "hp"
	UPROPERTY(BlueprintReadOnly) int32 DmgMin = 0;                // json "dmg_min"
	UPROPERTY(BlueprintReadOnly) int32 DmgMax = 0;                // json "dmg_max"
	UPROPERTY(BlueprintReadOnly) float AttackSeconds = 1.f;       // json "attack_s"
	UPROPERTY(BlueprintReadOnly) int32 ReachCm = 0;               // json "reach_cm"
	UPROPERTY(BlueprintReadOnly) int32 WalkCms = 0;               // json "walk_cms"
	UPROPERTY(BlueprintReadOnly) int32 Armor = 0;                 // json "armor"
	UPROPERTY(BlueprintReadOnly) int32 Str = 10;                  // json "str"
	UPROPERTY(BlueprintReadOnly) int32 Dex = 10;                  // json "dex"
	UPROPERTY(BlueprintReadOnly) int32 Con = 10;                  // json "con" (rules-2: adds Mod(con) to max HP)
	UPROPERTY(BlueprintReadOnly) int32 Wis = 10;                  // json "wis" (rules-2: monster notice roll)
	UPROPERTY(BlueprintReadOnly) int32 SightCm = 0;               // json "sight_cm"
	UPROPERTY(BlueprintReadOnly) EDDMood Mood = EDDMood::Hostile; // json "mood"
	UPROPERTY(BlueprintReadOnly) int32 Xp = 0;                    // json "xp"
	UPROPERTY(BlueprintReadOnly) int32 GoldPct = 0;               // json "drops.gold_pct"
	UPROPERTY(BlueprintReadOnly) int32 GoldMin = 0;               // json "drops.gold_min"
	UPROPERTY(BlueprintReadOnly) int32 GoldMax = 0;               // json "drops.gold_max"
	UPROPERTY(BlueprintReadOnly) int32 ItemPct = 0;               // json "drops.item_pct"
	UPROPERTY(BlueprintReadOnly) TArray<FDDWeighted> Items;       // json "drops.items"
	// T008 afflictions (monsters.json "afflict"). Kind None = none. Percent chances are before the Con adjustment.
	UPROPERTY(BlueprintReadOnly) FName AfflictKind = NAME_None;   // "stun" or "poison"
	UPROPERTY(BlueprintReadOnly) int32 AfflictBasePct = 0;        // json "afflict.base_pct"
	UPROPERTY(BlueprintReadOnly) int32 AfflictMinPct = 0;         // json "afflict.min_pct"
	UPROPERTY(BlueprintReadOnly) int32 AfflictMaxPct = 0;         // json "afflict.max_pct"
	UPROPERTY(BlueprintReadOnly) float AfflictSeconds = 0.f;      // json "afflict.seconds" (stun only)
};

// One class (rules.json "classes"). Tables index level 1 to 10 at [0] to [9].
USTRUCT(BlueprintType)
struct FDDClass
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName Id = NAME_None;            // warrior, thief, mage
	UPROPERTY(BlueprintReadOnly) FName ReqStat = NAME_None;       // json "req": the one stat key
	UPROPERTY(BlueprintReadOnly) int32 ReqMin = 0;                // json "req": its minimum
	UPROPERTY(BlueprintReadOnly) TArray<EDDAlign> Align;          // json "align"
	UPROPERTY(BlueprintReadOnly) TArray<int32> Hp;                // json "hp"
	UPROPERTY(BlueprintReadOnly) FName HpStat = NAME_None;        // json "hp_stat"
	UPROPERTY(BlueprintReadOnly) TArray<int32> Mp;                // json "mp"
	UPROPERTY(BlueprintReadOnly) FName MpStat = NAME_None;        // json "mp_stat"
	UPROPERTY(BlueprintReadOnly) FName MeleeStatR2 = NAME_None;   // json "melee_stat_r2" (rules-2): attack stat for melee; none = weapon or str
	UPROPERTY(BlueprintReadOnly) TArray<int32> MeleeBonus;        // json "melee_bonus"
	UPROPERTY(BlueprintReadOnly) TArray<int32> SpellBonus;        // json "spell_bonus"
	UPROPERTY(BlueprintReadOnly) TArray<int32> PickBonus;         // json "pick_bonus"
	UPROPERTY(BlueprintReadOnly) bool bCanPick = false;           // json "can_pick" (T008): only the Thief may pick a lock
	UPROPERTY(BlueprintReadOnly) int32 SearchBonus = 0;           // json "search_bonus"
	UPROPERTY(BlueprintReadOnly) FName StartSpell = NAME_None;    // json "start_spell"
	UPROPERTY(BlueprintReadOnly) TArray<FName> Proficient;        // json "proficient" (all four slots, by item id)
};

// One look choice offered at creation (looks.json; schema PROPOSAL until the Narrative Designer and Asset Curator confirm).
USTRUCT(BlueprintType)
struct FDDLook
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FName Id = NAME_None;            // e.g. face_1, hair_2, clothes_3
	UPROPERTY(BlueprintReadOnly) FName Part = NAME_None;          // face, hair or clothes
	UPROPERTY(BlueprintReadOnly) FName Gender = NAME_None;        // m, f or any
	UPROPERTY(BlueprintReadOnly) FString Name;                    // shown at creation
	UPROPERTY(BlueprintReadOnly) TArray<FName> FileBodies;        // body ids that have a "files" entry for this part (bodies: the body itself)
};

// The look a character was made with: one body, one face, hair, beard (NAME_None for none) and clothes,
// and three colours. Each colour is a 0-based place in its list: SkinTone in FDDRules::SkinTones(),
// HairColour in HairColours(), ClothColour in ClothColours().
USTRUCT(BlueprintType)
struct FDDAppearance
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Body = TEXT("body_m");    // body_m or body_f
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Face = NAME_None;         // face_N (looks.json faces)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Hair = NAME_None;         // hair_N (looks.json hair)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Beard = NAME_None;        // beard_N, or NAME_None for none
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Clothes = NAME_None;      // clothes_N (looks.json clothes)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 SkinTone = 0;             // place in skin_tones.tones
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 HairColour = 0;           // place in hair_colours.colours
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 ClothColour = 0;          // place in cloth_colours.colours
};

// One stock line, from shop_stock.json at the start of a Game, and later in the Game's saved stock.
USTRUCT(BlueprintType)
struct FDDStockLine
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Id = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Qty = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Price = 0;
};

// One hidden thing on the floor (hidden.json): found by search or by noticing it. Contents are gold or one item.
USTRUCT(BlueprintType)
struct FDDHiddenSpot
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FString Id;                     // hid_01 ...
	UPROPERTY(BlueprintReadOnly) FName Kind = NAME_None;         // loose_stone, rubble_heap, floor_gap
	UPROPERTY(BlueprintReadOnly) FVector Position = FVector::ZeroVector; // json "pos"
	UPROPERTY(BlueprintReadOnly) float Yaw = 0.f;                // json "yaw"
	UPROPERTY(BlueprintReadOnly) int32 Gold = 0;                 // json "contents.gold"
	UPROPERTY(BlueprintReadOnly) FName Item = NAME_None;         // json "contents.item"
	UPROPERTY(BlueprintReadOnly) int32 Difficulty = 1;           // json "difficulty": the search and notice penalty
	UPROPERTY(BlueprintReadOnly) FString FoundLine;              // json "found_line"
};

// One gust trap plate (traps.json). Notice, disarm and resist difficulties come from the file.
USTRUCT(BlueprintType)
struct FDDTrapSpot
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FString Id;                     // trap_02 (from traps.json)
	UPROPERTY(BlueprintReadOnly) FName Type = NAME_None;         // "gust"
	UPROPERTY(BlueprintReadOnly) FVector Position = FVector::ZeroVector;
	UPROPERTY(BlueprintReadOnly) int32 NoticeDifficulty = 1;     // json "difficulty.notice"
	UPROPERTY(BlueprintReadOnly) int32 DisarmDifficulty = 1;     // json "difficulty.disarm"
	UPROPERTY(BlueprintReadOnly) int32 ResistDifficulty = 1;     // json "difficulty.resist"
	// T008 (traps): damage per trap kind, from traps.json "damage" {rolls, sides}. Zero rolls = flat TrapFailDamage (gust).
	UPROPERTY(BlueprintReadOnly) int32 DamageRolls = 0;          // json "damage.rolls" (dart_volley: 2)
	UPROPERTY(BlueprintReadOnly) int32 DamageSides = 0;          // json "damage.sides" (pit: 6, dart_volley: 4)
	// T008: each damage roll gets its own resist roll (dart_volley). Json "resist_each_hit".
	UPROPERTY(BlueprintReadOnly) bool bResistEachHit = false;
	// T008: pit only. Json "drop_cm": how far the hero falls and is set down at the edge (never below the floor).
	UPROPERTY(BlueprintReadOnly) float DropCm = 0.f;
	// T008 afflictions (traps.json "afflict"). Kind None = none.
	UPROPERTY(BlueprintReadOnly) FName AfflictKind = NAME_None;  // "stun" or "poison"
	UPROPERTY(BlueprintReadOnly) int32 AfflictBasePct = 0;       // json "afflict.base_pct"
	UPROPERTY(BlueprintReadOnly) int32 AfflictMinPct = 0;        // json "afflict.min_pct"
	UPROPERTY(BlueprintReadOnly) int32 AfflictMaxPct = 0;        // json "afflict.max_pct"
	UPROPERTY(BlueprintReadOnly) float AfflictSeconds = 0.f;     // json "afflict.seconds" (stun)
	UPROPERTY(BlueprintReadOnly) bool bAfflictPerHit = false;    // json "afflict.per_hit" (poison, each hit that does damage)
	UPROPERTY(BlueprintReadOnly) bool bAfflictNoConRoll = false; // json "afflict.no_con_roll" (pit: always stuns when it drops the hero)
};

// ---------------------------------------------------------------------------------------------
// Saved state
// ---------------------------------------------------------------------------------------------

// Six stats. Keys in data: str, dex, con, int, wis, cha.
USTRUCT(BlueprintType)
struct FDDStats
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Str = 6;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Dex = 6;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Con = 6;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Int = 6;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Wis = 6;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Cha = 6;

	// The stat with this data key (str, dex, con, int, wis, cha; any case). 0 for an unknown key.
	int32 Get(FName Key) const
	{
		const FString K = Key.ToString().ToLower();
		if (K == TEXT("str")) return Str;
		if (K == TEXT("dex")) return Dex;
		if (K == TEXT("con")) return Con;
		if (K == TEXT("int")) return Int;
		if (K == TEXT("wis")) return Wis;
		if (K == TEXT("cha")) return Cha;
		return 0;
	}
	// Sets the stat with this data key. False for an unknown key.
	bool Set(FName Key, int32 Value)
	{
		const FString K = Key.ToString().ToLower();
		if (K == TEXT("str")) { Str = Value; return true; }
		if (K == TEXT("dex")) { Dex = Value; return true; }
		if (K == TEXT("con")) { Con = Value; return true; }
		if (K == TEXT("int")) { Int = Value; return true; }
		if (K == TEXT("wis")) { Wis = Value; return true; }
		if (K == TEXT("cha")) { Cha = Value; return true; }
		return false;
	}
};

// A stack of one item in the pack or in a slot. Count is 0 and Id is None for an empty slot.
// Torches never stack: each has its own Seconds.
USTRUCT(BlueprintType)
struct FDDItemStack
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Id = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Count = 0;
	// Torches only: seconds of burning left. Zero for everything else.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Seconds = 0.f;

	bool IsEmpty() const { return Id.IsNone() || Count <= 0; }
};

// What the character wears or holds in each slot.
USTRUCT(BlueprintType)
struct FDDEquipment
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDItemStack Weapon;   // a torch also goes here
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDItemStack Shield;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDItemStack Helmet;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDItemStack Armor;
};

// One class of one character: its own XP total and level. Level changes only at a successful rest.
USTRUCT(BlueprintType)
struct FDDClassProgress
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName ClassId = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Xp = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Level = 1;
};

// A deed counter for the AI watchers (later job). Stable ids, e.g. "kill:mon_1", "sold:wpn_sword", "bought:con_potion",
// "gift:<id>", "toll", "task:<id>". Count is the total; LastDay is the in-game day of the latest one.
// T008: a kill also names its area (the room's area on the mine map; NAME_None for other deeds and for older saves).
// Pending counts the kills not yet applied to encounter rates; the next day advance applies them and sets it to 0.
USTRUCT(BlueprintType)
struct FDDDeed
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Id = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Count = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 LastDay = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Area = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Pending = 0;
};

// Per-character, per-watcher relationship state (T007 Hobb Teague; GDD: Per-character relationships).
USTRUCT(BlueprintType)
struct FDDWatcherState
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName WatcherId;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Score = 45;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 LastDay = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 GreetDay = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString LastReason;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString LastChoice;
	// +1 after a band rise, -1 after a band fall; read once by the morning-after line, then cleared.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 PendingMorning = 0;
	// Deed counts as they stood at the last assessment (the stand-in works out the change from these).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDDeed> Snapshot;
	// T008 god action check_bonus: -1, 0 or +1 on one check (haggling, negotiation, searching). Set by the
	// night's judgment, replaced at the next day advance. No check reads it yet (see the software report).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 CheckBonus = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName CheckName;   // haggling, negotiation or searching
	// T008 god action loot_bias_up / loot_bias_down: percentage points added to the gold and item chance of
	// this hero's monster drops (PROPOSAL magnitudes, see design/gods-act-rules.md). Replaced at the next day advance.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 LootBias = 0;
	// T008 god action stat_bonus: +1/-1 on the god's own stat modifier (its boost_stat key), until the next day advance.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName StatKey;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 StatBonus = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString ActionId;  // the god's act tonight (watchers.json allowed_actions), or empty
	// T008 god gift (give_item): one item carried by one creature kind until it is killed. Kept across nights;
	// empty GiftItem = no gift out. Spent by ResolveMonsterKill. Never on the floor, never in the pack.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName GiftItem;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName GiftMonster;
	// T008 god place_enemy: the node where one creature of this god's kind stands tonight (NAME_None = none).
	// Cleared at the next day advance and when that creature is killed. Saved, so a reload keeps the one creature.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName PlacedNode;
};

// T008 talk (design/talk-rules.md v4): one option closed by a failed attempt, and the score it closed at.
USTRUCT(BlueprintType)
struct FDDTalkClosure
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Choice;   // peace, dungeon, loot
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 AtScore = 0;
};

// T008 talk: one hero's relationship with one talk group (a monster id, or "bandits").
// The bandits' score is the watcher's own (FDDWatcherState.Score); Score here is for monster groups only.
// Stage is not stored: it is BandOf(score). Older saves have no talk array and read as these defaults.
USTRUCT(BlueprintType)
struct FDDTalkState
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName GroupId;
	// Monster groups start hostile (10).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Score = 10;
	// Day cap (2b): the day the cap was set, and the highest score a gain may reach that day.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 CapDay = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 CapScore = 100;
	// One gift per group per day: the day of the last gift, and its roll term for that day (+10, +5, -5 or 0).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 GiftDay = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 GiftTerm = 0;
	// Options closed by a failure, with the score each closed at; they reopen when the score is back at or above it.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDTalkClosure> Closed;
	// XP already paid, once each: stage_<n>, peace_<n>, dungeon_<n>, loot_<n>, hint_<id>.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FName> XpPaid;
	// Authored dungeon hints this hero has been given by this group.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FName> HintsTold;
	// Loot once per hero per group.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bLootTaken = false;
};

// T008 errands (DDGameStore_Errand.cpp): the Mysterious Figure's errand turn for one hero.
// Turn: slay, then bring, then the next round's slay. Saved in the character record.
USTRUCT(BlueprintType)
struct FDDErrandState
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Round = 0;      // which round of the turn; goes up when a bring ends (slay and bring share a round)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Phase = 0;      // 0 none, 1 offered (not yet accepted), 2 accepted (kill or item owed)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Kind = 2;       // 0 slay (kill the round's monster), 1 bring (hand in the round's item), 2 ore lift (the core report, first in each round)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 ReadyDay = -1;  // day of the last report; a new offer waits for a later day (-1 never)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 AcceptDay = -1; // day the errand was accepted (for the 10-day withdrawal)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 KillBase = 0;   // kill total for the target when accepted; kills since = total - this
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bWithdrawn = false; // an errand was withdrawn at a daily update; the figure says so at the next press, then clears this
};

// One adventurer in a Game.
USTRUCT(BlueprintType)
struct FDDCharacter
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Id;                                 // "c1", "c2", ... unique in the Game
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Name;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Gender = NAME_None;                  // m, f or o
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDAppearance Looks;                       // body, face, hair, beard, clothes and colours (looks.json)
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Race = TEXT("human");                // demo: human only
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EDDAlign Alignment = EDDAlign::Neutral;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDStats Stats;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDClassProgress> Classes;          // one entry per class taken
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName SelectedClass = NAME_None;           // the class that earns XP at the next rest
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 SkillPoints = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 HitPoints = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Mana = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Gold = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDItemStack> Pack;                 // at most 12 stacks
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDEquipment Equipment;
	// T007: the weapon the hand held before a torch was lit (one item, saved with the character). Empty when none.
	// ToggleTorch puts it back when the torch goes away.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDItemStack HandBeforeTorch;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FName> Spells;                      // known spell ids
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bDead = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bPermanentlyDead = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EDDPlace Place = EDDPlace::Town;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName SpotId = NAME_None;                  // the spawn or spot the character stands at
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Position = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Yaw = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 CreatedDay = 1;
	// T008 haggle: the in-game day this hero last haggled with the shopkeeper (-1 never), and whether it was won.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 HaggleDay = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bHaggleWon = false;
	// The deed ledger (for the AI watchers, a later job).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDDeed> Deeds;
	// Watcher relationships for this character (T007).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDWatcherState> Watchers;
	// T008 talk: this hero's state with each talk group (see FDDTalkState). Empty in older saves.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDTalkState> Talk;
	// Reserved for the AI watchers (a later job). Empty now.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> Relationships;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> Assessments;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> SeerHints;   // T007 seer: last readings, shown when talked to again (no journal exists yet)
	// T008 fatigue (design/fatigue-rules.md): 0-100, builds in the dungeon and from fights; cleared by a good rest or revival. Saved.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Fatigue = 0;
	// T008 afflictions: in-game days of poison left (0 = not poisoned). Saved; old saves load 0.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 PoisonDaysLeft = 0;
	// T008 errands: the Mysterious Figure's errand turn for this hero. Saved.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDErrandState Errand;
};

// A dead character's body. Gear and gold stay with the character record (which is bDead), which is where the body is.
USTRUCT(BlueprintType)
struct FDDBody
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString CharacterId;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EDDBodyState State = EDDBodyState::Lying;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EDDPlace Place = EDDPlace::Dungeon;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName SpotId = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Position = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 DiedDay = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 ReturnDay = -1;   // the day it comes home when Waiting; -1 otherwise
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString RetrieverId;    // the character fetching it when Retrieving
};

// A thing lying in the dungeon: gold, or one item (a dropped sack).
USTRUCT(BlueprintType)
struct FDDGroundItem
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Id;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName SpotId = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Position = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FDDItemStack Item;     // empty when only gold lies here
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Gold = 0;
};

// A monster group that was killed and may come back at its spot (respawn rule in rules.json).
USTRUCT(BlueprintType)
struct FDDDeadMonster
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName SpotId = NAME_None;   // the original spot it returns to
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName MonsterId = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Position = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 DiedDay = 1;
	// T008: the area of the mine map the kill happened in (NAME_None for older saves).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Area = NAME_None;
};

// T008: how far the spawn odds of one creature kind are cut in one area (world state; GDD: encounter-rate changes persist).
// Pct is the cut in percent points (0 = normal odds). Recovers each day; see UDDGameStore::AdvanceDay.
USTRUCT(BlueprintType)
struct FDDSuppression
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Kind = NAME_None;   // the monster id, e.g. "mon_1"
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Area = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) double Pct = 0.0;
};

// One line of the Game's day log: each time the day moved (rest, Wait), what moved it and by how much.
USTRUCT(BlueprintType)
struct FDDDayEntry
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Day = 1;     // the day after the move
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Days = 1;    // how many days passed
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Reason;    // "inn rest", "wait"
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Respawned = 0; // monsters that came back in this move
};

// T007: one chest's saved state (chests list in the save). Keyed by the chest's place id.
USTRUCT(BlueprintType)
struct FDDChestState
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Id;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bOpened = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bUnlocked = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bKnown = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Gold = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDItemStack> Contents;
};

// T008 sw-night-resume: one morning-after line of the last night (kept in the save, so a loaded game still shows it).
// Magnitude is the size of the band move (used to pick the biggest three). Text may be empty (nothing to show).
USTRUCT(BlueprintType)
struct FDDMorningLine
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Watcher;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Magnitude = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Text;
};

// T008 hid-lines: Hobb's rumour of the day for one hero. Saved, so a load on the same day repeats it.
USTRUCT(BlueprintType)
struct FDDHobbRumour
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString CharacterId;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Day = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Text;
};

// One saved world. Owns the day, the stock, the doors, traps, what was found, who was killed, what lies on the
// ground, the quest, the puzzle and the wall torches (opaque text, made by DDSceneCarry and DDTorchBag), and its characters.
USTRUCT(BlueprintType)
struct FDDGame
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Version = 1;               // save format version
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Id;                      // the folder name under Saved/SaveGames/DD
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Name;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Day = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString SavedAt;                 // ISO time of the last write
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString ActiveCharacterId;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 NextCharacterNumber = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 NextGroundNumber = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDCharacter> Characters;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDBody> Bodies;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDStockLine> Stock;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> OpenDoors;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> TrapsSprung;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> TrapsDisarmed;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> HiddenFound;
	// T007: found places whose contents were taken (TakeHidden gives them once; a found place not listed here still has them).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> HiddenTaken;
	// T007: secret doors found by searching (ids of ADDFloorDoor).
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> SecretDoorsFound;
	// T008 sw-purse-taken: ids of gold purses already taken (the barracks purse). Shared by the world; a taken purse is not spawned again.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> PursesTaken;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDDeadMonster> DeadMonsters;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDGroundItem> Ground;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDDayEntry> DayLog;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString QuestText;               // opaque: DDQuestComponent save text
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString PuzzleText;              // opaque: DDPuzzleComponent save text
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString TorchText;               // opaque: torches placed on walls (DDTorchBag)
	// T007: chest states (FDDChestState). A chest with no entry here has not been touched yet.
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDChestState> Chests;
		// T008: the mine map's fog, shared by every character in the world. "floor_id:hex" per floor (DDMinimap.h).
		UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FString> MapFog;
		// T008: encounter-rate cuts by kind and area (FDDSuppression). Shared by every character in the world.
		UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDSuppression> Suppression;
		// T008 sw-night-resume: a night of watcher judgments is open (started on a day advance, not yet finished).
		// NightDay / NightDaysAdvanced / NightCharacterId say what it is for, so a load can finish it. The rest run on resume.
		UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bNightOpen = false;
		UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 NightDay = 0;
		UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 NightDaysAdvanced = 1;
		UPROPERTY(EditAnywhere, BlueprintReadWrite) FString NightCharacterId;
		// T008 sw-night-resume: the morning-after lines of the last night (saved, so they survive a close and a load).
		UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDMorningLine> Morning;
			// T008 hid-lines: Hobb's rumour of the day per hero (saved, so a same-day load repeats it).
			UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FDDHobbRumour> HobbRumours;
			// T008 sw-night-resume-2: a Wait whose revival is not yet done. Set before its day update, cleared once the healer
			// has revived (or refused) the hero. A load finishes it, so a close during the night cannot leave the hero dead.
			// (Saved with the night's first autosave; a load runs the rest of the night, then finishes the Wait.)
			UPROPERTY(EditAnywhere, BlueprintReadWrite) FString WaitCharacterId;
			UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 WaitDays = 0;
};

// One row of the save list (not saved itself).
USTRUCT(BlueprintType)
struct FDDGameSummary
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) FString Id;
	UPROPERTY(BlueprintReadOnly) FString Name;
	UPROPERTY(BlueprintReadOnly) int32 Day = 1;
	UPROPERTY(BlueprintReadOnly) FString SavedAt;
	UPROPERTY(BlueprintReadOnly) TArray<FString> CharacterNames;
	UPROPERTY(BlueprintReadOnly) bool bReadable = true;   // false when both autosave files are broken
};
