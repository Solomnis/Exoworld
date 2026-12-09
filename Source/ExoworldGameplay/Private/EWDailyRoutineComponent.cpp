#include "EWDailyRoutineComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "EWHearth.h"
#include "Navigation/NavLinkProxy.h"
#include "Camera/PlayerCameraManager.h"
#include "Containers/Ticker.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "EWTorchComponent.h"

#include "AIController.h"
#include "AITypes.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Character.h"
#include "Components/CapsuleComponent.h"
#include "Engine/OverlapResult.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "EWAppearanceComponent.h"
#include "EWCharacter.h"
#include "EWFeelingsComponent.h"
#include "EWHeldPropComponent.h"
#include "EWPopulationSubsystem.h"
#include "EWSaveGame.h"
#include "EWSaveSubsystem.h"
#include "EWSeat.h"
#include "EWSitComponent.h"
#include "EWTimeWeatherSubsystem.h"
#include "EWStreetGraphSubsystem.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "GameFramework/PlayerController.h"
#include "NavigationPath.h"
#include "NavigationSystem.h"
#include "TimerManager.h"
#include "UObject/UObjectIterator.h"
#include "Navigation/PathFollowingComponent.h"

// Roadmap "NPC's goedkoper op de game thread" (2026-11-23): CharacterMovement kostte op de Markt 2,6 ms voor 35 NPC's, terwijl
// de meesten stilstaan. Staand bezig (aangekomen, niet zittend): de bewegingscomponent tikt niet; bij vertrek weer aan.
/** Ziet de speler deze NPC? Het uiterlijk is een aangehangen MetaHuman (eigen mesh verborgen): die vragen (2026-11-26;
 *  AActor::WasRecentlyRendered gaf altijd "niet gezien", dus noodgrepen gebeurden ook in beeld). */
static bool IsSeen(const AActor* Actor, float Tolerance)
{
	if (const UEWAppearanceComponent* Look = Actor ? Actor->FindComponentByClass<UEWAppearanceComponent>() : nullptr)
	{
		return Look->WasRecentlyRendered(Tolerance);
	}
	return Actor && Actor->WasRecentlyRendered(Tolerance);
}

static TAutoConsoleVariable<bool> CVarEWNPCMoveSleep(TEXT("ew.NPCMoveSleep"), true,
	TEXT("1 = CharacterMovement van NPC's staat stil terwijl ze staand bezig zijn (aan het werk, praten); 0 = altijd aan."));

// Rest van dat roadmappunt: de onzichtbare mannequin draaide de hele GASP-AnimBP (motion matching enz.) terwijl de werklus
// in de DefaultSlot alles overschreef. Staand bezig: alleen de lus spelen (single node).
static TAutoConsoleVariable<bool> CVarEWNPCAnimSingle(TEXT("ew.NPCAnimSingle"), true,
	TEXT("1 = mannequin van een NPC die staand een werklus speelt draait alleen die lus (single node); 0 = de hele AnimBP."));

static TAutoConsoleVariable<bool> CVarEWNPCChoose(TEXT("ew.NPCChoose"), true,
	TEXT("NPC's kiezen in hun vrije tijd met utility-scores uit de gevoelens (1) of volgen alleen het vaste dagritme (0)."));

static TAutoConsoleVariable<bool> CVarEWNPCAltAnims(TEXT("ew.NPCAltAnims"), true,
	TEXT("1 = NPC's met AltAnimations wisselen van werklus (verfijnronde 4); 0 = steeds dezelfde lus (A/B-meting)."));

UEWDailyRoutineComponent::UEWDailyRoutineComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 1.f;   // een dagritme hoeft niet elke frame (gespreid in BeginPlay)
}

static TAutoConsoleVariable<int32> CVarEWNPCAvoid(TEXT("ew.NPCAvoid"), 1,
	TEXT("NPC's ontwijken elkaar onder het lopen (RVO); geldt voor NPC's die daarna starten."));

static FAutoConsoleCommandWithWorld GEWNPCOverlapsCommand(
	TEXT("ew.NPCOverlaps"),
	TEXT("ew.NPCOverlaps - telt paren NPC's binnen 45 cm van elkaar (door elkaar heen), lopend en totaal."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		TArray<APawn*> Npcs;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			if (It->FindComponentByClass<UEWDailyRoutineComponent>())
			{
				Npcs.Add(*It);
			}
		}
		int32 All = 0, Moving = 0;
		for (int32 i = 0; i < Npcs.Num(); ++i)
		{
			for (int32 j = i + 1; j < Npcs.Num(); ++j)
			{
				if (FVector::DistSquared(Npcs[i]->GetActorLocation(), Npcs[j]->GetActorLocation()) < FMath::Square(45.f))
				{
					++All;
					Moving += (Npcs[i]->GetVelocity().SizeSquared2D() > 400.f && Npcs[j]->GetVelocity().SizeSquared2D() > 400.f) ? 1 : 0;
				}
			}
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] overlap: %d paren binnen 45 cm (%d beide lopend)"), All, Moving);
	}));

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
			// ontwijken onderling (2026-11-26: twee lopende NPC's liepen door elkaar heen); RVO, uit met ew.NPCAvoid 0
			Move->bUseRVOAvoidance = CVarEWNPCAvoid.GetValueOnGameThread() != 0;
			Move->AvoidanceConsiderationRadius = 250.f;
			Move->AvoidanceWeight = 0.5f;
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

int32 UEWDailyRoutineComponent::FindStopForHour(float Hour, int32 Weekday) const
{
	const int32 Yesterday = Weekday < 0 ? -1 : (Weekday + 6) % 7;
	int32 Best = INDEX_NONE;
	float BestStart = -1.f;
	int32 Latest = INDEX_NONE;
	float LatestStart = -1.f;
	int32 AnyLatest = INDEX_NONE;
	float AnyLatestStart = -1.f;
	for (int32 i = 0; i < Stops.Num(); ++i)
	{
		if (Stops[i].bOptionOnly)
		{
			continue;
		}
		const float Start = Stops[i].StartHour;
		if (Start <= Hour && Start > BestStart && Stops[i].RunsOn(Weekday))
		{
			Best = i;
			BestStart = Start;
		}
		if (Start > LatestStart && Stops[i].RunsOn(Yesterday))
		{
			Latest = i;
			LatestStart = Start;
		}
		if (Start > AnyLatestStart)
		{
			AnyLatest = i;
			AnyLatestStart = Start;
		}
	}
	// vóór de eerste stop van de dag: nog bij de laatste van gisteren
	return Best != INDEX_NONE ? Best : Latest != INDEX_NONE ? Latest : AnyLatest;
}

static TAutoConsoleVariable<int32> CVarEWNPCColdStart(TEXT("ew.NPCColdStart"), 1,
	TEXT("Nieuw spel zonder bewaarde plek: NPC's beginnen meteen bij de stop van het uur (1) of lopen vanaf hun spawnplek (0)."));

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
		if (!RestoreFromPopulation(Hour, Day) && CVarEWNPCColdStart.GetValueOnGameThread())
		{
			// nieuw spel (geen bewaarde plek): meteen op de stop van dit uur, niet eerst vanaf de spawnplek (de Markt)
			// door de hele stad lopen (2026-11-26: om 6:20 liepen veel NPC's nog 50-200 m naar huis, de molenaar
			// kwam pas om 8:20 bij de molen)
			const int32 W = FindStopForHour(Hour, TW ? TW->GetWeekday() : -1);
			if (Stops.IsValidIndex(W))
			{
				// het navmesh-punt alleen als het op de hoogte van de stop ligt: anders koos de projectie soms een dak boven
				// de stop (test 2026-11-26: smidsknecht 3 m boven de smid, buurvrouw op een dak)
				FVector Goal;
				const float Half = GetOwner()->GetSimpleCollisionHalfHeight();
				const bool bNav = ProjectStop(W, Goal) && FMath::Abs(Goal.Z + Half - Stops[W].Location.Z) < 150.f;
				const FVector At = bNav ? Goal + FVector(0.f, 0.f, Half) : Stops[W].Location;
				const FVector From = GetOwner()->GetActorLocation();
				TeleportTo(At, GetOwner()->GetActorRotation());
				if (GetOwner()->GetActorLocation().Z - At.Z > 150.f)
				{
					// binnen in een gebouw neergezet duwt de botsing hem omhoog, het dak op (test 2026-11-26: waard en
					// meid in de herberg op 3,8 m): bij de eigen voordeur neerzetten (buitenpunt van de NavLink waarvan het
					// binnenpunt het dichtst bij de stop ligt) en naar binnen lopen; geen deur in de buurt -> spawnplek
					FVector Door = From;
					float Best = FMath::Square(1200.f);
					for (TActorIterator<ANavLinkProxy> L(GetWorld()); L; ++L)
					{
						const FTransform& LT = L->GetActorTransform();
						for (const FNavigationLink& Link : L->PointLinks)
						{
							const FVector In = LT.TransformPosition(Link.Right), Out = LT.TransformPosition(Link.Left);
							const float D = FVector::DistSquared(In, Stops[W].Location);
							if (D < Best)
							{
								Best = D;
								Door = Out + FVector(0.f, 0.f, GetOwner()->GetSimpleCollisionHalfHeight() + 10.f);
							}
						}
					}
					TeleportTo(Door, GetOwner()->GetActorRotation());
					UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: %s ligt binnen, loopt erheen (%s)"), *GetOwner()->GetName(), *Stops[W].Activity.ToString(),
						Door.Equals(From) ? TEXT("vanaf de spawnplek") : TEXT("vanaf de voordeur"));
				}
				else
				{
					ActiveStop = W;
					Route.Reset();
					ViaIndex = 0;
					SnapToFloor();
					Arrive();
					UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: begint bij %s"), *GetOwner()->GetName(), *GetActivity().ToString());
				}
			}
		}
	}

	const int32 Weekday = TW ? TW->GetWeekday() : -1;
	const int32 Wanted = ChooseStop(FindStopForHour(Hour, Weekday), Hour, Weekday);
	MaybeSwitchActivityAnim();
	MaybeGesture();
	MaybeKneel(Hour, TW ? TW->GetDayOfYear() : -1);
	UpdateTorch();
	RefreshAnimSingle();

	// Grond onder de voeten? Zo niet (World Partition: ver van de speler is het landschap niet geladen), dan de zweefstand.
	if (AEWCharacter* Character = Cast<AEWCharacter>(GetOwner()))
	{
		FHitResult Ground;
		// Eerst vlak onder de voeten (vloer, straat, landschap). In de zweefstand daarna ook van hoog naar het landschap
		// zoeken (hij kan onder of boven het maaiveld hangen). Alleen naar landschap zoeken ging mis op de testkaart
		// (vloer zonder landschap): bij het starten in de editor was de vloer een tel te laat geladen, de NPC ging de
		// zweefstand in en kwam er nooit meer uit (gemeld door de gebruiker, 2026-11-12).
		float Search = 200.f;
		bool bGround = Character->FindGround(Search, Ground);
		if (bGround && bOffWorld)
		{
			// een dak ver onder hem telt niet: de grond moet binnen 3 m onder zijn voeten liggen
			const float Feet = Character->GetActorLocation().Z - Character->GetSimpleCollisionHalfHeight();
			bGround = Ground.ImpactPoint.Z > Feet - 300.f;
		}
		if (!bGround && bOffWorld)
		{
			Search = 20000.f;
			bGround = Character->FindGround(Search, Ground);
		}
		if (!bGround && !bOffWorld)
		{
			EnterOffWorld();
		}
		else if (bGround && bOffWorld)
		{
			LeaveOffWorld(Search);
		}
		else if (bGround)
		{
			LastGroundZ = Character->GetActorLocation().Z;
			bHasGroundZ = true;
		}
	}
	if (bOffWorld)
	{
		TickOffWorld(DeltaTime, Wanted, Hour);
		return;
	}

	if (Wanted != ActiveStop)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: %.1f uur -> %s (stop %d)"), *GetOwner()->GetName(), Hour,
			*Stops[Wanted].Activity.ToString(), Wanted);
		const bool bWasSeated = StopActivity();
		ActiveStop = Wanted;
		ResetVia();
		bArrived = false;
		FailedAttempts = 0;
		PartialArrivals = 0;
		Stalls = 0;
		SetWideNav(false);
		RetryTimer = 0.f;
		if (bWasSeated)
		{
			ScheduleRetry(1.5f);   // eerst opstaan
		}
		else
		{
			MoveToActiveStop();
		}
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
	AAIController* AI = Pawn ? Cast<AAIController>(Pawn->GetController()) : nullptr;
	if (!AI || AI->GetMoveStatus() == EPathFollowingStatus::Idle)
	{
		StuckTime = 0.f;
		MoveToActiveStop();
		return;
	}
	// Waakhond 2: de padvolging zegt "lopen", maar hij komt al ~6 s niet van zijn plek (test 2026-11-07: boer bleef op de
	// terugweg minutenlang met status Moving en snelheid 0 staan nadat de navmesh rond hem vergroot was). Beweging
	// afbreken en opnieuw beginnen; telt als vastlopen (volgende tussendoel in een andere richting).
	const FVector Here = GetOwner()->GetActorLocation();
	if (AI->GetMoveStatus() != EPathFollowingStatus::Moving || FVector::Dist2D(Here, StuckCheckPos) > 100.f)
	{
		StuckCheckPos = Here;
		StuckTime = 0.f;
		return;
	}
	StuckTime += DeltaTime;
	if (StuckTime >= 6.f)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: staat stil tijdens het lopen (%.0f s), nieuw pad"), *GetOwner()->GetName(), StuckTime);
		StuckTime = 0.f;
		MoveRequestID = MAX_uint32;   // de melding van de afgebroken beweging negeren
		AI->StopMovement();
		if (OnVia() && Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].Via.Num() == 0)
		{
			++ViaIndex;                   // eigen route: dit tussenpunt overslaan (2026-11-26)
		}
		// steeds op dezelfde plek vast (koster op het kerkhof, 22x, 2026-11-26) en niemand kijkt: een stap richting het
		// doel op de navmesh
		const FVector StuckAt = GetOwner()->GetActorLocation();
		StuckSameSpot = FVector::Dist2D(StuckAt, LastStuckSpot) < 150.f ? StuckSameSpot + 1 : 1;
		LastStuckSpot = StuckAt;
		if (StuckSameSpot >= 3 && !IsSeen(GetOwner(), 2.f))
		{
			const FVector Dir = (GetTarget() - StuckAt).GetSafeNormal2D();
			FNavLocation Ahead;
			if (UNavigationSystemV1* NavSys = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
				NavSys && NavSys->ProjectPointToNavigation(StuckAt + Dir * 250.f, Ahead, FVector(150.f, 150.f, 250.f)))
			{
				UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: zit vast op %s, buiten beeld een stap verder"), *GetOwner()->GetName(),
					*StuckAt.ToCompactString());
				GetOwner()->TeleportTo(Ahead.Location + FVector(0.f, 0.f, GetOwner()->GetSimpleCollisionHalfHeight()), GetOwner()->GetActorRotation(),
					false, true);
				StuckSameSpot = 0;
			}
		}
		RegisterStall();
		ScheduleRetry(1.f);
	}
}

/** Het uiterlijk (MetaHuman) is een aangehangen actor: die verbergt niet vanzelf mee met de NPC. */
static void SetAttachedHidden(const AActor* Owner, bool bHidden)
{
	TArray<AActor*> Attached;
	Owner->GetAttachedActors(Attached, true, true);
	for (AActor* Actor : Attached)
	{
		Actor->SetActorHiddenInGame(bHidden);
	}
}

void UEWDailyRoutineComponent::EnterOffWorld()
{
	bOffWorld = true;
	AEWCharacter* Character = Cast<AEWCharacter>(GetOwner());
	if (AAIController* AI = Character ? Cast<AAIController>(Character->GetController()) : nullptr)
	{
		MoveRequestID = MAX_uint32;   // de melding van de afgebroken beweging negeren
		AI->StopMovement();
	}
	StopActivity();
	RetryTimer = 0.f;
	StuckTime = 0.f;
	Stalls = 0;
	SetWideNav(false);
	if (Character)
	{
		Character->HoldWithoutGround();
		Character->SetActorHiddenInGame(true);   // schuift zonder animatie: niet tonen
		SetAttachedHidden(Character, true);
		// tussen twee ticks kan hij al een stuk gevallen zijn: terug naar de hoogte waar nog grond was
		if (bHasGroundZ)
		{
			FVector Here = Character->GetActorLocation();
			Here.Z = LastGroundZ;
			Character->SetActorLocation(Here, false, nullptr, ETeleportType::TeleportPhysics);
		}
	}
	// onzichtbaar en alleen verschoven: beweging en animatie (mannequin + lichaam) hoeven niet te tikken (2026-11-23)
	SleepMovement(true);
	SetAnimFrozen(true);
	ActivitySeq = nullptr;   // StopActivity hierboven; voor de zekerheid
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: geen grond op %s, buiten het geladen gebied (zweefstand)"), *GetOwner()->GetName(),
		*GetOwner()->GetActorLocation().ToCompactString());
}

void UEWDailyRoutineComponent::LeaveOffWorld(float SearchAbove)
{
	bOffWorld = false;
	SleepMovement(false);
	SetAnimFrozen(false);
	if (AEWCharacter* Character = Cast<AEWCharacter>(GetOwner()))
	{
		Character->WaitForGround(SearchAbove);   // op de grond zetten, beweging weer aan
		Character->SetActorHiddenInGame(false);
		SetAttachedHidden(Character, false);
	}
	bSnapToNav = true;
	SnapTries = 0;
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: weer grond op %s, %s"), *GetOwner()->GetName(),
		*GetOwner()->GetActorLocation().ToCompactString(), bArrived ? TEXT("staat bij zijn stop") : TEXT("loopt verder"));
	if (bArrived)
	{
		Arrive();
	}
	else
	{
		ScheduleRetry(1.f);   // de navmesh rond hem even laten bouwen
	}
}

void UEWDailyRoutineComponent::TickOffWorld(float DeltaTime, int32 Wanted, float Hour)
{
	if (Wanted != ActiveStop)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: %.1f uur -> %s (stop %d, buiten het geladen gebied)"), *GetOwner()->GetName(), Hour,
			*Stops[Wanted].Activity.ToString(), Wanted);
		ActiveStop = Wanted;
		ResetVia();
		bArrived = false;
		FailedAttempts = 0;
		PartialArrivals = 0;
	}
	if (bArrived || !Stops.IsValidIndex(ActiveStop))
	{
		return;
	}
	AActor* Owner = GetOwner();
	const FEWRoutineStop& Stop = Stops[ActiveStop];
	const FVector Here = Owner->GetActorLocation();
	FVector Delta = GetTarget() - Here;
	Delta.Z = 0.f;
	const float Dist = Delta.Size();
	const float Step = OffWorldSpeed * FMath::Min(DeltaTime, 5.f);
	if (Dist <= FMath::Max(Step, GetTargetRadius()))
	{
		if (OnVia())
		{
			++ViaIndex;
			SkipUselessVia();
			return;
		}
		bArrived = true;   // de activiteit begint pas als er weer grond is (LeaveOffWorld)
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: bij %s (buiten het geladen gebied)"), *Owner->GetName(), *Stop.Activity.ToString());
		return;
	}
	const FVector Dir = Delta / Dist;
	Owner->SetActorLocationAndRotation(Here + Dir * Step, FRotator(0.f, Dir.Rotation().Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
}

bool UEWDailyRoutineComponent::SnapToNav()
{
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	AActor* Owner = GetOwner();
	const FVector From = Owner->GetActorLocation();
	FNavLocation Here;
	if (!Nav || Nav->ProjectPointToNavigation(From, Here, FVector(60.f, 60.f, 300.f)))
	{
		return true;   // staat al op de navmesh
	}
	if (Nav->ProjectPointToNavigation(From, Here, FVector(2000.f, 2000.f, 800.f)))
	{
		const FVector To = Here.Location + FVector(0.f, 0.f, Owner->GetSimpleCollisionHalfHeight() + 2.f);
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: landde naast de navmesh, %.0f cm verplaatst"), *Owner->GetName(), FVector::Dist(From, To));
		Owner->SetActorLocation(To, false, nullptr, ETeleportType::TeleportPhysics);
		return true;
	}
	return ++SnapTries >= 10;   // navmesh nog niet gebouwd: hooguit ~20 s wachten
}

void UEWDailyRoutineComponent::ScheduleRetry(float Seconds)
{
	RetryTimer = FMath::Max(Seconds, 0.1f);
}

void UEWDailyRoutineComponent::SetWideNav(bool bWide)
{
	GoodLegs = 0;
	if (bWide == bWideNav)
	{
		return;
	}
	bWideNav = bWide;
	if (UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))
	{
		// opnieuw registreren werkt de straal bij (Invokers.FindOrAdd)
		const float Gen = GetNavRadius();
		Nav->RegisterInvoker(*GetOwner(), Gen, Gen + (NavRemovalRadius - NavGenerationRadius), FNavAgentSelector(), ENavigationInvokerPriority::Default);
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: navmesh %s (%.0f m)"), *GetOwner()->GetName(),
		bWide ? TEXT("tijdelijk groter, zoekt een omweg") : TEXT("weer normaal"), GetNavRadius() / 100.f);
}

bool UEWDailyRoutineComponent::RegisterStall()
{
	++Stalls;
	if (Stalls >= 3 && !bWideNav)
	{
		SetWideNav(true);
		return true;
	}
	return false;
}

void UEWDailyRoutineComponent::SkipUselessVia()
{
	if (!Stops.IsValidIndex(ActiveStop))
	{
		return;
	}
	const FEWRoutineStop& Stop = Stops[ActiveStop];
	const float Own = FVector::Dist2D(GetOwner()->GetActorLocation(), Stop.Location);
	while (Route.IsValidIndex(ViaIndex) && FVector::Dist2D(Route[ViaIndex], Stop.Location) >= Own - 100.f)
	{
		++ViaIndex;
	}
}

// aan (2026-11-26): na de opstart-fix 0 overgeslagen, 55 tussenpunten gehaald; de vastlopers lagen niet aan de routes
static TAutoConsoleVariable<int32> CVarEWNPCStreetRoutes(TEXT("ew.NPCStreetRoutes"), 1,
	TEXT("1 = NPC's zoeken zelf een route over de stratengraaf als een stop geen eigen tussenpunten heeft (2026-11-26)."));

void UEWDailyRoutineComponent::BuildRoute()
{
	Route.Reset();
	if (!Stops.IsValidIndex(ActiveStop))
	{
		return;
	}
	const FEWRoutineStop& Stop = Stops[ActiveStop];
	if (Stop.Via.Num() > 0 || !CVarEWNPCStreetRoutes.GetValueOnGameThread())
	{
		Route = Stop.Via;
		return;
	}
	const FVector From = GetOwner()->GetActorLocation();
	const FVector To = Stop.RouteGoal.IsNearlyZero() ? Stop.Location : Stop.RouteGoal;
	if (FVector::Dist2D(From, To) < 6000.f)
	{
		return;
	}
	if (UEWStreetGraphSubsystem* Graph = UEWStreetGraphSubsystem::Get(this))
	{
		// per NPC en per dag een andere ruis: dezelfde dag dezelfde weg, een andere dag soms een andere straat
		const UEWTimeWeatherSubsystem* TW = GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>();
		const uint32 Day = TW ? static_cast<uint32>(TW->GetDayOfYear()) : 0u;
		const uint32 Seed = HashCombine(GetTypeHash(GetOwner()->GetFName()), Day * 7919u + static_cast<uint32>(ActiveStop));
		if (Graph->FindRoute(From, To, Seed, Route))
		{
			UE_LOG(LogExoworld, Verbose, TEXT("[EW] npc %s: eigen route naar %s, %d tussenpunten"), *GetOwner()->GetName(),
				*Stop.Activity.ToString(), Route.Num());
		}
	}
}

void UEWDailyRoutineComponent::ResetVia()
{
	ViaIndex = 0;
	BuildRoute();
	SkipUselessVia();
	SeatGoal.Reset();
	bSeatTried = false;
	SeatRetries = 0;
}

FVector UEWDailyRoutineComponent::GetTarget() const
{
	if (OnVia())
	{
		return Route[ViaIndex];
	}
	if (const AEWSeat* Seat = SeatGoal.Get())
	{
		return Seat->GetApproachPoint(GetOwner()->GetActorLocation());
	}
	return Stops[ActiveStop].Location;
}

AEWSeat* UEWDailyRoutineComponent::FindSeat() const
{
	const FVector Stop = Stops[ActiveStop].Location;
	const FVector Here = GetOwner()->GetActorLocation();
	AEWSeat* Best = nullptr;
	float BestDist = TNumericLimits<float>::Max();
	const FName Tag = Stops[ActiveStop].SeatTag;
	for (TActorIterator<AEWSeat> It(GetWorld()); It; ++It)
	{
		if (!It->HasFreeSlot())
		{
			continue;
		}
		if (!Tag.IsNone())
		{
			if (!It->ActorHasTag(Tag))
			{
				continue;                     // alleen de eigen bedstee (of een andere gemerkte plek)
			}
		}
		else
		{
			bool bBed = false;
			for (const FName& T : It->Tags)
			{
				bBed |= T.ToString().StartsWith(TEXT("Bed_"));
			}
			if (bBed || FVector::Dist2D(It->GetActorLocation(), Stop) > SeatSearchRadius)
			{
				continue;                     // een bedstee is geen bank
			}
		}
		const float Dist = FVector::Dist2D(It->GetActorLocation(), Here);
		if (Dist < BestDist)
		{
			Best = *It;
			BestDist = Dist;
		}
	}
	return Best;
}

bool UEWDailyRoutineComponent::IsSeated() const
{
	const AEWCharacter* Character = Cast<AEWCharacter>(GetOwner());
	return Character && Character->GetSit() && Character->GetSit()->IsSeated();
}

void UEWDailyRoutineComponent::Arrive()
{
	if (OnVia())
	{
		// een tussenpunt (brug, poort) gehaald: door naar het volgende of naar de stop
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: tussenpunt %d gehaald op weg naar %s"), *GetOwner()->GetName(), ViaIndex,
			*Stops[ActiveStop].Activity.ToString());
		++ViaIndex;
		SkipUselessVia();
		FailedAttempts = 0;
		PartialArrivals = 0;
		Stalls = 0;
		SetWideNav(false);
		RetryTimer = 0.f;
		MoveToActiveStop();
		return;
	}
	if (Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].bUseSeat && !bOffWorld)
	{
		if (!bSeatTried)
		{
			// bij de stop aangekomen: is er een vrije bank, dan daar nog heen
			bSeatTried = true;
			SeatGoal = FindSeat();
			if (SeatGoal.IsValid())
			{
				FailedAttempts = 0;
				PartialArrivals = 0;
				Stalls = 0;
				MoveToActiveStop();
				return;
			}
		}
		else if (AEWSeat* Seat = SeatGoal.Get())
		{
			// vóór de bank: gaan zitten (lukt niet als hij te ver weg strandde of de plek intussen bezet is)
			const bool bNear = FVector::Dist2D(GetOwner()->GetActorLocation(), Seat->GetApproachPoint(GetOwner()->GetActorLocation())) < 250.f;
			if (!bNear && SeatRetries < 3)
			{
				// 2026-11-25 (koster): het pad werd berekend voor de navmesh rond het huis er was (alleen rond invokers) en
				// eindigde op een afgesloten binnenplaats; even wachten en opnieuw zoeken
				++SeatRetries;
				FailedAttempts = 0;
				PartialArrivals = 0;
				Stalls = 0;
				UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: zitplek niet bereikt, poging %d"), *GetOwner()->GetName(), SeatRetries + 1);
				ScheduleRetry(2.f);
				return;
			}
			bool bJumped = false;
			if (!bNear && !Seat->Tags.IsEmpty() && !IsSeen(GetOwner(), 2.f))
			{
				// laatste redmiddel voor een eigen bed (SeatTag): de NPC staat op een navmesh-eiland (binnenplaats) en niemand
				// ziet het -> naar de aanloopplek zetten (zoals veel spellen doen buiten beeld)
				const FVector To = Seat->GetApproachPoint(GetOwner()->GetActorLocation()) + FVector(0.f, 0.f, 95.f);
				bJumped = GetOwner()->TeleportTo(To, GetOwner()->GetActorRotation(), false, true);
			}
			const bool bSat = (bNear || bJumped) && Seat->TrySit(GetOwner());
			const FVector Approach = Seat->GetApproachPoint(GetOwner()->GetActorLocation());
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: %s%s (%s, op %s, aanloop %s, %.0f cm)"), *GetOwner()->GetName(),
				bJumped ? TEXT("buiten beeld verplaatst, ") : TEXT(""), bSat ? TEXT("gaat zitten") : TEXT("bank niet bereikt, blijft staan"), Seat->Tags.Num() ? *Seat->Tags[0].ToString() : *Seat->GetName(),
				*GetOwner()->GetActorLocation().ToCompactString(), *Approach.ToCompactString(),
				FVector::Dist2D(GetOwner()->GetActorLocation(), Approach));
			SeatGoal.Reset();
		}
	}
	// werkplek met een kijkdoel (aambeeld, werkbank, kraam): het laatste stukje exact (2026-11-27, feedback 37: de smid
	// stopte 16 cm voor zijn plek en sloeg daardoor 13 cm voor het aambeeld in de lucht). Alleen binnen 45 cm, met sweep.
	if (Stops.IsValidIndex(ActiveStop) && !Stops[ActiveStop].bUseSeat && !Stops[ActiveStop].LookAt.IsNearlyZero() && !bOffWorld)
	{
		const FVector Here = GetOwner()->GetActorLocation();
		const FVector Goal(Stops[ActiveStop].Location.X, Stops[ActiveStop].Location.Y, Here.Z);
		const float Gap = FVector::Dist2D(Here, Goal);
		if (Gap > 3.f && Gap < 45.f)
		{
			// 2026-11-27 (feedback "de smid vliegt"): op 50 cm van het aambeeld overlapt de capsule het blok; de
			// bewegingscomponent loste dat op door hem er bovenop te zetten. Kleine voorwerpen op de werkplek (< 1,5 m)
			// negeert deze NPC voortaan; gebouwen niet.
			if (const ACharacter* Ch = Cast<ACharacter>(GetOwner()))
			{
				UCapsuleComponent* Cap = Ch->GetCapsuleComponent();
				TArray<FOverlapResult> Over;
				FCollisionQueryParams Q(SCENE_QUERY_STAT(EWWorkSpot), false, GetOwner());
				GetWorld()->OverlapMultiByChannel(Over, Goal, FQuat::Identity, ECC_Pawn,
					FCollisionShape::MakeCapsule(Cap->GetScaledCapsuleRadius() + 5.f, Cap->GetScaledCapsuleHalfHeight()), Q);
				for (const FOverlapResult& O : Over)
				{
					AActor* A = O.GetActor();
					if (A && !A->IsA<APawn>())
					{
						FVector Origin, Extent;
						A->GetActorBounds(true, Origin, Extent);
						if (Extent.GetMax() < 150.f)
						{
							Cap->IgnoreActorWhenMoving(A, true);
						}
					}
				}
			}
			GetOwner()->SetActorLocation(Goal, false, nullptr, ETeleportType::TeleportPhysics);
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: werkplek %.0f cm bijgeschoven, z %.0f"), *GetOwner()->GetName(), Gap, Goal.Z);
		}
	}
	bArrived = true;
	FailedAttempts = 0;
	PartialArrivals = 0;
	Stalls = 0;
	SetWideNav(false);
	RetryTimer = 0.f;
	if (!bDoingActivity)
	{
		StartActivity();
	}
}

void UEWDailyRoutineComponent::SleepMovement(bool bSleep)
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	UCharacterMovementComponent* Move = Character ? Character->GetCharacterMovement() : nullptr;
	if (!Move || bSleep == bMoveAsleep)
	{
		return;
	}
	if (bSleep)
	{
		Move->StopMovementImmediately();
	}
	Move->SetComponentTickEnabled(!bSleep);
	bMoveAsleep = bSleep;
}

void UEWDailyRoutineComponent::SetAnimFrozen(bool bFrozen)
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!Character)
	{
		return;
	}
	if (USkeletalMeshComponent* Mesh = Character->GetMesh())
	{
		Mesh->SetComponentTickEnabled(!bFrozen);
	}
	if (const UEWAppearanceComponent* App = Character->FindComponentByClass<UEWAppearanceComponent>(); App && App->GetBodyComponent())
	{
		App->GetBodyComponent()->SetComponentTickEnabled(!bFrozen);
	}
}

void UEWDailyRoutineComponent::PrepareForLineup()
{
	SetComponentTickEnabled(false);
	bDoingActivity = false;
	SleepMovement(false);
	SetAnimSingle(false, true);
	if (UEWHeldPropComponent* Prop = GetOwner()->FindComponentByClass<UEWHeldPropComponent>())
	{
		Prop->Release();
	}
	// regisseur v12/v13: "bekertjes in de handen" -> alle losse voorwerpen van de NPC zelf verbergen (kleding zit op het
	// MetaHuman-lichaam als skeletal mesh en blijft zichtbaar)
	TInlineComponentArray<UStaticMeshComponent*> Statics(GetOwner());
	for (UStaticMeshComponent* SM : Statics)
	{
		SM->SetVisibility(false, true);
	}
	if (ACharacter* C = Cast<ACharacter>(GetOwner()); C && C->GetCharacterMovement())
	{
		C->GetCharacterMovement()->SetComponentTickEnabled(true);
		C->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	}
}

void UEWDailyRoutineComponent::RefreshMoveSleep()
{
	// staand bezig en op de grond: bewegingscomponent stil (zittend regelt EWSitComponent de beweging; zweefstand apart)
	if (bOffWorld)
	{
		return;
	}
	const ACharacter* C = Cast<ACharacter>(GetOwner());
	const bool bWant = CVarEWNPCMoveSleep.GetValueOnGameThread() && bDoingActivity && !IsSeated() && C && C->GetCharacterMovement()
		&& (bMoveAsleep || C->GetCharacterMovement()->IsMovingOnGround());
	SleepMovement(bWant);
}

static void EWOnMoveSleepChanged(IConsoleVariable*)
{
	for (TObjectIterator<UEWDailyRoutineComponent> It; It; ++It)
	{
		if (It->GetWorld() && It->GetWorld()->IsGameWorld())
		{
			It->RefreshMoveSleep();
		}
	}
}
static struct FEWMoveSleepHook
{
	FEWMoveSleepHook() { CVarEWNPCMoveSleep->SetOnChangedCallback(FConsoleVariableDelegate::CreateStatic(&EWOnMoveSleepChanged)); }
} GEWMoveSleepHook;

void UEWDailyRoutineComponent::SetAnimSingle(bool bSingle, bool bStopping)
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	USkeletalMeshComponent* Mesh = Character ? Character->GetMesh() : nullptr;
	if (!Mesh || bSingle == bAnimSingle)
	{
		return;
	}
	UAnimSequenceBase* Seq = ActivitySeq.Get();
	if (bSingle)
	{
		UAnimInstance* Anim = Mesh->GetAnimInstance();
		UAnimMontage* Montage = Anim ? Anim->GetCurrentActiveMontage() : nullptr;
		if (!Seq || !Montage)
		{
			return;
		}
		// de dynamische montage herhaalt de lus 10000 keer: positie modulo de lengte = tijd in de lus
		const float Time = FMath::Fmod(Anim->Montage_GetPosition(Montage), FMath::Max(Seq->GetPlayLength(), 0.01f));
		Mesh->PlayAnimation(Seq, true);
		Mesh->SetPosition(Time, false);
		bAnimSingle = true;
		return;
	}
	const float Time = Mesh->GetPosition();
	bAnimSingle = false;
	// AnimBP terug (nieuw exemplaar van AnimClass); de lus op dezelfde tijd zonder inblenden, zodat er niets verspringt
	Mesh->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	UAnimInstance* Anim = Mesh->GetAnimInstance();
	if (!Anim || !Seq)
	{
		return;
	}
	if (UAnimMontage* Montage = Anim->PlaySlotAnimationAsDynamicMontage(Seq, TEXT("DefaultSlot"), 0.f, 0.4f, 1.f, 10000))
	{
		Anim->Montage_SetPosition(Montage, Time);
	}
	if (bStopping)
	{
		Anim->StopSlotAnimation(0.4f, TEXT("DefaultSlot"));
	}
}

void UEWDailyRoutineComponent::RefreshAnimSingle()
{
	// staand bezig, ingeblend (0,4 s), niet in de zweefstand (dan tikt de mannequin toch niet)
	// niet tijdens een gebaar: single node speelt ActivitySeq en kapte het gebaar na 0,6 s af (2026-11-26)
	const bool bWant = CVarEWNPCAnimSingle.GetValueOnGameThread() && bDoingActivity && ActivitySeq && !bOffWorld && !IsSeated() && !bGesturing
		&& GetWorld() && GetWorld()->GetTimeSeconds() - ActivityStartTime > 0.6;
	SetAnimSingle(bWant);
}

static void EWOnAnimSingleChanged(IConsoleVariable*)
{
	for (TObjectIterator<UEWDailyRoutineComponent> It; It; ++It)
	{
		if (It->GetWorld() && It->GetWorld()->IsGameWorld())
		{
			It->RefreshAnimSingle();
		}
	}
}
static struct FEWAnimSingleHook
{
	FEWAnimSingleHook() { CVarEWNPCAnimSingle->SetOnChangedCallback(FConsoleVariableDelegate::CreateStatic(&EWOnAnimSingleChanged)); }
} GEWAnimSingleHook;

void UEWDailyRoutineComponent::StartActivity()
{
	bDoingActivity = true;
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	const bool bSeated = IsSeated();
	UAnimSequenceBase* Seq = Stops.IsValidIndex(ActiveStop) && !bSeated ? Stops[ActiveStop].Animation.Get() : nullptr;
	if (!bSeated && Stops.IsValidIndex(ActiveStop) && !Stops[ActiveStop].LookAt.IsZero())
	{
		// naar het werkstuk kijken
		const FVector Dir = (Stops[ActiveStop].LookAt - GetOwner()->GetActorLocation()).GetSafeNormal2D();
		if (!Dir.IsNearlyZero())
		{
			GetOwner()->SetActorRotation(FRotator(0.f, Dir.Rotation().Yaw, 0.f));
		}
	}
	SetAnimSingle(false);   // (zou al uit moeten staan)
	if (Anim && Seq)
	{
		Anim->PlaySlotAnimationAsDynamicMontage(Seq, TEXT("DefaultSlot"), 0.4f, 0.4f, 1.f, 10000);
	}
	ActivitySeq = Anim ? Seq : nullptr;
	ActivityStartTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	NextAltSwitch = 0.0;
	if (ActivitySeq && Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].AltAnimations.Num() > 0)
	{
		NextAltSwitch = ActivityStartTime + Stops[ActiveStop].AltSeconds * FMath::FRandRange(0.6f, 1.4f);
	}
	if (bSeated && Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].SeatedAnimation)
	{
		// zittend bezig (drinken aan de bank): de zit-loop vervangen zodra hij echt zit
		if (const AEWCharacter* Sitter = Cast<AEWCharacter>(GetOwner()); Sitter && Sitter->GetSit())
		{
			Sitter->GetSit()->SetSeatedLoop(Stops[ActiveStop].SeatedAnimation, Stops[ActiveStop].SeatedForwardShift,
				Stops[ActiveStop].SeatedUpShift);
		}
	}
	// eten zonder brood in huis en zonder geld (2026-11-26): geen brood in de hand
	const UEWFeelingsComponent* Fe = GetOwner()->FindComponentByClass<UEWFeelingsComponent>();
	const bool bNoFood = Fe && Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].Activity == TEXT("Eten") && !Fe->HasFood();
	// thuis eten: een portie uit de pot aan de haal (AEWHearth, 2026-11-27, feedback 2026-11-26 (27) "de pot wordt leger")
	if (Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].Activity == TEXT("Eten"))
	{
		if (AEWHearth* Hearth = AEWHearth::FindNear(GetWorld(), GetOwner()->GetActorLocation(), 800.f))
		{
			Hearth->TakePortion(GetOwner());
		}
	}
	if (Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].PropMesh && !bNoFood)
	{
		const FEWRoutineStop& Stop = Stops[ActiveStop];
		const FName Hand = bSeated && !Stop.SeatedPropSocket.IsNone() ? Stop.SeatedPropSocket : Stop.PropSocket;
		UEWHeldPropComponent* Prop = GetOwner()->FindComponentByClass<UEWHeldPropComponent>();
		if (!Prop)
		{
			Prop = NewObject<UEWHeldPropComponent>(GetOwner(), TEXT("Rekwisiet"));
			Prop->RegisterComponent();
		}
		Prop->Hold(Stop.PropMesh, Hand, Stop.PropAimSocket, Stop.PropOffset);
	}
	RefreshMoveSleep();
	const UAnimSequenceBase* Shown = Seq ? Seq : (bSeated && Stops.IsValidIndex(ActiveStop) ? Stops[ActiveStop].SeatedAnimation.Get() : nullptr);
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: begint met %s%s%s"), *GetOwner()->GetName(), *GetActivity().ToString(),
		bSeated ? TEXT(" (zittend)") : TEXT(""), Shown ? *FString::Printf(TEXT(" (%s)"), *Shown->GetName()) : TEXT(""));
}

void UEWDailyRoutineComponent::MaybeSwitchActivityAnim()
{
	UWorld* World = GetWorld();
	if (!CVarEWNPCAltAnims.GetValueOnGameThread() || NextAltSwitch <= 0.0 || !World || World->GetTimeSeconds() < NextAltSwitch || !bDoingActivity || IsSeated()
		|| bOffWorld || !Stops.IsValidIndex(ActiveStop))
	{
		return;
	}
	const FEWRoutineStop& Stop = Stops[ActiveStop];
	TArray<UAnimSequenceBase*> Pool;
	if (Stop.Animation && Stop.Animation != ActivitySeq)
	{
		Pool.Add(Stop.Animation);
	}
	for (const TObjectPtr<UAnimSequenceBase>& A : Stop.AltAnimations)
	{
		if (A && A != ActivitySeq)
		{
			Pool.Add(A);
		}
	}
	NextAltSwitch = World->GetTimeSeconds() + Stop.AltSeconds * FMath::FRandRange(0.6f, 1.4f);
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	USkeletalMeshComponent* Mesh = Character ? Character->GetMesh() : nullptr;
	if (Pool.Num() == 0 || !Mesh)
	{
		return;
	}
	UAnimSequenceBase* Next = Pool[FMath::RandRange(0, Pool.Num() - 1)];
	// eerst de AnimBP terug (single node kan niet overvloeien), dan de nieuwe lus inblenden over de oude heen;
	// RefreshAnimSingle schakelt na 0,6 s weer naar single node met de nieuwe lus
	SleepMovement(false);
	SetAnimSingle(false);
	if (UAnimInstance* Anim = Mesh->GetAnimInstance())
	{
		Anim->PlaySlotAnimationAsDynamicMontage(Next, TEXT("DefaultSlot"), 0.5f, 0.4f, 1.f, 10000);
		ActivitySeq = Next;
		ActivityStartTime = World->GetTimeSeconds();
		UE_LOG(LogExoworld, Verbose, TEXT("[EW] npc %s: wisselt naar %s"), *GetOwner()->GetName(), *Next->GetName());
	}
	// rekwisiet bij deze lus (AltProps; de hoofdlus houdt PropMesh)
	if (Stop.AltProps.Num() > 0)
	{
		UStaticMesh* Want = Stop.PropMesh;
		const int32 Idx = Stop.AltAnimations.IndexOfByKey(Next);
		if (Idx != INDEX_NONE)
		{
			Want = Stop.AltProps.IsValidIndex(Idx) ? Stop.AltProps[Idx].Get() : nullptr;
		}
		if (UEWHeldPropComponent* Prop = GetOwner()->FindComponentByClass<UEWHeldPropComponent>())
		{
			if (Want)
			{
				Prop->Hold(Want, Stop.PropSocket, Stop.PropAimSocket, Stop.PropOffset);
			}
			else
			{
				Prop->Release();
			}
		}
	}
	RefreshMoveSleep();
}

// aan (2026-11-26, docs/lookdev/gebaren_v3.jpg); v1/v2 waren fout door een oude AnimInstance (zie PlayGesture)
static TAutoConsoleVariable<int32> CVarEWNPCGestures(TEXT("ew.NPCGestures"), 1,
	TEXT("1 = NPC's maken af en toe een gebaar naar hun behoefte (gapen, armen wrijven, ...), 2026-11-26."));

static TAutoConsoleVariable<int32> CVarEWNPCTorch(TEXT("ew.NPCTorch"), 1,
	TEXT("NPC's dragen 's nachts buiten lopend een fakkel (alleen binnen 50 m van de speler; 0 = uit)."));

void UEWDailyRoutineComponent::UpdateTorch()
{
	UEWTorchComponent* Torch = GetOwner()->FindComponentByClass<UEWTorchComponent>();
	const UWorld* World = GetWorld();
	if (!Torch || !World)
	{
		return;
	}
	bool bWant = false;
	const UEWTimeWeatherSubsystem* TW = World->GetSubsystem<UEWTimeWeatherSubsystem>();
	// afstand tot de camera (waar de speler kijkt), niet tot het lijf: met ew.Cam/CamFollow staat dat elders
	const APlayerController* PC = World->GetFirstPlayerController();
	const bool bView = PC && PC->PlayerCameraManager;
	const FVector Eye = bView ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	if (CVarEWNPCTorch.GetValueOnGameThread() && TW && TW->GetSunElevation() < -4.f && bView && !bOffWorld && !bDoingActivity
		&& !IsSeated() && !(Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].PropMesh)
		&& FVector::DistSquared(Eye, GetOwner()->GetActorLocation()) < FMath::Square(5000.f))
	{
		// buiten = geen dak boven hem
		const FVector Head = GetOwner()->GetActorLocation() + FVector(0.f, 0.f, 80.f);
		FCollisionQueryParams Q(SCENE_QUERY_STAT(EWTorchRoof), false, GetOwner());
		FHitResult Hit;
		bWant = !World->LineTraceSingleByChannel(Hit, Head, Head + FVector(0.f, 0.f, 800.f), ECC_Visibility, Q);
	}
	if (bWant != Torch->IsLit())
	{
		Torch->bLightShadows = false;   // veel fakkels tegelijk: schaduw alleen voor die van de speler
		Torch->LightIntensity = 15.f;   // opname 2026-11-26: met 30 lichtte de eigen kleding fel geel op
		Torch->SetLit(bWant);
	}
}

void UEWDailyRoutineComponent::MaybeGesture()
{
	UWorld* World = GetWorld();
	if (!CVarEWNPCGestures.GetValueOnGameThread() || !World || !bDoingActivity || IsSeated() || bOffWorld || !ActivitySeq
		|| !Stops.IsValidIndex(ActiveStop) || Stops[ActiveStop].PropMesh)
	{
		return;
	}
	const double Now = World->GetTimeSeconds();
	if (NextGesture <= 0.0)
	{
		NextGesture = Now + FMath::FRandRange(20.f, 90.f);
		return;
	}
	if (Now < NextGesture)
	{
		return;
	}
	NextGesture = Now + FMath::FRandRange(45.f, 150.f);
	const UEWFeelingsComponent* Fe = GetOwner()->FindComponentByClass<UEWFeelingsComponent>();
	if (!Fe || !IsSeen(GetOwner(), 1.f))
	{
		return;
	}
	// laagste behoefte onder 0,45 bepaalt het gebaar
	// per gebaar een drempel; joy ligt bij de meeste NPC's rond 0,35-0,40 (marktest 2026-11-26: 19 van 21 gebaren waren
	// zuchten), dus zuchten pas echt somber
	struct FPick { float Value; float Below; const TCHAR* Names; };
	const FPick Picks[] = {
		{ Fe->GetNeed(EEWNeed::NeedEnergy), 0.45f, TEXT("gapen,nek,rekken") },
		{ Fe->GetNeed(EEWNeed::Fullness), 0.4f, TEXT("honger") },
		{ Fe->GetWarmth(), 0.45f, TEXT("koud") },
		{ Fe->GetNeed(EEWNeed::Joy), 0.28f, TEXT("zucht") },
	};
	const FPick* Best = nullptr;
	for (const FPick& P : Picks)
	{
		if (P.Value < P.Below && (!Best || P.Value - P.Below < Best->Value - Best->Below))
		{
			Best = &P;
		}
	}
	if (!Best)
	{
		return;
	}
	TArray<FString> Names;
	FString(Best->Names).ParseIntoArray(Names, TEXT(","));
	PlayGesture(Names[FMath::RandRange(0, Names.Num() - 1)], FMath::RandRange(0, 1));
}

// Knielen bij de elevatie (speelwaarden ❓): de mis loopt ~9.30-10.30; om 10.00 knielt wie bij "Mis" is, een
// paar echte seconden na elkaar. De pastoor (spreker "Pastoor") knielt niet: die staat aan het altaar.
static TAutoConsoleVariable<float> CVarEWKneelHour(TEXT("ew.KneelHour"), 10.0f,
	TEXT("Spelklok (uur) waarop kerkgangers bij de Mis knielen; < 0 = uit (2026-12-01)."));

void UEWDailyRoutineComponent::MaybeKneel(float Hour, int32 Day)
{
	const float At = CVarEWKneelHour.GetValueOnGameThread();
	if (At < 0.f || Day < 0 || Day == KneelDay || Hour < At || Hour > At + 0.25f || !CanGesture() || bOffWorld
		|| !Stops.IsValidIndex(ActiveStop) || Stops[ActiveStop].Activity != FName(TEXT("Mis")) || !bArrived)
	{
		return;
	}
	const UEWFeelingsComponent* Fe = GetOwner()->FindComponentByClass<UEWFeelingsComponent>();
	if (Fe && Fe->SpeakerName.ToString() == TEXT("Pastoor"))
	{
		KneelDay = Day;
		return;
	}
	KneelDay = Day;
	TWeakObjectPtr<UEWDailyRoutineComponent> WeakThis(this);
	FTimerHandle Delay;
	GetWorld()->GetTimerManager().SetTimer(Delay, FTimerDelegate::CreateLambda([WeakThis]()
	{
		if (UEWDailyRoutineComponent* R = WeakThis.Get(); R && R->GetWorld() && R->CanGesture())
		{
			R->PlayKneel(2);
		}
	}), FMath::FRandRange(0.1f, 2.5f), false);   // niet iedereen precies tegelijk
}

static UAnimSequenceBase* EWFindOrRequestAnim(const FString& Path);   // hieronder, bij PlayGesture

bool UEWDailyRoutineComponent::PlayKneel(int32 Loops)
{
	static const TCHAR* Names[] = { TEXT("kniel_neer_00"), TEXT("kniel_lus_00"), TEXT("kniel_op_02") };
	UAnimSequenceBase* Seq[3] = {};
	for (int32 i = 0; i < 3; ++i)
	{
		Seq[i] = EWFindOrRequestAnim(FString::Printf(TEXT("/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_%s.AS_KM_%s"), Names[i], Names[i]));
	}
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!GetWorld() || !Seq[0] || !Seq[1] || !Seq[2] || !Character || !Character->GetMesh())
	{
		return false;
	}
	SleepMovement(false);
	SetAnimSingle(false);
	UAnimInstance* Anim = Character->GetMesh()->GetAnimInstance();   // nieuw na SetAnimSingle (zie PlayGesture)
	if (!Anim)
	{
		return false;
	}
	bGesturing = true;
	Anim->PlaySlotAnimationAsDynamicMontage(Seq[0], TEXT("DefaultSlot"), 0.35f, 0.1f, 1.f, 1);
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: knielt"), *GetOwner()->GetName());
	TWeakObjectPtr<UEWDailyRoutineComponent> WeakThis(this);
	const float T1 = FMath::Max(Seq[0]->GetPlayLength() - 0.1f, 0.2f);
	const float T2 = T1 + Seq[1]->GetPlayLength() * Loops - 0.1f;
	const float T3 = T2 + FMath::Max(Seq[2]->GetPlayLength() - 0.35f, 0.2f);
	auto Play = [WeakThis](UAnimSequenceBase* S, float BlendIn, float BlendOut, int32 Count)
	{
		UEWDailyRoutineComponent* R = WeakThis.Get();
		const ACharacter* C = R && R->GetWorld() ? Cast<ACharacter>(R->GetOwner()) : nullptr;
		if (UAnimInstance* A = C && C->GetMesh() ? C->GetMesh()->GetAnimInstance() : nullptr)
		{
			A->PlaySlotAnimationAsDynamicMontage(S, TEXT("DefaultSlot"), BlendIn, BlendOut, 1.f, Count);
		}
	};
	FTimerManager& TM = GetWorld()->GetTimerManager();
	FTimerHandle H1, H2;
	TM.SetTimer(H1, FTimerDelegate::CreateLambda([Play, S = Seq[1], Loops]() { Play(S, 0.1f, 0.1f, Loops); }), T1, false);
	TM.SetTimer(H2, FTimerDelegate::CreateLambda([Play, S = Seq[2]]() { Play(S, 0.1f, 0.35f, 1); }), T2, false);
	TM.SetTimer(KneelTimer, FTimerDelegate::CreateLambda([WeakThis]()
	{
		UEWDailyRoutineComponent* R = WeakThis.Get();
		if (!R)
		{
			return;
		}
		R->bGesturing = false;
		if (!R->GetWorld() || !R->bDoingActivity || !R->ActivitySeq || R->IsSeated())
		{
			return;
		}
		R->ActivityStartTime = R->GetWorld()->GetTimeSeconds();
		const ACharacter* C = Cast<ACharacter>(R->GetOwner());
		if (UAnimInstance* A = C && C->GetMesh() ? C->GetMesh()->GetAnimInstance() : nullptr)
		{
			A->PlaySlotAnimationAsDynamicMontage(R->ActivitySeq, TEXT("DefaultSlot"), 0.35f, 0.4f, 1.f, 10000);
		}
		R->RefreshMoveSleep();
	}), T3, false);
	return true;
}

bool UEWDailyRoutineComponent::CanGesture() const
{
	return CVarEWNPCGestures.GetValueOnGameThread() && GetWorld() && bDoingActivity && !IsSeated() && !bOffWorld && ActivitySeq
		&& Stops.IsValidIndex(ActiveStop) && !Stops[ActiveStop].PropMesh && !bGesturing;
}

void UEWDailyRoutineComponent::ChatGesture(bool bSpeaker, float Delay)
{
	if (!CanGesture() || !IsSeen(GetOwner(), 1.f))
	{
		return;
	}
	TWeakObjectPtr<UEWDailyRoutineComponent> WeakThis(this);
	FTimerHandle Handle;
	GetWorld()->GetTimerManager().SetTimer(Handle, FTimerDelegate::CreateLambda([WeakThis, bSpeaker]()
	{
		// uitgeladen door World Partition: het object bestaat nog even, maar zonder wereld (2026-12-01, crash van de slagboom)
		UEWDailyRoutineComponent* R = WeakThis.Get();
		if (R && R->GetWorld() && R->CanGesture())
		{
			R->PlayGesture(bSpeaker ? TEXT("praten") : TEXT("knik"), FMath::RandRange(0, 1));
			R->NextGesture = R->GetWorld()->GetTimeSeconds() + FMath::FRandRange(45.f, 150.f);   // niet meteen nog een
		}
	}), FMath::Max(Delay, 0.01f), false);
}

// 2026-12-09 (route HQ01): gebaren nooit synchroon laden tijdens het spelen. LoadObject op een pakket dat nog niet (of
// niet in de build) geladen is = FlushAsyncLoading = de hele wereld wacht op het streamen (haperingen van 0,5-4 s bij het
// binnenkomen van de stad). Nu: in het geheugen? gebruiken; anders asynchroon aanvragen en deze keer overslaan.
static UAnimSequenceBase* EWFindOrRequestAnim(const FString& Path)
{
	if (UAnimSequenceBase* Found = FindObject<UAnimSequenceBase>(nullptr, *Path))
	{
		return Found;
	}
	static TSet<FString> Requested;       // één aanvraag per animatie (ontbreekt hij in de build, dan niet steeds opnieuw)
	if (!Requested.Contains(Path))
	{
		Requested.Add(Path);
		UAssetManager::GetStreamableManager().RequestAsyncLoad(FSoftObjectPath(Path), FStreamableDelegate(), FStreamableManager::AsyncLoadHighPriority, true);
	}
	return nullptr;
}

bool UEWDailyRoutineComponent::PlayGesture(const FString& Name, int32 Var)
{
	UWorld* World = GetWorld();
	const FString Asset = FString::Printf(TEXT("/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_gebaar_%s_%02d.AS_KM_gebaar_%s_%02d"),
		*Name, Var, *Name, Var);
	UAnimSequenceBase* Gesture = EWFindOrRequestAnim(Asset);
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	if (!World || !Gesture || !Anim)
	{
		return false;
	}
	SleepMovement(false);
	SetAnimSingle(false);
	// na SetAnimSingle(false) is er een nieuwe AnimInstance (AnimBP opnieuw): die opnieuw ophalen; de oude speelde het
	// gebaar op een weggegooid exemplaar (2026-11-26: in beeld de verkoop-lus of de referentiehouding)
	Anim = Character->GetMesh()->GetAnimInstance();
	if (!Anim)
	{
		return false;
	}
	bGesturing = true;
	Anim->PlaySlotAnimationAsDynamicMontage(Gesture, TEXT("DefaultSlot"), 0.35f, 0.35f, 1.f, 1);
	UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: gebaar %s"), *GetOwner()->GetName(), *Gesture->GetName());
	// daarna de activiteit-lus weer
	TWeakObjectPtr<UEWDailyRoutineComponent> WeakThis(this);
	World->GetTimerManager().SetTimer(GestureTimer, FTimerDelegate::CreateLambda([WeakThis]()
	{
		UEWDailyRoutineComponent* R = WeakThis.Get();
		if (!R)
		{
			return;
		}
		R->bGesturing = false;
		if (!R->GetWorld() || !R->bDoingActivity || !R->ActivitySeq || R->IsSeated())
		{
			return;
		}
		R->ActivityStartTime = R->GetWorld()->GetTimeSeconds();   // single node pas weer na het inblenden
		const ACharacter* C = Cast<ACharacter>(R->GetOwner());
		if (UAnimInstance* A = C && C->GetMesh() ? C->GetMesh()->GetAnimInstance() : nullptr)
		{
			A->PlaySlotAnimationAsDynamicMontage(R->ActivitySeq, TEXT("DefaultSlot"), 0.35f, 0.4f, 1.f, 10000);
		}
		R->RefreshMoveSleep();
	}), FMath::Max(Gesture->GetPlayLength() - 0.35f, 0.5f), false);
	return true;
}

static FAutoConsoleCommandWithWorldAndArgs GEWNPCGestureCommand(
	TEXT("ew.NPCGesture"),
	TEXT("ew.NPCGesture <naamdeel> <gebaar: gapen|nek|koud|honger|rekken|zucht> [variant 0|1] - laat een NPC een gebaar maken (test)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 2)
		{
			return;
		}
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			UEWDailyRoutineComponent* R = It->FindComponentByClass<UEWDailyRoutineComponent>();
#if WITH_EDITOR
			const FString Name = It->GetActorLabel();
#else
			const FString Name = It->GetName();
#endif
			if (R && Name.Contains(Args[0]))
			{
				const bool bOk = R->PlayGesture(Args[1], Args.Num() > 2 ? FCString::Atoi(*Args[2]) : 0);
				UE_LOG(LogExoworld, Display, TEXT("[EW] npcgesture %s: %s %s"), *Name, *Args[1], bOk ? TEXT("speelt") : TEXT("niet gevonden"));
				return;
			}
		}
	}));

bool UEWDailyRoutineComponent::StopActivity()
{
	SleepMovement(false);
	bool bWasSeated = false;
	if (const AEWCharacter* Sitter = Cast<AEWCharacter>(GetOwner()); Sitter && Sitter->GetSit() && Sitter->GetSit()->IsSeated())
	{
		Sitter->GetSit()->StandUp();
		bWasSeated = true;
	}
	if (UEWHeldPropComponent* Prop = GetOwner()->FindComponentByClass<UEWHeldPropComponent>())
	{
		Prop->Release();
	}
	if (!bDoingActivity)
	{
		return bWasSeated;
	}
	bDoingActivity = false;
	if (bAnimSingle)
	{
		SetAnimSingle(false, true);   // AnimBP terug en de lus uitblenden
		ActivitySeq = nullptr;
		return bWasSeated;
	}
	ActivitySeq = nullptr;
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr)
	{
		Anim->StopSlotAnimation(0.4f, TEXT("DefaultSlot"));
	}
	return bWasSeated;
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
	SleepMovement(false);
	APawn* Pawn = Cast<APawn>(GetOwner());
	AAIController* AI = Pawn ? Cast<AAIController>(Pawn->GetController()) : nullptr;
	if (!AI || !Stops.IsValidIndex(ActiveStop))
	{
		ScheduleRetry(2.f);   // nog geen controller (wordt soms pas na BeginPlay toegewezen)
		return;
	}
	if (bSnapToNav)
	{
		if (!SnapToNav())
		{
			ScheduleRetry(2.f);
			return;
		}
		bSnapToNav = false;
	}
	BindMoveFinished(AI);
	const FEWRoutineStop& Stop = Stops[ActiveStop];
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	const FVector From = GetOwner()->GetActorLocation();
	const FVector Target = GetTarget();
	const float DistToStop = FVector::Dist2D(From, Target);
	const float Radius = GetNavRadius();
	// stops liggen vaak bij/in een gebouw (geen navmesh): naar de dichtstbijzijnde begaanbare plek binnen 10 m.
	// Alleen als einddoel als de stop binnen de navmesh rond deze NPC kan liggen: anders zou hij de stop op de navmesh
	// van een andere NPC (bv. op de Markt) vinden en een los eiland als einddoel nemen -> gedeeltelijk pad, "aangekomen"
	// midden in het veld.
	FVector Goal = Target;
	FNavLocation Projected;
	const bool bOnNav = DistToStop <= Radius + 1000.f && Nav && Nav->ProjectPointToNavigation(Target, Projected, FVector(1000.f, 1000.f, 500.f));
	if (bOnNav)
	{
		Goal = Projected.Location;
	}
	// De navmesh bestaat alleen rond invokers (straal Radius): ligt het doel daarbuiten, dan eerst een tussendoel binnen
	// die straal, richting het doel. Na dat been is de navmesh met de NPC meegeschoven. Liep het vorige been vast, dan
	// eerst een richting schuin ervan (40 / 80 graden links/rechts), zodat hij langs een obstakel zoekt.
	if (!bOnNav && Nav)
	{
		if (const AEWCharacter* Character = Cast<AEWCharacter>(GetOwner()))
		{
			const FVector Ahead = From + (Target - From).GetSafeNormal2D() * FMath::Min(DistToStop, 800.f);
			FHitResult Ground;
			if (!Character->FindGroundAt(Ahead, 20000.f, Ground))
			{
				// 8 m verderop in de richting van de stop is geen landschap geladen: daarheen en verder in de zweefstand
				GetOwner()->SetActorLocation(FVector(Ahead.X, Ahead.Y, From.Z), false, nullptr, ETeleportType::TeleportPhysics);
				bHasGroundZ = false;
				EnterOffWorld();
				return;
			}
		}
		static const float Angles[] = { 0.f, 40.f, -40.f, 80.f, -80.f };
		constexpr int32 NumAngles = UE_ARRAY_COUNT(Angles);
		const FVector Dir = (Target - From).GetSafeNormal2D();
		const float Step = FMath::Min(DistToStop, Radius * 0.7f);
		for (int32 k = 0; k < NumAngles; ++k)
		{
			const float Angle = Angles[(Stalls + k) % NumAngles];
			FNavLocation Mid;
			if (Nav->ProjectPointToNavigation(From + Dir.RotateAngleAxis(Angle, FVector::UpVector) * Step, Mid, FVector(800.f, 800.f, 500.f))
				&& FVector::Dist2D(Mid.Location, From) > 300.f)
			{
				Goal = Mid.Location;
				break;
			}
		}
	}
	LegStartDist = DistToStop;
	bFinalLeg = bOnNav;
	CurrentGoal = Goal;

	bRequestingMove = true;
	// 2026-11-23 (verfijnronde): met bStopOnOverlap telt de capsulestraal (~34 cm) mee met de aankomststraal: werkplekken
	// (straal 20 cm) werden 54 cm te vroeg bereikt (metselaar naast de mortelbak, tuinvrouw, kopers op de Markt). Voor het
	// laatste stuk naar een precieze plek dus zonder overlap-stop.
	const bool bPrecise = bOnNav && !OnVia() && !SeatGoal.IsValid() && GetTargetRadius() < 60.f;
	const EPathFollowingRequestResult::Type Result = AI->MoveToLocation(Goal, bOnNav ? GetTargetRadius() : 50.f, !bPrecise, true, false, false);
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
			RegisterStall();
			ScheduleRetry(2.f);   // aan de rand van de navmesh: even wachten tot die met de NPC meegeschoven is
		}
		break;
	default:
		MoveRequestID = MAX_uint32;
		FNavLocation OnNavHere;
		if (OnVia() && Route.Num() > 0 && Stops.IsValidIndex(ActiveStop) && Stops[ActiveStop].Via.Num() == 0 && Nav
			&& Nav->ProjectPointToNavigation(From, OnNavHere, FVector(50.f, 50.f, 250.f)))
		{
			// (alleen als hij zelf al op de navmesh staat: bij het opstarten is die er nog niet en ging tussenpunt 0 verloren)
			// tussenpunt van een eigen route (stratengraaf) onbereikbaar, bv. een moderne straat door een huis van 1535:
			// overslaan en naar het volgende (2026-11-26)
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: tussenpunt %d %s onbereikbaar, overgeslagen"), *GetOwner()->GetName(), ViaIndex,
				*Route[ViaIndex].ToCompactString());
			++ViaIndex;
			ScheduleRetry(0.3f);
			break;
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: geen pad naar %s (navmesh nog niet klaar?)"), *GetOwner()->GetName(), *Target.ToCompactString());
		// staat hij zelf al op de navmesh, dan ligt het niet aan een nog niet gebouwde navmesh: telt als vastlopen
		if (FNavLocation Here; Nav && Nav->ProjectPointToNavigation(From, Here, FVector(50.f, 50.f, 250.f)))
		{
			RegisterStall();
			OffNavFails = 0;
		}
		else if (++OffNavFails >= 4 && Nav && Nav->ProjectPointToNavigation(From, Here, FVector(600.f, 600.f, 1000.f)))
		{
			// staat zelf op een plek zonder navmesh (op een kraam, op de poort, 2026-11-26: tolgaarder Z 708, wacht Z 834)
			// terwijl de navmesh in de buurt er wel is: naar het dichtstbijzijnde beloopbare punt
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: staat op een onbegaanbare plek, naar %s"), *GetOwner()->GetName(),
				*Here.Location.ToCompactString());
			// bNoCheck: anders weigert de teleport als de capsule nog een kraam raakt (tolgaarder: 3x zonder resultaat)
			GetOwner()->TeleportTo(Here.Location + FVector(0.f, 0.f, GetOwner()->GetSimpleCollisionHalfHeight()), GetOwner()->GetActorRotation(),
				false, true);
			OffNavFails = 0;
			ScheduleRetry(0.5f);
			break;
		}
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
			// tussendoel gehaald: voortgang naar de stop? Zo niet (muur, water, doodlopend), dan telt het als vastlopen
			const float Progress = LegStartDist - FVector::Dist2D(GetOwner()->GetActorLocation(), GetTarget());
			if (Progress < 200.f)
			{
				if (RegisterStall())
				{
					ScheduleRetry(3.f);   // de grotere navmesh even laten bouwen
					return;
				}
			}
			else
			{
				Stalls = 0;
				if (bWideNav && ++GoodLegs >= 2)
				{
					SetWideNav(false);
				}
			}
			MoveToActiveStop();   // meteen het volgende been, zonder stil te staan
			return;
		}
		// Een gedeeltelijk pad (doel nog buiten de navmesh) meldt ook "gelukt" aan het eind van het stuk: dan verder lopen,
		// maar hooguit drie keer (anders staat hij eindeloos te proberen bij een doel dat niet te bereiken is).
		if (DistToGoal > GetTargetRadius() + 300.f && PartialArrivals < 3)
		{
			++PartialArrivals;
			MoveToActiveStop();
			return;
		}
		// nog ver weg en steeds een gedeeltelijk pad: eerst met een grotere navmesh een omweg zoeken
		if (DistToGoal > 600.f && !bWideNav)
		{
			PartialArrivals = 0;
			Stalls = 3;
			SetWideNav(true);
			ScheduleRetry(3.f);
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
	if (const UEWFeelingsComponent* Feelings = Owner->FindComponentByClass<UEWFeelingsComponent>())
	{
		Out.Feelings = Feelings->GetState();
		Out.bHasFeelings = true;
	}
}

void UEWDailyRoutineComponent::SnapToFloor()
{
	// 2026-12-01: een navmesh-punt ligt iets boven de vloer. Wie daar werd neergezet en meteen aan zijn activiteit begon
	// (beweging slaapt), bleef ~8 cm zweven (zondagstest in de kerk: z 640 tegen 632 voor wie kwam aanlopen).
	const ACharacter* Ch = Cast<ACharacter>(GetOwner());
	const UCapsuleComponent* Cap = Ch ? Ch->GetCapsuleComponent() : nullptr;
	if (!Cap || !GetWorld())
	{
		return;
	}
	const FVector From = GetOwner()->GetActorLocation();
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(EWSnapFloor), false, GetOwner());
	const bool bHit = GetWorld()->SweepSingleByChannel(Hit, From, From - FVector(0.f, 0.f, 30.f), FQuat::Identity, ECC_Pawn,
		FCollisionShape::MakeCapsule(Cap->GetScaledCapsuleRadius(), Cap->GetScaledCapsuleHalfHeight()), Q);
	if (!bHit || Hit.bStartPenetrating || Hit.ImpactNormal.Z < 0.7f || (Hit.GetActor() && Hit.GetActor()->IsA<APawn>()))
	{
		return;
	}
	const float Drop = Hit.Distance - 2.f;   // 2 cm boven de vloer, zoals de bewegingscomponent
	if (Drop > 1.f)
	{
		GetOwner()->SetActorLocation(From - FVector(0.f, 0.f, Drop), false, nullptr, ETeleportType::TeleportPhysics);
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: %.0f cm omlaag op de vloer gezet"), *GetOwner()->GetName(), Drop);
	}
}

void UEWDailyRoutineComponent::TeleportTo(const FVector& Location, const FRotator& Rotation)
{
	SleepMovement(false);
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
	const int32 Wanted = FindStopForHour(Hour, Day > 0 ? UEWTimeWeatherSubsystem::WeekdayOfDay(Day) : -1);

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
		Route.Reset();
		ViaIndex = 0;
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
		Route.Reset();
		ViaIndex = 0;
		SnapToFloor();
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

void UEWDailyRoutineComponent::BuildOptions()
{
	bOptionsBuilt = true;
	// openbare plekken uit de dagritmes van alle NPC's (ze zijn altijd geladen); vast gesorteerd, zodat de volgorde
	// (en dus de stopnummers) elke keer gelijk is
	// Kopen (2026-11-26): brood halen aan een kraam als de voorraad thuis laag is (UEWFeelingsComponent::ScoreActivity)
	static const FName Public[] = { TEXT("Drinken"), TEXT("Markt"), TEXT("Kerk"), TEXT("Praten"), TEXT("Wandelen"), TEXT("Kijken"), TEXT("Kopen") };
	TArray<FEWRoutineStop> Found;
	for (TObjectIterator<UEWDailyRoutineComponent> It; It; ++It)
	{
		if (*It == this || It->GetWorld() != GetWorld())
		{
			continue;
		}
		for (const FEWRoutineStop& S : It->Stops)
		{
			bool bPublic = false;
			for (const FName& P : Public)
			{
				bPublic |= S.Activity == P;
			}
			if (!bPublic || S.bOptionOnly)
			{
				continue;
			}
			auto Near = [&S](const FEWRoutineStop& F) { return F.Activity == S.Activity && FVector::Dist2D(F.Location, S.Location) < 2000.f; };
			if (Found.ContainsByPredicate(Near) || Stops.ContainsByPredicate(Near))
			{
				continue;
			}
			FEWRoutineStop O = S;
			O.bOptionOnly = true;
			O.Days = 0;
			O.StartHour = 0.f;
			O.LookAt = FVector::ZeroVector;            // werkplek van een ander: niet zijn kijkrichting
			if (S.Activity != FName(TEXT("Drinken")))
			{
				O.PropMesh = nullptr;                   // en niet zijn gereedschap (wel de kroes in de herberg)
			}
			Found.Add(O);
		}
	}
	Found.Sort([](const FEWRoutineStop& A, const FEWRoutineStop& B)
	{
		if (A.Activity != B.Activity)
		{
			return A.Activity.LexicalLess(B.Activity);
		}
		return A.Location.X != B.Location.X ? A.Location.X < B.Location.X : A.Location.Y < B.Location.Y;
	});
	Stops.Append(Found);
	// Hij woont hier al jaren: openbare plekken kent hij (anders telt elke plek op dag 1 als origineel, 2x dopamine, en
	// liep iedereen naar de "nieuwe" herberg of 's avonds naar de kerk; test 2026-11-25).
	if (UEWFeelingsComponent* Feelings = GetOwner()->FindComponentByClass<UEWFeelingsComponent>())
	{
		for (const FEWRoutineStop& O : Found)
		{
			Feelings->SeedPlaceMemory(O.Activity, O.Location, 1.5f, 48.0);
		}
	}
}

bool UEWDailyRoutineComponent::IsPlaceOpen(FName Activity, float Hour, int32 Weekday)
{
	const bool bMarket = Activity == FName(TEXT("Markt")) || Activity == FName(TEXT("Kopen"));
	const bool bInn = Activity == FName(TEXT("Drinken"));
	// kerk (2026-11-26): overdag open (missen 's ochtends, vesper ~17-18 uur), 's avonds dicht; de smid koos om 19 uur nog
	// de kerk door de plicht-bonus ❓ precieze tijden 1535
	const bool bChurch = Activity == FName(TEXT("Kerk"));
	return !((bMarket && (Hour < 7.f || Hour > 16.5f || Weekday == 0)) || (bInn && (Hour < 10.f || Hour > 21.5f))
		|| (bChurch && (Hour < 6.f || Hour > 19.f)));
}

int32 UEWDailyRoutineComponent::ChooseStop(int32 Scheduled, float Hour, int32 Weekday, bool bLog)
{
	UEWFeelingsComponent* Feelings = GetOwner()->FindComponentByClass<UEWFeelingsComponent>();
	const FEWFeelingActivity* Planned = Feelings && Stops.IsValidIndex(Scheduled) ? Feelings->FindActivity(Stops[Scheduled].Activity) : nullptr;
	if ((!CVarEWNPCChoose.GetValueOnGameThread() && !bLog) || !Planned || !Planned->bFree)
	{
		ChoiceScheduled = INDEX_NONE;
		return Scheduled;
	}
	const UEWTimeWeatherSubsystem* TW = GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>();
	const double Now = TW ? TW->GetDayOfYear() * 24.0 + TW->GetTimeOfDay() : 0.0;
	const bool bSameBlock = Scheduled == ChoiceScheduled && Stops.IsValidIndex(ChoiceStop);
	// nog niet opnieuw kijken, of nog onderweg naar de vorige keuze (klok teruggezet: NextChoiceHour ver weg -> wel kijken)
	if (!bLog && bSameBlock && NextChoiceHour - Now < 48.0 && (Now < NextChoiceHour || !bArrived))
	{
		return ChoiceStop;
	}
	if (!bOptionsBuilt)
	{
		BuildOptions();
	}

	// hoe lang duurt dit vrije blok nog?
	float NextStart = 48.f;
	for (const FEWRoutineStop& S : Stops)
	{
		if (!S.bOptionOnly && S.RunsOn(Weekday) && S.StartHour > Hour + 0.01f)
		{
			NextStart = FMath::Min(NextStart, S.StartHour);
		}
	}
	if (NextStart > 24.f)
	{
		NextStart = 30.f;   // na de laatste stop van de dag: tot de ochtend
	}
	const float Remaining = NextStart - Hour;
	const float Scale = TW ? FMath::Max(TW->GetTimeScale(), 1.f) : 30.f;
	const bool bDark = TW && TW->IsNight();
	const FVector Here = GetOwner()->GetActorLocation();
	const float PlannedWalkHours = FVector::Dist2D(Here, Stops[Scheduled].Location) / FMath::Max(RestoreWalkSpeed, 1.f) * Scale / 3600.f;

	struct FCand
	{
		int32 Index;
		float Score;
	};
	TArray<FCand> Cands;
	for (int32 i = 0; i < Stops.Num(); ++i)
	{
		const FEWRoutineStop& S = Stops[i];
		const FEWFeelingActivity* A = Feelings->FindActivity(S.Activity);
		if (i != Scheduled && !S.bOptionOnly && (!A || !A->bFree))
		{
			continue;   // eigen stops: alleen vrije tijd (niet naar zijn werk in zijn vrije tijd)
		}
		if (i != Scheduled && Cands.ContainsByPredicate([&](const FCand& C)
			{ return Stops[C.Index].Activity == S.Activity && FVector::Dist2D(Stops[C.Index].Location, S.Location) < 2000.f; }))
		{
			continue;
		}
		const float WalkHours = FVector::Dist2D(Here, S.Location) / FMath::Max(RestoreWalkSpeed, 1.f) * Scale / 3600.f;
		if (i != Scheduled && i != ActiveStop && WalkHours * 2.f + 0.5f > Remaining)
		{
			continue;   // niet genoeg tijd om erheen te gaan, er te zijn en terug te komen
		}
		if (S.bOptionOnly && !IsPlaceOpen(S.Activity, Hour, Weekday))
		{
			continue;   // test 2026-11-25: om 17 uur koos iemand de net gesloten Markt
		}
		// afstand telt ten opzichte van de geplande stop (die heeft de maker van het dagritme bewust gekozen; met tempo 30 is
		// 150 m al een speluur lopen, test 2026-11-25: geplande herberg scoorde 0,08 alleen door de afstand)
		float Feasible = FMath::Clamp(1.f - FMath::Max(WalkHours - PlannedWalkHours, 0.f) / ChoiceMaxWalkHours, 0.2f, 1.f);
		if (bDark && S.bOptionOnly && S.Activity != FName(TEXT("Drinken")))
		{
			Feasible *= 0.5f;   // in het donker niet zomaar de straat op (wel naar de herberg)
		}
		const int32 X = FMath::FloorToInt(S.Location.X / Feelings->ZoneCellSize);
		const int32 Y = FMath::FloorToInt(S.Location.Y / Feelings->ZoneCellSize);
		const FName Zone(*FString::Printf(TEXT("Z%d_%d"), X, Y));
		const bool bSocial = A && A->Company > 0.f;
		float Score = FMath::Max(0.f, Feelings->ScoreActivity(S.Activity, Zone, bSocial ? FName(TEXT("anderen")) : FName(TEXT("alleen")),
			i == Scheduled, Weekday)) * Feasible;
		if (i == ActiveStop)
		{
			Score *= 1.15f;   // volhouden
		}
		Cands.Add({ i, Score });
	}
	Cands.Sort([](const FCand& A, const FCand& B) { return A.Score > B.Score; });
	if (bLog)
	{
		for (const FCand& C : Cands)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] keuze %s: %-10s %s score %.3f%s%s"), *GetOwner()->GetName(), *Stops[C.Index].Activity.ToString(),
				*Stops[C.Index].Location.ToCompactString(), C.Score, C.Index == Scheduled ? TEXT(" (gepland)") : TEXT(""),
				C.Index == ActiveStop ? TEXT(" (nu)") : TEXT(""));
		}
		return Scheduled;   // alleen kijken
	}

	// gewogen uit de top 3 (scores onder de helft van de beste tellen niet mee)
	int32 Pick = Scheduled;
	if (Cands.Num() > 0 && Cands[0].Score > 0.f)
	{
		const int32 N = FMath::Min(3, Cands.Num());
		auto Weight = [&Cands](int32 k) { return Cands[k].Score >= 0.5f * Cands[0].Score ? Cands[k].Score : 0.f; };
		float Sum = 0.f;
		for (int32 k = 0; k < N; ++k)
		{
			Sum += Weight(k);
		}
		float R = FMath::FRand() * Sum;
		Pick = Cands[0].Index;
		for (int32 k = 0; k < N; ++k)
		{
			if (R < Weight(k))
			{
				Pick = Cands[k].Index;
				break;
			}
			R -= Weight(k);
		}
	}
	if (Pick != ChoiceStop || !bSameBlock)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s: kiest %s%s (gepland %s)"), *GetOwner()->GetName(), *Stops[Pick].Activity.ToString(),
			Stops[Pick].bOptionOnly ? TEXT(" (openbare plek)") : TEXT(""), *Stops[Scheduled].Activity.ToString());
	}
	ChoiceScheduled = Scheduled;
	ChoiceStop = Pick;
	NextChoiceHour = Now + ChoiceIntervalHours;
	return Pick;
}

static FAutoConsoleCommandWithWorldAndArgs GEWNPCWhyCommand(
	TEXT("ew.NPCWhy"),
	TEXT("ew.NPCWhy <naamdeel> - logt de keuze-opties van een NPC in zijn vrije tijd met hun utility-score (verandert niets)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const FString Filter = Args.Num() > 0 ? Args[0] : FString();
		const UEWTimeWeatherSubsystem* TW = World->GetSubsystem<UEWTimeWeatherSubsystem>();
		const float Hour = TW ? TW->GetTimeOfDay() : 12.f;
		const int32 Weekday = TW ? TW->GetWeekday() : -1;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			UEWDailyRoutineComponent* R = It->FindComponentByClass<UEWDailyRoutineComponent>();
#if WITH_EDITOR
			const FString Name = It->GetActorLabel();
#else
			const FString Name = It->GetName();
#endif
			if (!R || (!Filter.IsEmpty() && !Name.Contains(Filter) && !It->GetName().Contains(Filter)))
			{
				continue;
			}
			const int32 Planned = R->FindStopForHour(Hour, Weekday);
			UE_LOG(LogExoworld, Display, TEXT("[EW] keuze %s (%s): gepland %s"), *It->GetName(), *Name,
				R->Stops.IsValidIndex(Planned) ? *R->Stops[Planned].Activity.ToString() : TEXT("-"));
			R->ChooseStop(Planned, Hour, Weekday, true);
		}
	}));

// ew.CamFollow (2026-11-26): meelopende camera voor opnames van lopende NPC's (ew.CamNPC staat stil: de NPC liep eruit)
namespace EWCamFollow
{
	static TWeakObjectPtr<ACameraActor> Camera;
	static TWeakObjectPtr<APawn> Target;
	static float Dist = 220.f, Angle = 30.f;
	static FTSTicker::FDelegateHandle Ticker;

	static bool Tick(float)
	{
		ACameraActor* Cam = Camera.Get();
		const APawn* T = Target.Get();
		if (!Cam || !T)
		{
			Ticker.Reset();
			return false;
		}
		const FVector Chest = T->GetActorLocation() + FVector(0.f, 0.f, 30.f);
		const FVector Dir = T->GetActorForwardVector().RotateAngleAxis(Angle, FVector::UpVector);
		FVector Loc = Chest + Dir * Dist + FVector(0.f, 0.f, 25.f);
		// vrij zicht: zit er een muur tussen, dan de camera ervoor (2026-11-26: binnen de herberg zat hij in de muur)
		FCollisionQueryParams Q(SCENE_QUERY_STAT(EWCamFollow), false, T);
		for (TActorIterator<APawn> P(T->GetWorld()); P; ++P)
		{
			Q.AddIgnoredActor(*P);
		}
		FHitResult Hit;
		if (T->GetWorld()->SweepSingleByChannel(Hit, Chest, Loc, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(12.f), Q))
		{
			Loc = Hit.Location;
		}
		Cam->SetActorLocationAndRotation(Loc, (Chest - Loc).Rotation());
		return true;
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWCamFollowCommand(
	TEXT("ew.CamFollow"),
	TEXT("ew.CamFollow <naamdeel> [afstand cm=220] [hoek graden=30] [fov=50] - camera loopt mee met de NPC (schuin voor hem); zonder argumenten terug naar de speler."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		if (!PC)
		{
			return;
		}
		if (Args.Num() < 1)
		{
			EWCamFollow::Target.Reset();
			if (APawn* P = PC->GetPawn())
			{
				PC->SetViewTarget(P);
			}
			return;
		}
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			const UEWFeelingsComponent* Fe = It->FindComponentByClass<UEWFeelingsComponent>();
			const FString Speaker = Fe ? Fe->SpeakerName.ToString() : FString();
			if (!It->FindComponentByClass<UEWDailyRoutineComponent>() || !(Speaker.Contains(Args[0]) || It->GetName().Contains(Args[0])))
			{
				continue;
			}
			if (!EWCamFollow::Camera.IsValid() || EWCamFollow::Camera->GetWorld() != World)
			{
				FActorSpawnParameters Params;
				Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
				EWCamFollow::Camera = World->SpawnActor<ACameraActor>(FVector::ZeroVector, FRotator::ZeroRotator, Params);
			}
			ACameraActor* Cam = EWCamFollow::Camera.Get();
			if (!Cam)
			{
				return;
			}
			EWCamFollow::Target = *It;
			EWCamFollow::Dist = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 220.f;
			EWCamFollow::Angle = Args.Num() > 2 ? FCString::Atof(*Args[2]) : 30.f;
			Cam->GetCameraComponent()->SetConstraintAspectRatio(false);
			Cam->GetCameraComponent()->SetFieldOfView(Args.Num() > 3 ? FCString::Atof(*Args[3]) : 50.f);
			EWCamFollow::Tick(0.f);
			PC->SetViewTarget(Cam);
			if (!EWCamFollow::Ticker.IsValid())
			{
				EWCamFollow::Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&EWCamFollow::Tick));
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] camera volgt %s"), *Speaker);
			return;
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWNPCInfoCommand(
	TEXT("ew.NPCInfo"),
	TEXT("ew.NPCInfo [naamdeel] - logt elke NPC met dagritme (of alleen wie het naamdeel in naam/label heeft): plek, activiteit, afstand tot de stop, of hij loopt of aangekomen is, animatiedetail."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		int32 N = 0;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			const UEWDailyRoutineComponent* R = It->FindComponentByClass<UEWDailyRoutineComponent>();
			if (!R)
			{
				continue;
			}
			// naam zoals boven de ondertitel erbij (2026-11-26: "BP_EW_NPC_C_UAID_..." zei niets), en filteren
			const UEWFeelingsComponent* Fe = It->FindComponentByClass<UEWFeelingsComponent>();
			const FString Speaker = Fe && !Fe->SpeakerName.IsEmpty() ? Fe->SpeakerName.ToString() : FString();
			if (Args.Num() && !Speaker.Contains(Args[0]) && !It->GetName().Contains(Args[0]))
			{
				continue;
			}
			++N;
			const int32 S = R->GetActiveStop();
			const FVector Target = R->Stops.IsValidIndex(S) ? R->Stops[S].Location : FVector::ZeroVector;
			const AAIController* AI = Cast<AAIController>(It->GetController());
			const UEWAppearanceComponent* Look = It->FindComponentByClass<UEWAppearanceComponent>();
			const ACharacter* Ch = Cast<ACharacter>(*It);
			const UCharacterMovementComponent* MC = Ch ? Ch->GetCharacterMovement() : nullptr;
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s (%s): beweging tikt %d, modus %d, bezig %d, alleen lus %d"), *It->GetName(), *Speaker,
				MC && MC->IsComponentTickEnabled() ? 1 : 0, MC ? static_cast<int32>(MC->MovementMode.GetValue()) : -1, R->IsDoingActivity() ? 1 : 0,
				R->IsAnimSingle() ? 1 : 0);
			UE_LOG(LogExoworld, Display, TEXT("[EW] npc %s (%s): op %s, %s (stop z %.0f), nog %.0f cm, snelheid %.0f, AI %s, status %d, %s%s, detail %d"), *It->GetName(), *Speaker,
				*It->GetActorLocation().ToCompactString(), *R->GetActivity().ToString(), Target.Z, FVector::Dist2D(It->GetActorLocation(), Target),
				It->GetVelocity().Size2D(), AI ? TEXT("ja") : TEXT("nee"), AI ? static_cast<int32>(AI->GetMoveStatus()) : -1,
				R->HasArrived() ? TEXT("aangekomen") : TEXT("onderweg"), R->IsOffWorld() ? TEXT(", zweefstand") : TEXT(""),
				Look ? Look->GetAnimDetail() : -1);
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] %d NPC's met dagritme"), N);
	}));

// ew.NPCHideTag (2026-11-23, roadmap "Markt mooier"): NPC's met een actor-tag (gezet door setup_npcs.py, bv. EWMarktExtra)
// verbergen en stilzetten, om binnen één run te meten wat ze kosten (A/B). Zet ook de ticks van het aangehangen uiterlijk
// (MetaHuman) en de AI-controller uit; de navigatie-invoker blijft.
// Alleen terugzetten wat hier is uitgezet (tag EWSlept): NPC's hebben bewust ticks uit (camera-rig, klimmen, praten, ...).
static const FName EWSleptTag(TEXT("EWSlept"));

static void EWSetTicksAsleep(AActor* Actor, bool bAsleep)
{
	if (bAsleep)
	{
		if (Actor->IsActorTickEnabled() && !Actor->Tags.Contains(EWSleptTag))
		{
			Actor->Tags.Add(EWSleptTag);
			Actor->SetActorTickEnabled(false);
		}
	}
	else if (Actor->Tags.Remove(EWSleptTag) > 0)
	{
		Actor->SetActorTickEnabled(true);
	}
	for (UActorComponent* C : Actor->GetComponents())
	{
		if (bAsleep)
		{
			if (C->IsComponentTickEnabled() && !C->ComponentTags.Contains(EWSleptTag))
			{
				C->ComponentTags.Add(EWSleptTag);
				C->SetComponentTickEnabled(false);
			}
		}
		else if (C->ComponentTags.Remove(EWSleptTag) > 0)
		{
			C->SetComponentTickEnabled(true);
		}
	}
}

static void EWSetActorAsleep(AActor* Actor, bool bAsleep)
{
	Actor->SetActorHiddenInGame(bAsleep);
	Actor->SetActorEnableCollision(!bAsleep);
	EWSetTicksAsleep(Actor, bAsleep);
	TArray<AActor*> Attached;
	Actor->GetAttachedActors(Attached, true, true);
	for (AActor* A : Attached)
	{
		A->SetActorHiddenInGame(bAsleep);
		EWSetTicksAsleep(A, bAsleep);
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWNPCHideTagCommand(
	TEXT("ew.NPCHideTag"),
	TEXT("ew.NPCHideTag <tag> [1|0] - NPC's met deze actor-tag verbergen en stilzetten (1, standaard) of terugzetten (0). Voor A/B-metingen."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (Args.Num() < 1 || !World)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] gebruik: ew.NPCHideTag <tag> [1|0]"));
			return;
		}
		const FName Tag(*Args[0]);
		const bool bAsleep = Args.Num() < 2 || FCString::Atoi(*Args[1]) != 0;
		int32 N = 0;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			if (!It->ActorHasTag(Tag))
			{
				continue;
			}
			EWSetActorAsleep(*It, bAsleep);
			if (AController* C = It->GetController())
			{
				EWSetTicksAsleep(C, bAsleep);
			}
			++N;
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] ew.NPCHideTag %s: %d NPC's %s"), *Tag.ToString(), N, bAsleep ? TEXT("verborgen en stil") : TEXT("weer actief"));
	}));

// ew.NPCGait (2026-11-21, roadmap "NPC-loopanimatie": "NPC's lijken heel snel kleine stapjes te zetten"). Meet het looppatroon
// in getallen: snelheid, pasfrequentie (stappen/s), paslengte, versnelling en hoe vaak hij stilvalt. Een stap = de voeten
// wisselen van voor/achter langs de looprichting (teken van (voet_l - voet_r) . richting). Natuurlijk wandelen: ~1,7-2,0
// stappen/s bij 0,65-0,8 m per stap; trippelen = hoge frequentie met korte passen.
static FAutoConsoleCommandWithWorldAndArgs GEWNPCGaitCommand(
	TEXT("ew.NPCGait"),
	TEXT("ew.NPCGait [naamdeel|speler] [seconden=8] - volgt een lopende NPC (zonder naam: de dichtstbijzijnde die loopt) en logt snelheid, pasfrequentie, paslengte en stilvallen."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APawn* Player = World->GetFirstPlayerController() ? World->GetFirstPlayerController()->GetPawn() : nullptr;
		const FString Wanted = Args.Num() > 0 ? Args[0] : FString();
		const float Seconds = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 8.f;
		ACharacter* Target = nullptr;
		if (Wanted.Equals(TEXT("speler"), ESearchCase::IgnoreCase))
		{
			Target = Cast<ACharacter>(Player);
		}
		else
		{
			float Best = TNumericLimits<float>::Max();
			for (TActorIterator<ACharacter> It(World); It; ++It)
			{
				if (*It == Player || !It->FindComponentByClass<UEWDailyRoutineComponent>())
				{
					continue;
				}
				if (!Wanted.IsEmpty() ? !It->GetName().Contains(Wanted) : It->GetVelocity().Size2D() < 50.f)
				{
					continue;
				}
				const float D = Player ? FVector::Dist(It->GetActorLocation(), Player->GetActorLocation()) : 0.f;
				if (D < Best)
				{
					Best = D;
					Target = *It;
				}
			}
		}
		USkeletalMeshComponent* Mesh = Target ? Target->GetMesh() : nullptr;
		if (!Mesh || Mesh->GetBoneIndex(TEXT("foot_l")) == INDEX_NONE || Mesh->GetBoneIndex(TEXT("foot_r")) == INDEX_NONE)
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] gang: geen (lopende) NPC '%s' met voetbotten gevonden"), *Wanted);
			return;
		}
		struct FGait { float T = 0.f; float Dist = 0.f; float SpeedSum = 0.f; float SpeedSq = 0.f; float AccelSum = 0.f; int32 N = 0;
			int32 Steps = 0; int32 Stops = 0; bool bMoving = true; float LastSign = 0.f; FVector Last = FVector::ZeroVector;
			FVector FootL = FVector::ZeroVector; FVector FootR = FVector::ZeroVector; double FootTime = 0.0; float SlideSum = 0.f; int32 SlideN = 0;
			FVector FootCS = FVector::ZeroVector; int32 Stale = 0; int32 CSN = 0; };
		TSharedRef<FGait> G = MakeShared<FGait>();
		G->Last = Target->GetActorLocation();
		TWeakObjectPtr<ACharacter> Weak = Target;
		TSharedRef<FTimerHandle> Timer = MakeShared<FTimerHandle>();
		constexpr float Step = 0.02f;
		UE_LOG(LogExoworld, Display, TEXT("[EW] gang: volg %s %.0f s (afstand tot de speler %.0f cm)"), *Target->GetName(), Seconds,
			Player ? FVector::Dist(Target->GetActorLocation(), Player->GetActorLocation()) : 0.f);
		World->GetTimerManager().SetTimer(*Timer, FTimerDelegate::CreateLambda([Weak, G, Timer, World, Seconds]()
		{
			ACharacter* C = Weak.Get();
			if (!C)
			{
				World->GetTimerManager().ClearTimer(*Timer);
				return;
			}
			const UCharacterMovementComponent* Move = C->GetCharacterMovement();
			const FVector Loc = C->GetActorLocation();
			const FVector Vel = C->GetVelocity();
			const float Speed = Vel.Size2D();
			G->T += Step;
			G->Dist += FVector::Dist2D(Loc, G->Last);
			G->Last = Loc;
			G->SpeedSum += Speed;
			G->SpeedSq += Speed * Speed;
			G->AccelSum += Move ? Move->GetCurrentAcceleration().Size2D() : 0.f;
			++G->N;
			if (G->bMoving && Speed < 20.f)
			{
				++G->Stops;
			}
			G->bMoving = Speed >= 20.f;
			if (Speed > 30.f)
			{
				const USkeletalMeshComponent* M = C->GetMesh();
				const FVector Dir = Vel.GetSafeNormal2D();
				// glijden: de stilste voet is de standvoet (hoort stil te staan); zijn horizontale snelheid in de wereld, over de
				// echte tijd sinds de vorige botstand (de timer kan in één frame twee keer of een frame overslaan)
				const FVector L = M->GetSocketLocation(TEXT("foot_l")), R = M->GetSocketLocation(TEXT("foot_r"));
				const double Now = World->GetTimeSeconds();
				const double Dt = Now - G->FootTime;
				if (!G->FootL.IsZero() && Dt > 0.005 && Dt < 0.2)
				{
					const float VL = FVector::Dist2D(L, G->FootL) / Dt, VR = FVector::Dist2D(R, G->FootR) / Dt;
					G->SlideSum += FMath::Min(VL, VR);
					++G->SlideN;
				}
				// bevroren pose: voet in componentruimte precies gelijk aan de vorige meting (animatie niet bijgewerkt of geïnterpoleerd)
				if (Dt > 0.005)
				{
					const FVector CS = M->GetSocketTransform(TEXT("foot_l"), RTS_Component).GetLocation();
					G->Stale += CS.Equals(G->FootCS, 0.001) ? 1 : 0;
					++G->CSN;
					G->FootCS = CS;
				}
				if (Dt > 0.005 || G->FootL.IsZero())
				{
					G->FootL = L;
					G->FootR = R;
					G->FootTime = Now;
				}
				const float Ahead = FVector::DotProduct(M->GetSocketLocation(TEXT("foot_l")) - M->GetSocketLocation(TEXT("foot_r")), Dir);
				const float Sign = Ahead > 3.f ? 1.f : (Ahead < -3.f ? -1.f : 0.f);   // 3 cm dode zone tegen ruis
				if (Sign != 0.f)
				{
					if (G->LastSign != 0.f && Sign != G->LastSign)
					{
						++G->Steps;
					}
					G->LastSign = Sign;
				}
			}
			if (G->T >= Seconds)
			{
				const float Mean = G->SpeedSum / FMath::Max(G->N, 1);
				const float Sd = FMath::Sqrt(FMath::Max(G->SpeedSq / FMath::Max(G->N, 1) - Mean * Mean, 0.f));
				const float Cadence = G->Steps / FMath::Max(G->T, 0.01f);
				const float StepLen = G->Steps > 0 ? G->Dist / G->Steps : 0.f;
				const UEWAppearanceComponent* Look = C->FindComponentByClass<UEWAppearanceComponent>();
				UE_LOG(LogExoworld, Display, TEXT("[EW] gang %s: %.1f s, %.0f cm, snelheid %.0f +- %.0f cm/s (max wandel %.0f), versnelling %.0f, %d stappen = %.2f /s, paslengte %.0f cm, standvoet glijdt %.0f cm/s, %d keer stilgevallen, detail %d, pose bevroren %.0f %%, extern %d"),
					*C->GetName(), G->T, G->Dist, Mean, Sd, C->GetCharacterMovement()->MaxWalkSpeed, G->AccelSum / FMath::Max(G->N, 1),
					G->Steps, Cadence, StepLen, G->SlideSum / FMath::Max(G->SlideN, 1), G->Stops, Look ? Look->GetAnimDetail() : -1,
					100.f * G->Stale / FMath::Max(G->CSN, 1), C->GetMesh()->IsUsingExternalInterpolation() ? 1 : 0);
				World->GetTimerManager().ClearTimer(*Timer);
			}
		}), Step, true);
	}));

// ew.Opstellen (2026-12-04, regisseur bewoners v09: "groepsfoto op 10 m, voeten, lopen en draaien van alle acht"):
// zet alle NPC's met een dagritme (of alleen wie in de lijst staat) naast elkaar op de grond, gezicht naar yaw, en zet hun
// dagritme stil. Met een loopafstand lopen ze daarna die afstand vooruit (navigatie), zodat lopen en draaien te filmen zijn.
static FAutoConsoleCommandWithWorldAndArgs GEWOpstellenCommand(
	TEXT("ew.Opstellen"),
	TEXT("ew.Opstellen <x> <y> [tussenruimte cm=160] [yaw=0] [loop cm=0] [naam+naam+...|alle] [animatiepad] - NPC's op een rij voor bewijsfoto's (dagritme stil; met animatie: die lus spelen, bijv. bukken)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (Args.Num() < 2 || !World)
		{
			return;
		}
		const float X = FCString::Atof(*Args[0]), Y = FCString::Atof(*Args[1]);
		const float Gap = Args.Num() > 2 ? FCString::Atof(*Args[2]) : 160.f;
		const float Yaw = Args.Num() > 3 ? FCString::Atof(*Args[3]) : 0.f;
		const float Walk = Args.Num() > 4 ? FCString::Atof(*Args[4]) : 0.f;
		TArray<FString> Only;
		if (Args.Num() > 5 && Args[5] != TEXT("alle"))
		{
			Args[5].ParseIntoArray(Only, TEXT("+"));   // "+" (een komma splitst -ExecCmds)
		}
		TArray<APawn*> Pawns;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			if (!It->FindComponentByClass<UEWDailyRoutineComponent>())
			{
				continue;
			}
#if WITH_EDITOR
			const FString Name = It->GetActorLabel();
#else
			const FString Name = It->GetName();
#endif
			if (Only.Num() && !Only.ContainsByPredicate([&Name](const FString& O) { return Name.EndsWith(TEXT("_") + O) || Name == O; }))
			{
				continue;
			}
			Pawns.Add(*It);
		}
		// volgorde van de lijst, anders op naam
		Pawns.Sort([&Only](const APawn& A, const APawn& B)
		{
#if WITH_EDITOR
			const FString NA = A.GetActorLabel(), NB = B.GetActorLabel();
#else
			const FString NA = A.GetName(), NB = B.GetName();
#endif
			if (Only.Num())
			{
				const int32 IA = Only.IndexOfByPredicate([&NA](const FString& O) { return NA.EndsWith(TEXT("_") + O); });
				const int32 IB = Only.IndexOfByPredicate([&NB](const FString& O) { return NB.EndsWith(TEXT("_") + O); });
				return IA < IB;
			}
			return NA < NB;
		});
		const FRotator Rot(0.f, Yaw, 0.f);
		const FVector Side = Rot.RotateVector(FVector::RightVector), Fwd = Rot.Vector();
		FCollisionQueryParams Query(SCENE_QUERY_STAT(EWOpstellen), false);
		for (TActorIterator<APawn> P(World); P; ++P)
		{
			Query.AddIgnoredActor(*P);
		}
		for (int32 i = 0; i < Pawns.Num(); ++i)
		{
			APawn* Pawn = Pawns[i];
			if (UEWDailyRoutineComponent* R = Pawn->FindComponentByClass<UEWDailyRoutineComponent>())
			{
				R->PrepareForLineup();
			}
			AAIController* AI = Cast<AAIController>(Pawn->GetController());
			if (AI)
			{
				AI->StopMovement();
			}
			FVector At = FVector(X, Y, 0.f) + Side * ((i - (Pawns.Num() - 1) * 0.5f) * Gap);
			FHitResult Hit;
			const float HalfHeight = Cast<ACharacter>(Pawn) ? Cast<ACharacter>(Pawn)->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 90.f;
			if (World->LineTraceSingleByChannel(Hit, At + FVector(0.f, 0.f, 20000.f), At - FVector(0.f, 0.f, 20000.f), ECC_Visibility, Query))
			{
				At.Z = Hit.ImpactPoint.Z + HalfHeight + 2.f;
			}
			Pawn->SetActorLocationAndRotation(At, Rot, false, nullptr, ETeleportType::TeleportPhysics);
			if (AController* Ctrl = Pawn->GetController())
			{
				Ctrl->SetControlRotation(Rot);   // anders draait de controller hem terug naar de vorige kijkrichting
			}
			if (AI)
			{
				AI->ClearFocus(EAIFocusPriority::Gameplay);   // kijkdoel van het dagritme weg, anders draait hij terug
				AI->ClearFocus(EAIFocusPriority::Move);
				AI->ClearFocus(EAIFocusPriority::Default);
			}
			if (Args.Num() > 6)
			{
				if (UAnimSequenceBase* Anim = LoadObject<UAnimSequenceBase>(nullptr, *Args[6]))
				{
					if (ACharacter* Ch = Cast<ACharacter>(Pawn))
					{
						Ch->GetMesh()->PlayAnimation(Anim, true);
					}
				}
				else
				{
					UE_LOG(LogExoworld, Warning, TEXT("[EW] opstellen: animatie %s niet gevonden"), *Args[6]);
				}
			}
			if (AI && !FMath::IsNearlyZero(Walk))   // negatief: eerst omdraaien, dan teruglopen (draaitest)
			{
				AI->MoveToLocation(At + Fwd * Walk, 30.f, false, true, false, true);
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] opstellen %s -> %s"), *Pawn->GetName(), *At.ToCompactString());
		}
	}));

// ew.CamNPC (2026-11-25, roadmap "Animaties herzien" stap 2): camera op een NPC richten voor opnames, zonder camerastanden
// op te zoeken. Zet de (verborgen) speler vlakbij, zodat World Partition en de NPC-LOD daar volledig detail geven.
static FAutoConsoleCommandWithWorldAndArgs GEWCamNPCCommand(
	TEXT("ew.CamNPC"),
	TEXT("ew.CamNPC <naamdeel> [afstand cm=320] [hoek graden=35] [fov=50] [hoogte cm=20] - losse camera schuin voor de NPC (via ew.Cam), speler ernaast."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (Args.Num() < 1)
		{
			return;
		}
		for (TActorIterator<APawn> It(World); It; ++It)
		{
#if WITH_EDITOR
			const FString Name = It->GetActorLabel();
#else
			const FString Name = It->GetName();
#endif
			if (!It->FindComponentByClass<UEWDailyRoutineComponent>() || !(Name == Args[0] || Name.EndsWith(TEXT("_") + Args[0])))
			{
				continue;
			}
			const float Dist = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 320.f;
			const float Angle = Args.Num() > 2 ? FCString::Atof(*Args[2]) : 35.f;
			const float Fov = Args.Num() > 3 ? FCString::Atof(*Args[3]) : 50.f;
			// borsthoogte (capsulemidden + 20); 5e argument: andere hoogte (70 = gezicht, 2026-11-27 voor de mondtest)
			const float Up = Args.Num() > 4 ? FCString::Atof(*Args[4]) : 20.f;
			const FVector Target = It->GetActorLocation() + FVector(0.f, 0.f, Up);
			FCollisionQueryParams Query(SCENE_QUERY_STAT(EWCamNPC), false, *It);
			if (const APlayerController* PCQ = World->GetFirstPlayerController())
			{
				Query.AddIgnoredActor(PCQ->GetPawn());
			}
			// Vrij zicht zoeken (opnames 2026-11-25: een paal of een andere NPC vlak voor de camera gaf beelden van een gezicht
			// of romp; een gevel gaf alleen baksteen): meerdere hoeken proberen, de eerste met >= 80 % van de afstand vrij,
			// anders de vrijste. Andere NPC's en de speler tellen niet als obstakel.
			for (TActorIterator<APawn> P(World); P; ++P)
			{
				Query.AddIgnoredActor(*P);
			}
			const float Tries[] = { Angle, -Angle, 0.f, 2.f * Angle, -2.f * Angle, 90.f, -90.f, 180.f };
			FVector Dir = FVector::ForwardVector, Cam = Target;
			float BestClear = -1.f;
			for (const float A : Tries)
			{
				const FVector D = It->GetActorForwardVector().RotateAngleAxis(A, FVector::UpVector);
				const FVector Want = Target + D * Dist + FVector(0.f, 0.f, 40.f);
				FHitResult Hit;
				const bool bHit = World->LineTraceSingleByChannel(Hit, Target, Want, ECC_Visibility, Query);
				const float Clear = bHit ? Hit.Distance - 25.f : Dist;
				if (Clear > BestClear)
				{
					BestClear = Clear;
					Dir = D;
					Cam = Target + (Want - Target).GetSafeNormal() * FMath::Max(Clear, 60.f);
				}
				if (Clear >= 0.8f * Dist)
				{
					break;
				}
			}
			const FRotator Rot = (Target - Cam).Rotation();
			if (APlayerController* PC = World->GetFirstPlayerController())
			{
				if (APawn* Player = PC->GetPawn())
				{
					Player->SetActorLocation(Cam + Dir * 80.f + FVector(0.f, 0.f, 60.f), false, nullptr, ETeleportType::TeleportPhysics);
				}
			}
			GEngine->Exec(World, *FString::Printf(TEXT("ew.Cam %.0f %.0f %.0f %.1f %.1f %.0f"), Cam.X, Cam.Y, Cam.Z, Rot.Pitch, Rot.Yaw, Fov));
			UE_LOG(LogExoworld, Display, TEXT("[EW] camnpc %s: %s, bezig %s"), *Name, *Cam.ToCompactString(),
				*It->FindComponentByClass<UEWDailyRoutineComponent>()->GetActivity().ToString());
			return;
		}
		UE_LOG(LogExoworld, Warning, TEXT("[EW] camnpc: geen NPC '%s'"), *Args[0]);
	}));

// ew.NavCheck (2026-11-25, huizen van binnen: "geen pad naar" het midden van een huis): ligt een punt op de navmesh en is
// er een pad vanaf de speler? Logt het dichtstbijzijnde navmesh-punt (binnen 1 m horizontaal, 2 m verticaal) en het pad.
static FAutoConsoleCommandWithWorldAndArgs GEWNavCheckCommand(
	TEXT("ew.NavCheck"),
	TEXT("ew.NavCheck <x> <y> <z> - navmesh bij dit punt? en een pad vanaf de speler (lengte, gedeeltelijk)?"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
		const APlayerController* PC = World->GetFirstPlayerController();
		if (!Nav || Args.Num() < 3 || !PC || !PC->GetPawn())
		{
			return;
		}
		const FVector Goal(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), FCString::Atof(*Args[2]));
		FNavLocation OnNav;
		const bool bOn = Nav->ProjectPointToNavigation(Goal, OnNav, FVector(100.f, 100.f, 200.f));
		UE_LOG(LogExoworld, Display, TEXT("[EW] navcheck %s: %s"), *Goal.ToCompactString(),
			bOn ? *FString::Printf(TEXT("navmesh op %s (%.0f cm ervan)"), *OnNav.Location.ToCompactString(), FVector::Dist(OnNav.Location, Goal)) : TEXT("GEEN navmesh binnen 1 m"));
		const FVector From = PC->GetPawn()->GetActorLocation();
		UNavigationPath* Path = UNavigationSystemV1::FindPathToLocationSynchronously(World, From, Goal);
		if (Path && Path->IsValid())
		{
			const FVector End = Path->PathPoints.Num() ? Path->PathPoints.Last() : From;
			UE_LOG(LogExoworld, Display, TEXT("[EW] navcheck pad vanaf %s: %.0f cm, %d punten, %s, eindigt %.0f cm van het doel"), *From.ToCompactString(),
				Path->GetPathLength(), Path->PathPoints.Num(), Path->IsPartial() ? TEXT("GEDEELTELIJK") : TEXT("volledig"), FVector::Dist(End, Goal));
		}
		else
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] navcheck: geen pad vanaf %s"), *From.ToCompactString());
		}
	}));
