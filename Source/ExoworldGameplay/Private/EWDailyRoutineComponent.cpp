#include "EWDailyRoutineComponent.h"

#include "AIController.h"
#include "AITypes.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "EWAppearanceComponent.h"
#include "EWCharacter.h"
#include "EWPopulationSubsystem.h"
#include "EWSaveGame.h"
#include "EWSaveSubsystem.h"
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
	PrimaryComponentTick.TickInterval = 1.f;   // een dagritme hoeft niet elke frame (gespreid in BeginPlay)
}

void UEWDailyRoutineComponent::BeginPlay()
{
	Super::BeginPlay();
	// niet alle NPC's in dezelfde frame laten beslissen en pathfinden (review NPC-4)
	SetComponentTickIntervalAndCooldown(FMath::FRandRange(0.8f, 1.2f));
	if (UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))
	{
		Nav->RegisterInvoker(*GetOwner(), NavGenerationRadius, NavRemovalRadius, FNavAgentSelector(), ENavigationInvokerPriority::Default);
	}
	if (AEWCharacter* Character = Cast<AEWCharacter>(GetOwner()))
	{
		Character->SetWantsToWalk(true);   // NPC's wandelen
		// Motion matching (GASP) kiest animaties op versnelling. Bij AI-paden zet de CMC standaard alleen de snelheid
		// (versnelling 0) -> de AnimBP ziet steeds start/stop en de NPC "trippelt" met snelle kleine pasjes.
		// Met versnelling langs het pad loopt hij zoals de speler.
		if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
		{
			Move->GetNavMovementProperties()->bUseAccelerationForPaths = true;
			Move->bRequestedMoveUseAcceleration = true;
		}
	}
	if (UEWPopulationSubsystem* Population = UEWPopulationSubsystem::Get(this))
	{
		Population->RegisterNPC(this);
		// Meteen naar de bewaarde plek, zodat hij niet eerst ~1 s op zijn spawnplek (de Markt) staat tot de eerste tick.
		// De keuze van de stop (en of hij intussen al bij zijn stop zou zijn) volgt in de eerste tick, na het terugzetten van de klok.
		if (const FEWSavedNPC* Record = Population->FindRecord(UEWPopulationSubsystem::MakeKey(GetOwner())))
		{
			const FEWSavedNPC Copy = *Record;
			TeleportTo(Copy.Location, Copy.Rotation);
		}
	}
}

void UEWDailyRoutineComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	UnbindMoveFinished();
	// eerst de plek bewaren (bij uitladen van de cel), dan pas de rest afbreken
	if (UEWPopulationSubsystem* Population = UEWPopulationSubsystem::Get(this))
	{
		Population->UnregisterNPC(this, EndPlayReason);
	}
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
	const int32 Day = TW ? TW->GetDayOfYear() : 0;

	if (!bStarted)
	{
		// Na ew.Load zet de save de klok pas een frame later terug; tot dan niet kiezen (anders eerst de stop van de
		// begintijd van de kaart). Hooguit 5 s wachten.
		const UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this);
		StartWait += DeltaTime;
		if (Saves && Saves->HasPendingClock() && StartWait < 5.f)
		{
			return;
		}
		bStarted = true;
		RestoreFromPopulation(Hour, Day);
	}

	const int32 Wanted = FindStopForHour(Hour);
	if (Wanted != ActiveStop)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: %.1f uur -> %s (stop %d)"), *GetOwner()->GetName(), Hour,
			*Stops[Wanted].Activity.ToString(), Wanted);
		StopActivity();
		ActiveStop = Wanted;
		bArrived = false;
		FailedAttempts = 0;
		PartialArrivals = 0;
		RetryTimer = 0.f;
		MoveToActiveStop();
		return;
	}
	if (bArrived)
	{
		return;
	}
	// een mislukte of geblokkeerde beweging: na een korte pauze opnieuw
	if (RetryTimer > 0.f)
	{
		RetryTimer -= DeltaTime;
		if (RetryTimer <= 0.f)
		{
			RetryTimer = 0.f;
			MoveToActiveStop();
		}
		return;
	}
	// Waakhond: geen beweging actief en niets gepland (melding gemist, controller pas later toegewezen, iemand anders
	// stopte de beweging): opnieuw beginnen.
	const APawn* Pawn = Cast<APawn>(GetOwner());
	const AAIController* AI = Pawn ? Cast<AAIController>(Pawn->GetController()) : nullptr;
	if (!AI || AI->GetMoveStatus() == EPathFollowingStatus::Idle)
	{
		MoveToActiveStop();
	}
}

void UEWDailyRoutineComponent::ScheduleRetry(float Seconds)
{
	RetryTimer = FMath::Max(Seconds, 0.1f);
}

void UEWDailyRoutineComponent::Arrive()
{
	bArrived = true;
	FailedAttempts = 0;
	PartialArrivals = 0;
	RetryTimer = 0.f;
	if (!bDoingActivity)
	{
		StartActivity();
	}
}

void UEWDailyRoutineComponent::StartActivity()
{
	bDoingActivity = true;
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	UAnimSequenceBase* Seq = Stops.IsValidIndex(ActiveStop) ? Stops[ActiveStop].Animation.Get() : nullptr;
	if (Anim && Seq)
	{
		Anim->PlaySlotAnimationAsDynamicMontage(Seq, TEXT("DefaultSlot"), 0.4f, 0.4f, 1.f, 10000);
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: begint met %s%s"), *GetOwner()->GetName(), *GetActivity().ToString(),
		Seq ? *FString::Printf(TEXT(" (%s)"), *Seq->GetName()) : TEXT(""));
}

void UEWDailyRoutineComponent::StopActivity()
{
	if (!bDoingActivity)
	{
		return;
	}
	bDoingActivity = false;
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr)
	{
		Anim->StopSlotAnimation(0.4f, TEXT("DefaultSlot"));
	}
}

bool UEWDailyRoutineComponent::ProjectStop(int32 StopIndex, FVector& OutGoal) const
{
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	if (!Nav || !Stops.IsValidIndex(StopIndex))
	{
		return false;
	}
	FNavLocation Projected;
	if (Nav->ProjectPointToNavigation(Stops[StopIndex].Location, Projected, FVector(1000.f, 1000.f, 500.f)))
	{
		OutGoal = Projected.Location;
		return true;
	}
	return false;
}

void UEWDailyRoutineComponent::BindMoveFinished(AAIController* AI)
{
	UPathFollowingComponent* PathFollowing = AI ? AI->GetPathFollowingComponent() : nullptr;
	if (PathFollowing == BoundPathFollowing.Get())
	{
		return;
	}
	UnbindMoveFinished();
	if (PathFollowing)
	{
		MoveFinishedHandle = PathFollowing->OnRequestFinished.AddUObject(this, &UEWDailyRoutineComponent::OnMoveFinished);
		BoundPathFollowing = PathFollowing;
	}
}

void UEWDailyRoutineComponent::UnbindMoveFinished()
{
	if (UPathFollowingComponent* PathFollowing = BoundPathFollowing.Get())
	{
		PathFollowing->OnRequestFinished.Remove(MoveFinishedHandle);
	}
	BoundPathFollowing.Reset();
	MoveFinishedHandle.Reset();
}

void UEWDailyRoutineComponent::MoveToActiveStop()
{
	APawn* Pawn = Cast<APawn>(GetOwner());
	AAIController* AI = Pawn ? Cast<AAIController>(Pawn->GetController()) : nullptr;
	if (!AI || !Stops.IsValidIndex(ActiveStop))
	{
		ScheduleRetry(2.f);   // nog geen controller (wordt soms pas na BeginPlay toegewezen)
		return;
	}
	BindMoveFinished(AI);
	const FEWRoutineStop& Stop = Stops[ActiveStop];
	// stops liggen vaak bij/in een gebouw (geen navmesh): naar de dichtstbijzijnde begaanbare plek binnen 10 m
	FVector Goal = Stop.Location;
	const bool bOnNav = ProjectStop(ActiveStop, Goal);
	// De navmesh bestaat alleen rond invokers (NavGenerationRadius): ligt het doel daarbuiten, dan eerst een tussendoel
	// aan de rand ervan, richting het doel. Na dat been is de navmesh met de NPC meegeschoven.
	if (!bOnNav)
	{
		if (const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))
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
	}
	bFinalLeg = bOnNav;
	CurrentGoal = Goal;

	bRequestingMove = true;
	const EPathFollowingRequestResult::Type Result = AI->MoveToLocation(Goal, bOnNav ? Stop.AcceptRadius : 50.f, true, true, false, false);
	bRequestingMove = false;

	switch (Result)
	{
	case EPathFollowingRequestResult::RequestSuccessful:
		MoveRequestID = AI->GetCurrentMoveRequestID().GetID();
		RetryTimer = 0.f;
		break;
	case EPathFollowingRequestResult::AlreadyAtGoal:
		MoveRequestID = MAX_uint32;
		if (bFinalLeg)
		{
			Arrive();
		}
		else
		{
			ScheduleRetry(2.f);   // aan de rand van de navmesh: even wachten tot die met de NPC meegeschoven is
		}
		break;
	default:
		MoveRequestID = MAX_uint32;
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: geen pad naar %s (navmesh nog niet klaar?)"), *GetOwner()->GetName(), *Stop.Location.ToCompactString());
		ScheduleRetry(3.f);
		break;
	}
}

void UEWDailyRoutineComponent::OnMoveFinished(FAIRequestID RequestID, const FPathFollowingResult& Result)
{
	// tijdens onze eigen aanvraag (de vorige beweging wordt afgebroken, of meteen klaar) of een andere/oudere aanvraag: negeren
	if (bRequestingMove || RequestID.GetID() != MoveRequestID)
	{
		return;
	}
	MoveRequestID = MAX_uint32;
	if (bArrived || !Stops.IsValidIndex(ActiveStop))
	{
		return;
	}
	const float DistToGoal = FVector::Dist2D(GetOwner()->GetActorLocation(), CurrentGoal);
	if (Result.IsSuccess())
	{
		FailedAttempts = 0;
		if (!bFinalLeg)
		{
			MoveToActiveStop();   // tussendoel gehaald: meteen het volgende been, zonder stil te staan
			return;
		}
		// Een gedeeltelijk pad (doel nog buiten de navmesh) meldt ook "gelukt" aan het eind van het stuk: dan verder lopen,
		// maar hooguit drie keer (anders staat hij eindeloos te proberen bij een doel dat niet te bereiken is).
		if (DistToGoal > Stops[ActiveStop].AcceptRadius + 300.f && PartialArrivals < 3)
		{
			++PartialArrivals;
			MoveToActiveStop();
			return;
		}
		Arrive();
		return;
	}
	// door iemand anders vervangen (nieuwe MoveTo): die beslist
	if (Result.HasFlag(FPathFollowingResultFlags::NewRequest))
	{
		return;
	}
	// geblokkeerd, van het pad af of afgebroken: kort wachten en opnieuw. Al bijna bij het einddoel en het lukt steeds niet:
	// dan hier de activiteit doen (in plaats van eindeloos proberen).
	++FailedAttempts;
	if (bFinalLeg && FailedAttempts >= 3 && DistToGoal < 600.f)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: einddoel niet helemaal bereikbaar (%.0f cm), activiteit hier"), *GetOwner()->GetName(), DistToGoal);
		Arrive();
		return;
	}
	ScheduleRetry(FMath::FRandRange(1.f, 2.f));
}

void UEWDailyRoutineComponent::CaptureRecord(FEWSavedNPC& Out) const
{
	const AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}
	Out.Location = Owner->GetActorLocation();
	Out.Rotation = Owner->GetActorRotation();
	Out.ActiveStop = ActiveStop;
	Out.bArrived = bArrived;
	const UEWTimeWeatherSubsystem* TW = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	Out.TimeOfDay = TW ? TW->GetTimeOfDay() : 0.f;
	Out.DayOfYear = TW ? TW->GetDayOfYear() : 0;
}

void UEWDailyRoutineComponent::TeleportTo(const FVector& Location, const FRotator& Rotation)
{
	AActor* Owner = GetOwner();
	Owner->SetActorLocationAndRotation(Location, FRotator(0.f, Rotation.Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
	if (AEWCharacter* Character = Cast<AEWCharacter>(Owner))
	{
		Character->WaitForGround();   // World Partition: de grond daar is misschien nog niet geladen
	}
}

bool UEWDailyRoutineComponent::RestoreFromPopulation(float Hour, int32 Day)
{
	const UEWPopulationSubsystem* Population = UEWPopulationSubsystem::Get(this);
	const FEWSavedNPC* Found = Population ? Population->FindRecord(UEWPopulationSubsystem::MakeKey(GetOwner())) : nullptr;
	if (!Found || !Stops.Num())
	{
		return false;
	}
	const FEWSavedNPC Record = *Found;
	const int32 Wanted = FindStopForHour(Hour);

	// verstreken spelseconden sinds het record (over de jaarwisseling heen)
	double Elapsed = 0.0;
	if (Record.DayOfYear > 0 && Day > 0)
	{
		Elapsed = (Day - Record.DayOfYear) * 86400.0 + (Hour - Record.TimeOfDay) * 3600.0;
		if (Elapsed < 0.0)
		{
			Elapsed += 365.0 * 86400.0;
		}
	}

	TeleportTo(Record.Location, Record.Rotation);

	// stond hij al bij de stop die nu nog geldt: gewoon verder met de activiteit
	if (Wanted == Record.ActiveStop && Record.bArrived)
	{
		ActiveStop = Wanted;
		Arrive();
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: terug op zijn plek (%s)"), *GetOwner()->GetName(), *GetActivity().ToString());
		return true;
	}

	// onderweg, of intussen een nieuwe stop: zou hij er al zijn? Dan meteen daar (op de navmesh bij de stop).
	// Alleen na een echte afwezigheid (>= 10 spelminuten): na ew.Load of kort uitladen loopt hij gewoon verder vanaf de
	// bewaarde plek (anders "springt" hij zichtbaar tientallen meters; test 2026-11-07: smid 34 m na 1 s laden).
	const double Remaining = FVector::Dist2D(Record.Location, Stops[Wanted].Location);
	FVector Goal;
	if (Elapsed >= 600.0 && Elapsed * RestoreWalkSpeed >= Remaining && ProjectStop(Wanted, Goal))
	{
		TeleportTo(Goal + FVector(0.f, 0.f, GetOwner()->GetSimpleCollisionHalfHeight()), Record.Rotation);
		ActiveStop = Wanted;
		Arrive();
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: intussen bij %s (%.0f spelminuten weg)"), *GetOwner()->GetName(),
			*GetActivity().ToString(), Elapsed / 60.0);
		return true;
	}

	// anders: vanaf de bewaarde plek verder lopen (de tick kiest de stop en vraagt het pad aan)
	ActiveStop = INDEX_NONE;
	bArrived = false;
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: loopt verder vanaf %s"), *GetOwner()->GetName(), *Record.Location.ToCompactString());
	return true;
}

static FAutoConsoleCommandWithWorld GEWNPCInfoCommand(
	TEXT("ew.NPCInfo"),
	TEXT("ew.NPCInfo - logt elke NPC met dagritme: plek, activiteit, afstand tot de stop, of hij loopt of aangekomen is, animatiedetail."),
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
			const UEWAppearanceComponent* Look = It->FindComponentByClass<UEWAppearanceComponent>();
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: op %s, %s, nog %.0f cm, snelheid %.0f, AI %s, status %d, %s, detail %d"), *It->GetName(),
				*It->GetActorLocation().ToCompactString(), *R->GetActivity().ToString(), FVector::Dist2D(It->GetActorLocation(), Target),
				It->GetVelocity().Size2D(), AI ? TEXT("ja") : TEXT("nee"), AI ? static_cast<int32>(AI->GetMoveStatus()) : -1,
				R->HasArrived() ? TEXT("aangekomen") : TEXT("onderweg"), Look ? Look->GetAnimDetail() : -1);
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] %d NPC's met dagritme"), N);
	}));
