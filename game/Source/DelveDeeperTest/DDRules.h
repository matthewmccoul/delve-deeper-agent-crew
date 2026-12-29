// T007 sw-core (PROPOSAL, not yet compiled: Unreal missing).
// The rules: reads the data files once (Plugins/DelveDeeperContent/Content/Data), gives typed accessors, and holds the
// pure formulas of work/T007/design/rules.md (numbers and a random stream in, numbers out). Names: work/T007/design/api.md.
#pragma once

#include "CoreMinimal.h"
#include "Math/RandomStream.h"
#include "DDGameTypes.h"

// Every numeric rule value from rules.json, named as in the file. Defaults here match rules.json; LoadAll overwrites them.
struct DELVEDEEPERTEST_API FDDTuning
{
	// stats and creation (stats.*)
	TArray<FName> StatKeys = { TEXT("str"), TEXT("dex"), TEXT("con"), TEXT("int"), TEXT("wis"), TEXT("cha") }; // stats.keys
	int32 HumanStartMin = 6;            // stats.human.start_min
	int32 HumanStartMax = 15;           // stats.human.start_max
	int32 HumanFinalMax = 18;           // stats.human.final_max
	int32 CreationPoints = 27;          // stats.creation_points
	int32 BuyCostPerPoint = 1;          // stats.buy_cost_per_point
	// levels (levels.*)
	int32 MaxLevel = 10;                // levels.max
	TArray<int32> XpNeed = { 0, 150, 500, 1100, 2000, 3200, 4800, 7000, 10000, 14000, 20000 }; // levels.xp_need, [i] = total XP for level i+1
	int32 SkillPointsPerLevel = 1;      // levels.skill_points_per_level
	// hit and damage (hit.*, damage.*, spell.*)
	int32 HitMin = 5;                   // hit.min_pct
	int32 HitMax = 95;                  // hit.max_pct
	int32 HitBase = 60;                 // hit.base
	int32 HitPerAtkMod = 4;             // hit.per_atk_mod
	int32 HitPerLevel = 2;              // hit.per_level
	int32 HitEvadePerDexMod = 4;        // hit.evade_per_dex_mod
	int32 HitEvadePerArmor = 3;         // hit.evade_per_armor
	int32 ArmorDivisor = 2;             // damage.armor_divisor
	int32 MinAfterArmor = 1;            // damage.min_after_armor
	int32 BlockPerDexMod = 2;           // damage.block_base_per_dex_mod
	int32 BlockMaxPct = 75;             // damage.block_max_pct
	float BlockDamageFactor = 0.5f;     // damage.block_damage_factor
	int32 SpellHitBase = 75;            // spell.hit_base
	int32 SpellHitPerIntMod = 4;        // spell.hit_per_int_mod
	bool bSpellIgnoresArmor = true;     // spell.ignores_armor (damage only; the hit uses target armour)
	// doors (doors.*)
	int32 PickBase = 20;                // doors.pick_base
	int32 PickPerDexMod = 8;            // doors.pick_per_dex_mod
	int32 PickPerClassBonus = 1;        // doors.pick_per_class_bonus
	int32 BreakBase = 30;               // doors.break_base
	int32 BreakPerStrMod = 10;          // doors.break_per_str_mod
	int32 MagicBase = 50;               // doors.magic_base
	int32 MagicPerIntMod = 5;           // doors.magic_per_int_mod
	int32 DoorMinPct = 5;               // doors.min_pct
	int32 DoorMaxPct = 95;              // doors.max_pct
	float PickAttemptSeconds = 3.f;     // doors.pick_attempt_s
	float BreakStrikeSeconds = 1.f;     // doors.break_strike_s
	float MagicCastSeconds = 0.8f;      // doors.magic_cast_s
	// search and noticing (search.*)
	int32 SearchBase = 20;              // search.base
	int32 SearchPerWisMod = 5;          // search.per_wis_mod
	int32 SearchPerIntMod = 4;          // search.per_int_mod
	int32 SearchPerLevelAbove1 = 2;     // search.per_level_above_1
	int32 SearchDifficultyPenalty = 5;  // search.difficulty_penalty
	int32 SearchMinPct = 5;             // search.min_pct
	int32 SearchMaxPct = 95;            // search.max_pct
	float SearchSeconds = 3.f;          // search.time_s
	int32 NoticeBase = 5;               // search.notice_base
	int32 NoticePerWisMod = 4;          // search.notice_per_wis_mod
	int32 NoticePerLevelAbove1 = 2;     // search.notice_per_level_above_1 (rules.md: 2 per level above 1); default only when absent, with one warning
	int32 NoticeMaxPct = 40;            // search.notice_max_pct (the floor is 0)
	// charisma (charisma.*, rules-2 PROPOSAL values; m = Mod(CHA))
	int32 ChaShopPctPerMod = 2;         // charisma.shop_pct_per_mod: shop adj % = clamp(2m, -shop_max, +shop_max)
	int32 ChaShopMaxPct = 10;           // charisma.shop_max_pct
	int32 SeerPrice = 8;     // seer.price: gold for one paid reading
	int32 SeerChance = 75;   // seer.chance: percent a reading succeeds
	int32 ChaTollPctPerMod = 5;         // charisma.toll_pct_per_mod: toll = base x (1 - clamp(5m, -toll_max, +toll_max)/100)
	int32 ChaTollMaxPct = 25;           // charisma.toll_max_pct
	// torch traps (trap_torch.*)
	int32 AvoidBase = 20;               // trap_torch.avoid_base
	int32 AvoidPerDexMod = 6;           // trap_torch.avoid_per_dex_mod
	int32 DisarmBase = 35;              // trap_torch.disarm_base
	int32 DisarmPerDexMod = 7;          // trap_torch.disarm_per_dex_mod
	int32 TrapMinPct = 5;               // trap_torch.min_pct
	int32 TrapMaxPct = 90;              // trap_torch.max_pct
	int32 TrapFailDamage = 0;           // trap_torch.fail_damage
	FString TrapEffect;                 // trap_torch.effect (text for the log and the message)
	// torches and pack (torch.*, pack.*)
	float TorchSeconds = 3600.f;        // torch.seconds
	int32 TorchCarryMax = 3;            // torch.carry_max
	int32 TorchEquippedMax = 1;         // torch.equipped_max
	int32 PackSlots = 12;               // pack.slots
	int32 PackStackMax = 9;             // pack.stack_max
	// inn, death, respawn, shop, start (inn.*, death.*, respawn.*, shop.*, start.*)
	int32 InnCostGold = 0;              // inn.cost_gold
	FString InnHeal = TEXT("full");     // inn.heal
	int32 InnDays = 1;                  // inn.days
	bool bInnLiftsXpCap = true;         // inn.lifts_xp_cap
	int32 WaitDaysBase = 6;             // death.wait_days_base
	int32 WaitDaysRoll = 6;             // death.wait_days_roll (a d6)
	int32 WaitFloorGrowthPct = 100;     // death.wait_floor_growth_pct (PROPOSAL: each floor deeper than 1 doubles the wait)
	int32 ReviveFeeGold = 10;           // death.revive_fee_gold (PROPOSAL in rules.md: 10 gold)
	int32 ConLossPct = 5;               // death.con_loss_pct
	int32 PermDeathPct = 1;             // death.perm_death_pct
	int32 RespawnPctPerDay = 20;        // respawn.pct_per_day
	int32 DungeonRestDays = 1;          // dungeon_rest.days
	int32 DungeonHealBase = 10;         // dungeon_rest.heal_base (plus the Constitution stat)
	int32 DungeonAmbushPct = 25;        // dungeon_rest.ambush_chance_pct
	// T008 fatigue (rules.json "fatigue"; design/fatigue-rules.md)
	int32 FatigueMax = 100;             // fatigue.max
	int32 FatiguePerSecondsInDungeon = 30; // fatigue.per_seconds_in_dungeon: +1 per this many real seconds in the dungeon
	int32 FatiguePerFightEnd = 3;       // fatigue.per_fight_end: added when a fight ends with the adventurer alive
	int32 FatigueWearyAt = 60;          // fatigue.weary_at: at or above this, Weary
	float FatigueWearyTimerMult = 1.25f; // fatigue.weary_timer_mult: swing and spell timers multiplied by this while Weary
	// T008 flee and fight (rules.json "flee" and "fight"; design/flee-rules.md part 2)
	float FleeIgnoreSeconds = 10.f;      // flee.ignore_after_s: a creature the hero fled from ignores them this long
	bool bFleeFreeAttackBlockable = false; // flee.free_attack_blockable: false, so a free attack ignores blocking
	float NoReachFailsafeSeconds = 15.f; // fight.no_reach_failsafe_s: no creature in reach this long ends the fight
	// T008 afflictions (rules.json "afflictions"; design/afflictions.md section 6)
	float StunImmuneSeconds = 6.f;       // afflictions.stun_immune_s: no new stun for this long after a stun ends
	int32 PoisonDays = 3;                // afflictions.poison_days: in-game days a poison lasts
	float PoisonTickSeconds = 15.f;      // afflictions.poison_tick_s: real seconds per poison tick (alive, in dungeon, unpaused)
	int32 PoisonHpPerTick = 1;           // afflictions.poison_hp_per_tick
	int32 PoisonFloorHp = 1;             // afflictions.poison_floor_hp: poison never takes HP below this
	int32 AfflictConResistPerModPct = 5; // afflictions.con_resist_per_mod_pct: each Con modifier lowers the chance by this
	int32 SuppressPerKillPct = 10;      // suppression.per_kill_pct
	int32 SuppressIntervalCapPct = 30;  // suppression.per_type_interval_cap_pct
	int32 SuppressTotalCapPct = 60;     // suppression.total_cap_pct
	int32 SuppressRecoverPct = 20;      // suppression.recovery_pct_of_remaining_per_day
	bool bShopRestock = false;          // shop.restock
	float SellRate = 0.5f;              // shop.sell_rate (used only when an item gives no sell value)
	int32 SoldPriceCap = 24;            // shop.sold_price_cap
	int32 StockQtyCheap = 3;            // shop.stock_qty_cheap
	int32 StockQtyMid = 2;              // shop.stock_qty_mid
	int32 StockQtyDear = 1;             // shop.stock_qty_dear
	int32 CheapPriceMax = 5;            // shop.cheap_price_max
	int32 MidPriceMax = 9;              // shop.mid_price_max
	int32 StartGold = 20;               // start.gold
};

// One playable race (rules.json stats.races): its starting stat range, the most each stat can reach, and the classes it may take.
struct DELVEDEEPERTEST_API FDDRace
{
	FName Id;                           // human, elf, dwarf or yeti
	int32 StartMin = 6;                 // stats.races.<id>.start_min
	int32 StartMax = 15;                // stats.races.<id>.start_max
	int32 FinalMax = 18;                // stats.races.<id>.final_max
	TArray<FName> Classes;              // stats.races.<id>.classes (warrior, thief, mage)
	FString Resistance;                 // stats.races.<id>.resistance (PROPOSAL text, inert)
	FString GoodAt;                     // stats.races.<id>.good_at (the one plain line on the creation page)
};

// The rules of the Game: data loaded once, typed accessors, and the formulas. Use FDDRules::Get().
class DELVEDEEPERTEST_API FDDRules
{
public:
	// The one loaded copy of the rules. The first call loads the data files.
	static FDDRules& Get();
	// Reads every data file again. A missing file or field keeps its default and adds one warning (see Warnings).
	void LoadAll();
	// The warnings from the last LoadAll: one line per missing file or field.
	const TArray<FString>& Warnings() const { return WarningList; }
	// The numeric rule values (rules.json).
	const FDDTuning& Tuning() const { return T; }

	// Class by id (warrior, thief, mage), or null when unknown.
	const FDDClass* FindClass(FName ClassId) const;
	// Ids of every class in the demo, in file order.
	const TArray<FName>& ClassIds() const { return ClassOrder; }
	// True when the stats meet the class requirement and the alignment is one the class allows.
	bool CanTakeClass(FName ClassId, const FDDStats& Stats, EDDAlign Alignment) const;
	// True when the class may hold this item in its slot (its proficiency list in rules.json).
	bool IsProficient(FName ClassId, FName ItemId) const;
	// True when the stats are legal point-buy at creation for this race: each within the race's start range, and the points spent
	// (sum of stat - the race's start_min) within 27. An unknown race is checked with the human numbers.
	bool PointBuyLegal(const FDDStats& Stats, FName RaceId, int32& OutSpent) const;
	// The race with this id (stats.races), or null when unknown.
	const FDDRace* FindRace(FName RaceId) const;
	// The race's numbers; an unknown race gets the human numbers (so a missing race never breaks creation).
	FDDRace Race(FName RaceId) const;
	// Every race in the demo, in file order (the creation page shows them in its own fixed order).
	const TArray<FDDRace>& Races() const { return RaceList; }
	// True when the race may take this class (its "classes" list in rules.json).
	bool RaceTakesClass(FName RaceId, FName ClassId) const;
	// The folder holding one body's parts (looks.json bodies "folder"; default /Game/T007/<BodyId>).
	FString BodyFolder(FName BodyId) const;
	// The item with this id, or null when unknown.
	const FDDItem* FindItem(FName ItemId) const;
	// True when this item is a torch (it has torch seconds).
	bool IsTorch(FName ItemId) const;
	// Every item in items.json.
	const TArray<FDDItem>& Items() const { return ItemList; }
	// The spell with this id, or null when unknown.
	const FDDSpell* FindSpell(FName SpellId) const;
	// Every spell in spells.json, by id (a level-up checks each spell's "learn" list).
	const TMap<FName, FDDSpell>& SpellMap() const { return Spells; }
	// The monster group with this id, or null when unknown.
	const FDDMonster* FindMonster(FName MonsterId) const;
	// All monster groups (for the dd.odds console readout).
	const TMap<FName, FDDMonster>& MonsterMap() const { return Monsters; }
	// The look choice with this id, or null when unknown.
	const FDDLook* FindLook(FName LookId) const;
	// Every look choice (looks.json), for the creation menu.
	const TArray<FDDLook>& Looks() const { return LookList; }
	// True when the look (face, hair, beard or clothes) has a model for this body (its "files" entry); false when the look is unknown.
	bool LookFits(FName LookId, FName Body) const;
	// The skin tone colours (looks.json skin_tones.tones), in file order: the place is the index.
	const TArray<FColor>& SkinTones() const { return SkinToneList; }
	// The hair colours (looks.json hair_colours.colours), in file order.
	const TArray<FColor>& HairColours() const { return HairColourList; }
	// The cloth colours (looks.json cloth_colours.colours), in file order.
	const TArray<FColor>& ClothColours() const { return ClothColourList; }
	// The colour the skin mesh is baked in (skin_tones.base_hex); the game multiplies by tone / base per channel.
	FColor SkinBase() const { return SkinBaseColour; }
	// The colour the hair mesh is baked in (hair_colours.base_hex).
	FColor HairBase() const { return HairBaseColour; }
	// Words line for a key (words.json), or the key itself when missing.
	FString Word(FName Key) const;
	// Words line for a key with each {blank} replaced by its value (blank name without braces).
	FString Word(FName Key, const TMap<FString, FString>& Blanks) const;
	// The stock every new Game starts with (shop_stock.json), each line with its quantity from the price rule.
	TArray<FDDStockLine> StartStock() const;
	// Hidden things on the floor (hidden.json).
	const TArray<FDDHiddenSpot>& Hidden() const { return HiddenList; }
	// Trap plates on the floor (traps.json).
	const TArray<FDDTrapSpot>& Traps() const { return TrapList; }
	// Starting gear for a class (rules.json start.gear): each slot's item id in a stack of one.
	FDDEquipment StartGear(FName ClassId) const;
	// Starting pack lines for every new character (rules.json start.pack).
	TArray<FDDItemStack> StartPack() const;
	// XP for a named event (rules.json xp_events, e.g. flee, door_picked); 0 when the event is unknown.
	int32 XpForEvent(FName EventId) const;

	// Mod(stat) = floor((stat - 10) / 2).
	static int32 Mod(int32 Stat);
	// The value limited to [Lo, Hi].
	static int32 Clamp(int32 Value, int32 Lo, int32 Hi);
	// A whole number from Min to Max inclusive, from the random stream (Min and Max may be given either way round).
	static int32 Roll(FRandomStream& Rng, int32 Min, int32 Max);
	// True with a Pct percent chance (0 never, 100 always).
	static bool Percent(FRandomStream& Rng, int32 Pct);

	// Hit chance (percent) of an attack: 60 + 4 x attacker STR mod + 2 x (level - 1), less 4 x target DEX mod + 3 x target armour; 5 to 95.
	int32 HitChancePct(int32 AttackerStrMod, int32 AttackerLevel, int32 TargetDexMod, int32 TargetArmor) const;
	// Melee damage: roll Min..Max plus stat mod plus class melee bonus, less floor(target armour / 2); at least 1.
	int32 MeleeDamage(FRandomStream& Rng, int32 DmgMin, int32 DmgMax, int32 StatMod, int32 ClassBonus, int32 TargetArmor) const;
	// Monster damage: roll Min..Max less floor(adventurer armour / 2); at least 1.
	int32 MonsterDamage(FRandomStream& Rng, int32 DmgMin, int32 DmgMax, int32 PlayerArmor) const;
	// Armour total: helmet armour plus body armour (shields add block, not armour).
	static int32 ArmorTotal(int32 HelmetArmor, int32 BodyArmor);
	// Block chance (percent) while holding a shield: shield block + 2 x DEX mod, at most 75.
	int32 BlockChancePct(int32 ShieldBlock, int32 DexMod) const;
	// Damage after a block: half, rounded down, at least 1.
	int32 BlockedDamage(int32 Damage) const;
	// Spell hit chance (percent): 75 + 4 x INT mod, less 4 x target DEX mod + 3 x target armour; 5 to 95.
	int32 SpellHitChancePct(int32 IntMod, int32 TargetDexMod, int32 TargetArmor) const;
	// Spell damage: roll Min..Max plus stat mod plus class spell bonus plus staff bonus; at least 1. Armour is not subtracted.
	int32 SpellDamage(FRandomStream& Rng, int32 DmgMin, int32 DmgMax, int32 StatMod, int32 ClassSpellBonus, int32 StaffBonus) const;
	// Maximum hit points: the class table at this level plus the CON mod; at least 1.
	int32 MaxHitPoints(FName ClassId, int32 Level, int32 ConMod) const;
	// Maximum mana: the class table at this level plus the mana stat's mod; at least 0.
	int32 MaxMana(FName ClassId, int32 Level, int32 ManaStatMod) const;
	// The level a total XP reaches on a class table (1 to MaxLevel).
	int32 LevelForXp(int32 Xp) const;
	// Highest XP a class may hold at this level before a successful rest: xp_need[level + 1] - 1; -1 when there is no cap.
	int32 XpCap(int32 Level) const;
	// XP after a gain: the gain is added and cut at the cap; XP already held is never reduced.
	int32 XpAfterGain(int32 Xp, int32 Level, int32 Gain) const;
	// Levels a successful rest applies: the level the XP reaches, less the current level; never below 0.
	int32 PendingLevels(int32 Xp, int32 Level) const;
	// Pick chance (percent) per 3 s: 20 + 8 x DEX mod + pick bonus of the class at its level; 5 to 95.
	int32 PickChancePct(int32 DexMod, int32 ClassPickBonus) const;
	// Break chance (percent) per 1 s strike: 30 + 10 x STR mod; 5 to 95.
	int32 BreakChancePct(int32 StrMod) const;
	// Magic unlock chance (percent) per cast: 50 + 5 x INT mod; 5 to 95.
	int32 MagicUnlockChancePct(int32 IntMod) const;
	// Search chance (percent) per 3 s: 20 + 5 x WIS mod + 4 x INT mod + 2 x (level - 1) + class search bonus - 5 x difficulty; 5 to 95.
	int32 SearchChancePct(int32 WisMod, int32 IntMod, int32 Level, int32 ClassSearchBonus, int32 Difficulty) const;
	// Passive notice chance (percent): 5 + 4 x WIS mod + 2 x (level - 1) - 5 x difficulty; 0 to 40.
	int32 NoticeChancePct(int32 WisMod, int32 Level, int32 Difficulty) const;
	// Torch-trap resist chance (percent): 20 + 6 x DEX mod; 5 to 90.
	int32 TrapResistChancePct(int32 DexMod) const;
	// Torch-trap disarm chance (percent): 35 + 7 x DEX mod; 5 to 90.
	int32 TrapDisarmChancePct(int32 DexMod) const;
	// Days a Wait lasts on a floor (1 = the first floor): (base + d(roll)) scaled by the floor (T008 sw-wait-floor).
	// Floor 1 is 6 plus a d6 (7 to 12). Each floor deeper scales both by wait_floor_growth_pct (PROPOSAL).
	int32 WaitDays(FRandomStream& Rng, int32 FloorNo) const;
	// True when a revived character loses one CON point (5 percent).
	bool RollConLoss(FRandomStream& Rng) const;
	// True when a revived character dies for good (1 percent).
	bool RollPermanentDeath(FRandomStream& Rng) const;
	// True when a killed monster returns at its spot on a given day (20 percent).
	bool RollRespawn(FRandomStream& Rng) const;
	// True when a dungeon rest is broken by an ambush (dungeon_rest.ambush_chance_pct).
	bool RollAmbush(FRandomStream& Rng) const;
	// Gold and item one monster group drops: gold by gold_pct and gold_min..gold_max, one weighted item by item_pct.
	void RollDrops(FRandomStream& Rng, const FDDMonster& Monster, int32& OutGold, FName& OutItem) const;
	// T008: as RollDrops, with BiasPts percentage points (god loot_bias) added to both chances, clamped to 0-100.
	void RollDropsBiased(FRandomStream& Rng, const FDDMonster& Monster, int32 BiasPts, int32& OutGold, FName& OutItem) const;
		// T008 sw-gods-act-5: the chance (percent) a drop roll uses: BasePct plus BiasPts (clamped -100..100), 0 to 100.
		static int32 DropChancePct(int32 BasePct, int32 BiasPts);
	// One id from a weighted list (weights are the entries' weights); None when the list is empty.
	static FName PickWeighted(FRandomStream& Rng, const TArray<FDDWeighted>& List);

	// Shop asking price of an item: its price in items.json.
	int32 BuyPrice(FName ItemId) const;
	// Shop payout for an item: its sell value, or price x sell rate when the item gives none.
	int32 SellPrice(FName ItemId) const;
	// Asking price after the player sells an item to the shop: the item's price, capped at 24.
	int32 StockPriceAfterSale(FName ItemId) const;

	// Charisma (rules-2 PROPOSAL). ChaMod = Mod(Charisma) of the active character.
	int32 ChaShopAdjPct(int32 ChaMod) const;
	// Charisma applied to a base price (the stock line's price for buying, the rules' sell price for selling).
	int32 BuyPriceFor(int32 Base, int32 ChaMod) const;
	int32 SellPriceFor(int32 Base, int32 ChaMod) const;
	int32 TollFor(int32 BaseToll, int32 ChaMod) const;
	// Quantity the stock starts with for a price: 3 at 5 or less, 2 at 6 to 9, 1 at 10 or more.
	int32 StockQuantity(int32 Price) const;
	// True when Count more of this item fits the pack: at most 12 slots, stacks of 9, and at most 3 torches carried.
	bool CanAddToPack(const TArray<FDDItemStack>& Pack, FName ItemId, int32 Count) const;

private:
	// Reads one data file into text, or logs one warning and returns false.
	bool ReadFile(const TCHAR* FileName, FString& OutText);
	// Adds one warning line (also written to the log once).
	void Warn(const FString& Line);

	FDDTuning T;
	TArray<FString> WarningList;
	TArray<FName> ClassOrder;
	TArray<FDDRace> RaceList;
	TMap<FName, FString> BodyFolders;
	TMap<FName, FDDClass> Classes;
	TArray<FDDItem> ItemList;
	TMap<FName, int32> ItemIndex;
	TMap<FName, FDDSpell> Spells;
	TMap<FName, FDDMonster> Monsters;
	TArray<FDDLook> LookList;
	TMap<FName, FDDLook> LookIndex;
	TArray<FColor> SkinToneList;
	TArray<FColor> HairColourList;
	TArray<FColor> ClothColourList;
	FColor SkinBaseColour = FColor(0xDB, 0xAD, 0x8C);
	FColor HairBaseColour = FColor(0xCC, 0xCC, 0xC7);
	TMap<FName, FString> WordMap;
	TArray<FDDStockLine> StockList;
	TArray<FDDHiddenSpot> HiddenList;
	TArray<FDDTrapSpot> TrapList;
	TMap<FName, FDDEquipment> GearMap;
	TArray<FDDItemStack> StartPackList;
	TMap<FName, int32> XpEvents;
	bool bLoaded = false;
};
