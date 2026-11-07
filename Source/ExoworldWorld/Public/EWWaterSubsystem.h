#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWWaterSubsystem.generated.h"

/** Eén watervlak (setup_hattem_water.py): actor met tag EWWater, peil = actor-Z, omtrek = bounds (zonder botsing). */
struct FEWWaterSurface
{
	TWeakObjectPtr<AActor> Actor;
	FBox Bounds = FBox(ForceInit);
	float Level = 0.f;
};

/**
 * Kent alle watervlakken in de wereld, zodat personages niet zelf de hele wereld hoeven te doorzoeken (review 2026-11-06,
 * top-3). Eén volledige zoektocht bij de start; daarna alleen de actors van een World Partition-cel die (uit)geladen wordt.
 * Peil en omtrek worden bij het aanmelden bewaard (water beweegt niet).
 */
UCLASS()
class EXOWORLDWORLD_API UEWWaterSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;

	/**
	 * Waterdiepte (cm) op plek Feet boven grondhoogte GroundZ: het diepste vlak waarvan de omtrek Feet bevat en waarvan het
	 * peil boven de grond ligt. 0 = droog. OutLevel krijgt dan het wateroppervlak (anders ongewijzigd).
	 */
	float GetWaterDepth(const FVector& Feet, float GroundZ, float& OutLevel) const;

	int32 GetNumSurfaces() const { return Surfaces.Num(); }

	/** Tag van een watervlak-actor. */
	static const FName WaterTag;

private:
	void AddLevel(ULevel* Level);
	void AddActor(AActor* Actor);
	void HandleLevelAdded(ULevel* Level, UWorld* World);
	void HandleLevelRemoved(ULevel* Level, UWorld* World);

	TArray<FEWWaterSurface> Surfaces;
	FDelegateHandle LevelAddedHandle;
	FDelegateHandle LevelRemovedHandle;
};
