#include "EWInventoryComponent.h"

#include "Engine/World.h"
#include "EWGameplayTags.h"
#include "EWItemDefinition.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"

UEWInventoryComponent::UEWInventoryComponent()
{
	PrimaryComponentTick.bCanEverTick = false;

	// realistische orde van grootte voor iemand te voet rond 1535
	Slots = {
		{ EWTags::Inventory_Slot_Belt, 3, 6.f },
		{ EWTags::Inventory_Slot_Pouch, 6, 2.f },
		{ EWTags::Inventory_Slot_Back, 16, 30.f },
	};
}

int32 UEWInventoryComponent::AddItem(UEWItemDefinition* Item, int32 Count)
{
	if (!Item || Count <= 0 || Item->Weight < 0.f)
	{
		return Count;
	}

	int32 Remaining = Count;
	for (const FGameplayTag& Slot : Item->PreferredSlots)
	{
		const FEWInventorySlotConfig* Config = FindSlotConfig(Slot);
		if (!Config || Remaining == 0)
		{
			continue;
		}

		// hoeveel stuks passen er nog qua gewicht op deze plek
		const float FreeWeight = Config->MaxWeight - GetSlotWeight(Slot);
		int32 FitByWeight = Item->Weight > 0.f ? FMath::FloorToInt(FreeWeight / Item->Weight + KINDA_SMALL_NUMBER) : Remaining;
		FitByWeight = FMath::Clamp(FitByWeight, 0, Remaining);

		// eerst bestaande stapels aanvullen
		for (FEWInventoryEntry& Entry : Entries)
		{
			if (FitByWeight == 0)
			{
				break;
			}
			if (Entry.Item == Item && Entry.Slot == Slot && Entry.Count < Item->MaxStack)
			{
				const int32 Added = FMath::Min(Item->MaxStack - Entry.Count, FitByWeight);
				Entry.Count += Added;
				Remaining -= Added;
				FitByWeight -= Added;
			}
		}

		// daarna nieuwe stapels zolang er plek is
		while (FitByWeight > 0 && CountEntriesInSlot(Slot) < Config->MaxEntries)
		{
			const int32 Added = FMath::Min(Item->MaxStack, FitByWeight);
			Entries.Add({ Item, Added, Slot });
			Remaining -= Added;
			FitByWeight -= Added;
		}
	}

	if (Remaining != Count)
	{
		OnInventoryChanged.Broadcast();
	}
	return Remaining;
}

int32 UEWInventoryComponent::RemoveItem(UEWItemDefinition* Item, int32 Count)
{
	int32 Removed = 0;
	// van achteren af, zodat de laatst opgepakte stapel eerst leegraakt
	for (int32 Index = Entries.Num() - 1; Index >= 0 && Removed < Count; --Index)
	{
		FEWInventoryEntry& Entry = Entries[Index];
		if (Entry.Item != Item)
		{
			continue;
		}
		const int32 Take = FMath::Min(Entry.Count, Count - Removed);
		Entry.Count -= Take;
		Removed += Take;
		if (Entry.Count == 0)
		{
			Entries.RemoveAt(Index);
		}
	}

	if (Removed > 0)
	{
		OnInventoryChanged.Broadcast();
	}
	return Removed;
}

void UEWInventoryComponent::SetEntries(const TArray<FEWInventoryEntry>& NewEntries)
{
	Entries = NewEntries;
	OnInventoryChanged.Broadcast();
}

int32 UEWInventoryComponent::CountItem(const UEWItemDefinition* Item) const
{
	int32 Total = 0;
	for (const FEWInventoryEntry& Entry : Entries)
	{
		if (Entry.Item == Item)
		{
			Total += Entry.Count;
		}
	}
	return Total;
}

float UEWInventoryComponent::GetTotalWeight() const
{
	float Total = 0.f;
	for (const FEWInventoryEntry& Entry : Entries)
	{
		Total += Entry.Item ? Entry.Item->Weight * Entry.Count : 0.f;
	}
	return Total;
}

float UEWInventoryComponent::GetSlotWeight(FGameplayTag Slot) const
{
	float Total = 0.f;
	for (const FEWInventoryEntry& Entry : Entries)
	{
		if (Entry.Slot == Slot && Entry.Item)
		{
			Total += Entry.Item->Weight * Entry.Count;
		}
	}
	return Total;
}

FString UEWInventoryComponent::Describe() const
{
	FString Out = FString::Printf(TEXT("Totaal %.1f / %.1f kg%s"), GetTotalWeight(), CarryLimit, IsOverburdened() ? TEXT(" (OVERBELAST)") : TEXT(""));
	for (const FEWInventorySlotConfig& Config : Slots)
	{
		Out += FString::Printf(TEXT("\n  %s: %.1f / %.1f kg, %d / %d stapels"), *Config.Slot.ToString(),
			GetSlotWeight(Config.Slot), Config.MaxWeight, CountEntriesInSlot(Config.Slot), Config.MaxEntries);
		for (const FEWInventoryEntry& Entry : Entries)
		{
			if (Entry.Slot == Config.Slot && Entry.Item)
			{
				Out += FString::Printf(TEXT("\n    %d x %s (%.2f kg)"), Entry.Count, *Entry.Item->DisplayName.ToString(), Entry.Item->Weight * Entry.Count);
			}
		}
	}
	return Out;
}

const FEWInventorySlotConfig* UEWInventoryComponent::FindSlotConfig(const FGameplayTag& Slot) const
{
	return Slots.FindByPredicate([&Slot](const FEWInventorySlotConfig& Config) { return Config.Slot == Slot; });
}

int32 UEWInventoryComponent::CountEntriesInSlot(const FGameplayTag& Slot) const
{
	int32 Num = 0;
	for (const FEWInventoryEntry& Entry : Entries)
	{
		Num += Entry.Slot == Slot ? 1 : 0;
	}
	return Num;
}

// Console: ew.Inventory -> inhoud van de inventaris van de speler in het log
static FAutoConsoleCommandWithWorld GEWInventoryCommand(
	TEXT("ew.Inventory"),
	TEXT("Toont de inventaris van de speler in het log."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		const UEWInventoryComponent* Inventory = Pawn ? Pawn->FindComponentByClass<UEWInventoryComponent>() : nullptr;
		UE_LOG(LogExoworld, Display, TEXT("%s"), Inventory ? *Inventory->Describe() : TEXT("Geen speler met inventaris"));
	}));
