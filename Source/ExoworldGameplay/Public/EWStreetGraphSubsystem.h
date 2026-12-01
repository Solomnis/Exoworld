#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWStreetGraphSubsystem.generated.h"

/**
 * Stratengraaf van Hattem (roadmap "Zelf de route bepalen", stap 2, 2026-11-26).
 *
 * Laadt Art/Terrain/Hattem_1535/stratengraaf.json (Tools/Terrain/build_hattem_stratengraaf.py: NWB-straten, poorten,
 * bruggen, Unreal-cm) en zoekt met A* een route tussen twee plekken. Kosten: lengte * (1 + ruis per NPC per dag, tot
 * +-30 %), poorten 's nachts (21-5 uur) duur. De NPC loopt elk stuk met de navmesh (UEWDailyRoutineComponent: de route
 * vult zijn tussenpunten als een stop zelf geen Via heeft).
 * Console: ew.Route <x> <y> (route van de speler naar dat punt, in de log).
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWStreetGraphSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	static UEWStreetGraphSubsystem* Get(const UObject* WorldContext);

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;

	/** Route van From naar To over de straten; tussenpunten (met grondhoogte), uitgedund tot ~MinSpacing cm. Seed:
	 *  per NPC en dag een andere ruis (zelfde dag = zelfde route). False als er geen graaf is of beide eind te ver
	 *  van een straat liggen. */
	bool FindRoute(const FVector& From, const FVector& To, uint32 Seed, TArray<FVector>& OutPoints, float MinSpacing = 2500.f);

	bool HasGraph() const { return Nodes.Num() > 0; }

private:
	void EnsureLoaded();
	int32 Nearest(const FVector& P, float& OutDist) const;
	float GroundZ(const FVector2D& P, float Fallback) const;

	bool bLoaded = false;
	TArray<FVector2D> Nodes;
	struct FEdge
	{
		int32 To = INDEX_NONE;
		float Length = 0.f;
		uint8 bGate : 1;
		uint8 bBridge : 1;
		int32 Id = 0;
	};
	TArray<TArray<FEdge>> Adjacent;
};
