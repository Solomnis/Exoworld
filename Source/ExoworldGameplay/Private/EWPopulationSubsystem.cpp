#include "EWPopulationSubsystem.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EWDailyRoutineComponent.h"
#include "ExoworldCore.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"
#include "UObject/Package.h"

UEWPopulationSubsystem* UEWPopulationSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UEWPopulationSubsystem>() : nullptr;
}

FName UEWPopulationSubsystem::MakeKey(const AActor* Actor)
{
	const UWorld* World = Actor ? Actor->GetWorld() : nullptr;
	if (!World)
	{
		return NAME_None;
	}
	// volledig kaartpakket (niet de korte naam): Era1500/L_Hattem en Era2026/L_Hattem botsen dan niet
	const FString Map = UWorld::RemovePIEPrefix(World->GetOutermost()->GetName());
	return FName(*FString::Printf(TEXT("%s.%s"), *Map, *Actor->GetName()));
}

void UEWPopulationSubsystem::RegisterNPC(UEWDailyRoutineComponent* Routine)
{
	if (Routine)
	{
		Active.RemoveAll([](const TWeakObjectPtr<UEWDailyRoutineComponent>& R) { return !R.IsValid(); });
		Active.AddUnique(Routine);
	}
}

void UEWPopulationSubsystem::UnregisterNPC(UEWDailyRoutineComponent* Routine, EEndPlayReason::Type Reason)
{
	if (!Routine)
	{
		return;
	}
	Active.Remove(Routine);
	// Alleen bij uitladen door streaming. Bij afsluiten of een kaartwissel (ew.Load) laadt World Partition de cellen ook uit
	// met RemovedFromWorld, maar dan is de wereld aan het afbreken: niet bewaren, anders overschrijft de oude wereld de
	// zojuist geladen records.
	const UWorld* World = Routine->GetWorld();
	if (Reason != EEndPlayReason::RemovedFromWorld || !World || World->bIsTearingDown)
	{
		return;
	}
	const FName Key = MakeKey(Routine->GetOwner());
	if (Key.IsNone())
	{
		return;
	}
	FEWSavedNPC& Record = Records.FindOrAdd(Key);
	Routine->CaptureRecord(Record);
	Record.Key = Key;
	UE_LOG(LogExoworld, Display, TEXT("[EW] populatie: %s uitgeladen op %s (stop %d%s)"), *Key.ToString(),
		*Record.Location.ToCompactString(), Record.ActiveStop, Record.bArrived ? TEXT(", aangekomen") : TEXT(""));
}

TArray<FEWSavedNPC> UEWPopulationSubsystem::CaptureRecords()
{
	for (const TWeakObjectPtr<UEWDailyRoutineComponent>& Weak : Active)
	{
		const UEWDailyRoutineComponent* Routine = Weak.Get();
		const FName Key = Routine ? MakeKey(Routine->GetOwner()) : NAME_None;
		if (!Key.IsNone())
		{
			FEWSavedNPC& Record = Records.FindOrAdd(Key);
			Routine->CaptureRecord(Record);
			Record.Key = Key;
		}
	}
	TArray<FEWSavedNPC> Out;
	Records.GenerateValueArray(Out);
	return Out;
}

void UEWPopulationSubsystem::SetRecords(const TArray<FEWSavedNPC>& InRecords)
{
	Records.Reset();
	for (const FEWSavedNPC& Record : InRecords)
	{
		if (!Record.Key.IsNone())
		{
			Records.Add(Record.Key, Record);
		}
	}
}

int32 UEWPopulationSubsystem::GetNumActive() const
{
	int32 N = 0;
	for (const TWeakObjectPtr<UEWDailyRoutineComponent>& Weak : Active)
	{
		N += Weak.IsValid() ? 1 : 0;
	}
	return N;
}

static FAutoConsoleCommandWithWorld GEWPopulationCommand(
	TEXT("ew.Population"),
	TEXT("ew.Population - logt de NPC-records van het populatiesubsystem (plek, stop, speltijd) en hoeveel NPC's er geladen zijn."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		UEWPopulationSubsystem* Population = UEWPopulationSubsystem::Get(World);
		if (!Population)
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] populatie: geen spel"));
			return;
		}
		const TArray<FEWSavedNPC> Records = Population->CaptureRecords();
		for (const FEWSavedNPC& R : Records)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] populatie: %s op %s, stop %d%s, dag %d %.2f uur"), *R.Key.ToString(),
				*R.Location.ToCompactString(), R.ActiveStop, R.bArrived ? TEXT(" (aangekomen)") : TEXT(""), R.DayOfYear, R.TimeOfDay);
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] populatie: %d records, %d NPC's geladen"), Population->GetNumRecords(), Population->GetNumActive());
	}));
