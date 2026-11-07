#pragma once

#include "CoreMinimal.h"
#include "EWSaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "EWPopulationSubsystem.generated.h"

class UEWDailyRoutineComponent;

/**
 * Populatie v1 (review 2026-11-06, NPC-2): onthoudt waar NPC's met een dagritme zijn, los van hun lichaam.
 * - Geladen NPC's melden zich aan (UEWDailyRoutineComponent::BeginPlay) en af (EndPlay).
 * - Laadt World Partition de cel van een NPC uit, dan bewaart dit subsystem zijn plek, stop en speltijd. Komt de cel
 *   terug, dan zet de dagritme-component hem daar neer (of op zijn huidige stop, als hij daar intussen zou zijn),
 *   in plaats van opnieuw vanaf zijn spawnplek op de Markt te lopen.
 * - Opslaan/laden: de records gaan mee in de save (versie 5), zodat NPC's na ew.Load niet allemaal vanaf de Markt lopen.
 * Leeft in de GameInstance, dus overleeft kaartwissels; records hebben de kaart in hun sleutel.
 * Later (NPC-2/NPC-7): hier ook verre NPC's "op papier" simuleren en lichamen spawnen/opruimen rond de speler.
 * Console: ew.Population.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWPopulationSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UEWPopulationSubsystem* Get(const UObject* WorldContext);

	/** Sleutel van een NPC: "<kaartpakket zonder PIE-voorvoegsel>.<actornaam>". */
	static FName MakeKey(const AActor* Actor);

	void RegisterNPC(UEWDailyRoutineComponent* Routine);
	/** Bij uitladen door streaming (RemovedFromWorld, niet bij afsluiten of kaartwissel) wordt de plek bewaard. */
	void UnregisterNPC(UEWDailyRoutineComponent* Routine, EEndPlayReason::Type Reason);

	/** Record van deze NPC, of nullptr. */
	const FEWSavedNPC* FindRecord(FName Key) const { return Records.Find(Key); }

	/** Werkt de records van alle geladen NPC's bij en geeft alle records terug (voor de save). */
	TArray<FEWSavedNPC> CaptureRecords();

	/** Vervangt alle records (na het laden van een save). */
	void SetRecords(const TArray<FEWSavedNPC>& InRecords);

	int32 GetNumRecords() const { return Records.Num(); }
	int32 GetNumActive() const;

private:
	TMap<FName, FEWSavedNPC> Records;
	TArray<TWeakObjectPtr<UEWDailyRoutineComponent>> Active;
};
