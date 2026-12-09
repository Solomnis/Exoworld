#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "EWQuestSubsystem.generated.h"

/** Eén stap van een quest: klaar zodra feit `Fact` >= `Value`. */
USTRUCT(BlueprintType)
struct FEWQuestStep
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Quest") FName Id;
	/** Korte doelzin voor de speler ("Haal touw op de markt"). */
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FString Goal;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FName Fact;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") int32 Value = 1;
	/** Hulpzin als de speler te lang in deze stap blijft (QUESTS: "Berend haalt je op"). Leeg = geen. */
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FString Hint;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FString HintSpeaker;
	/** "Berend haalt je op" (T7, 2026-12-09): plek waar de speler na lang wegblijven neergezet wordt (UE-cm; nul = niet). */
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FVector FetchLocation = FVector::ZeroVector;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") float FetchYaw = 0.f;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FString FetchLine;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FString FetchSpeaker;
	/** Actortag van wie je ophaalt ("ophalen_npc", REGISSEUR v0.9 T7): hij staat in beeld als het scherm weer opengaat. */
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FName FetchNpc;
};

USTRUCT(BlueprintType)
struct FEWQuestDef
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Quest") FName Id;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FString Title;
	/** Quest begint zodra dit feit >= StartValue (leeg = altijd gestart). */
	UPROPERTY(BlueprintReadOnly, Category = "Quest") FName StartFact;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") int32 StartValue = 1;
	UPROPERTY(BlueprintReadOnly, Category = "Quest") TArray<FEWQuestStep> Steps;
	/** Na zoveel seconden speeltijd zonder voortgang in een stap komt de hulpzin (0 = nooit). */
	UPROPERTY(BlueprintReadOnly, Category = "Quest") float HintAfterSeconds = 0.f;
	/** Na zoveel seconden speeltijd zonder voortgang haalt iemand je op (FetchLocation van de stap; 0 = nooit). */
	UPROPERTY(BlueprintReadOnly, Category = "Quest") float FetchAfterSeconds = 0.f;
};

/**
 * Questsysteem (order 002, HQ01). Quests staan als data in `Config/EWQuests.json`; voortgang leeft helemaal in de
 * wereldfeiten van UEWSaveSubsystem, dus opslaan/laden werkt vanzelf. Huidige stap = eerste stap waarvan het feit nog
 * niet gehaald is; die wordt ook als feit `<Quest>.Stap` bewaard (0 = niet gestart, 1..N = stap, N+1 = klaar).
 * Gameplay zet alleen feiten (gesprek, oppakken, trigger); dit systeem rekent de stap uit.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWQuestSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UEWQuestSubsystem* Get(const UObject* WorldContext);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Leest quests uit JSON (formaat: zie Config/EWQuests.json). False + Error bij een fout. */
	static bool ParseQuests(const FString& Json, TArray<FEWQuestDef>& Out, FString& Error);

	/** 0 = niet gestart, 1..N = huidige stap (1-gebaseerd), N+1 = klaar. */
	static int32 EvaluateStep(const FEWQuestDef& Quest, TFunctionRef<int32(FName)> GetFact);

	static FName StepFactName(FName Quest);

	UFUNCTION(BlueprintPure, Category = "Quest")
	int32 GetStep(FName Quest) const;

	UFUNCTION(BlueprintPure, Category = "Quest")
	bool IsComplete(FName Quest) const;

	/** Doelzin van de huidige stap; leeg als niet gestart of klaar. */
	UFUNCTION(BlueprintPure, Category = "Quest")
	FString GetCurrentGoal(FName Quest) const;

	const TArray<FEWQuestDef>& GetQuests() const { return Quests; }
	const FEWQuestDef* FindQuest(FName Quest) const;

	/** Rekent alle quests opnieuw uit en schrijft `<Quest>.Stap`. */
	void Refresh();

	bool Reload();

	DECLARE_MULTICAST_DELEGATE_TwoParams(FEWOnQuestStep, FName /*Quest*/, int32 /*Step*/);
	FEWOnQuestStep OnQuestStep;

private:
	void HandleFactChanged(FName Fact, int32 Value);
	bool TickHints(float DeltaSeconds);

	/** Speeltijd sinds de laatste stapwissel, per quest. */
	TMap<FName, float> TimeInStep;
	/** Speeltijd zonder voortgang voor het ophalen (los van TimeInStep: die gaat na elke hulpzin terug naar 0). */
	TMap<FName, float> TimeAway;
	void FetchPlayer(UWorld* World, const FEWQuestDef& Quest, int32 Step);
	/** Zet de ophaler neer voor de speler (of draait de speler naar hem toe als hij er al staat). */
	void PlaceFetcher(UWorld* World, APawn* Player, FName Tag, const FVector& Where, float Yaw);
	/** Ophaler die van zijn plek is gehaald, en die plek: terug zodra de speler hem niet meer ziet. */
	TWeakObjectPtr<AActor> FetchedNpc;
	FTransform FetchedNpcHome;
	void TickFetchedNpc(UWorld* World);
	FTSTicker::FDelegateHandle HintTicker;
	/** Speeltijd (World->GetTimeSeconds) bij de vorige tik: de ticker geeft alleen de frametijd door. */
	double LastHintTick = -1.0;

	TArray<FEWQuestDef> Quests;
	FDelegateHandle FactHandle;
	bool bRefreshing = false;
};
