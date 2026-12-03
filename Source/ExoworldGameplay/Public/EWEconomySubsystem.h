#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWEconomySubsystem.generated.h"

/**
 * Economie met productieketens, stap 1 (roadmap fase 3, 2026-11-26): de keten graan -> meel -> brood.
 *
 * Voorraden op stadsniveau (vervoer nog abstract): een boer die een stuk werk afmaakt oogst graan, de molenaar maalt
 * graan tot meel, de bakker bakt meel tot brood; Kopen (UEWFeelingsComponent) neemt brood uit de voorraad en betaalt
 * de bakker. Ontbreekt een grondstof, dan kan de stap niet en komt er een gedachte (gedachtenlogboek).
 * Console: ew.Economy (voorraden en tellers).
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWEconomySubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	static UEWEconomySubsystem* Get(const UObject* WorldContext);
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;

	/** Een stuk werk af: produceert naar beroep (naamdeel van de spreker). Geeft het aantal geproduceerde eenheden
	 *  (0 = niet gelukt, OutMissing = wat ontbrak). */
	int32 Produce(const FString& Who, FString& OutMissing);

	/** Een brood kopen uit de stadsvoorraad; false als er geen is. */
	bool TakeBread();

	int32 GetStock(FName Good) const { return Stock.FindRef(Good); }
	/** Prijs van een brood in stuivers naar de voorraad (2026-11-26): 1, of 2 als het schaars is (< ScarceBread). ❓ 1535 */
	int32 GetBreadPrice() const { return Stock.FindRef(FName(TEXT("brood"))) < ScarceBread ? 2 : 1; }
	/** Oogsttijd van de streek (dag van het jaar): alleen dan maken boeren graan. */
	bool IsHarvest() const;
	static constexpr int32 ScarceBread = 10;

	/** Streek (roadmap 2.9, 2026-12-03): eigen voorraad, oogsttijd en munt per streek. Hattem houdt de oude feitnamen
	 *  "Economie.<goed>" (oude saves blijven werken); andere streken "Economie.<streek>.<goed>". */
	struct FRegion
	{
		FString Key;            // "hattem", "karavaan"
		FString FactPrefix;     // "Economie." of "Economie.karavaan."
		int32 HarvestFrom = 196, HarvestTo = 288;
		FString Coin, Coins;    // munt enkelvoud/meervoud
		int32 StartGrain = 400, StartFlour = 8, StartBread = 30;
	};
	const FRegion& GetRegion() const;
	/** Munt van deze streek met het juiste getal: "1 stuiver", "3 stuivers", "2 shahi". */
	FString CoinText(int32 N) const;
	void Log();
	/** Voorraad opnieuw uit de feiten lezen (na ew.Load). */
	void Reload() { bSeeded = false; Stock.Reset(); Seed(); }

	/** Broodmanden op de kramen tonen naar de voorraad (2026-11-26): vol = BreadFullStock of meer, 0 = geen brood. */
	void UpdateStallDisplay();
	void SetStockForTest(FName Good, int32 N) { Seed(); Stock.FindOrAdd(Good) = FMath::Max(0, N); Store(); }

private:
	TArray<TWeakObjectPtr<AActor>> BreadBaskets;
	bool bBasketsFound = false;
	TMap<FName, int32> Stock;
	TMap<FName, int32> Made;
	bool bSeeded = false;
	mutable FRegion Region;
	mutable bool bRegionSet = false;
	void Seed();
	/** Voorraad als feiten "Economie.<goed>" in het save-subsysteem (gaat mee in de savegame). */
	void Store();
};
