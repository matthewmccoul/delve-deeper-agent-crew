// T008 god act: drop weights by favour (design/gods-act-rules.md section 4, data in Data/gods_act.json).
// PROPOSAL, team decision (lead-team-decides note). Rough build: the table is data, the rule is code.
#pragma once

#include "CoreMinimal.h"
#include "DDGameTypes.h"

class UWorld;

namespace DDGodsAct
{
	// The god (watcher id) tied to a monster kind: mon_1 -> god_neutral, mon_2 -> god_good, mon_3 -> god_evil.
	// Returns NAME_None for any other monster (bandits and the boss have no god).
	FName GodForMonster(FName MonsterId);

	// The monster kind a god places (place_enemy): the inverse of GodForMonster. NAME_None for an unknown god.
	FName MonsterForGod(FName GodWatcherId);

	// Band 0..4 (hostile..allied) of the god tied to this monster kind, for this hero. Neutral (2) if the hero has no state.
	int32 TiedBand(FDDCharacter& Hero, FName MonsterId);

	// A copy of Base whose item weights are the gods_act.json column for the tied god's band. Items the table does not
	// name keep their own weight; a weight of 0 drops the item. Monsters with no table here are returned unchanged.
	FDDMonster BandedMonster(const FDDMonster& Base, FDDCharacter& Hero);

	// T008 sw-gods-act-3 (D-5): the place_enemy node the hero stands in tonight, or NAME_None in town (nothing is skipped
	// there). Uses the live pawn when the hero is in the dungeon and a director is in the world; otherwise Hero.Position.
	FName HeroNodeFor(const UWorld* World, const FDDCharacter& Hero);

	// place_enemy: the node for this god tonight, from gods_act.json place_enemy_nodes: nodes[(Day + god_index) % 6],
	// taking the next node when another god already holds it. The hero's own node (HeroNode, NAME_None in town) is
	// taken too, so the next free node is used instead. NAME_None if none is free.
	FName PickPlaceNode(FDDCharacter& Hero, int32 Day, FName GodWatcherId, FName HeroNode = NAME_None);

	// Clears every god's placed node for this hero (called at the day advance, before the new assessments).
	void ClearPlaced(FDDCharacter& Hero);

	// Clears the god's placed node when its placed creature dies (the kill path calls this for "placed_" spots).
	void ClearPlacedFor(FDDCharacter& Hero, FName MonsterId);
}
