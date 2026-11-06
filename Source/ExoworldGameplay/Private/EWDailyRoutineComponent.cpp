#include "EWDailyRoutineComponent.h"

#include "AIController.h"
#include "EWCharacter.h"
#include "EWTimeWeatherSubsystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "NavigationSystem.h"
#include "Navigation/PathFollowingComponent.h"

UEWDailyRoutineComponent::UEWDailyRoutineComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 1.f;   // een dagritme hoeft niet elke frame
}

void UEWDailyRoutineComponent::BeginPlay()
{
	Super::BeginPlay();
	if (UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))
	{
		Nav->RegisterInvoker(*GetOwner(), NavGenerationRadius, NavRemovalRadius, FNavAgentSelector(), ENavigationInvokerPriority::Default);
	}
	if (AEWCharacter* Character = Cast<AEWCharacter>(GetOwner()))
	{
		Character->SetWantsToWalk(true);   // NPC's wandelen
	}
}

void UEWDailyRoutineComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))
	{
		Nav->UnregisterInvoker(*GetOwner());
	}
	Super::EndPlay(EndPlayReason);
}

int32 UEWDailyRoutineComponent::FindStopForHour(float Hour) const
{
	int32 Best = INDEX_NONE;
	float BestStart = -1.f;
	int32 Latest = INDEX_NONE;
	float LatestStart = -1.f;
	for (int32 i = 0; i < Stops.Num(); ++i)
	{
		const float Start = Stops[i].StartHour;
		if (Start <= Hour && Start > BestStart)
		{
			Best = i;
			BestStart = Start;
		}
		if (Start > LatestStart)
		{
			Latest = i;
			LatestStart = Start;
		}
	}
	return Best != INDEX_NONE ? Best : Latest;   // vóór de eerste stop van de dag: nog bij de laatste van gisteren
}

void UEWDailyRoutineComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (Stops.Num() == 0)
	{
		return;
	}
	const UEWTimeWeatherSubsystem* TW = GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>();
	const float Hour = TW ? TW->GetTimeOfDay() : 12.f;
	const int32 Wanted = FindStopForHour(Hour);
	if (Wanted != ActiveStop)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: %.1f uur -> %s (stop %d)"), *GetOwner()->GetName(), Hour,
			*Stops[Wanted].Activity.ToString(), Wanted);
		ActiveStop = Wanted;
		MoveToActiveStop();
		return;
	}
	// onderweg vastgelopen of niet begonnen (navmesh nog niet klaar): elke paar seconden opnieuw proberen
	const APawn* Pawn = Cast<APawn>(GetOwner());
	const AAIController* AI = Pawn ? Cast<AAIController>(Pawn->GetController()) : nullptr;
	const float Dist = FVector::Dist2D(GetOwner()->GetActorLocation(), Stops[ActiveStop].Location);
	if (AI && Dist > Stops[ActiveStop].AcceptRadius * 1.5f && AI->GetMoveStatus() == EPathFollowingStatus::Idle)
	{
		RetryTimer -= DeltaTime;
		if (RetryTimer <= 0.f)
		{
			RetryTimer = 3.f;
			MoveToActiveStop();
		}
	}
}

void UEWDailyRoutineComponent::MoveToActiveStop()
{
	APawn* Pawn = Cast<APawn>(GetOwner());
	AAIController* AI = Pawn ? Cast<AAIController>(Pawn->GetController()) : nullptr;
	if (!AI || !Stops.IsValidIndex(ActiveStop))
	{
		return;
	}
	const FEWRoutineStop& Stop = Stops[ActiveStop];
	// stops liggen vaak bij/in een gebouw (geen navmesh): naar de dichtstbijzijnde begaanbare plek binnen 6 m
	FVector Goal = Stop.Location;
	bool bOnNav = false;
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	if (Nav)
	{
		FNavLocation Projected;
		if (Nav->ProjectPointToNavigation(Stop.Location, Projected, FVector(1000.f, 1000.f, 500.f)))
		{
			Goal = Projected.Location;
			bOnNav = true;
		}
	}
	// De navmesh bestaat alleen rond invokers (NavGenerationRadius): ligt het doel daarbuiten, dan eerst een tussendoel
	// aan de rand ervan, richting het doel. Bij de volgende poging is de navmesh met de NPC meegeschoven.
	if (!bOnNav && Nav)
	{
		const FVector From = GetOwner()->GetActorLocation();
		const FVector Dir = (Stop.Location - From).GetSafeNormal2D();
		const float Step = FMath::Min(FVector::Dist2D(From, Stop.Location), NavGenerationRadius * 0.7f);
		FNavLocation Mid;
		if (Nav->ProjectPointToNavigation(From + Dir * Step, Mid, FVector(800.f, 800.f, 500.f)))
		{
			Goal = Mid.Location;
		}
	}
	const EPathFollowingRequestResult::Type Result = AI->MoveToLocation(Goal, bOnNav ? Stop.AcceptRadius : 50.f, true, true, false, false);
	if (Result == EPathFollowingRequestResult::Failed)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: geen pad naar %s (navmesh nog niet klaar?)"), *GetOwner()->GetName(), *Stop.Location.ToCompactString());
	}
}

static FAutoConsoleCommandWithWorld GEWNPCInfoCommand(
	TEXT("ew.NPCInfo"),
	TEXT("ew.NPCInfo - logt elke NPC met dagritme: plek, activiteit, afstand tot de stop, of hij loopt."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		int32 N = 0;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			const UEWDailyRoutineComponent* R = It->FindComponentByClass<UEWDailyRoutineComponent>();
			if (!R)
			{
				continue;
			}
			++N;
			const int32 S = R->GetActiveStop();
			const FVector Target = R->Stops.IsValidIndex(S) ? R->Stops[S].Location : FVector::ZeroVector;
			const AAIController* AI = Cast<AAIController>(It->GetController());
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: op %s, %s, nog %.0f cm, snelheid %.0f, AI %s, status %d"), *It->GetName(),
				*It->GetActorLocation().ToCompactString(), *R->GetActivity().ToString(), FVector::Dist2D(It->GetActorLocation(), Target),
				It->GetVelocity().Size2D(), AI ? TEXT("ja") : TEXT("nee"), AI ? static_cast<int32>(AI->GetMoveStatus()) : -1);
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] %d NPC's met dagritme"), N);
	}));
