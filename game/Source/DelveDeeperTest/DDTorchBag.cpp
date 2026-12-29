// T006 torch carry, T007 rework: the torches are equipment. The bag reads and changes the active character through
// UDDGameStore; placed torches are kept in the Game's TorchText.
#include "DDTorchBag.h"

#include "DDGameStore.h"
#include "DDGameTypes.h"
#include "DDRules.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

namespace
{
	// Age reported before any screen line has been set: far older than any line's 4-second hold.
	constexpr float NoLineAge = 9999.f;
	// Seconds between periodic writes of the placed torches' seconds into the Game's TorchText.
	constexpr float TextWriteInterval = 5.f;
	const FName TorchItemId(TEXT("torch_dark"));

	// True for one pack or hand stack that holds a torch.
	bool IsTorchStack(const FDDItemStack& Stack)
	{
		return !Stack.IsEmpty() && FDDRules::Get().IsTorch(Stack.Id);
	}
}

UDDTorchBag* UDDTorchBag::Get(const UWorld* World)
{
	if (!World)
	{
		return nullptr;
	}
	UGameInstance* GI = World->GetGameInstance();
	return GI ? GI->GetSubsystem<UDDTorchBag>() : nullptr;
}

// T008 new-game: the screen line and the placed-torch cache belong to the game that was running. Forget them; the next
// read takes the new game's TorchText (LoadPlaced compares WrittenText with it).
void UDDTorchBag::ResetForNewGame()
{
	LineText.Empty();
	bHasLine = false;
	LineAt = 0.f;
	Placed.Empty();
	WrittenText.Empty();
	NextTextWriteAt = 0.f;
}

UDDGameStore* UDDTorchBag::GetStore() const
{
	UGameInstance* GI = GetGameInstance();
	return GI ? UDDGameStore::Get(GI->GetWorld()) : nullptr;
}

// The torch in the active character's Weapon slot, if one is worn (lit).
bool UDDTorchBag::WornTorch(FDDItemStack& OutTorch) const
{
	UDDGameStore* Store = GetStore();
	FDDCharacter Character;
	if (!Store || !Store->GetCharacter(Store->GetActiveCharacterId(), Character))
	{
		return false;
	}
	if (!IsTorchStack(Character.Equipment.Weapon))
	{
		return false;
	}
	OutTorch = Character.Equipment.Weapon;
	return true;
}

bool UDDTorchBag::TakeOne()
{
	UDDGameStore* Store = GetStore();
	if (!Store || Carried() >= MaxCarried)
	{
		return false;
	}
	if (!Store->AddItem(Store->GetActiveCharacterId(), TorchItemId, 1))
	{
		return false;
	}
	UE_LOG(LogTemp, Log, TEXT("UDDTorchBag: took a torch; carried %d."), Carried());
	return true;
}

bool UDDTorchBag::ToggleHand()
{
	UDDGameStore* Store = GetStore();
	return Store && Store->ToggleTorch(Store->GetActiveCharacterId());
}

int32 UDDTorchBag::Carried() const
{
	UDDGameStore* Store = GetStore();
	FDDCharacter Character;
	if (!Store || !Store->GetCharacter(Store->GetActiveCharacterId(), Character))
	{
		return 0;
	}
	int32 Count = IsTorchStack(Character.Equipment.Weapon) ? 1 : 0;
	for (const FDDItemStack& Stack : Character.Pack)
	{
		if (IsTorchStack(Stack))
		{
			++Count;
		}
	}
	return Count;
}

bool UDDTorchBag::HasLitHand() const
{
	FDDItemStack Torch;
	return WornTorch(Torch);
}

float UDDTorchBag::HandSeconds() const
{
	FDDItemStack Torch;
	return WornTorch(Torch) ? Torch.Seconds : 0.f;
}

TArray<float> UDDTorchBag::PackSeconds() const
{
	TArray<float> Result;
	UDDGameStore* Store = GetStore();
	FDDCharacter Character;
	if (!Store || !Store->GetCharacter(Store->GetActiveCharacterId(), Character))
	{
		return Result;
	}
	for (const FDDItemStack& Stack : Character.Pack)
	{
		if (IsTorchStack(Stack))
		{
			Result.Add(Stack.Seconds);
		}
	}
	return Result;
}

void UDDTorchBag::SetHandSeconds(float Seconds)
{
	FDDItemStack Torch;
	UDDGameStore* Store = GetStore();
	if (!Store || !WornTorch(Torch))
	{
		return;
	}
	if (Seconds <= 0.f)
	{
		BurnOutHand();
		return;
	}
	Store->SetWornSeconds(Store->GetActiveCharacterId(), EDDSlot::Weapon, Seconds);
}

void UDDTorchBag::BurnOutHand()
{
	UDDGameStore* Store = GetStore();
	if (Store)
	{
		Store->SetWornSeconds(Store->GetActiveCharacterId(), EDDSlot::Weapon, 0.f);
	}
	SetLine(TEXT("Your torch burns out."));
}

void UDDTorchBag::SetLine(const FString& Text)
{
	LineText = Text;
	bHasLine = true;
	LineAt = Clock;
	UE_LOG(LogTemp, Display, TEXT("[Torch] %s"), *Text);
}

float UDDTorchBag::LineAge() const
{
	return bHasLine ? Clock - LineAt : NoLineAge;
}

// Reads the Game's TorchText ("id=seconds;" entries) into Placed, when the text has changed since it was last read or written.
void UDDTorchBag::LoadPlaced() const
{
	UDDGameStore* Store = GetStore();
	const FString Text = Store ? Store->GetTorchText() : FString();
	if (Text == WrittenText)
	{
		return;
	}
	Placed.Reset();
	TArray<FString> Entries;
	Text.ParseIntoArray(Entries, TEXT(";"), true);
	for (const FString& Entry : Entries)
	{
		FString Id;
		FString Value;
		if (Entry.Split(TEXT("="), &Id, &Value))
		{
			Placed.Add(Id, FCString::Atof(*Value));
		}
	}
	WrittenText = Text;
}

// Writes Placed into the Game's TorchText, only when the text would change.
void UDDTorchBag::WriteText()
{
	UDDGameStore* Store = GetStore();
	if (!Store)
	{
		return;
	}
	FString Text;
	for (const TPair<FString, float>& Pair : Placed)
	{
		Text += FString::Printf(TEXT("%s=%.2f;"), *Pair.Key, Pair.Value);
	}
	if (Text == WrittenText)
	{
		return;
	}
	WrittenText = Text;
	Store->SetTorchText(Text);
}

void UDDTorchBag::Advance(float Seconds)
{
	Clock += Seconds;
	LoadPlaced();

	// The hand torch burns down; it leaves the hand when it burns out.
	FDDItemStack Torch;
	if (WornTorch(Torch))
	{
		const float Left = Torch.Seconds - Seconds;
		if (Left <= 0.f)
		{
			BurnOutHand();
		}
		else
		{
			UDDGameStore* Store = GetStore();
			Store->SetWornSeconds(Store->GetActiveCharacterId(), EDDSlot::Weapon, Left);
		}
	}

	// Placed torches burn down too; a burnt-out one leaves the wall.
	bool bMembershipChanged = false;
	for (auto It = Placed.CreateIterator(); It; ++It)
	{
		It.Value() -= Seconds;
		if (It.Value() <= 0.f)
		{
			It.RemoveCurrent();
			bMembershipChanged = true;
			SetLine(TEXT("A torch on the wall burns out."));
		}
	}

	// Seconds are saved about every few seconds while placed torches burn; a change of membership is saved at once.
	if (bMembershipChanged || (Placed.Num() > 0 && Clock >= NextTextWriteAt))
	{
		WriteText();
		NextTextWriteAt = Clock + TextWriteInterval;
	}
}

bool UDDTorchBag::PlaceAt(FString Id)
{
	LoadPlaced();
	UDDGameStore* Store = GetStore();
	if (!Store || Placed.Contains(Id))
	{
		return false;
	}

	const FString CharacterId = Store->GetActiveCharacterId();
	float Seconds = 0.f;
	FDDItemStack Torch;
	if (WornTorch(Torch))
	{
		// The torch in hand goes onto the wall; the hand is left empty.
		Seconds = Torch.Seconds;
		Store->SetWornSeconds(CharacterId, EDDSlot::Weapon, 0.f);
	}
	else
	{
		// Otherwise the lightest torch in the pack goes onto the wall.
		FDDCharacter Character;
		if (!Store->GetCharacter(CharacterId, Character))
		{
			return false;
		}
		int32 Lightest = INDEX_NONE;
		for (int32 Index = 0; Index < Character.Pack.Num(); ++Index)
		{
			const FDDItemStack& Stack = Character.Pack[Index];
			if (!IsTorchStack(Stack))
			{
				continue;
			}
			if (Lightest == INDEX_NONE || Stack.Seconds < Character.Pack[Lightest].Seconds)
			{
				Lightest = Index;
			}
		}
		if (Lightest == INDEX_NONE)
		{
			return false;
		}
		Seconds = Character.Pack[Lightest].Seconds;
		Store->SetPackSeconds(CharacterId, Lightest, 0.f);
	}

	Placed.Add(Id, Seconds);
	WriteText();
	UE_LOG(LogTemp, Log, TEXT("UDDTorchBag: placed a torch at %s, %.0f s left."), *Id, Seconds);
	return true;
}

bool UDDTorchBag::TakeFrom(FString Id)
{
	LoadPlaced();
	const float* Found = Placed.Find(Id);
	if (!Found || Carried() >= MaxCarried)
	{
		return false;
	}
	UDDGameStore* Store = GetStore();
	if (!Store)
	{
		return false;
	}

	const float Seconds = *Found;
	const FString CharacterId = Store->GetActiveCharacterId();
	if (!Store->AddItem(CharacterId, TorchItemId, 1))
	{
		return false;
	}
	// AddItem appends a torch at the end of the pack; it is never merged, so it is the last stack.
	FDDCharacter Character;
	if (!Store->GetCharacter(CharacterId, Character) || Character.Pack.Num() == 0)
	{
		return false;
	}
	const int32 Last = Character.Pack.Num() - 1;
	if (!IsTorchStack(Character.Pack[Last]))
	{
		return false;
	}
	Store->SetPackSeconds(CharacterId, Last, Seconds);

	Placed.Remove(Id);
	WriteText();
	UE_LOG(LogTemp, Log, TEXT("UDDTorchBag: took a torch from %s; carried %d."), *Id, Carried());
	return true;
}

int32 UDDTorchBag::PlacedCount() const
{
	LoadPlaced();
	return Placed.Num();
}

float UDDTorchBag::PlacedSeconds(FString Id) const
{
	LoadPlaced();
	const float* Found = Placed.Find(Id);
	return Found ? *Found : 0.f;
}

void UDDTorchBag::SetPlacedSeconds(FString Id, float Seconds)
{
	LoadPlaced();
	if (Seconds <= 0.f)
	{
		Placed.Remove(Id);
	}
	else
	{
		Placed.Add(Id, Seconds);
	}
	WriteText();
}
