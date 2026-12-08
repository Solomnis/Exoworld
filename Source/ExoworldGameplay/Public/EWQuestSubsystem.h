#pragma once

#include "CoreMinimal.h"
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

	TArray<FEWQuestDef> Quests;
	FDelegateHandle FactHandle;
	bool bRefreshing = false;
};
