// T007 watchers: the daily assessment of the watchers, and Hobb Teague's talk and walk-past count.
// Version 0.1 | task T007 | author development-software-engineer (sub-brief T007-sw-hobb)
// Status: written, NOT BUILT, NOT TESTED. Evidence: STATIC.
// Inputs read: work/T007/briefs/T007-sw-hobb.md; work/T007/design/watchers.md (v0.1, PROPOSAL);
//   Data/watchers.json; Data/hobb_lines.json (PROPOSAL); work/T007/plan.md; DDGameStore.h; DDGameTypes.h (FDDDeed).
// This file is one of the parts in work/T007/parts_in/. It needs the lines in work/T007/parts_in/JOIN_hobb.md
// (FDDWatcherState, the save and load lines, the store members) before it compiles.
// The score is never shown to the player. The reason string is for the log only.
// The stand-in mind is TEMPORARY, for testing only. The Anthropic mind is an empty slot (not set up).
#pragma once

#include "CoreMinimal.h"
#include "Dom/JsonValue.h"
#include "DDGameTypes.h"

class UWorld;

// The five stages of the GDD, in even bands of 20: 0-19 hostile, 20-39 threatening, 40-59 neutral,
// 60-79 friendly, 80-100 allied. 0 = hostile ... 4 = allied.
namespace DDWatcherBand
{
	constexpr int32 Hostile = 0;
	constexpr int32 Threatening = 1;
	constexpr int32 Neutral = 2;
	constexpr int32 Friendly = 3;
	constexpr int32 Allied = 4;
}

// One deed rule of a watcher, from watchers.json "deeds".
struct FDDWatcherDeedRule
{
	FName Id;
	int32 Points = 0;          // points per counted unit
	FString Per;               // "count", "day" or "days_since_greet"
	int32 EveryDays = 1;       // days_since_greet only: one unit per this many days without a greeting
	int32 MaxPerNight = 1;     // most units that count in one daily update
};

// One watcher, from watchers.json "watchers".
struct FDDWatcherConfig
{
	FName Id;
	FString Name;
	FString Profile;
	FName TownPlacementId;
	int32 StartScore = 45;
	int32 ScoreMin = 0;
	int32 ScoreMax = 100;
	int32 MaxMovePerNight = 15;
	FString LinkedNpc;              // gods only: the person whose standing they follow
	TArray<FDDWatcherDeedRule> Deeds;
	TArray<FName> GiftItems;        // T008 gods only: items a give_item gift may pick (watchers.json "gift", PROPOSAL)
	TArray<FName> GiftMonsters;     // T008 gods only: creature kinds a gift may be placed on
	FName BoostStat;                // T008 gods only: the stat key a stat_bonus act moves (watchers.json "boost_stat")
};

// What the mind is asked, for one watcher, for one day.
struct FDDWatcherRequest
{
	FString Entity;                 // the watcher id, "hobb"
	int32 Day = 0;                  // the day the update is for (the day after the advance)
	FString Profile;
	int32 YesterdayScore = 0;
	int32 YesterdayDay = 0;
	TArray<FDDDeed> TodaysDeeds;    // Count = units since the last accepted update (a delta, not a total)
	int32 DaysSinceGreet = 0;
	int32 DaysAdvanced = 1;         // T008 sw-wait-floor: length of this advance (a Wait's whole length, or one rest day)
};

// What the mind answers. bOk false means no usable answer: not set up, failed, or a bad shape.
struct FDDWatcherAnswer
{
	bool bOk = false;
	FString Entity;
	int32 Day = 0;
	int32 Score = 0;
	FString Reason;                 // at most 120 characters; logged only
	FString Choice;                 // warm | neutral | cool | wary
	FString Source;                 // "stand_in" or "anthropic"
	FString Error;
};

// The interface every mind answers through. A mind calls OnDone exactly once.
class IDDWatcherMind
{
public:
	virtual ~IDDWatcherMind() = default;
	virtual FString Name() const = 0;
	// Answers through OnDone. The stand-in calls it at once. A real mind may call it later (see the note in DDWatchers.cpp).
	virtual void Assess(const FDDWatcherRequest& Request, TFunction<void(FDDWatcherAnswer)> OnDone) = 0;
};

// TEMPORARY stand-in mind: applies the written rule (watchers.json "stand_in"). For testing only.
class FDDStandInMind : public IDDWatcherMind
{
public:
	virtual FString Name() const override;
	virtual void Assess(const FDDWatcherRequest& Request, TFunction<void(FDDWatcherAnswer)> OnDone) override;
};

// The slot for the real model. NOT SET UP: it answers "not set up" at once, so the stand-in answers.
// When set up: the key comes from the environment variable DD_ANTHROPIC_API_KEY, is never written to a file,
// never logged and never saved. The model, server and five-model fallback ladder are to be added here by the user.
class FDDAnthropicMind : public IDDWatcherMind
{
public:
	virtual FString Name() const override;
	virtual void Assess(const FDDWatcherRequest& Request, TFunction<void(FDDWatcherAnswer)> OnDone) override;
};

// The steps of Hobb's talk. The store member HobbStep() carries each one out.
enum class EDDHobbStep : uint8
{
	Greet,      // greeted:hobb, once a day; also starts the talk (the morning line comes first after a band change)
	GiveCoin,   // gave:coin, once a day, one coin (the store takes 1 gold)
	Refuse,     // refused:coin, once a day
	Rumour,     // no deed; the rumour tier follows the band
	Farewell    // no deed
};

// Walk-past count: nearer than 3 m to Hobb, then gone again without a word = passed:hobb.
// The store holds one of these and feeds it the distance every tick (see JOIN_hobb.md).
struct FDDWalkPast
{
	static constexpr float RadiusCm = 300.f;
	bool bNear = false;
	bool bTalked = false;

	// Call every tick with the distance to Hobb in cm. True on the one tick the adventurer leaves
	// the 3 m circle having not talked since entering it.
	bool Update(float DistanceCm);
	// Call when Hobb's talk starts while the adventurer is near.
	void MarkTalked() { bTalked = true; }
};

namespace DDWatchers
{
	// Reads watchers.json and watcher_lines.json, once per session. False with OutError when a file cannot be read.
	bool LoadConfig(FString& OutError);
	// The watcher's rules, or null when it is not in watchers.json.
	const FDDWatcherConfig* FindWatcher(FName Id);
	// The band (0-4) for a score, after the score is clamped to 0-100.
	int32 BandOf(int32 Score);
	// The band key used in watcher_lines.json (hobb_bands, greeting_by_stage): "hostile", "threatening", "neutral", "friendly" or "allied".
	FString BandKey(int32 Band);
	// The choice word for a band: wary, cool, neutral, warm, warm.
	FString ChoiceOf(int32 Band);
	// The state of a watcher on a character, or null.
	FDDWatcherState* FindState(FDDCharacter& Hero, FName WatcherId);
	// The state of a watcher on a character; made on first sight (score = start, LastDay = GreetDay = Day, empty
	// snapshot: deeds done before the first judgment still count at it).
	FDDWatcherState& EnsureState(FDDCharacter& Hero, const FDDWatcherConfig& Config, int32 Day);
	// Runs the daily update for every watcher of the active character, for the given day. Runs once per day
	// advance: a watcher already updated for Day is skipped (completed updates are never rerun).
	// T008 sw-night-resume: AfterEach (optional) runs after each watcher's judgment is finished and saved in the state.
		// T008 sw-gods-act-3: HeroNode = the node the hero stands in while resting in the dungeon (NAME_None in town).
		void AssessAll(FDDCharacter& Hero, int32 Day, int32 DaysAdvanced = 1, const TFunction<void()>& AfterEach = nullptr, FName HeroNode = NAME_None);
	// T008 sw-night-resume-2: TEST ONLY. ArmCutAfter(n) makes the next AssessAll stop after n finished judgments, as if the
		// game closed mid-night (the night stays open). TakeCutFired() reports whether the last AssessAll stopped that way.
		void ArmCutAfter(int32 Judgments);
		bool TakeCutFired();
		// What the gods add tonight to one check ("haggling", "negotiation" or "searching"): each god -1, 0 or +1.
	// A point counts as one point of the ability modifier the check uses.
	int32 CheckBonusFor(const FDDCharacter& Hero, FName Check);
	// T008: the gods' loot_bias for this hero, summed over every god (percentage points). Added to monster drop chances.
	int32 LootBiasFor(const FDDCharacter& Hero);
	// T008: the gods' stat_bonus on one stat key for this hero, summed over every god (added to that stat's modifier).
	int32 StatBonusFor(const FDDCharacter& Hero, FName StatKey);
	// True when the answer may be used for the request and the state. OutError says why not.
	bool ValidateAnswer(const FDDWatcherAnswer& Answer, const FDDWatcherRequest& Request, const FDDWatcherState& State, FString& OutError);
	// The stand-in's answer: the written rule, applied to the request. Always valid.
	FDDWatcherAnswer StandInAnswer(const FDDWatcherRequest& Request, const FDDWatcherConfig& Config);
	// Save and load of a character's watcher states (the "watchers" array).
	TArray<TSharedPtr<FJsonValue>> WatchersToJson(const TArray<FDDWatcherState>& In);
	void WatchersFromJson(const TArray<TSharedPtr<FJsonValue>>& In, TArray<FDDWatcherState>& Out);
	// The line Hobb says for a step, from watcher_lines.json (hobb_teague.hobb_bands), for the band of his score.
	// Empty = nothing to say. For Greet, a pending morning-after line is said first and cleared (once per band change).
	FString HobbLine(EDDHobbStep Step, FDDWatcherState& State, int32 Day);
		// T008: Hobb's rumour for this hero, from the stage he is at. Decision 2: one rumour per hero per day, chosen at random from that
		// stage's pool (turns, per hero and stage, kept in memory for this session). Empty = nothing to say
		// at that stage; the talk then keeps the subject's own lines.
		// World is used to reach the seer's placed things (for the useful rumour's blanks).
		FString HobbRumour(const UWorld* World, FDDCharacter& Hero, const FString& CharacterId, const FDDWatcherState& State, int32 Day);
		// T008 hid-lines: Hobb's rumours of the day, as saved. SetRumours replaces them (on load); ClearRumours empties them (new game).
		TArray<FDDHobbRumour> RumourSnapshot();
		void SetRumours(const TArray<FDDHobbRumour>& Lines);
		void ClearRumours();
	// T008: up to three morning-after lines from the last night's band moves, biggest move first.
	// Empty = nothing was noticed. Kept in memory only; a new night replaces them.
	TArray<FString> MorningLines();
		// T008 sw-night-resume: the morning-after records, as saved. SetMorning replaces them (on load); ClearMorning empties them (new game, new night).
		TArray<FDDMorningLine> MorningSnapshot();
		void SetMorning(const TArray<FDDMorningLine>& Lines);
		void ClearMorning();
	// T008: the shopkeeper's greeting for the hero's stage, with {hero} filled. Empty = no usable line.
	FString ShopkeeperGreeting(FDDCharacter& Hero);
}
