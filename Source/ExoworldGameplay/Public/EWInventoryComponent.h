#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameplayTagContainer.h"
#include "EWInventoryComponent.generated.h"

class UEWItemDefinition;

/** Een plek op het lichaam en hoeveel er past. */
USTRUCT(BlueprintType)
struct FEWInventorySlotConfig
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inventory", meta = (Categories = "Inventory.Slot"))
	FGameplayTag Slot;

	/** Aantal verschillende stapels dat er past. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inventory", meta = (ClampMin = 0))
	int32 MaxEntries = 4;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inventory", meta = (ClampMin = 0, Units = "kg"))
	float MaxWeight = 5.f;
};

/** Een stapel van één soort voorwerp op één plek. */
USTRUCT(BlueprintType)
struct FEWInventoryEntry
{
	GENERATED_BODY()

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Inventory")
	TObjectPtr<UEWItemDefinition> Item = nullptr;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Inventory")
	int32 Count = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Inventory")
	FGameplayTag Slot;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FEWInventoryChangedSignature);

/**
 * Wat een personage bij zich draagt, verdeeld over plekken op het lichaam (riem, buidel, rug).
 * Elke plek heeft een maximum aan stapels en gewicht. Boven CarryLimit is het personage overbelast
 * (langzamer, niet sprinten; het personage leest IsOverburdened()).
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWInventoryComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWInventoryComponent();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inventory")
	TArray<FEWInventorySlotConfig> Slots;

	/** Boven dit totaalgewicht is het personage overbelast. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Inventory", meta = (ClampMin = 0, Units = "kg"))
	float CarryLimit = 25.f;

	UPROPERTY(BlueprintAssignable, Category = "Inventory")
	FEWInventoryChangedSignature OnInventoryChanged;

	/** Voegt zoveel mogelijk toe; geeft het aantal terug dat niet paste. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	int32 AddItem(UEWItemDefinition* Item, int32 Count = 1);

	/** Haalt maximaal Count stuks weg; geeft het aantal terug dat echt weg is. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	int32 RemoveItem(UEWItemDefinition* Item, int32 Count = 1);

	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 CountItem(const UEWItemDefinition* Item) const;

	UFUNCTION(BlueprintPure, Category = "Inventory")
	float GetTotalWeight() const;

	UFUNCTION(BlueprintPure, Category = "Inventory")
	float GetSlotWeight(FGameplayTag Slot) const;

	UFUNCTION(BlueprintPure, Category = "Inventory")
	bool IsOverburdened() const { return GetTotalWeight() > CarryLimit; }

	const TArray<FEWInventoryEntry>& GetEntries() const { return Entries; }

	/** Vervangt de hele inhoud (bij laden). */
	void SetEntries(const TArray<FEWInventoryEntry>& NewEntries);

	/** Leesbare samenvatting voor debug/log. */
	FString Describe() const;

private:
	const FEWInventorySlotConfig* FindSlotConfig(const FGameplayTag& Slot) const;
	int32 CountEntriesInSlot(const FGameplayTag& Slot) const;

	UPROPERTY(VisibleInstanceOnly, Category = "Inventory")
	TArray<FEWInventoryEntry> Entries;
};
