// DDWatchersAll.h
// version 0.1 | task T008 | piece: watchers | author: development-ai-integration-engineer
// status: compiled in the editor build (see software_report.md). NOT JOINED to the day advance, NOT TESTED in Unreal.
// Stand-in "brain" for all seven daily watchers. No API key, no network call, no FHttp.
// Data: Plugins/DelveDeeperContent/Content/Data/watchers.json (the project copy; source was work/T008/design/watchers.json).
// Numbers are PROPOSAL. The stand-in is for testing only. Every answer is logged as STAND-IN.
#pragma once

#include "CoreMinimal.h"

DECLARE_LOG_CATEGORY_EXTERN(LogDDJudge, Log, All);

namespace DDJudge
{
	// One deed a watcher counts (watchers.json "deeds").
	struct FDeedRule
	{
		FString Id;
		int32 Points = 0;
		int32 MaxPerNight = 1;
	};

	// One watcher's fixed rules (watchers.json "watchers").
	struct FWatcherRule
	{
		FString Id;
		FString Name;
		FString Kind;          // "npc" | "god" | "faction"
		FString Alignment;     // "Good" | "Neutral" | "Evil" | ""
		FString LinkedNpc;     // gods only: the NPC whose band they follow
		TArray<FDeedRule> Deeds;
		TArray<FString> Terms; // standing_terms: absence, alignment, linked_npc, boss_standing
		TArray<FString> Favour;    // gods only: actions used when the band moves to friendly or allied
		TArray<FString> Disfavour; // gods only: actions used when the band moves to threatening or hostile
		FString LineUp;        // line_keys.band_up
		FString LineDown;      // line_keys.band_down
	};

	// One entry of watchers.json "allowed_actions". The six ids are the only effects allowed.
	struct FActionLimit
	{
		FString Id;
		FString Kind;          // loot_bias | check_bonus | give_item | place_enemy
		int32 Min = 0;
		int32 Max = 0;
		int32 Count = 0;
		int32 StandInAmount = 0;
		bool Enabled = true;   // "enabled" in the data; a switched-off action is never picked or accepted
	};

	// The action an answer asks the game to apply. Kind "none" means nothing.
	struct FActionPick
	{
		FString Kind = TEXT("none");
		FString Id;
		int32 Amount = 0;
		int32 Count = 0;
		FString Target;        // left empty: the game fills it from its authored lists
	};

	// The report sent to one watcher for one day advance (the request).
	struct FReport
	{
		FString Entity;               // watcher id, e.g. "hobb"
		int32 Day = 0;                // in-game day this report belongs to
		int32 YesterdayScore = 45;
		int32 YesterdayDay = 0;
		TMap<FString, int32> Deeds;   // deed id -> count since the last report
		int32 DaysSinceSeen = 0;
		int32 DaysAdvanced = 1;       // T008 sw-wait-floor: length of this advance (a Wait's whole length, or one rest day)
		int32 StartScore = 45;       // where this watcher began: absence never takes a score below it
		FString HeroAlignment;        // "Good" | "Neutral" | "Evil"
		bool bHasAlignment = false;
		int32 LinkedScore = 0;        // gods: the linked NPC's score
		bool bHasLinked = false;
		int32 BossScore = 0;          // faction: the boss's score (source OPEN; absent = 0)
		bool bHasBoss = false;
	};

	// The fixed answer (the response). Only these fields are accepted.
	struct FAnswer
	{
		bool bOk = false;
		FString Entity;
		int32 Day = 0;
		int32 Score = 0;              // integer 0..100
		FString Mood;                 // wary | cool | neutral | warm | glad
		FString LineKey;              // "" or the watcher's band_up / band_down key
		FActionPick Action;
		FString Reason;               // log only, 120 characters at most
		FString Source;               // "STAND-IN" or "ANTHROPIC"
		FString Error;                // empty when bOk
	};

	// Reads watchers.json text. Call once at load. Returns false with OutError on failure.
	bool LoadConfig(const FString& WatchersJsonText, FString& OutError);

	// True after a successful LoadConfig.
	bool IsLoaded();

	// T008 sw-gods-act-3 (take-next, gods-act-rules line 33): the switched-on acts a god's list offers at this band
	// stage (Favour at 3-4, Disfavour at 0-1, none at 2), in list order. Each carries the pick the stand-in would make
	// for it on this day (Amount, Count, check Target). Empty when the god has no list at this stage or is not loaded.
	TArray<FActionPick> OfferedActions(const FString& Entity, int32 Stage, int32 Day);

	// The ONE function. Takes the day's report, returns the answer.
	// mind_setting "stand_in": the stand-in rule decides.
	// mind_setting "anthropic": not set up; returns bOk=false ("Anthropic slot not set up"). No network.
	FAnswer Judge(const FReport& Report);

	// Checks an answer against its report and the authored lists. Returns false with OutError.
	bool ValidateAnswer(const FReport& Report, const FAnswer& Answer, FString& OutError);

	// For the later Anthropic slot: parses the model's JSON reply into an answer. Does not validate.
	bool ParseAnswerJson(const FString& JsonText, FAnswer& OutAnswer, FString& OutError);

	// One call-log line (JSON): assessor, day, model_rung, attempt, status, validated_score, error.
	FString CallLogLine(const FAnswer& Answer, const FString& ModelRung, int32 Attempt);

	// Band stage 0 hostile .. 4 allied, from a 0..100 score (GDD bands in even 20s).
	int32 StageOf(int32 Score);
}
