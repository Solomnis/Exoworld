#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWDailyRoutineComponent.generated.h"

/** Eén stop in een dagritme: vanaf StartHour gaat de NPC naar Location en doet daar Activity. */
USTRUCT(BlueprintType)
struct FEWRoutineStop
{
	GENERATED_BODY()

	/** Uur van de dag (0-24) waarop deze stop begint; de stop loopt tot de volgende. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	float StartHour = 8.f;

	/** Wereldplek van de stop. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	FVector Location = FVector::ZeroVector;

	/** Wat de NPC daar doet (werken, markt, kerk, eten, slapen ...); later gekoppeld aan Smart Objects. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	FName Activity = TEXT("Rondhangen");

	/** Hoe dichtbij is "aangekomen" (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	float AcceptRadius = 120.f;

	/** Animatie (lus in de DefaultSlot) zolang de NPC hier is; leeg = gewoon staan. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	TObjectPtr<class UAnimSequenceBase> Animation = nullptr;
};

/**
 * Dagritme v1 voor NPC's: kiest bij de tijd van de dag (UEWTimeWeatherSubsystem) de actieve stop en laat de
 * AI-controller er via de navmesh heen lopen (wandeltempo). Registreert de eigenaar als navigation invoker, zodat
 * de navmesh alleen rond NPC's en de speler wordt gebouwd. Later: StateTree + Smart Objects voor de activiteiten.
 * Console: ew.NPCInfo.
 */
UCLASS(ClassGroup = Exoworld, meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWDailyRoutineComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWDailyRoutineComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	TArray<FEWRoutineStop> Stops;

	/** Navmesh rond deze NPC (cm): binnen Generation wordt gebouwd, buiten Removal weggehaald. */
	UPROPERTY(EditAnywhere, Category = "Routine")
	float NavGenerationRadius = 3000.f;

	UPROPERTY(EditAnywhere, Category = "Routine")
	float NavRemovalRadius = 5000.f;

	UFUNCTION(BlueprintPure, Category = "Routine")
	int32 GetActiveStop() const { return ActiveStop; }

	UFUNCTION(BlueprintPure, Category = "Routine")
	FName GetActivity() const { return Stops.IsValidIndex(ActiveStop) ? Stops[ActiveStop].Activity : NAME_None; }

	/** Index van de stop die bij dit uur hoort (de laatste met StartHour <= Hour; voor de eerste: de laatste van gisteren). */
	int32 FindStopForHour(float Hour) const;

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	void MoveToActiveStop();

	void StartActivity();
	void StopActivity();

	int32 ActiveStop = INDEX_NONE;
	float RetryTimer = 0.f;
	bool bDoingActivity = false;
};
