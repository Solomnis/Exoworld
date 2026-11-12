#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWWaterSubsystem.generated.h"

/**
 * Eén watervlak (setup_hattem_water.py): actor met tag EWWater, peil = actor-Z. De omtrek is de echte vorm van de mesh,
 * gerasterd op een rooster van MaskCell cm (bij het aanmelden). Alleen de bounds was te grof: de bounds van de IJssel/Streng
 * (peil 0,5) bedekken de hele stad, die van de gracht (1,7) de Streng bij de sluis -> zwemmen boven het water (feedback 8-11).
 */
struct FEWWaterSurface
{
	TWeakObjectPtr<AActor> Actor;
	FBox Bounds = FBox(ForceInit);
	float Level = 0.f;
	/** Rastermasker over Bounds (rij-voor-rij, X eerst); leeg = geen meshdata, dan geldt alleen de bounds. */
	TBitArray<> Mask;
	int32 MaskW = 0;
	int32 MaskH = 0;

	/** Ligt (X, Y) binnen het water (masker), of binnen de bounds als er geen masker is? */
	bool ContainsXY(const FVector& P) const;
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

	/** Celgrootte (cm) van het watermasker. */
	static constexpr float MaskCell = 50.f;

private:
	void AddLevel(ULevel* Level);
	void AddActor(AActor* Actor);
	/** Rastert de driehoeken van de static mesh(es) van het watervlak in S.Mask; false = geen meshdata (alleen bounds). */
	static bool BuildMask(FEWWaterSurface& S);
	/** Hangt een UEWWaterNavComponent aan het watervlak: de navmesh loopt niet meer door het water (NPC's). */
	static void BuildNavBlocker(const FEWWaterSurface& S);
	void HandleLevelAdded(ULevel* Level, UWorld* World);
	void HandleLevelRemoved(ULevel* Level, UWorld* World);

	TArray<FEWWaterSurface> Surfaces;
	FDelegateHandle LevelAddedHandle;
	FDelegateHandle LevelRemovedHandle;
};
