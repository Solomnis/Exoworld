#include "EWGate.h"

#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EWDailyRoutineComponent.h"
#include "EWTimeWeatherSubsystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/Character.h"
#include "HAL/IConsoleManager.h"

namespace
{
	TAutoConsoleVariable<int32> CVarGateForce(TEXT("ew.GateForce"), -1,
		TEXT("Stadspoorten: -1 = volgens de klok en de wachters, 0 = open, 1 = dicht."));

	UStaticMeshComponent* MakePart(AEWGate* Gate, const TCHAR* Name, USceneComponent* Root)
	{
		UStaticMeshComponent* Part = Gate->CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Part->SetupAttachment(Root);
		Part->SetMobility(EComponentMobility::Movable);
		Part->SetCollisionProfileName(TEXT("BlockAll"));
		// de navmesh blijft door de doorgang lopen: NPC's met een dagritme mogen door (de wacht laat ze erdoor)
		Part->SetCanEverAffectNavigation(false);
		return Part;
	}
}

AEWGate::AEWGate()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.f;
	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	DoorL = MakePart(this, TEXT("DoorL"), Root);
	DoorR = MakePart(this, TEXT("DoorR"), Root);
	Portcullis = MakePart(this, TEXT("Portcullis"), Root);
}

void AEWGate::BeginPlay()
{
	Super::BeginPlay();
	DoorLClosed = DoorL->GetRelativeTransform();
	DoorRClosed = DoorR->GetRelativeTransform();
	PortcullisClosed = Portcullis->GetRelativeTransform();
}

bool AEWGate::InNightWindow(float Hour) const
{
	return CloseHour > OpenHour ? (Hour >= CloseHour || Hour < OpenHour) : (Hour >= CloseHour && Hour < OpenHour);
}

bool AEWGate::GuardPresent() const
{
	const FVector Here = GetActorLocation();
	for (TActorIterator<ACharacter> It(GetWorld()); It; ++It)
	{
		const UEWDailyRoutineComponent* Routine = It->FindComponentByClass<UEWDailyRoutineComponent>();
		if (Routine && Routine->GetActivity() == GuardActivity && Routine->HasArrived() &&
			FVector::Dist(It->GetActorLocation(), Here) < GuardRadius)
		{
			return true;
		}
	}
	return false;
}

void AEWGate::LetVillagersThrough()
{
	// dorpelingen (NPC's met dagritme) botsen niet met de deuren en het valhek; de speler wel
	for (TActorIterator<ACharacter> It(GetWorld()); It; ++It)
	{
		if (It->FindComponentByClass<UEWDailyRoutineComponent>())
		{
			It->GetCapsuleComponent()->IgnoreActorWhenMoving(this, true);
		}
	}
}

void AEWGate::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const UEWTimeWeatherSubsystem* TW = GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>();
	const float Hour = TW ? TW->GetTimeOfDay() : 12.f;
	const bool bNight = InNightWindow(Hour);
	const int32 Force = CVarGateForce.GetValueOnGameThread();

	VillagerTimer -= DeltaSeconds;
	if (VillagerTimer <= 0.f)
	{
		VillagerTimer = 5.f;                      // ook NPC's die later verschijnen
		LetVillagersThrough();
	}

	if (!bInitialized)
	{
		// bij het laden meteen in de stand van het uur, zonder beweging
		bInitialized = true;
		bWantClosed = Force >= 0 ? Force == 1 : bNight;
		DoorAlpha = PortcullisAlpha = bWantClosed ? 1.f : 0.f;
		Apply();
		UE_LOG(LogExoworld, Display, TEXT("[EW] poort %s: %s bij het laden (%.2f uur)"), *GetActorNameOrLabel(), bWantClosed ? TEXT("dicht") : TEXT("open"), Hour);
		return;
	}

	bool bTarget = bWantClosed;
	if (Force >= 0)
	{
		bTarget = Force == 1;
	}
	else if (bNight != bWantClosed)
	{
		GuardCheckTimer -= DeltaSeconds;
		if (GuardCheckTimer <= 0.f)
		{
			GuardCheckTimer = 1.f;
			// twee keer achter elkaar gezien: direct na een tijdsprong staat het dagritme van de wacht nog een tel op
			// de oude stop (test 2026-11-13: om 22.30 ging de bewaakte poort dicht terwijl de wacht al naar huis ging)
			GuardSeen = (!bNeedsGuard || GuardPresent()) ? GuardSeen + 1 : 0;
			bGuardCached = GuardSeen >= 2;
		}
		if (bGuardCached)
		{
			bTarget = bNight;
		}
	}
	if (bTarget != bWantClosed)
	{
		bWantClosed = bTarget;
		bGuardCached = false;
		GuardCheckTimer = 0.f;
		GuardSeen = 0;
		UE_LOG(LogExoworld, Display, TEXT("[EW] poort %s: gaat %s (%.2f uur)"), *GetActorNameOrLabel(), bWantClosed ? TEXT("dicht") : TEXT("open"), Hour);
	}

	// dicht: eerst de deuren, dan het valhek; open: eerst het valhek omhoog, dan de deuren
	const float DoorStep = DeltaSeconds / FMath::Max(DoorTime, 0.1f);
	const float PortStep = DeltaSeconds / FMath::Max(PortcullisTime, 0.1f);
	const float OldDoor = DoorAlpha, OldPort = PortcullisAlpha;
	if (bWantClosed)
	{
		if (DoorAlpha < 1.f)
		{
			DoorAlpha = FMath::Min(1.f, DoorAlpha + DoorStep);
		}
		else
		{
			PortcullisAlpha = FMath::Min(1.f, PortcullisAlpha + PortStep);
		}
	}
	else
	{
		if (PortcullisAlpha > 0.f)
		{
			PortcullisAlpha = FMath::Max(0.f, PortcullisAlpha - PortStep);
		}
		else
		{
			DoorAlpha = FMath::Max(0.f, DoorAlpha - DoorStep);
		}
	}
	if (OldDoor != DoorAlpha || OldPort != PortcullisAlpha)
	{
		Apply();
	}
}

void AEWGate::Apply()
{
	const float DoorEase = FMath::InterpEaseInOut(0.f, 1.f, DoorAlpha, 2.f);
	const float OpenYaw = DoorOpenAngle * (1.f - DoorEase);
	const auto Turn = [](const FTransform& Closed, float Yaw)
	{
		// draaien om het eigen scharnier (de oorsprong van het deel), om de verticale as van de poort
		FTransform T = Closed;
		T.SetRotation(FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw)) * Closed.GetRotation());
		return T;
	};
	DoorL->SetRelativeTransform(Turn(DoorLClosed, OpenYaw));
	DoorR->SetRelativeTransform(Turn(DoorRClosed, -OpenYaw));
	// valhek: zwaar, eerst langzaam en op het eind snel naar beneden (vrije val in de sleuf)
	const float Drop = PortcullisAlpha * PortcullisAlpha;
	FTransform P = PortcullisClosed;
	P.AddToTranslation(FVector(0.f, 0.f, PortcullisLift * (1.f - Drop)));
	Portcullis->SetRelativeTransform(P);
}

FString AEWGate::Describe() const
{
	const auto Where = [](const UStaticMeshComponent* C)
	{
		const FBox B = C->Bounds.GetBox();
		return FString::Printf(TEXT("[%s rel %s, midden %s, maat %s]"), C->GetStaticMesh() ? *C->GetStaticMesh()->GetName() : TEXT("-"),
			*C->GetRelativeLocation().ToCompactString(), *B.GetCenter().ToCompactString(), *B.GetSize().ToCompactString());
	};
	return FString::Printf(TEXT("%s op %s: %s (deuren %.0f%%, valhek %.0f%%), wachter nodig %s; L %s R %s valhek %s"), *GetActorNameOrLabel(),
		*GetActorLocation().ToCompactString(), bWantClosed ? TEXT("dicht") : TEXT("open"), DoorAlpha * 100.f, PortcullisAlpha * 100.f,
		bNeedsGuard ? TEXT("ja") : TEXT("nee"), *Where(DoorL), *Where(DoorR), *Where(Portcullis));
}

static FAutoConsoleCommandWithWorld GEWGatesCommand(
	TEXT("ew.Gates"),
	TEXT("ew.Gates - stand van alle stadspoorten."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		int32 N = 0;
		for (TActorIterator<AEWGate> It(World); It; ++It, ++N)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] %s"), *It->Describe());
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] %d poorten"), N);
	}));
