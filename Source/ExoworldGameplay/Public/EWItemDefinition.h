#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameplayTagContainer.h"
#include "EWItemDefinition.generated.h"

class UStaticMesh;

/**
 * Beschrijving van één soort voorwerp (data-asset, één per soort). Wat de speler bij zich
 * heeft is een aantal van zo'n definitie in de inventaris.
 */
UCLASS(BlueprintType)
class EXOWORLDGAMEPLAY_API UEWItemDefinition : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item")
	FText DisplayName;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item", meta = (MultiLine = true))
	FText Description;

	/** Gewicht van één stuk. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item", meta = (ClampMin = 0, Units = "kg"))
	float Weight = 0.5f;

	/** Hoeveel er op één plek op elkaar passen (munten veel, een zwaard 1). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item", meta = (ClampMin = 1))
	int32 MaxStack = 1;

	/** Waar het gedragen mag worden, in volgorde van voorkeur (bijv. eerst riem, anders rug). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item", meta = (Categories = "Inventory.Slot"))
	TArray<FGameplayTag> PreferredSlots;

	/** Vorm als het voorwerp in de wereld ligt (neergelegd). Leeg = een kubus van de engine. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item|World")
	TSoftObjectPtr<UStaticMesh> WorldMesh;

	/** Schaal van WorldMesh (de engine-kubus is 100 cm: 0,3 = 30 cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Item|World")
	FVector WorldScale = FVector(0.3f);

	virtual FPrimaryAssetId GetPrimaryAssetId() const override;
};
