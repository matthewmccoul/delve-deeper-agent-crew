// T007 sw-core (PROPOSAL, not yet compiled: Unreal missing).
// DDRules.cpp: reads the data files once and implements the lookups and formulas declared in DDRules.h.
//
// Word keys (Word(Key)): "items.<id>", "spells.<id>", "monsters.<id>", "stats.<id>", "classes.<id>",
//   "alignments.<id>", "traps.<id>", "hidden.<id>" give the entry's "line"; "items.<id>.name" gives its "name";
//   every string in the "lines" object of words.json is its own key (e.g. "out_of_mana").
// Looks (looks.json): bodies have Part "body" and Gender "m" or "f"; faces, hair, beards and clothes have Gender "any";
//   the colour lists are kept as looks too: Part "skin_tone", "hair_colour" or "cloth_colour", Id "skin_1" and so on,
//   Name = the hex colour. FDDLook has no file field, so the look file paths are not kept (see the report).
// Missing fields keep their default and add one warning. Missing files keep the defaults and add one warning.

#include "DDRules.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace DDRulesFile
{
	// The data folder, relative to the Plugins folder.
	const TCHAR* DataFolder = TEXT("DelveDeeperContent/Content/Data");

	// Parses JSON text. False when the text is not one JSON object.
	bool ParseObject(const FString& Text, TSharedPtr<FJsonObject>& Root)
	{
		const TSharedRef<TJsonReader<TCHAR>> Reader = TJsonReaderFactory<TCHAR>::Create(Text);
		return FJsonSerializer::Deserialize(Reader, Root) && Root.IsValid();
	}

	// One number field. A missing field keeps the caller's default and adds one warning (none when bRequired is false).
	bool GetNumber(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, double& Out, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		if (Obj.IsValid() && Obj->TryGetNumberField(FString(Key), Out))
		{
			return true;
		}
		if (bRequired)
		{
			Warns.Add(FString::Printf(TEXT("missing or bad %s.%s (default kept)"), *Where, Key));
		}
		return false;
	}

	bool GetInt(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, int32& Out, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		double Number = 0.0;
		if (!GetNumber(Obj, Key, Number, Where, Warns, bRequired))
		{
			return false;
		}
		Out = static_cast<int32>(Number);
		return true;
	}

	bool GetFloat(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, float& Out, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		double Number = 0.0;
		if (!GetNumber(Obj, Key, Number, Where, Warns, bRequired))
		{
			return false;
		}
		Out = static_cast<float>(Number);
		return true;
	}

	bool GetBool(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, bool& Out, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		if (Obj.IsValid() && Obj->TryGetBoolField(FString(Key), Out))
		{
			return true;
		}
		if (bRequired)
		{
			Warns.Add(FString::Printf(TEXT("missing or bad %s.%s (default kept)"), *Where, Key));
		}
		return false;
	}

	bool GetString(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, FString& Out, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		if (Obj.IsValid() && Obj->TryGetStringField(FString(Key), Out))
		{
			return true;
		}
		if (bRequired)
		{
			Warns.Add(FString::Printf(TEXT("missing or bad %s.%s (default kept)"), *Where, Key));
		}
		return false;
	}

	bool GetName(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, FName& Out, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		FString Text;
		if (!GetString(Obj, Key, Text, Where, Warns, bRequired))
		{
			return false;
		}
		Out = FName(*Text);
		return true;
	}

	// A child object, or null (with a warning when required).
	TSharedPtr<FJsonObject> GetObject(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		const TSharedPtr<FJsonObject>* Found = nullptr;
		if (Obj.IsValid() && Obj->TryGetObjectField(FString(Key), Found) && Found && Found->IsValid())
		{
			return *Found;
		}
		if (bRequired)
		{
			Warns.Add(FString::Printf(TEXT("missing or bad %s.%s (default kept)"), *Where, Key));
		}
		return nullptr;
	}

	// A child array, or empty (with a warning when required).
	TArray<TSharedPtr<FJsonValue>> GetArray(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		const TArray<TSharedPtr<FJsonValue>>* Found = nullptr;
		if (Obj.IsValid() && Obj->TryGetArrayField(FString(Key), Found) && Found)
		{
			return *Found;
		}
		if (bRequired)
		{
			Warns.Add(FString::Printf(TEXT("missing or bad %s.%s (default kept)"), *Where, Key));
		}
		return {};
	}

	// An array of numbers into Out. False (Out kept) when the array is missing or empty.
	bool GetIntArray(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, TArray<int32>& Out, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		const TArray<TSharedPtr<FJsonValue>> Values = GetArray(Obj, Key, Where, Warns, bRequired);
		if (Values.Num() == 0)
		{
			return false;
		}
		TArray<int32> Result;
		for (const TSharedPtr<FJsonValue>& Value : Values)
		{
			double Number = 0.0;
			if (Value.IsValid() && Value->TryGetNumber(Number))
			{
				Result.Add(static_cast<int32>(Number));
			}
		}
		Out = Result;
		return true;
	}

	// An array of strings as names. Empty when the array is missing; an empty array in the file is kept as empty.
	TArray<FName> GetNameArray(const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, const FString& Where, TArray<FString>& Warns, bool bRequired = true)
	{
		TArray<FName> Result;
		for (const TSharedPtr<FJsonValue>& Value : GetArray(Obj, Key, Where, Warns, bRequired))
		{
			FString Text;
			if (Value.IsValid() && Value->TryGetString(Text))
			{
				Result.Add(FName(*Text));
			}
		}
		return Result;
	}

	// The lowercase data word for an alignment ("good", "neutral", "evil").
	bool AlignFromName(const FName Name, EDDAlign& Out)
	{
		const FString S = Name.ToString().ToLower();
		if (S == TEXT("good")) { Out = EDDAlign::Good; return true; }
		if (S == TEXT("neutral")) { Out = EDDAlign::Neutral; return true; }
		if (S == TEXT("evil")) { Out = EDDAlign::Evil; return true; }
		return false;
	}

	// The data word for a gear slot ("weapon", "shield", "helmet", "armor", "consumable", "ground").
	EDDSlot SlotFromName(const FString& Text)
	{
		if (Text == TEXT("weapon")) return EDDSlot::Weapon;
		if (Text == TEXT("shield")) return EDDSlot::Shield;
		if (Text == TEXT("helmet")) return EDDSlot::Helmet;
		if (Text == TEXT("armor")) return EDDSlot::Armor;
		if (Text == TEXT("consumable")) return EDDSlot::Consumable;
		if (Text == TEXT("ground")) return EDDSlot::Ground;
		return EDDSlot::None;
	}

	// The data word for a monster mood ("hostile", "threatening").
	EDDMood MoodFromName(const FString& Text)
	{
		return Text == TEXT("threatening") ? EDDMood::Threatening : EDDMood::Hostile;
	}
}

// ---------------------------------------------------------------------------------------------
// Static helpers (formulas that need no data)
// ---------------------------------------------------------------------------------------------

// Floor of a / b for whole numbers, so negative values round down (-3 / 2 gives -2).
static int32 FloorDiv(int32 A, int32 B)
{
	return FMath::FloorToInt(static_cast<float>(A) / static_cast<float>(B));
}

int32 FDDRules::Mod(int32 Stat)
{
	return FloorDiv(Stat - 10, 2);
}

int32 FDDRules::Clamp(int32 Value, int32 Lo, int32 Hi)
{
	return FMath::Clamp(Value, Lo, Hi);
}

int32 FDDRules::Roll(FRandomStream& Rng, int32 Min, int32 Max)
{
	if (Min > Max)
	{
		Swap(Min, Max);
	}
	return Rng.RandRange(Min, Max);
}

bool FDDRules::Percent(FRandomStream& Rng, int32 Pct)
{
	if (Pct <= 0)
	{
		return false;
	}
	if (Pct >= 100)
	{
		return true;
	}
	return Rng.RandRange(1, 100) <= Pct;
}

// ---------------------------------------------------------------------------------------------
// Loading
// ---------------------------------------------------------------------------------------------

FDDRules& FDDRules::Get()
{
	static FDDRules Instance;
	if (!Instance.bLoaded)
	{
		Instance.LoadAll();
	}
	return Instance;
}

void FDDRules::Warn(const FString& Line)
{
	WarningList.Add(Line);
	UE_LOG(LogTemp, Warning, TEXT("DDRules: %s"), *Line);
}

bool FDDRules::ReadFile(const TCHAR* FileName, FString& OutText)
{
	const FString Path = FPaths::ProjectPluginsDir() + DDRulesFile::DataFolder + TEXT("/") + FileName;
	if (FFileHelper::LoadFileToString(OutText, *Path))
	{
		return true;
	}
	Warn(FString::Printf(TEXT("missing file %s (defaults kept)"), FileName));
	return false;
}

void FDDRules::LoadAll()
{
	using namespace DDRulesFile;

	// Start from the defaults again.
	T = FDDTuning();
	WarningList.Reset();
	ClassOrder.Reset();
	RaceList.Reset();
	BodyFolders.Reset();
	Classes.Reset();
	ItemList.Reset();
	ItemIndex.Reset();
	Spells.Reset();
	Monsters.Reset();
	LookList.Reset();
	LookIndex.Reset();
	SkinToneList.Reset();
	HairColourList.Reset();
	ClothColourList.Reset();
	WordMap.Reset();
	StockList.Reset();
	HiddenList.Reset();
	TrapList.Reset();
	GearMap.Reset();
	StartPackList.Reset();
	XpEvents.Reset();
	bLoaded = false;

	// Warnings found while reading one file; written out with Warn at the end of each file.
	TArray<FString> Pending;
	auto Flush = [this, &Pending]()
	{
		for (const FString& Line : Pending)
		{
			Warn(Line);
		}
		Pending.Reset();
	};

	// Reads a whole data file into a JSON object. False (with a warning) when missing or not valid.
	auto LoadJson = [this](const TCHAR* FileName, TSharedPtr<FJsonObject>& Root) -> bool
	{
		FString Text;
		if (!ReadFile(FileName, Text))
		{
			return false;
		}
		if (!ParseObject(Text, Root))
		{
			Warn(FString::Printf(TEXT("%s is not one JSON object (defaults kept)"), FileName));
			return false;
		}
		return true;
	};

	// ---- rules.json: the numeric values --------------------------------------------------------
	TSharedPtr<FJsonObject> Rules;
	if (LoadJson(TEXT("rules.json"), Rules))
	{
		const FString W = TEXT("rules.json");

		if (TSharedPtr<FJsonObject> Stats = GetObject(Rules, TEXT("stats"), W, Pending))
		{
			const TArray<FName> Keys = GetNameArray(Stats, TEXT("keys"), TEXT("rules.json stats"), Pending);
			if (Keys.Num() > 0)
			{
				T.StatKeys = Keys;
			}
			GetInt(Stats, TEXT("creation_points"), T.CreationPoints, TEXT("rules.json stats"), Pending);
			GetInt(Stats, TEXT("buy_cost_per_point"), T.BuyCostPerPoint, TEXT("rules.json stats"), Pending);
			if (TSharedPtr<FJsonObject> Human = GetObject(Stats, TEXT("human"), TEXT("rules.json stats"), Pending))
			{
				GetInt(Human, TEXT("start_min"), T.HumanStartMin, TEXT("rules.json stats.human"), Pending);
				GetInt(Human, TEXT("start_max"), T.HumanStartMax, TEXT("rules.json stats.human"), Pending);
				GetInt(Human, TEXT("final_max"), T.HumanFinalMax, TEXT("rules.json stats.human"), Pending);
			}
			// stats.races: one block per race id (the "status" note is skipped).
			if (TSharedPtr<FJsonObject> Races = GetObject(Stats, TEXT("races"), TEXT("rules.json stats"), Pending))
			{
				for (const auto& Pair : Races->Values)
				{
					const TSharedPtr<FJsonObject>* RaceObj = nullptr;
					if (Pair.Key == TEXT("status") || !Pair.Value.IsValid() || !Pair.Value->TryGetObject(RaceObj) || !RaceObj || !RaceObj->IsValid())
					{
						continue;
					}
					FDDRace Entry;
					Entry.Id = FName(*Pair.Key);
					const FString RaceWhere = FString::Printf(TEXT("rules.json stats.races.%s"), *Pair.Key);
					GetInt(*RaceObj, TEXT("start_min"), Entry.StartMin, RaceWhere, Pending);
					GetInt(*RaceObj, TEXT("start_max"), Entry.StartMax, RaceWhere, Pending);
					GetInt(*RaceObj, TEXT("final_max"), Entry.FinalMax, RaceWhere, Pending);
					Entry.Classes = GetNameArray(*RaceObj, TEXT("classes"), RaceWhere, Pending);
					(*RaceObj)->TryGetStringField(TEXT("resistance"), Entry.Resistance);
					(*RaceObj)->TryGetStringField(TEXT("good_at"), Entry.GoodAt);
					RaceList.Add(Entry);
				}
			}
		}
		Flush();

		if (TSharedPtr<FJsonObject> Levels = GetObject(Rules, TEXT("levels"), W, Pending))
		{
			GetInt(Levels, TEXT("max"), T.MaxLevel, TEXT("rules.json levels"), Pending);
			GetIntArray(Levels, TEXT("xp_need"), T.XpNeed, TEXT("rules.json levels"), Pending);
			GetInt(Levels, TEXT("skill_points_per_level"), T.SkillPointsPerLevel, TEXT("rules.json levels"), Pending);
		}

		if (TSharedPtr<FJsonObject> Hit = GetObject(Rules, TEXT("hit"), W, Pending))
		{
			GetInt(Hit, TEXT("min_pct"), T.HitMin, TEXT("rules.json hit"), Pending);
			GetInt(Hit, TEXT("max_pct"), T.HitMax, TEXT("rules.json hit"), Pending);
			GetInt(Hit, TEXT("base"), T.HitBase, TEXT("rules.json hit"), Pending);
			GetInt(Hit, TEXT("per_atk_mod"), T.HitPerAtkMod, TEXT("rules.json hit"), Pending);
			GetInt(Hit, TEXT("per_level"), T.HitPerLevel, TEXT("rules.json hit"), Pending);
			GetInt(Hit, TEXT("evade_per_dex_mod"), T.HitEvadePerDexMod, TEXT("rules.json hit"), Pending);
			GetInt(Hit, TEXT("evade_per_armor"), T.HitEvadePerArmor, TEXT("rules.json hit"), Pending);
		}

		if (TSharedPtr<FJsonObject> Damage = GetObject(Rules, TEXT("damage"), W, Pending))
		{
			GetInt(Damage, TEXT("armor_divisor"), T.ArmorDivisor, TEXT("rules.json damage"), Pending);
			GetInt(Damage, TEXT("min_after_armor"), T.MinAfterArmor, TEXT("rules.json damage"), Pending);
			GetInt(Damage, TEXT("block_base_per_dex_mod"), T.BlockPerDexMod, TEXT("rules.json damage"), Pending);
			GetInt(Damage, TEXT("block_max_pct"), T.BlockMaxPct, TEXT("rules.json damage"), Pending);
			GetFloat(Damage, TEXT("block_damage_factor"), T.BlockDamageFactor, TEXT("rules.json damage"), Pending);
		}

		if (TSharedPtr<FJsonObject> Spell = GetObject(Rules, TEXT("spell"), W, Pending))
		{
			GetInt(Spell, TEXT("hit_base"), T.SpellHitBase, TEXT("rules.json spell"), Pending);
			GetInt(Spell, TEXT("hit_per_int_mod"), T.SpellHitPerIntMod, TEXT("rules.json spell"), Pending);
			GetBool(Spell, TEXT("ignores_armor"), T.bSpellIgnoresArmor, TEXT("rules.json spell"), Pending);
		}

		if (TSharedPtr<FJsonObject> Doors = GetObject(Rules, TEXT("doors"), W, Pending))
		{
			GetInt(Doors, TEXT("pick_base"), T.PickBase, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("pick_per_dex_mod"), T.PickPerDexMod, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("pick_per_class_bonus"), T.PickPerClassBonus, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("break_base"), T.BreakBase, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("break_per_str_mod"), T.BreakPerStrMod, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("magic_base"), T.MagicBase, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("magic_per_int_mod"), T.MagicPerIntMod, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("min_pct"), T.DoorMinPct, TEXT("rules.json doors"), Pending);
			GetInt(Doors, TEXT("max_pct"), T.DoorMaxPct, TEXT("rules.json doors"), Pending);
			GetFloat(Doors, TEXT("pick_attempt_s"), T.PickAttemptSeconds, TEXT("rules.json doors"), Pending);
			GetFloat(Doors, TEXT("break_strike_s"), T.BreakStrikeSeconds, TEXT("rules.json doors"), Pending);
			GetFloat(Doors, TEXT("magic_cast_s"), T.MagicCastSeconds, TEXT("rules.json doors"), Pending);
		}

		if (TSharedPtr<FJsonObject> Search = GetObject(Rules, TEXT("search"), W, Pending))
		{
			GetInt(Search, TEXT("base"), T.SearchBase, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("per_wis_mod"), T.SearchPerWisMod, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("per_int_mod"), T.SearchPerIntMod, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("per_level_above_1"), T.SearchPerLevelAbove1, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("difficulty_penalty"), T.SearchDifficultyPenalty, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("min_pct"), T.SearchMinPct, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("max_pct"), T.SearchMaxPct, TEXT("rules.json search"), Pending);
			GetFloat(Search, TEXT("time_s"), T.SearchSeconds, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("notice_base"), T.NoticeBase, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("notice_per_wis_mod"), T.NoticePerWisMod, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("notice_per_level_above_1"), T.NoticePerLevelAbove1, TEXT("rules.json search"), Pending);
			GetInt(Search, TEXT("notice_max_pct"), T.NoticeMaxPct, TEXT("rules.json search"), Pending);
		}

		if (TSharedPtr<FJsonObject> Cha = GetObject(Rules, TEXT("charisma"), W, Pending))
			{
				GetInt(Cha, TEXT("shop_pct_per_mod"), T.ChaShopPctPerMod, TEXT("rules.json charisma"), Pending);
				GetInt(Cha, TEXT("shop_max_pct"), T.ChaShopMaxPct, TEXT("rules.json charisma"), Pending);
				GetInt(Cha, TEXT("toll_pct_per_mod"), T.ChaTollPctPerMod, TEXT("rules.json charisma"), Pending);
				GetInt(Cha, TEXT("toll_max_pct"), T.ChaTollMaxPct, TEXT("rules.json charisma"), Pending);
			}

			if (TSharedPtr<FJsonObject> Seer = GetObject(Rules, TEXT("seer"), W, Pending))
			{
				GetInt(Seer, TEXT("price"), T.SeerPrice, TEXT("rules.json seer"), Pending);
				GetInt(Seer, TEXT("chance"), T.SeerChance, TEXT("rules.json seer"), Pending);
			}

			if (TSharedPtr<FJsonObject> Trap = GetObject(Rules, TEXT("trap_torch"), W, Pending))
		{
			GetInt(Trap, TEXT("avoid_base"), T.AvoidBase, TEXT("rules.json trap_torch"), Pending);
			GetInt(Trap, TEXT("avoid_per_dex_mod"), T.AvoidPerDexMod, TEXT("rules.json trap_torch"), Pending);
			GetInt(Trap, TEXT("disarm_base"), T.DisarmBase, TEXT("rules.json trap_torch"), Pending);
			GetInt(Trap, TEXT("disarm_per_dex_mod"), T.DisarmPerDexMod, TEXT("rules.json trap_torch"), Pending);
			GetInt(Trap, TEXT("min_pct"), T.TrapMinPct, TEXT("rules.json trap_torch"), Pending);
			GetInt(Trap, TEXT("max_pct"), T.TrapMaxPct, TEXT("rules.json trap_torch"), Pending);
			GetInt(Trap, TEXT("fail_damage"), T.TrapFailDamage, TEXT("rules.json trap_torch"), Pending);
			GetString(Trap, TEXT("effect"), T.TrapEffect, TEXT("rules.json trap_torch"), Pending);
		}

		if (TSharedPtr<FJsonObject> Torch = GetObject(Rules, TEXT("torch"), W, Pending))
		{
			GetFloat(Torch, TEXT("seconds"), T.TorchSeconds, TEXT("rules.json torch"), Pending);
			GetInt(Torch, TEXT("carry_max"), T.TorchCarryMax, TEXT("rules.json torch"), Pending);
			GetInt(Torch, TEXT("equipped_max"), T.TorchEquippedMax, TEXT("rules.json torch"), Pending);
		}

		if (TSharedPtr<FJsonObject> Pack = GetObject(Rules, TEXT("pack"), W, Pending))
		{
			GetInt(Pack, TEXT("slots"), T.PackSlots, TEXT("rules.json pack"), Pending);
			GetInt(Pack, TEXT("stack_max"), T.PackStackMax, TEXT("rules.json pack"), Pending);
		}

		if (TSharedPtr<FJsonObject> Inn = GetObject(Rules, TEXT("inn"), W, Pending))
		{
			GetInt(Inn, TEXT("cost_gold"), T.InnCostGold, TEXT("rules.json inn"), Pending);
			GetString(Inn, TEXT("heal"), T.InnHeal, TEXT("rules.json inn"), Pending);
			GetInt(Inn, TEXT("days"), T.InnDays, TEXT("rules.json inn"), Pending);
			GetBool(Inn, TEXT("lifts_xp_cap"), T.bInnLiftsXpCap, TEXT("rules.json inn"), Pending);
		}

		if (TSharedPtr<FJsonObject> Death = GetObject(Rules, TEXT("death"), W, Pending))
		{
			GetInt(Death, TEXT("wait_days_base"), T.WaitDaysBase, TEXT("rules.json death"), Pending);
			GetInt(Death, TEXT("wait_days_roll"), T.WaitDaysRoll, TEXT("rules.json death"), Pending);
			GetInt(Death, TEXT("wait_floor_growth_pct"), T.WaitFloorGrowthPct, TEXT("rules.json death"), Pending);
			GetInt(Death, TEXT("revive_fee_gold"), T.ReviveFeeGold, TEXT("rules.json death"), Pending);
			GetInt(Death, TEXT("con_loss_pct"), T.ConLossPct, TEXT("rules.json death"), Pending);
			GetInt(Death, TEXT("perm_death_pct"), T.PermDeathPct, TEXT("rules.json death"), Pending);
		}

		if (TSharedPtr<FJsonObject> Respawn = GetObject(Rules, TEXT("respawn"), W, Pending))
		{
			GetInt(Respawn, TEXT("pct_per_day"), T.RespawnPctPerDay, TEXT("rules.json respawn"), Pending);
		}

		if (TSharedPtr<FJsonObject> DungeonRest = GetObject(Rules, TEXT("dungeon_rest"), W, Pending))
		{
			GetInt(DungeonRest, TEXT("days"), T.DungeonRestDays, TEXT("rules.json dungeon_rest"), Pending);
			GetInt(DungeonRest, TEXT("heal_base"), T.DungeonHealBase, TEXT("rules.json dungeon_rest"), Pending);
			GetInt(DungeonRest, TEXT("ambush_chance_pct"), T.DungeonAmbushPct, TEXT("rules.json dungeon_rest"), Pending);
		}

		if (TSharedPtr<FJsonObject> Fatigue = GetObject(Rules, TEXT("fatigue"), W, Pending))
		{
			GetInt(Fatigue, TEXT("max"), T.FatigueMax, TEXT("rules.json fatigue"), Pending);
			GetInt(Fatigue, TEXT("per_seconds_in_dungeon"), T.FatiguePerSecondsInDungeon, TEXT("rules.json fatigue"), Pending);
			GetInt(Fatigue, TEXT("per_fight_end"), T.FatiguePerFightEnd, TEXT("rules.json fatigue"), Pending);
			GetInt(Fatigue, TEXT("weary_at"), T.FatigueWearyAt, TEXT("rules.json fatigue"), Pending);
			double Mult = T.FatigueWearyTimerMult;
			if (Fatigue->TryGetNumberField(TEXT("weary_timer_mult"), Mult))
			{
				T.FatigueWearyTimerMult = (float)Mult;
			}
		}

		// T008 flee and fight (design/flee-rules.md part 2)
			if (TSharedPtr<FJsonObject> Flee = GetObject(Rules, TEXT("flee"), W, Pending))
			{
				double IgnoreS = T.FleeIgnoreSeconds;
				if (Flee->TryGetNumberField(TEXT("ignore_after_s"), IgnoreS))
				{
					T.FleeIgnoreSeconds = (float)IgnoreS;
				}
				bool bBlockable = T.bFleeFreeAttackBlockable;
				if (Flee->TryGetBoolField(TEXT("free_attack_blockable"), bBlockable))
				{
					T.bFleeFreeAttackBlockable = bBlockable;
				}
			}

			if (TSharedPtr<FJsonObject> Fight = GetObject(Rules, TEXT("fight"), W, Pending))
			{
				double FailS = T.NoReachFailsafeSeconds;
				if (Fight->TryGetNumberField(TEXT("no_reach_failsafe_s"), FailS))
				{
					T.NoReachFailsafeSeconds = (float)FailS;
				}
			}

			// T008 afflictions (rules.json "afflictions")
			if (TSharedPtr<FJsonObject> Aff = GetObject(Rules, TEXT("afflictions"), W, Pending))
			{
				double ImmuneS = T.StunImmuneSeconds, TickS = T.PoisonTickSeconds;
				if (Aff->TryGetNumberField(TEXT("stun_immune_s"), ImmuneS)) T.StunImmuneSeconds = (float)ImmuneS;
				if (Aff->TryGetNumberField(TEXT("poison_tick_s"), TickS)) T.PoisonTickSeconds = (float)TickS;
				GetInt(Aff, TEXT("poison_days"), T.PoisonDays, TEXT("rules.json afflictions"), Pending);
				GetInt(Aff, TEXT("poison_hp_per_tick"), T.PoisonHpPerTick, TEXT("rules.json afflictions"), Pending);
				GetInt(Aff, TEXT("poison_floor_hp"), T.PoisonFloorHp, TEXT("rules.json afflictions"), Pending);
				GetInt(Aff, TEXT("con_resist_per_mod_pct"), T.AfflictConResistPerModPct, TEXT("rules.json afflictions"), Pending);
			}

			if (TSharedPtr<FJsonObject> Suppress = GetObject(Rules, TEXT("suppression"), W, Pending))
		{
			GetInt(Suppress, TEXT("per_kill_pct"), T.SuppressPerKillPct, TEXT("rules.json suppression"), Pending);
			GetInt(Suppress, TEXT("per_type_interval_cap_pct"), T.SuppressIntervalCapPct, TEXT("rules.json suppression"), Pending);
			GetInt(Suppress, TEXT("total_cap_pct"), T.SuppressTotalCapPct, TEXT("rules.json suppression"), Pending);
			GetInt(Suppress, TEXT("recovery_pct_of_remaining_per_day"), T.SuppressRecoverPct, TEXT("rules.json suppression"), Pending);
		}

		if (TSharedPtr<FJsonObject> Shop = GetObject(Rules, TEXT("shop"), W, Pending))
		{
			GetBool(Shop, TEXT("restock"), T.bShopRestock, TEXT("rules.json shop"), Pending);
			GetFloat(Shop, TEXT("sell_rate"), T.SellRate, TEXT("rules.json shop"), Pending);
			GetInt(Shop, TEXT("sold_price_cap"), T.SoldPriceCap, TEXT("rules.json shop"), Pending);
			GetInt(Shop, TEXT("stock_qty_cheap"), T.StockQtyCheap, TEXT("rules.json shop"), Pending);
			GetInt(Shop, TEXT("stock_qty_mid"), T.StockQtyMid, TEXT("rules.json shop"), Pending);
			GetInt(Shop, TEXT("stock_qty_dear"), T.StockQtyDear, TEXT("rules.json shop"), Pending);
			GetInt(Shop, TEXT("cheap_price_max"), T.CheapPriceMax, TEXT("rules.json shop"), Pending);
			GetInt(Shop, TEXT("mid_price_max"), T.MidPriceMax, TEXT("rules.json shop"), Pending);
		}

		if (TSharedPtr<FJsonObject> Events = GetObject(Rules, TEXT("xp_events"), W, Pending))
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : Events->Values)
			{
				double Xp = 0.0;
				if (Pair.Value.IsValid() && Pair.Value->TryGetNumber(Xp))
				{
					XpEvents.Add(FName(*Pair.Key), static_cast<int32>(Xp));
				}
				else
				{
					Pending.Add(FString::Printf(TEXT("rules.json xp_events.%s is not a number (ignored)"), *Pair.Key));
				}
			}
		}

		// Classes: an object keyed by class id. The usual order comes first, then any other class in the file.
		if (TSharedPtr<FJsonObject> ClassRoot = GetObject(Rules, TEXT("classes"), W, Pending))
		{
			TArray<FString> Ids = { TEXT("warrior"), TEXT("thief"), TEXT("mage") };
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : ClassRoot->Values)
			{
				Ids.AddUnique(Pair.Key);
			}
			for (const FString& Id : Ids)
			{
				const FString Where = FString::Printf(TEXT("rules.json classes.%s"), *Id);
				const TSharedPtr<FJsonObject> Obj = GetObject(ClassRoot, *Id, TEXT("rules.json classes"), Pending);
				if (!Obj.IsValid())
				{
					continue;
				}
				FDDClass Cls;
				Cls.Id = FName(*Id);
				// "req" holds one stat and its minimum.
				if (TSharedPtr<FJsonObject> Req = GetObject(Obj, TEXT("req"), Where, Pending))
				{
					for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : Req->Values)
					{
						double Min = 0.0;
						if (Pair.Value.IsValid() && Pair.Value->TryGetNumber(Min))
						{
							Cls.ReqStat = FName(*Pair.Key);
							Cls.ReqMin = static_cast<int32>(Min);
							break;
						}
					}
				}
				for (const FName& AlignName : GetNameArray(Obj, TEXT("align"), Where, Pending))
				{
					EDDAlign Align = EDDAlign::Neutral;
					if (AlignFromName(AlignName, Align))
					{
						Cls.Align.Add(Align);
					}
				}
				GetIntArray(Obj, TEXT("hp"), Cls.Hp, Where, Pending);
				GetName(Obj, TEXT("hp_stat"), Cls.HpStat, Where, Pending);
				GetIntArray(Obj, TEXT("mp"), Cls.Mp, Where, Pending);
				GetName(Obj, TEXT("mp_stat"), Cls.MpStat, Where, Pending);
				GetIntArray(Obj, TEXT("melee_bonus"), Cls.MeleeBonus, Where, Pending);
				if (Obj->HasField(TEXT("melee_stat_r2")))
				{
					GetName(Obj, TEXT("melee_stat_r2"), Cls.MeleeStatR2, Where, Pending);
				}
				GetIntArray(Obj, TEXT("spell_bonus"), Cls.SpellBonus, Where, Pending);
				GetIntArray(Obj, TEXT("pick_bonus"), Cls.PickBonus, Where, Pending);
				// T008: only a class with can_pick true may pick a lock (the Thief, per rules.json).
				GetBool(Obj, TEXT("can_pick"), Cls.bCanPick, Where, Pending);
				GetInt(Obj, TEXT("search_bonus"), Cls.SearchBonus, Where, Pending);
				GetName(Obj, TEXT("start_spell"), Cls.StartSpell, Where, Pending);
				// "proficient" has one list per slot; the class gets all of them together.
				if (TSharedPtr<FJsonObject> Prof = GetObject(Obj, TEXT("proficient"), Where, Pending))
				{
					for (const TCHAR* Slot : { TEXT("weapon"), TEXT("shield"), TEXT("helmet"), TEXT("armor") })
					{
						Cls.Proficient.Append(GetNameArray(Prof, Slot, Where, Pending));
					}
				}
				ClassOrder.Add(Cls.Id);
				Classes.Add(Cls.Id, Cls);
			}
		}

		// Starting gear per class and the starting pack.
		if (TSharedPtr<FJsonObject> Start = GetObject(Rules, TEXT("start"), W, Pending))
		{
			GetInt(Start, TEXT("gold"), T.StartGold, TEXT("rules.json start"), Pending);

			// Sets one gear stack from a slot key (weapon, shield, helmet, armor) when the item id is present.
			auto SetStack = [](const TSharedPtr<FJsonObject>& Set, const TCHAR* Key, FDDItemStack& Stack)
			{
				FString Text;
				if (Set.IsValid() && Set->TryGetStringField(FString(Key), Text) && !Text.IsEmpty())
				{
					Stack.Id = FName(*Text);
					Stack.Count = 1;
				}
			};

			if (TSharedPtr<FJsonObject> GearRoot = GetObject(Start, TEXT("gear"), TEXT("rules.json start"), Pending))
			{
				for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : GearRoot->Values)
				{
					const TSharedPtr<FJsonObject>* SetPtr = nullptr;
					if (!Pair.Value.IsValid() || !Pair.Value->TryGetObject(SetPtr) || !SetPtr || !SetPtr->IsValid())
					{
						Pending.Add(FString::Printf(TEXT("rules.json start.gear.%s is not an object (no gear)"), *Pair.Key));
						continue;
					}
					FDDEquipment Gear;
					SetStack(*SetPtr, TEXT("weapon"), Gear.Weapon);
					SetStack(*SetPtr, TEXT("shield"), Gear.Shield);
					SetStack(*SetPtr, TEXT("helmet"), Gear.Helmet);
					SetStack(*SetPtr, TEXT("armor"), Gear.Armor);
					GearMap.Add(FName(*Pair.Key), Gear);
				}
			}

			// The starting pack: entries {id, n}.
			for (const TSharedPtr<FJsonValue>& Value : GetArray(Start, TEXT("pack"), TEXT("rules.json start"), Pending))
			{
				const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
				if (Value.IsValid() && Value->TryGetObject(EntryPtr) && EntryPtr && EntryPtr->IsValid())
				{
					FDDItemStack Stack;
					Stack.Count = 1;
					GetName(*EntryPtr, TEXT("id"), Stack.Id, TEXT("rules.json start.pack"), Pending);
					GetInt(*EntryPtr, TEXT("n"), Stack.Count, TEXT("rules.json start.pack"), Pending, false);
					StartPackList.Add(Stack);
				}
			}
		}
		Flush();
	}

	// ---- items.json ---------------------------------------------------------------------------
	TSharedPtr<FJsonObject> ItemsRoot;
	if (LoadJson(TEXT("items.json"), ItemsRoot))
	{
		for (const TSharedPtr<FJsonValue>& Value : GetArray(ItemsRoot, TEXT("items"), TEXT("items.json"), Pending))
		{
			const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
			if (!Value.IsValid() || !Value->TryGetObject(EntryPtr) || !EntryPtr || !EntryPtr->IsValid())
			{
				Pending.Add(TEXT("items.json has an entry that is not an object (skipped)"));
				continue;
			}
			const TSharedPtr<FJsonObject>& Entry = *EntryPtr;

			FDDItem Item;
			FString IdText;
			FString SlotText;
			GetString(Entry, TEXT("id"), IdText, TEXT("items.json"), Pending);
			Item.Id = FName(*IdText);
			const FString Where = FString::Printf(TEXT("items.json %s"), *IdText);
			GetString(Entry, TEXT("slot"), SlotText, Where, Pending);
			Item.Slot = SlotFromName(SlotText);
			GetString(Entry, TEXT("name"), Item.Name, Where, Pending);
			GetString(Entry, TEXT("material"), Item.Material, Where, Pending, false);
			GetInt(Entry, TEXT("price"), Item.Price, Where, Pending);
			GetInt(Entry, TEXT("sell"), Item.Sell, Where, Pending);
			GetInt(Entry, TEXT("dmg_min"), Item.DmgMin, Where, Pending, false);
			GetInt(Entry, TEXT("dmg_max"), Item.DmgMax, Where, Pending, false);
			GetFloat(Entry, TEXT("swing_s"), Item.SwingSeconds, Where, Pending, false);
			GetInt(Entry, TEXT("reach_cm"), Item.ReachCm, Where, Pending, false);
			GetName(Entry, TEXT("stat"), Item.Stat, Where, Pending, false);
			GetInt(Entry, TEXT("armor"), Item.Armor, Where, Pending, false);
			GetInt(Entry, TEXT("block"), Item.Block, Where, Pending, false);
			GetInt(Entry, TEXT("spell_bonus"), Item.SpellBonus, Where, Pending, false);
			// "needs" is null for items any proficient character may use; null is not a warning.
			GetName(Entry, TEXT("needs"), Item.Needs, Where, Pending, false);
			GetFloat(Entry, TEXT("torch_seconds"), Item.TorchSeconds, Where, Pending, false);
			GetName(Entry, TEXT("effect"), Item.Effect, Where, Pending, false);
			GetInt(Entry, TEXT("amount"), Item.Amount, Where, Pending, false);

			if (Item.Id.IsNone())
			{
				Pending.Add(TEXT("items.json entry with no id (skipped)"));
				continue;
			}
			if (ItemIndex.Contains(Item.Id))
			{
				Pending.Add(FString::Printf(TEXT("items.json duplicate id %s (skipped)"), *IdText));
				continue;
			}
			ItemIndex.Add(Item.Id, ItemList.Add(Item));
		}
		Flush();
	}

	// ---- spells.json --------------------------------------------------------------------------
	TSharedPtr<FJsonObject> SpellsRoot;
	if (LoadJson(TEXT("spells.json"), SpellsRoot))
	{
		for (const TSharedPtr<FJsonValue>& Value : GetArray(SpellsRoot, TEXT("spells"), TEXT("spells.json"), Pending))
		{
			const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
			if (!Value.IsValid() || !Value->TryGetObject(EntryPtr) || !EntryPtr || !EntryPtr->IsValid())
			{
				Pending.Add(TEXT("spells.json has an entry that is not an object (skipped)"));
				continue;
			}
			const TSharedPtr<FJsonObject>& Entry = *EntryPtr;

			FDDSpell Spell;
			FString IdText;
			GetString(Entry, TEXT("id"), IdText, TEXT("spells.json"), Pending);
			Spell.Id = FName(*IdText);
			const FString Where = FString::Printf(TEXT("spells.json %s"), *IdText);
			GetString(Entry, TEXT("name"), Spell.Name, Where, Pending, false);
				GetName(Entry, TEXT("kind"), Spell.Kind, Where, Pending);
			GetInt(Entry, TEXT("mana"), Spell.Mana, Where, Pending, false);
			GetFloat(Entry, TEXT("cast_s"), Spell.CastSeconds, Where, Pending, false);
			GetFloat(Entry, TEXT("cooldown_s"), Spell.CooldownSeconds, Where, Pending, false);
			GetInt(Entry, TEXT("dmg_min"), Spell.DmgMin, Where, Pending, false);
			GetInt(Entry, TEXT("dmg_max"), Spell.DmgMax, Where, Pending, false);
			GetInt(Entry, TEXT("heal_min"), Spell.HealMin, Where, Pending, false);
			GetInt(Entry, TEXT("heal_max"), Spell.HealMax, Where, Pending, false);
			GetName(Entry, TEXT("stat"), Spell.Stat, Where, Pending, false);
			GetInt(Entry, TEXT("slow_pct"), Spell.SlowPct, Where, Pending, false);
			GetFloat(Entry, TEXT("slow_s"), Spell.SlowSeconds, Where, Pending, false);
			GetInt(Entry, TEXT("range_cm"), Spell.RangeCm, Where, Pending, false);
			GetInt(Entry, TEXT("speed_cms"), Spell.SpeedCms, Where, Pending, false);
			GetName(Entry, TEXT("effect"), Spell.Effect, Where, Pending, false);
			GetInt(Entry, TEXT("open_base_pct"), Spell.OpenBasePct, Where, Pending, false);
			GetInt(Entry, TEXT("open_per_int_mod"), Spell.OpenPerIntMod, Where, Pending, false);
			Spell.Start = GetNameArray(Entry, TEXT("start"), Where, Pending, false);
			// "learn" is an object: class id -> level at which the class gets the spell.
			if (TSharedPtr<FJsonObject> LearnRoot = GetObject(Entry, TEXT("learn"), Where, Pending, false))
			{
				for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : LearnRoot->Values)
				{
					double Level = 1.0;
					if (Pair.Value.IsValid() && Pair.Value->TryGetNumber(Level))
					{
						FDDLearn Learn;
						Learn.ClassId = FName(*Pair.Key);
						Learn.Level = static_cast<int32>(Level);
						Spell.Learn.Add(Learn);
					}
				}
			}
			if (Spell.Id.IsNone())
			{
				Pending.Add(TEXT("spells.json entry with no id (skipped)"));
				continue;
			}
			Spells.Add(Spell.Id, Spell);
		}
		Flush();
	}

	// ---- monsters.json ------------------------------------------------------------------------
	TSharedPtr<FJsonObject> MonstersRoot;
	if (LoadJson(TEXT("monsters.json"), MonstersRoot))
	{
		for (const TSharedPtr<FJsonValue>& Value : GetArray(MonstersRoot, TEXT("monsters"), TEXT("monsters.json"), Pending))
		{
			const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
			if (!Value.IsValid() || !Value->TryGetObject(EntryPtr) || !EntryPtr || !EntryPtr->IsValid())
			{
				Pending.Add(TEXT("monsters.json has an entry that is not an object (skipped)"));
				continue;
			}
			const TSharedPtr<FJsonObject>& Entry = *EntryPtr;

			FDDMonster Mon;
			FString IdText;
			GetString(Entry, TEXT("id"), IdText, TEXT("monsters.json"), Pending);
			Mon.Id = FName(*IdText);
			const FString Where = FString::Printf(TEXT("monsters.json %s"), *IdText);
			GetInt(Entry, TEXT("hp"), Mon.Hp, Where, Pending);
				// rules-2: hp_r2 replaces hp when present (bandit_boss 45 for 60).
				if (Entry->HasField(TEXT("hp_r2")))
				{
					GetInt(Entry, TEXT("hp_r2"), Mon.Hp, Where, Pending);
				}
				GetInt(Entry, TEXT("con"), Mon.Con, Where, Pending, false);
				GetInt(Entry, TEXT("wis"), Mon.Wis, Where, Pending, false);
			GetInt(Entry, TEXT("dmg_min"), Mon.DmgMin, Where, Pending);
			GetInt(Entry, TEXT("dmg_max"), Mon.DmgMax, Where, Pending);
			GetFloat(Entry, TEXT("attack_s"), Mon.AttackSeconds, Where, Pending, false);
			GetInt(Entry, TEXT("reach_cm"), Mon.ReachCm, Where, Pending, false);
			GetInt(Entry, TEXT("walk_cms"), Mon.WalkCms, Where, Pending, false);
			GetInt(Entry, TEXT("armor"), Mon.Armor, Where, Pending, false);
			GetInt(Entry, TEXT("str"), Mon.Str, Where, Pending, false);
			GetInt(Entry, TEXT("dex"), Mon.Dex, Where, Pending, false);
			GetInt(Entry, TEXT("sight_cm"), Mon.SightCm, Where, Pending, false);
			FString MoodText;
			GetString(Entry, TEXT("mood"), MoodText, Where, Pending, false);
			Mon.Mood = MoodFromName(MoodText);
			GetInt(Entry, TEXT("xp"), Mon.Xp, Where, Pending, false);

			// T008 afflictions (monsters.json "afflict"): kind stun or poison, with percent chances and seconds.
			if (TSharedPtr<FJsonObject> Aff = GetObject(Entry, TEXT("afflict"), Where, Pending, false))
			{
				FString AffKind;
				GetString(Aff, TEXT("kind"), AffKind, Where, Pending, false);
				Mon.AfflictKind = FName(*AffKind);
				GetInt(Aff, TEXT("base_pct"), Mon.AfflictBasePct, Where, Pending, false);
				GetInt(Aff, TEXT("min_pct"), Mon.AfflictMinPct, Where, Pending, false);
				GetInt(Aff, TEXT("max_pct"), Mon.AfflictMaxPct, Where, Pending, false);
				double AffS = 0.0;
				if (Aff->TryGetNumberField(TEXT("seconds"), AffS)) Mon.AfflictSeconds = (float)AffS;
			}

			// Drops: gold and item chances, and the weighted item list ("w" is the weight).
			if (TSharedPtr<FJsonObject> Drops = GetObject(Entry, TEXT("drops"), Where, Pending, false))
			{
				GetInt(Drops, TEXT("gold_pct"), Mon.GoldPct, Where, Pending, false);
				GetInt(Drops, TEXT("gold_min"), Mon.GoldMin, Where, Pending, false);
				GetInt(Drops, TEXT("gold_max"), Mon.GoldMax, Where, Pending, false);
				GetInt(Drops, TEXT("item_pct"), Mon.ItemPct, Where, Pending, false);
				for (const TSharedPtr<FJsonValue>& DropValue : GetArray(Drops, TEXT("items"), Where, Pending, false))
				{
					const TSharedPtr<FJsonObject>* DropPtr = nullptr;
					if (DropValue.IsValid() && DropValue->TryGetObject(DropPtr) && DropPtr && DropPtr->IsValid())
					{
						FDDWeighted Weighted;
						Weighted.Weight = 1;
						GetName(*DropPtr, TEXT("id"), Weighted.Id, Where, Pending);
						GetInt(*DropPtr, TEXT("w"), Weighted.Weight, Where, Pending, false);
						Mon.Items.Add(Weighted);
					}
				}
			}
			if (Mon.Id.IsNone())
			{
				Pending.Add(TEXT("monsters.json entry with no id (skipped)"));
				continue;
			}
			Monsters.Add(Mon.Id, Mon);
		}
		Flush();
	}

	// ---- words.json ---------------------------------------------------------------------------
	// Sections are objects keyed by id; each entry is an object with "line" and "name", or a plain string.
	// Keys: "<section>.<id>" -> line, "<section>.<id>.name" -> name. The "lines" object: its own key -> text.
	TSharedPtr<FJsonObject> WordsRoot;
	if (LoadJson(TEXT("words.json"), WordsRoot))
	{
		const TCHAR* Sections[] = { TEXT("items"), TEXT("spells"), TEXT("monsters"), TEXT("stats"), TEXT("classes"), TEXT("alignments"), TEXT("traps"), TEXT("hidden") };
		for (const TCHAR* Section : Sections)
		{
			const TSharedPtr<FJsonObject> SectionObj = GetObject(WordsRoot, Section, TEXT("words.json"), Pending, false);
			if (!SectionObj.IsValid())
			{
				continue;
			}
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : SectionObj->Values)
			{
				const FString Key = FString::Printf(TEXT("%s.%s"), Section, *Pair.Key);
				FString Text;
				const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
				if (Pair.Value.IsValid() && Pair.Value->TryGetString(Text))
				{
					WordMap.Add(FName(*Key), Text);
				}
				else if (Pair.Value.IsValid() && Pair.Value->TryGetObject(EntryPtr) && EntryPtr && EntryPtr->IsValid())
				{
					FString Line;
					if (GetString(*EntryPtr, TEXT("line"), Line, Key, Pending, false))
					{
						WordMap.Add(FName(*Key), Line);
					}
					FString Name;
					if (GetString(*EntryPtr, TEXT("name"), Name, Key, Pending, false))
					{
						WordMap.Add(FName(*(Key + TEXT(".name"))), Name);
					}
				}
			}
		}
		if (TSharedPtr<FJsonObject> Lines = GetObject(WordsRoot, TEXT("lines"), TEXT("words.json"), Pending, false))
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : Lines->Values)
			{
				FString Text;
				if (Pair.Value.IsValid() && Pair.Value->TryGetString(Text))
				{
					WordMap.Add(FName(*Pair.Key), Text);
				}
			}
		}
		Flush();
	}

	// ---- looks.json ---------------------------------------------------------------------------
	// Looks are FDDLook entries. Gender: "male" -> "m", "female" -> "f", anything else (or none) -> "any".
	// Colour lists become looks too: Part skin_tone / hair_colour / cloth_colour, Id skin_1 ..., Name = the hex colour.
	TSharedPtr<FJsonObject> LooksRoot;
	if (LoadJson(TEXT("looks.json"), LooksRoot))
	{
		// Bodies: the body ids the look has files for (a body's own id; for other parts, the keys of "files").
		auto AddLook = [this](const TCHAR* Part, const FString& Id, const FString& Gender, const FString& Name, const TArray<FName>& Bodies)
		{
			if (Id.IsEmpty() || LookIndex.Contains(FName(*Id)))
			{
				Warn(FString::Printf(TEXT("looks.json: %s look %s empty or repeated (skipped)"), Part, *Id));
				return;
			}
			FDDLook Look;
			Look.Id = FName(*Id);
			Look.Part = FName(Part);
			Look.Gender = FName(*Gender);
			Look.Name = Name;
			Look.FileBodies = Bodies;
			LookList.Add(Look);
			LookIndex.Add(Look.Id, Look);
		};

		// Bodies, faces, hair, beards and clothes: an array of entries with id, name_shown and optional gender.
		auto AddList = [&](const TCHAR* Section, const TCHAR* Part)
		{
			for (const TSharedPtr<FJsonValue>& Value : GetArray(LooksRoot, Section, TEXT("looks.json"), Pending))
			{
				const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
				if (!Value.IsValid() || !Value->TryGetObject(EntryPtr) || !EntryPtr || !EntryPtr->IsValid())
				{
					Pending.Add(FString::Printf(TEXT("looks.json %s has an entry that is not an object (skipped)"), Section));
					continue;
				}
				const TSharedPtr<FJsonObject>& Entry = *EntryPtr;
				FString Id;
				FString Shown;
				FString Sex;
				GetString(Entry, TEXT("id"), Id, FString(Section), Pending);
				GetString(Entry, TEXT("name_shown"), Shown, FString(Section), Pending, false);
				GetString(Entry, TEXT("gender"), Sex, FString(Section), Pending, false);
				const FString Gender = Sex == TEXT("male") ? TEXT("m") : (Sex == TEXT("female") ? TEXT("f") : TEXT("any"));
				// The body ids this part has files for: a body is its own body; other parts list the body ids in "files".
					TArray<FName> Bodies;
					if (FCString::Strcmp(Section, TEXT("bodies")) == 0)
					{
						Bodies.Add(FName(*Id));
					}
					else
					{
						const TSharedPtr<FJsonObject>* Files = nullptr;
						if (Entry->TryGetObjectField(TEXT("files"), Files) && Files && Files->IsValid())
						{
							for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*Files)->Values)
							{
								Bodies.Add(FName(*Pair.Key));
							}
						}
					}
					AddLook(Part, Id, Gender, Shown.IsEmpty() ? Id : Shown, Bodies);
					// A body may name its own folder (race bodies live in /Game/T008/<race>); others use the default.
					FString BodyDir;
					if (FCString::Strcmp(Section, TEXT("bodies")) == 0 && Entry->TryGetStringField(TEXT("folder"), BodyDir) && !BodyDir.IsEmpty())
					{
						BodyFolders.Add(FName(*Id), BodyDir);
					}
			}
		};
		AddList(TEXT("bodies"), TEXT("body"));
		AddList(TEXT("faces"), TEXT("face"));
		AddList(TEXT("hair"), TEXT("hair"));
		AddList(TEXT("beards"), TEXT("beard"));
		AddList(TEXT("clothes"), TEXT("cloth"));

		// Colour lists: {section: {list key: [hex, ...]}}.
		// A "#RRGGBB" colour (the # is optional) to an opaque FColor; false if it is not six hex digits.
		auto ParseHex = [](FString Hex, FColor& Out) -> bool
		{
			Hex.RemoveFromStart(TEXT("#"));
			if (Hex.Len() != 6)
			{
				return false;
			}
			for (const TCHAR C : Hex)
			{
				if (!FChar::IsHexDigit(C))
				{
					return false;
				}
			}
			const uint32 V = FParse::HexNumber(*Hex);
			Out = FColor((V >> 16) & 0xFF, (V >> 8) & 0xFF, V & 0xFF, 0xFF);
			return true;
		};

		// Each colour is also added to Out (its index + 1 is the look's number); Base receives the section's base_hex.
		auto AddColours = [&](const TCHAR* Section, const TCHAR* ListKey, const TCHAR* Part, const TCHAR* IdPrefix, TArray<FColor>& Out, FColor* Base)
		{
			const TSharedPtr<FJsonObject> Obj = GetObject(LooksRoot, Section, TEXT("looks.json"), Pending);
				FString BaseHex;
				if (Base && GetString(Obj, TEXT("base_hex"), BaseHex, FString(Section), Pending, false) && !ParseHex(BaseHex, *Base))
				{
					Warn(FString::Printf(TEXT("looks.json: %s base_hex %s is not #RRGGBB (default kept)"), Section, *BaseHex));
				}
			int32 Index = 0;
			for (const TSharedPtr<FJsonValue>& Value : GetArray(Obj, ListKey, FString(Section), Pending))
			{
				FString Hex;
				if (Value.IsValid() && Value->TryGetString(Hex))
				{
					++Index;
					FColor Colour(255, 255, 255);
						if (!ParseHex(Hex, Colour))
						{
							Warn(FString::Printf(TEXT("looks.json: %s colour %s is not #RRGGBB (white used)"), Section, *Hex));
						}
						Out.Add(Colour);
						AddLook(Part, FString::Printf(TEXT("%s_%d"), IdPrefix, Index), TEXT("any"), Hex, TArray<FName>());
				}
			}
		};
		AddColours(TEXT("skin_tones"), TEXT("tones"), TEXT("skin_tone"), TEXT("skin"), SkinToneList, &SkinBaseColour);
		AddColours(TEXT("hair_colours"), TEXT("colours"), TEXT("hair_colour"), TEXT("hairc"), HairColourList, &HairBaseColour);
		AddColours(TEXT("cloth_colours"), TEXT("colours"), TEXT("cloth_colour"), TEXT("clothc"), ClothColourList, nullptr);
		Flush();
	}

	// ---- shop_stock.json ----------------------------------------------------------------------
	// Each line: id, price, and optional qty. The file's qty is used when present (see ISSUES: torch_dark is 12 in the file);
	// otherwise the quantity comes from the price rule (StockQuantity).
	TSharedPtr<FJsonObject> ShopRoot;
	if (LoadJson(TEXT("shop_stock.json"), ShopRoot))
	{
		for (const TSharedPtr<FJsonValue>& Value : GetArray(ShopRoot, TEXT("stock"), TEXT("shop_stock.json"), Pending))
		{
			const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
			if (!Value.IsValid() || !Value->TryGetObject(EntryPtr) || !EntryPtr || !EntryPtr->IsValid())
			{
				Pending.Add(TEXT("shop_stock.json stock has an entry that is not an object (skipped)"));
				continue;
			}
			FDDStockLine Line;
			int32 FileQty = -1;
			GetName(*EntryPtr, TEXT("id"), Line.Id, TEXT("shop_stock.json stock"), Pending);
			GetInt(*EntryPtr, TEXT("price"), Line.Price, TEXT("shop_stock.json stock"), Pending);
			GetInt(*EntryPtr, TEXT("qty"), FileQty, TEXT("shop_stock.json stock"), Pending, false);
			Line.Qty = FileQty >= 0 ? FileQty : StockQuantity(Line.Price);
			if (Line.Id.IsNone())
			{
				continue;
			}
			StockList.Add(Line);
		}
		Flush();
	}

	// ---- hidden.json --------------------------------------------------------------------------
	// Position is "pos" [x, y, z]. Contents is {gold} or {item}; reach_cell is not used by the rules.
	auto ReadVector = [&](const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, FVector& Out, const FString& Where)
	{
		Out = FVector::ZeroVector;
		int32 Index = 0;
		for (const TSharedPtr<FJsonValue>& Value : GetArray(Obj, Key, Where, Pending))
		{
			double Number = 0.0;
			if (Index < 3 && Value.IsValid() && Value->TryGetNumber(Number))
			{
				Out[Index] = Number;
			}
			++Index;
		}
		if (Index != 3)
		{
			Pending.Add(FString::Printf(TEXT("%s: %s should hold 3 numbers (position left at 0,0,0)"), *Where, Key));
		}
	};

	TSharedPtr<FJsonObject> HiddenRoot;
	if (LoadJson(TEXT("hidden.json"), HiddenRoot))
	{
		for (const TSharedPtr<FJsonValue>& Value : GetArray(HiddenRoot, TEXT("hidden"), TEXT("hidden.json"), Pending))
		{
			const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
			if (!Value.IsValid() || !Value->TryGetObject(EntryPtr) || !EntryPtr || !EntryPtr->IsValid())
			{
				Pending.Add(TEXT("hidden.json hidden has an entry that is not an object (skipped)"));
				continue;
			}
			const TSharedPtr<FJsonObject>& Entry = *EntryPtr;
			FDDHiddenSpot Spot;
			GetString(Entry, TEXT("id"), Spot.Id, TEXT("hidden.json hidden"), Pending);
			GetName(Entry, TEXT("kind"), Spot.Kind, TEXT("hidden.json hidden"), Pending);
			ReadVector(Entry, TEXT("pos"), Spot.Position, TEXT("hidden.json hidden"));
			GetFloat(Entry, TEXT("yaw"), Spot.Yaw, TEXT("hidden.json hidden"), Pending, false);
			if (TSharedPtr<FJsonObject> Contents = GetObject(Entry, TEXT("contents"), TEXT("hidden.json hidden"), Pending, false))
			{
				GetInt(Contents, TEXT("gold"), Spot.Gold, TEXT("hidden.json contents"), Pending, false);
				GetName(Contents, TEXT("item"), Spot.Item, TEXT("hidden.json contents"), Pending, false);
			}
			GetInt(Entry, TEXT("difficulty"), Spot.Difficulty, TEXT("hidden.json hidden"), Pending, false);
			GetString(Entry, TEXT("found_line"), Spot.FoundLine, TEXT("hidden.json hidden"), Pending, false);
			if (Spot.Id.IsEmpty())
			{
				continue;
			}
			HiddenList.Add(Spot);
		}
		Flush();
	}

	// ---- traps.json ---------------------------------------------------------------------------
	// Each trap: id, type, pos [x, y, z], yaw, and difficulty {notice, disarm, resist} (all default 1).
	TSharedPtr<FJsonObject> TrapRoot;
	if (LoadJson(TEXT("traps.json"), TrapRoot))
	{
		for (const TSharedPtr<FJsonValue>& Value : GetArray(TrapRoot, TEXT("traps"), TEXT("traps.json"), Pending))
		{
			const TSharedPtr<FJsonObject>* EntryPtr = nullptr;
			if (!Value.IsValid() || !Value->TryGetObject(EntryPtr) || !EntryPtr || !EntryPtr->IsValid())
			{
				Pending.Add(TEXT("traps.json traps has an entry that is not an object (skipped)"));
				continue;
			}
			const TSharedPtr<FJsonObject>& Entry = *EntryPtr;
			FDDTrapSpot Spot;
			GetString(Entry, TEXT("id"), Spot.Id, TEXT("traps.json traps"), Pending);
			GetName(Entry, TEXT("type"), Spot.Type, TEXT("traps.json traps"), Pending);
			ReadVector(Entry, TEXT("pos"), Spot.Position, TEXT("traps.json traps"));
			if (TSharedPtr<FJsonObject> Diff = GetObject(Entry, TEXT("difficulty"), TEXT("traps.json traps"), Pending, false))
			{
				// notice_r2 (rules-2, PROPOSAL) replaces notice when present; the old key stays as the fallback.
				GetInt(Diff, TEXT("notice"), Spot.NoticeDifficulty, TEXT("traps.json difficulty"), Pending, false);
				if (Diff->HasField(TEXT("notice_r2")))
				{
					GetInt(Diff, TEXT("notice_r2"), Spot.NoticeDifficulty, TEXT("traps.json difficulty"), Pending, false);
				}
				GetInt(Diff, TEXT("disarm"), Spot.DisarmDifficulty, TEXT("traps.json difficulty"), Pending, false);
				GetInt(Diff, TEXT("resist"), Spot.ResistDifficulty, TEXT("traps.json difficulty"), Pending, false);
			}
			// T008: damage per kind (rolls x sides), per-hit resist, and the pit's drop distance.
			if (TSharedPtr<FJsonObject> Dmg = GetObject(Entry, TEXT("damage"), TEXT("traps.json traps"), Pending, false))
			{
				GetInt(Dmg, TEXT("rolls"), Spot.DamageRolls, TEXT("traps.json damage"), Pending, false);
				GetInt(Dmg, TEXT("sides"), Spot.DamageSides, TEXT("traps.json damage"), Pending, false);
			}
			GetBool(Entry, TEXT("resist_each_hit"), Spot.bResistEachHit, TEXT("traps.json traps"), Pending, false);
			GetFloat(Entry, TEXT("drop_cm"), Spot.DropCm, TEXT("traps.json traps"), Pending, false);
			// T008 afflictions (traps.json "afflict"): kind stun (pit) or poison (dart volley).
			if (TSharedPtr<FJsonObject> Aff = GetObject(Entry, TEXT("afflict"), TEXT("traps.json traps"), Pending, false))
			{
				FString AffKind;
				GetString(Aff, TEXT("kind"), AffKind, TEXT("traps.json afflict"), Pending, false);
				Spot.AfflictKind = FName(*AffKind);
				GetInt(Aff, TEXT("base_pct"), Spot.AfflictBasePct, TEXT("traps.json afflict"), Pending, false);
				GetInt(Aff, TEXT("min_pct"), Spot.AfflictMinPct, TEXT("traps.json afflict"), Pending, false);
				GetInt(Aff, TEXT("max_pct"), Spot.AfflictMaxPct, TEXT("traps.json afflict"), Pending, false);
				double AffS = 0.0;
				if (Aff->TryGetNumberField(TEXT("seconds"), AffS)) Spot.AfflictSeconds = (float)AffS;
				GetBool(Aff, TEXT("per_hit"), Spot.bAfflictPerHit, TEXT("traps.json afflict"), Pending, false);
				GetBool(Aff, TEXT("no_con_roll"), Spot.bAfflictNoConRoll, TEXT("traps.json afflict"), Pending, false);
			}
			if (Spot.Id.IsEmpty())
			{
				continue;
			}
			TrapList.Add(Spot);
		}
		Flush();
	}

	// ---- torch burn time ----------------------------------------------------------------------
	// A torch (an item with torch_seconds > 0) starts with its own full burn time, in the pack and in the starting gear.
	auto FixTorch = [this](FDDItemStack& Stack)
	{
		if (Stack.IsEmpty())
		{
			return;
		}
		if (const int32* Index = ItemIndex.Find(Stack.Id))
		{
			if (ItemList[*Index].TorchSeconds > 0.f)
			{
				Stack.Seconds = ItemList[*Index].TorchSeconds;
			}
		}
	};
	for (FDDItemStack& Stack : StartPackList)
	{
		FixTorch(Stack);
	}
	for (TPair<FName, FDDEquipment>& Pair : GearMap)
	{
		FixTorch(Pair.Value.Weapon);
		FixTorch(Pair.Value.Shield);
		FixTorch(Pair.Value.Helmet);
		FixTorch(Pair.Value.Armor);
	}

	// Loaded: Get() must not read every file again. Set last, after every list is filled.
	bLoaded = true;
}

// ---- lookups --------------------------------------------------------------------------------

const FDDClass* FDDRules::FindClass(FName ClassId) const
{
	return Classes.Find(ClassId);
}

bool FDDRules::CanTakeClass(FName ClassId, const FDDStats& Stats, EDDAlign Alignment) const
{
	const FDDClass* Cls = FindClass(ClassId);
	if (!Cls)
	{
		return false;
	}
	if (!Cls->Align.Contains(Alignment))
	{
		return false;
	}
	if (Cls->ReqStat != NAME_None && Stats.Get(Cls->ReqStat) < Cls->ReqMin)
	{
		return false;
	}
	return true;
}

bool FDDRules::IsProficient(FName ClassId, FName ItemId) const
{
	const FDDClass* Cls = FindClass(ClassId);
	return Cls && Cls->Proficient.Contains(ItemId);
}

const FDDRace* FDDRules::FindRace(FName RaceId) const
{
	for (const FDDRace& Race : RaceList)
	{
		if (Race.Id == RaceId)
		{
			return &Race;
		}
	}
	return nullptr;
}

FDDRace FDDRules::Race(FName RaceId) const
{
	if (const FDDRace* Found = FindRace(RaceId))
	{
		return *Found;
	}
	// Unknown race: the human numbers from the tuning block (rules.json stats.human), with the human classes.
	FDDRace Human;
	Human.Id = TEXT("human");
	Human.StartMin = T.HumanStartMin;
	Human.StartMax = T.HumanStartMax;
	Human.FinalMax = T.HumanFinalMax;
	Human.Classes = { TEXT("warrior"), TEXT("thief"), TEXT("mage") };
	return Human;
}

bool FDDRules::RaceTakesClass(FName RaceId, FName ClassId) const
{
	const FDDRace* Found = FindRace(RaceId);
	return Found && Found->Classes.Contains(ClassId);
}

bool FDDRules::PointBuyLegal(const FDDStats& Stats, FName RaceId, int32& OutSpent) const
{
	const FDDRace R = Race(RaceId);
	OutSpent = 0;
	bool bLegal = true;
	for (const FName& Key : T.StatKeys)
	{
		const int32 Value = Stats.Get(Key);
		if (Value < R.StartMin || Value > R.StartMax)
		{
			bLegal = false;
		}
		OutSpent += (Value - R.StartMin) * T.BuyCostPerPoint;
	}
	return bLegal && OutSpent <= T.CreationPoints;
}

const FDDItem* FDDRules::FindItem(FName ItemId) const
{
	const int32* Index = ItemIndex.Find(ItemId);
	return Index ? &ItemList[*Index] : nullptr;
}

bool FDDRules::IsTorch(FName ItemId) const
{
	const FDDItem* Item = FindItem(ItemId);
	return Item && Item->TorchSeconds > 0.f;
}

const FDDSpell* FDDRules::FindSpell(FName SpellId) const
{
	return Spells.Find(SpellId);
}

const FDDMonster* FDDRules::FindMonster(FName MonsterId) const
{
	return Monsters.Find(MonsterId);
}

const FDDLook* FDDRules::FindLook(FName LookId) const
{
	return LookIndex.Find(LookId);
}

// A part fits a body when looks.json has a file for that part on that body. The only limit on a
// look is its files: for example the beard exists on body_m only, so it does not fit body_f.
bool FDDRules::LookFits(FName LookId, FName Body) const
{
	const FDDLook* Look = LookIndex.Find(LookId);
	return Look != nullptr && Look->FileBodies.Contains(Body);
}

FString FDDRules::BodyFolder(FName BodyId) const
{
	if (const FString* Folder = BodyFolders.Find(BodyId))
	{
		return *Folder;
	}
	return FString(TEXT("/Game/T007/")) + BodyId.ToString();
}

// ---- words ----------------------------------------------------------------------------------

FString FDDRules::Word(FName Key) const
{
	if (const FString* Line = WordMap.Find(Key))
	{
		return *Line;
	}
	// T007 mend-4: a missing word never shows the raw code. Cut any section prefix ("hidden.x" -> "x"),
	// turn underscores into spaces and capitalise the first letter; log the gap so it can be filled in words.json.
	FString Id = Key.ToString();
	int32 Dot = INDEX_NONE;
	if (Id.FindChar(TEXT('.'), Dot))
	{
		Id = Id.RightChop(Dot + 1);
	}
	Id = Id.Replace(TEXT("_"), TEXT(" "));
	if (Id.Len() > 0)
	{
		Id = Id.Left(1).ToUpper() + Id.RightChop(1);
	}
	UE_LOG(LogTemp, Warning, TEXT("DDRules: missing word '%s' shown as '%s'; add it to words.json"), *Key.ToString(), *Id);
	return Id;
}

FString FDDRules::Word(FName Key, const TMap<FString, FString>& Blanks) const
{
	FString Out = Word(Key);
	for (const TPair<FString, FString>& Pair : Blanks)
	{
		const FString Token = FString::Printf(TEXT("{%s}"), *Pair.Key);
		Out = Out.Replace(*Token, *Pair.Value, ESearchCase::CaseSensitive);
	}
	return Out;
}

// ---- starting stock, gear and pack ----------------------------------------------------------

TArray<FDDStockLine> FDDRules::StartStock() const
{
	return StockList;
}

FDDEquipment FDDRules::StartGear(FName ClassId) const
{
	if (const FDDEquipment* Gear = GearMap.Find(ClassId))
	{
		return *Gear;
	}
	return FDDEquipment();
}

TArray<FDDItemStack> FDDRules::StartPack() const
{
	return StartPackList;
}

int32 FDDRules::XpForEvent(FName EventId) const
{
	const int32* Xp = XpEvents.Find(EventId);
	return Xp ? *Xp : 0;
}

// ---- class tables: a table has one entry per level (entry 0 is level 1); a level past the end uses the last entry ----

static int32 TableAt(const TArray<int32>& Table, int32 Level)
{
	if (Table.Num() == 0)
	{
		return 0;
	}
	return Table[FDDRules::Clamp(Level - 1, 0, Table.Num() - 1)];
}

// ---- hit, damage and armour -----------------------------------------------------------------

int32 FDDRules::HitChancePct(int32 AttackerStrMod, int32 AttackerLevel, int32 TargetDexMod, int32 TargetArmor) const
{
	const int32 Chance = T.HitBase
		+ T.HitPerAtkMod * AttackerStrMod
		+ T.HitPerLevel * (AttackerLevel - 1)
		- T.HitEvadePerDexMod * TargetDexMod
		- T.HitEvadePerArmor * TargetArmor;
	return Clamp(Chance, T.HitMin, T.HitMax);
}

int32 FDDRules::MeleeDamage(FRandomStream& Rng, int32 DmgMin, int32 DmgMax, int32 StatMod, int32 ClassBonus, int32 TargetArmor) const
{
	const int32 Damage = Roll(Rng, DmgMin, DmgMax) + StatMod + ClassBonus - FloorDiv(TargetArmor, T.ArmorDivisor);
	return FMath::Max(T.MinAfterArmor, Damage);
}

int32 FDDRules::MonsterDamage(FRandomStream& Rng, int32 DmgMin, int32 DmgMax, int32 PlayerArmor) const
{
	const int32 Damage = Roll(Rng, DmgMin, DmgMax) - FloorDiv(PlayerArmor, T.ArmorDivisor);
	return FMath::Max(T.MinAfterArmor, Damage);
}

int32 FDDRules::ArmorTotal(int32 HelmetArmor, int32 BodyArmor)
{
	return HelmetArmor + BodyArmor;
}

int32 FDDRules::BlockChancePct(int32 ShieldBlock, int32 DexMod) const
{
	return Clamp(ShieldBlock + T.BlockPerDexMod * DexMod, 0, T.BlockMaxPct);
}

int32 FDDRules::BlockedDamage(int32 Damage) const
{
	return FMath::Max(T.MinAfterArmor, FMath::FloorToInt(Damage * T.BlockDamageFactor));
}

// ---- spells ---------------------------------------------------------------------------------

int32 FDDRules::SpellHitChancePct(int32 IntMod, int32 TargetDexMod, int32 TargetArmor) const
{
	const int32 Chance = T.SpellHitBase
		+ T.SpellHitPerIntMod * IntMod
		- T.HitEvadePerDexMod * TargetDexMod
		- T.HitEvadePerArmor * TargetArmor;
	return Clamp(Chance, T.HitMin, T.HitMax);
}

int32 FDDRules::SpellDamage(FRandomStream& Rng, int32 DmgMin, int32 DmgMax, int32 StatMod, int32 ClassSpellBonus, int32 StaffBonus) const
{
	// Armour is not subtracted from spell damage (spell.ignores_armor).
	const int32 Damage = Roll(Rng, DmgMin, DmgMax) + StatMod + ClassSpellBonus + StaffBonus;
	return FMath::Max(T.MinAfterArmor, Damage);
}

// ---- hit points, mana and levels ------------------------------------------------------------

int32 FDDRules::MaxHitPoints(FName ClassId, int32 Level, int32 ConMod) const
{
	const FDDClass* Cls = FindClass(ClassId);
	const int32 Base = Cls ? TableAt(Cls->Hp, Level) : 0;
	return FMath::Max(1, Base + ConMod);
}

int32 FDDRules::MaxMana(FName ClassId, int32 Level, int32 ManaStatMod) const
{
	const FDDClass* Cls = FindClass(ClassId);
	const int32 Base = Cls ? TableAt(Cls->Mp, Level) : 0;
	return FMath::Max(0, Base + ManaStatMod);
}

int32 FDDRules::LevelForXp(int32 Xp) const
{
	// XpNeed[i] is the total XP for level i + 1.
	int32 Level = 1;
	for (int32 I = 1; I < T.XpNeed.Num() && I + 1 <= T.MaxLevel; ++I)
	{
		if (Xp >= T.XpNeed[I])
		{
			Level = I + 1;
		}
	}
	return Level;
}

int32 FDDRules::XpCap(int32 Level) const
{
	// The second level above the current one: its threshold less one point. No cap at the top level.
	if (Level >= T.MaxLevel || Level + 1 >= T.XpNeed.Num())
	{
		return -1;
	}
	return T.XpNeed[Level + 1] - 1;
}

int32 FDDRules::XpAfterGain(int32 Xp, int32 Level, int32 Gain) const
{
	const int32 Added = Xp + FMath::Max(0, Gain);
	const int32 Cap = XpCap(Level);
	if (Cap < 0 || Added <= Cap)
	{
		return Added;
	}
	// The cap never takes away XP the character already holds.
	return FMath::Max(Xp, Cap);
}

int32 FDDRules::PendingLevels(int32 Xp, int32 Level) const
{
	return FMath::Max(0, LevelForXp(Xp) - Level);
}

// ---- doors, search, traps ----------------------------------------------------------------------

int32 FDDRules::PickChancePct(int32 DexMod, int32 ClassPickBonus) const
{
	const int32 Chance = T.PickBase + T.PickPerDexMod * DexMod + T.PickPerClassBonus * ClassPickBonus;
	return Clamp(Chance, T.DoorMinPct, T.DoorMaxPct);
}

int32 FDDRules::BreakChancePct(int32 StrMod) const
{
	return Clamp(T.BreakBase + T.BreakPerStrMod * StrMod, T.DoorMinPct, T.DoorMaxPct);
}

int32 FDDRules::MagicUnlockChancePct(int32 IntMod) const
{
	return Clamp(T.MagicBase + T.MagicPerIntMod * IntMod, T.DoorMinPct, T.DoorMaxPct);
}

int32 FDDRules::SearchChancePct(int32 WisMod, int32 IntMod, int32 Level, int32 ClassSearchBonus, int32 Difficulty) const
{
	const int32 Chance = T.SearchBase
		+ T.SearchPerWisMod * WisMod
		+ T.SearchPerIntMod * IntMod
		+ T.SearchPerLevelAbove1 * (Level - 1)
		+ ClassSearchBonus
		- T.SearchDifficultyPenalty * Difficulty;
	return Clamp(Chance, T.SearchMinPct, T.SearchMaxPct);
}

int32 FDDRules::NoticeChancePct(int32 WisMod, int32 Level, int32 Difficulty) const
{
	// rules.md gives 5 per point of difficulty here; the search penalty value stands for it (no separate notice value in rules.json).
	const int32 Chance = T.NoticeBase
		+ T.NoticePerWisMod * WisMod
		+ T.NoticePerLevelAbove1 * (Level - 1)
		- T.SearchDifficultyPenalty * Difficulty;
	return Clamp(Chance, 0, T.NoticeMaxPct);
}

int32 FDDRules::TrapResistChancePct(int32 DexMod) const
{
	return Clamp(T.AvoidBase + T.AvoidPerDexMod * DexMod, T.TrapMinPct, T.TrapMaxPct);
}

int32 FDDRules::TrapDisarmChancePct(int32 DexMod) const
{
	return Clamp(T.DisarmBase + T.DisarmPerDexMod * DexMod, T.TrapMinPct, T.TrapMaxPct);
}

// ---- death, waiting and drops -----------------------------------------------------------------

int32 FDDRules::WaitDays(FRandomStream& Rng, int32 FloorNo) const
{
	// T008 sw-wait-floor: floor 1 is base + d(roll) unchanged; deeper floors scale both by growth percent per floor.
	const int32 Depth = FMath::Max(0, FloorNo - 1);
	const double Scale = FMath::Pow(1.0 + T.WaitFloorGrowthPct / 100.0, static_cast<double>(Depth));
	const int32 Base = FMath::RoundToInt(T.WaitDaysBase * Scale);
	const int32 Sides = FMath::Max(1, FMath::RoundToInt(T.WaitDaysRoll * Scale));
	return FMath::Max(1, Base + Roll(Rng, 1, Sides));
}

bool FDDRules::RollConLoss(FRandomStream& Rng) const
{
	return Percent(Rng, T.ConLossPct);
}

bool FDDRules::RollPermanentDeath(FRandomStream& Rng) const
{
	return Percent(Rng, T.PermDeathPct);
}

bool FDDRules::RollRespawn(FRandomStream& Rng) const
{
	return Percent(Rng, T.RespawnPctPerDay);
}

bool FDDRules::RollAmbush(FRandomStream& Rng) const
{
	return Percent(Rng, T.DungeonAmbushPct);
}

void FDDRules::RollDrops(FRandomStream& Rng, const FDDMonster& Monster, int32& OutGold, FName& OutItem) const
{
	RollDropsBiased(Rng, Monster, 0, OutGold, OutItem);
}

// T008 sw-gods-act-5: the one formula for a drop chance. The game's roll and the test readout both call it.
int32 FDDRules::DropChancePct(int32 BasePct, int32 BiasPts)
{
	return FMath::Clamp(BasePct + FMath::Clamp(BiasPts, -100, 100), 0, 100);
}

// T008: same draws in the same order as before; the bias only moves the two chances (PROPOSAL: gold and item chance).
void FDDRules::RollDropsBiased(FRandomStream& Rng, const FDDMonster& Monster, int32 BiasPts, int32& OutGold, FName& OutItem) const
{
	OutGold = 0;
	OutItem = NAME_None;
	if (Percent(Rng, DropChancePct(Monster.GoldPct, BiasPts)))
	{
		OutGold = Roll(Rng, Monster.GoldMin, Monster.GoldMax);
	}
	if (Percent(Rng, DropChancePct(Monster.ItemPct, BiasPts)))
	{
		OutItem = PickWeighted(Rng, Monster.Items);
	}
}

FName FDDRules::PickWeighted(FRandomStream& Rng, const TArray<FDDWeighted>& List)
{
	int32 Total = 0;
	for (const FDDWeighted& Entry : List)
	{
		Total += FMath::Max(0, Entry.Weight);
	}
	if (Total <= 0)
	{
		return NAME_None;
	}
	int32 Pick = Roll(Rng, 1, Total);
	for (const FDDWeighted& Entry : List)
	{
		const int32 Weight = FMath::Max(0, Entry.Weight);
		if (Pick <= Weight)
		{
			return Entry.Id;
		}
		Pick -= Weight;
	}
	return NAME_None;
}

// ---- shop and pack ----------------------------------------------------------------------------

int32 FDDRules::BuyPrice(FName ItemId) const
{
	const FDDItem* Item = FindItem(ItemId);
	return Item ? Item->Price : 0;
}

int32 FDDRules::SellPrice(FName ItemId) const
{
	const FDDItem* Item = FindItem(ItemId);
	if (!Item)
	{
		return 0;
	}
	if (Item->Sell > 0)
	{
		return Item->Sell;
	}
	return FMath::FloorToInt(Item->Price * T.SellRate);
}

int32 FDDRules::StockPriceAfterSale(FName ItemId) const
{
	return FMath::Min(BuyPrice(ItemId), T.SoldPriceCap);
}

// ---- charisma (rules-2, PROPOSAL). ChaMod is Mod(Charisma) of the active character. ----------

int32 FDDRules::ChaShopAdjPct(int32 ChaMod) const
{
	return Clamp(T.ChaShopPctPerMod * ChaMod, -T.ChaShopMaxPct, T.ChaShopMaxPct);
}

int32 FDDRules::BuyPriceFor(int32 Base, int32 ChaMod) const
{
	const int32 Adj = ChaShopAdjPct(ChaMod);
	// Brief T007: round to the nearest whole gold (not always up), never under 1. Shown and paid use this same number.
	if (Base <= 0)
	{
		return 0;
	}
	return FMath::Max(1, (Base * (100 - Adj) + 50) / 100);
}

int32 FDDRules::SellPriceFor(int32 Base, int32 ChaMod) const
{
	const int32 Adj = ChaShopAdjPct(ChaMod);
	// Brief T007: round to the nearest whole gold (not always down), never under 1 when there is a price.
	if (Base <= 0)
	{
		return 0;
	}
	return FMath::Max(1, (Base * (100 + Adj) + 50) / 100);
}

int32 FDDRules::TollFor(int32 BaseToll, int32 ChaMod) const
{
	const int32 Adj = Clamp(T.ChaTollPctPerMod * ChaMod, -T.ChaTollMaxPct, T.ChaTollMaxPct);
	return FMath::RoundToInt(static_cast<float>(BaseToll) * (100 - Adj) / 100.f);
}

int32 FDDRules::StockQuantity(int32 Price) const
{
	if (Price <= T.CheapPriceMax)
	{
		return T.StockQtyCheap;
	}
	if (Price <= T.MidPriceMax)
	{
		return T.StockQtyMid;
	}
	return T.StockQtyDear;
}

bool FDDRules::CanAddToPack(const TArray<FDDItemStack>& Pack, FName ItemId, int32 Count) const
{
	if (Count <= 0)
	{
		return true;
	}

	// At most three torches carried in the pack.
	if (IsTorch(ItemId))
	{
		int32 Carried = 0;
		for (const FDDItemStack& Stack : Pack)
		{
			if (!Stack.IsEmpty() && IsTorch(Stack.Id))
			{
				Carried += Stack.Count;
			}
		}
		if (Carried + Count > T.TorchCarryMax)
		{
			return false;
		}
	}

	// Fill existing stacks of this item first, then new slots; stacks hold PackStackMax each.
	const int32 StackMax = FMath::Max(1, T.PackStackMax);
	int32 Remaining = Count;
	int32 UsedSlots = 0;
	for (const FDDItemStack& Stack : Pack)
	{
		if (Stack.IsEmpty())
		{
			continue;
		}
		++UsedSlots;
		if (Stack.Id == ItemId && Stack.Count < StackMax)
		{
			Remaining -= FMath::Min(Remaining, StackMax - Stack.Count);
		}
	}
	if (Remaining <= 0)
	{
		return true;
	}

	const int32 FreeSlots = T.PackSlots - UsedSlots;
	const int32 NeededSlots = (Remaining + StackMax - 1) / StackMax;
	return FreeSlots > 0 && NeededSlots <= FreeSlots;
}

