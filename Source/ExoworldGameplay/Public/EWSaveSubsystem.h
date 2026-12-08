#pragma once

#include "CoreMinimal.h"
#include "EWSaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "EWSaveSubsystem.generated.h"

/**
 * Opslaan en laden van de spelwereld.
 *
 * De wereldtoestand leeft hier zolang het spel draait (ook als World Partition delen uitlaadt):
 * - IEWSaveable-actors melden zich in BeginPlay (RegisterSaveable) en krijgen dan hun bewaarde
 *   toestand terug, of worden verwijderd als ze eerder opgepakt/vernietigd zijn;
 * - bij uitladen (EndPlay RemovedFromWorld) geven ze hun toestand terug (UnregisterSaveable);
 * - wereldfeiten (SetFact/GetFact) zijn de basis voor het causaliteitssysteem.
 * Laden opent altijd de kaart opnieuw, zodat ook teruggekeerde actors weer verschijnen.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWSaveSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UEWSaveSubsystem* Get(const UObject* WorldContext);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	UFUNCTION(BlueprintCallable, Category = "Save")
	bool SaveToSlot(const FString& Slot);

	UFUNCTION(BlueprintCallable, Category = "Save")
	bool LoadFromSlot(const FString& Slot);

	// --- Actors ---

	void RegisterSaveable(AActor* Actor);
	void UnregisterSaveable(AActor* Actor, EEndPlayReason::Type Reason);

	/** Voor actors die blijvend uit de wereld gaan (opgepakt, vernietigd). */
	void MarkActorRemoved(AActor* Actor);

	/**
	 * Voor IEWSaveable-actors die tijdens het spel gespawnd worden: aanroepen vóór FinishSpawning.
	 * Ze worden opgeslagen met klasse en plek en bij laden opnieuw gespawnd (hun naam is niet stabiel,
	 * dus ze doen niet mee met de toestand op naam).
	 */
	void RegisterDynamic(AActor* Actor);

	bool IsDynamic(const AActor* Actor) const;

	// --- Wereldfeiten ---

	UFUNCTION(BlueprintCallable, Category = "Save|Facts")
	void SetFact(FName Fact, int32 Value);

	UFUNCTION(BlueprintPure, Category = "Save|Facts")
	int32 GetFact(FName Fact, int32 Default = 0) const;

	/** Na elke SetFact die de waarde verandert (questsysteem luistert hierop). */
	DECLARE_MULTICAST_DELEGATE_TwoParams(FEWOnFactChanged, FName /*Fact*/, int32 /*Value*/);
	FEWOnFactChanged OnFactChanged;

	static const FString QuickSlot;

	/** Wacht er na het laden nog een klok (tijd/weer) om teruggezet te worden? NPC's kiezen pas daarna hun stop (SV-5). */
	bool HasPendingClock() const { return PendingClock.bValid; }

private:
	/** Sleutel van een geplaatste actor in de save: "<kaart>.<actornaam>". */
	static FName ActorKey(const AActor* Actor);
	/** Geladen save is ouder dan versie 4 (sleutels zonder kaartnaam). */
	bool bLegacyKeys = false;

	/**
	 * Wereld waaruit geladen wordt (LoadFromSlot), tot de nieuwe kaart er is. World Partition laadt bij het afbreken de
	 * cellen uit met RemovedFromWorld; de oude stand mag de zojuist geladen stand dan niet overschrijven (2026-12-01).
	 */
	TWeakObjectPtr<UWorld> LoadingFromWorld;

	static void WriteActor(AActor* Actor, FEWSavedActor& Out);
	static void ReadActor(AActor* Actor, const FEWSavedActor& In);

	void CapturePlayer(FEWSavedPlayer& Out) const;
	void ApplyPendingPlayer();
	void HandlePostLoadMap(UWorld* World);
	void SpawnPendingDynamicActors();

	TMap<FName, FEWSavedActor> ActorStates;
	TSet<FName> RemovedActors;
	TMap<FName, int32> Facts;
	TArray<TWeakObjectPtr<AActor>> Saveables;
	TArray<TWeakObjectPtr<AActor>> DynamicActors;
	TArray<FEWSavedDynamicActor> PendingDynamicActors;

	TOptional<FEWSavedPlayer> PendingPlayer;
	FEWSavedClock PendingClock;
	void ApplyPendingClock();
	int32 PlayerApplyAttempts = 0;
	FDelegateHandle PostLoadMapHandle;
};
