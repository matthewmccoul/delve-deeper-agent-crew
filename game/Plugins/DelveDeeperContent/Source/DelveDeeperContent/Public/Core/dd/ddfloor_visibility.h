// Hidden-until-found helper for the T003 room-and-hall shell (ui-shell.md v0.3 sections 1a, 2, 2a; CD-94).
// Hidden means hidden, not removed: the piece stays spawned and keeps its tags, so counts do not change.
// Ceiling tops are never passed here (CD-97).

#ifndef DDFLOOR_VISIBILITY_H
#define DDFLOOR_VISIBILITY_H

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"

// Hides one shell piece in play and in the editor when HideId is set. NAME_None leaves it visible.
// The piece also gets the tag DDHidden:<HideId>, which the reveal hook uses to show it again.
inline void DDHideShellPiece(AActor* Piece, const FName& HideId)
{
	if (!Piece || HideId.IsNone())
	{
		return;
	}
	Piece->Tags.AddUnique(FName(*FString::Printf(TEXT("DDHidden:%s"), *HideId.ToString())));
	Piece->SetActorHiddenInGame(true);
#if WITH_EDITOR
	Piece->SetIsTemporarilyHiddenInEditor(true);
#endif
}

#endif // DDFLOOR_VISIBILITY_H
