#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "GameplayTagContainer.h"
#include "EWFeelingsComponent.h"
#include "EWSaveGame.generated.h"

/** Klok en weer (UEWTimeWeatherSubsystem). */
USTRUCT()
struct FEWSavedClock
{
	GENERATED_BODY()

	UPROPERTY() bool bValid = false;
	UPROPERTY() float TimeOfDay = 6.5f;
	UPROPERTY() int32 DayOfYear = 135;
	UPROPERTY() float TimeScale = 30.f;
	UPROPERTY() uint8 Weather = 0;
	UPROPERTY() bool bAutoWeather = true;
};

/** Opgeslagen voorwerp in de inventaris. */
USTRUCT()
struct FEWSavedInventoryEntry
{
	GENERATED_BODY()

	UPROPERTY()
	FSoftObjectPath Item;

	UPROPERTY()
	int32 Count = 0;

	UPROPERTY()
	FGameplayTag Slot;
};

/** Opgeslagen toestand van de speler. */
USTRUCT()
struct FEWSavedPlayer
{
	GENERATED_BODY()

	UPROPERTY()
	FTransform Transform;

	UPROPERTY()
	FRotator ControlRotation = FRotator::ZeroRotator;

	/** Basiswaarde per attribuut, op naam (bijv. "Stamina"). */
	UPROPERTY()
	TMap<FName, float> Attributes;

	UPROPERTY()
	TArray<FEWSavedInventoryEntry> Inventory;
};

/** Opgeslagen SaveGame-velden van één actor in het level. */
USTRUCT()
struct FEWSavedActor
{
	GENERATED_BODY()

	UPROPERTY()
	TArray<uint8> Data;
};

/**
 * Een actor die tijdens het spel gespawnd is (bijv. een neergelegd voorwerp). Die staat niet in het level,
 * dus bij laden wordt hij opnieuw gespawnd: klasse + plek + SaveGame-velden.
 */
USTRUCT()
struct FEWSavedDynamicActor
{
	GENERATED_BODY()

	UPROPERTY()
	FSoftClassPath Class;

	UPROPERTY()
	FTransform Transform;

	UPROPERTY()
	TArray<uint8> Data;
};

/**
 * Waar een NPC met dagritme was (UEWPopulationSubsystem): bij het uitladen van zijn World Partition-cel en bij opslaan.
 * Bij het terugkomen zet de dagritme-component hem daar (of, als hij er intussen zou zijn, op zijn huidige stop).
 */
USTRUCT()
struct FEWSavedNPC
{
	GENERATED_BODY()

	/** "<kaartpakket>.<actornaam>" (zie UEWPopulationSubsystem::MakeKey). */
	UPROPERTY()
	FName Key;

	UPROPERTY()
	FVector Location = FVector::ZeroVector;

	UPROPERTY()
	FRotator Rotation = FRotator::ZeroRotator;

	/** Stop waar hij heen ging of was (index in Stops), -1 = nog geen. */
	UPROPERTY()
	int32 ActiveStop = INDEX_NONE;

	/** Was hij bij die stop aangekomen (bezig met de activiteit)? */
	UPROPERTY()
	bool bArrived = false;

	/** Speltijd van dit record (uur en dag van het jaar); DayOfYear 0 = onbekend. */
	UPROPERTY()
	float TimeOfDay = 0.f;

	UPROPERTY()
	int32 DayOfYear = 0;

	/** Gevoelens (UEWFeelingsComponent, save-versie 6); alleen geldig als bHasFeelings. */
	UPROPERTY()
	bool bHasFeelings = false;

	UPROPERTY()
	FEWFeelingsState Feelings;
};

/**
 * Eén savebestand: speler + wereld. De wereld bestaat uit de toestand van IEWSaveable-actors
 * (op actornaam, die is stabiel in World Partition), actors die uit het level verdwenen zijn
 * (opgepakt, vernietigd) en wereldfeiten voor het latere causaliteitssysteem.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	/** Ophogen bij een formaatwijziging; oudere saves kunnen dan omgezet of geweigerd worden. */
	static constexpr int32 CurrentVersion = 6; // 2: DynamicActors, 3: Clock, 4: actorsleutels met kaartnaam, 5: NPCs, 6: NPC-gevoelens

	UPROPERTY()
	int32 Version = CurrentVersion;

	UPROPERTY()
	FDateTime SavedAt;

	/** Pakketnaam van de kaart, zonder PIE-voorvoegsel. */
	UPROPERTY()
	FString MapPackage;

	UPROPERTY()
	FEWSavedPlayer Player;

	UPROPERTY()
	TMap<FName, FEWSavedActor> Actors;

	UPROPERTY()
	TSet<FName> RemovedActors;

	/** Tijdens het spel gespawnde actors (sinds versie 2). */
	UPROPERTY()
	TArray<FEWSavedDynamicActor> DynamicActors;

	/** Wereldfeiten, bijv. "Quest.Molen.Afgebrand" = 1. */
	UPROPERTY()
	TMap<FName, int32> Facts;

	/** Tijd van de dag en weer (sinds versie 3; leeg bij een kaart zonder tijd/weer). */
	UPROPERTY()
	FEWSavedClock Clock;

	/** NPC's met dagritme: waar ze waren (sinds versie 5; leeg in oudere saves, dan beginnen ze op hun spawnplek). */
	UPROPERTY()
	TArray<FEWSavedNPC> NPCs;
};
