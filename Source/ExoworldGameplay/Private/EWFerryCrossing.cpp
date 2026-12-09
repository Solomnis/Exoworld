#include "EWFerryCrossing.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSaveSubsystem.h"
#include "EWSubtitleSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "EWFerry"

namespace
{
	const FName FactTouw(TEXT("HQ01.Touw"));
	const FName FactOver(TEXT("HQ01.Overgestoken"));
	const FName FactGrip(TEXT("HQ01.TouwVastgehouden"));
	const FName FactZelf(TEXT("HQ01.ZelfGeroeid"));
	constexpr float OfferAfter = 12.f;      // geen slag: Berend biedt aan
	constexpr float TakeOverAfter = 25.f;   // geen slag: Berend neemt over (nooit vast)
	const FVector RiderOffset(-120.f, 40.f, 120.f);    // achterin, naast het touw
	const FVector BerendOffset(150.f, -40.f, 120.f);   // voorin aan de riemen
}

AEWFerryCrossing::AEWFerryCrossing()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	Boat = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Boat"));
	RootComponent = Boat;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded())
	{
		Boat->SetStaticMesh(Cube.Object);
	}
	Boat->SetRelativeScale3D(FVector(7.f, 2.4f, 0.5f));   // blokvorm 7 x 2,4 m; lengte langs +X (vaarrichting)
	Boat->SetCollisionProfileName(TEXT("BlockAll"));

	Board = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Board"));
	Board->SetupAttachment(Boat);
	Board->SetAbsolute(false, false, true);
	Board->InteractionType = EWTags::Interaction_Use;
	Board->ActionText = LOCTEXT("Board", "Zelf roeien");
	Board->ObjectName = LOCTEXT("Boat", "Veerschuit");
	Board->InteractionRange = 400.f;
	Board->SetRelativeLocation(FVector(-40.f, 0.f, 120.f));

	Grip = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Grip"));
	Grip->SetupAttachment(Boat);
	Grip->SetAbsolute(false, false, true);
	Grip->InteractionType = EWTags::Interaction_Use;
	Grip->ActionText = LOCTEXT("Grip", "Vasthouden");
	Grip->ObjectName = LOCTEXT("Rope", "Touw");
	Grip->InteractionRange = 400.f;
	Grip->bEnabled = false;
	Grip->SetRelativeLocation(FVector(-10.f, 20.f, 160.f));

	BoardBerend = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("BoardBerend"));
	BoardBerend->SetupAttachment(Boat);
	BoardBerend->SetAbsolute(false, false, true);
	BoardBerend->InteractionType = EWTags::Interaction_Use;
	BoardBerend->ActionText = LOCTEXT("BoardBerend", "Laten roeien");
	BoardBerend->ObjectName = LOCTEXT("Berend", "Berend");
	BoardBerend->InteractionRange = 400.f;
	BoardBerend->SetRelativeLocation(FVector(25.f, -10.f, 120.f));   // voorin, bij Berends plek

	Row = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Row"));
	Row->SetupAttachment(Boat);
	Row->SetAbsolute(false, false, true);
	Row->InteractionType = EWTags::Interaction_Use;
	Row->ActionText = LOCTEXT("Row", "Roeien");
	Row->ObjectName = LOCTEXT("Oars", "Riemen");
	Row->InteractionRange = 400.f;
	Row->bEnabled = false;
	Row->SetRelativeLocation(FVector(10.f, 0.f, 150.f));
}

void AEWFerryCrossing::BeginPlay()
{
	Super::BeginPlay();
	Home = GetActorLocation();
	Board->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleBoard);
	Grip->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleGrip);
	BoardBerend->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleBoardBerend);
	Row->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleRow);
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("Berend")))
		{
			Berend = *It;
			break;
		}
	}
	if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
	{
		Save->OnFactChanged.AddWeakLambda(this, [this](FName, int32) { UpdateBoardPrompt(); });
	}
	UpdateBoardPrompt();
}

void AEWFerryCrossing::UpdateBoardPrompt() const
{
	const UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this);
	Board->bEnabled = Phase == EPhase::Idle && Save && Save->GetFact(FactTouw) == 1 && Save->GetFact(FactOver) == 0;
	// tijdens het zelf roeien: dezelfde knop bij Berend = het roeien aan hem overgeven
	const bool bHandOver = Phase == EPhase::Out && bPlayerRowing;
	BoardBerend->bEnabled = Board->bEnabled || bHandOver;
	BoardBerend->ActionText = bHandOver ? LOCTEXT("HandOver", "Overgeven") : LOCTEXT("BoardBerend", "Laten roeien");
}

void AEWFerryCrossing::Say(const TCHAR* Speaker, const TCHAR* Line, float Duration)
{
	if (UEWSubtitleSubsystem* Subs = UEWSubtitleSubsystem::Get(this))
	{
		Subs->ShowLine(FText::FromString(Speaker), FText::FromString(Line), Duration, true);
	}
}

void AEWFerryCrossing::HandleBoard(UEWInteractableComponent*, AActor* ByActor)
{
	StartCrossing(ByActor, true);
}

void AEWFerryCrossing::HandleBoardBerend(UEWInteractableComponent*, AActor* ByActor)
{
	if (Phase == EPhase::Out && bPlayerRowing)
	{
		TakeOverRowing();
		return;
	}
	StartCrossing(ByActor, false);
}

void AEWFerryCrossing::HandleRow(UEWInteractableComponent*, AActor*)
{
	RowStroke();
}

void AEWFerryCrossing::RowStroke()
{
	if (Phase != EPhase::Out || !bPlayerRowing)
	{
		return;
	}
	++Strokes;
	SinceStroke = 0.f;
	RowTarget = FMath::Min(FMath::Max(RowTarget, Travelled) + StrokeDistance, OutDistance);
	if (Strokes == 1)
	{
		Say(TEXT("Berend"), TEXT("Rustig. Lang trekken, niet hard. Zo."));
	}
	else if (Strokes == 5)
	{
		Say(TEXT("Berend"), TEXT("Je hebt het eerder gedaan, hè?"));
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: roeislag %d (%.0f m van %.0f)"), Strokes, RowTarget / 100.f, OutDistance / 100.f);
}

void AEWFerryCrossing::TakeOverRowing()
{
	bPlayerRowing = false;
	Row->bEnabled = false;
	UpdateBoardPrompt();
	Say(TEXT("Berend"), TEXT("Geef maar hier. Ik roei wel."));
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: Berend neemt het roeien over (na %d slagen)"), Strokes);
}

void AEWFerryCrossing::HandleGrip(UEWInteractableComponent*, AActor*)
{
	TryGrip();
}

void AEWFerryCrossing::StartCrossing(AActor* Player, bool bPlayerRows)
{
	const UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this);
	if (Phase != EPhase::Idle || !Player || !Save || Save->GetFact(FactTouw) != 1 || Save->GetFact(FactOver) != 0)
	{
		return;
	}
	Rider = Player;
	if (const APawn* Pawn = Cast<APawn>(Player))
	{
		if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
		{
			PC->SetIgnoreMoveInput(true);
		}
	}
	Travelled = 0.f;
	Misses = 0;
	Strokes = 0;
	RowTarget = 0.f;
	SinceStroke = 0.f;
	bOffered = false;
	bPlayerRowing = bPlayerRows;
	if (UEWSaveSubsystem* SaveW = UEWSaveSubsystem::Get(this))
	{
		SaveW->SetFact(FactZelf, bPlayerRows ? 1 : 0);
	}
	SetPhase(EPhase::Out);
	Say(TEXT("Berend"), bPlayerRows ? TEXT("Jij aan de riemen dan. Rustig aan, de rivier loopt niet weg.")
	                                : TEXT("Zit stil en houd het touw bij je. Ik roei."));
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: oversteek begint (%s roeit)"), bPlayerRows ? TEXT("speler") : TEXT("Berend"));
}

void AEWFerryCrossing::SetPhase(EPhase NewPhase)
{
	Phase = NewPhase;
	PhaseTime = 0.f;
	Grip->bEnabled = Phase == EPhase::Wave;
	Row->bEnabled = Phase == EPhase::Out && bPlayerRowing;
	SetActorTickEnabled(Phase != EPhase::Idle);
	UpdateBoardPrompt();
}

void AEWFerryCrossing::TryGrip()
{
	if (Phase != EPhase::Wave)
	{
		return;
	}
	if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
	{
		Save->SetFact(FactGrip, 1);
	}
	Say(TEXT("Berend"), TEXT("Goed zo. Goed zo, jongen. Laat niet los. ... Een golf zonder wind. Dat heb ik nooit gezien."), 6.f);
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: touw vastgehouden (na %d keer missen)"), Misses);
	SetPhase(EPhase::Back);
}

void AEWFerryCrossing::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	PhaseTime += DeltaSeconds;
	const FVector Dir = GetActorForwardVector();

	switch (Phase)
	{
	case EPhase::Out:
		if (bPlayerRowing)
		{
			// rustige stand: de schuit glijdt naar het doel van de laatste slag; niets kan mislukken
			Travelled = FMath::Min(Travelled + FMath::Min(Speed * DeltaSeconds, RowTarget - Travelled), OutDistance);
			Travelled = FMath::Max(Travelled, 0.f);
			SinceStroke += DeltaSeconds;
			if (!bOffered && SinceStroke > OfferAfter)
			{
				bOffered = true;
				Say(TEXT("Berend"), TEXT("Moe? Zeg het maar, dan neem ik het over."));
			}
			if (SinceStroke > TakeOverAfter)
			{
				TakeOverRowing();
			}
		}
		else
		{
			Travelled = FMath::Min(Travelled + Speed * DeltaSeconds, OutDistance);
		}
		if (Travelled >= OutDistance)
		{
			if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
			{
				Save->SetFact(FactOver, 1);
			}
			Say(TEXT("Berend"), TEXT("Wat is dat... Houd het touw vast!"), GripWindow);
			UE_LOG(LogExoworld, Display, TEXT("[EW] veer: de golf komt"));
			SetPhase(EPhase::Wave);
		}
		break;
	case EPhase::Wave:
		if (PhaseTime > GripWindow)   // gemist: opnieuw vanaf het vastgrijpen
		{
			++Misses;
			Say(TEXT("Berend"), TEXT("Pak het touw! Nu!"), GripWindow);
			UE_LOG(LogExoworld, Display, TEXT("[EW] veer: touw gemist (%d), opnieuw vastgrijpen"), Misses);
			PhaseTime = 0.f;
		}
		break;
	case EPhase::Back:
		Travelled = FMath::Max(Travelled - Speed * DeltaSeconds, 0.f);
		if (Travelled <= 0.f)
		{
			Finish();
			return;
		}
		break;
	default:
		break;
	}

	// schommelen bij de golf (alleen beeld)
	const float Roll = Phase == EPhase::Wave ? 8.f * FMath::Sin(PhaseTime * 5.f) : 0.f;
	SetActorLocationAndRotation(Home + Dir * Travelled, FRotator(0.f, GetActorRotation().Yaw, Roll));
	const FTransform T = GetActorTransform();
	if (AActor* R = Rider.Get())
	{
		R->SetActorLocation(T.TransformPositionNoScale(RiderOffset), false, nullptr, ETeleportType::TeleportPhysics);
	}
	if (AActor* B = Berend.Get())
	{
		B->SetActorLocation(T.TransformPositionNoScale(BerendOffset), false, nullptr, ETeleportType::TeleportPhysics);
	}
}

void AEWFerryCrossing::Finish()
{
	SetActorLocationAndRotation(Home, FRotator(0.f, GetActorRotation().Yaw, 0.f));
	if (AActor* R = Rider.Get())
	{
		// uitstappen op de stoep (achter de schuit, richting oever)
		R->SetActorLocation(Home - GetActorRightVector() * 300.f + FVector(0.f, 0.f, 150.f), false, nullptr, ETeleportType::TeleportPhysics);
		if (const APawn* Pawn = Cast<APawn>(R))
		{
			if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
			{
				PC->SetIgnoreMoveInput(false);
			}
		}
	}
	Rider.Reset();
	Say(TEXT("Berend"), TEXT("De schuit lekt. Morgen kijken wij. Kom binnen, het is warm in het veerhuis."), 6.f);
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: terug aan de stoep"));
	SetPhase(EPhase::Idle);
}

static FAutoConsoleCommandWithWorldAndArgs GEWFerryCommand(
	TEXT("ew.Ferry"), TEXT("ew.Ferry start [zelf|berend]|row|grip - oversteek starten (zelf roeien of Berend) / een roeislag / touw vasthouden (tests)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() == 0)
		{
			return;
		}
		for (TActorIterator<AEWFerryCrossing> It(World); It; ++It)
		{
			if (Args[0] == TEXT("start"))
			{
				It->StartCrossing(UGameplayStatics::GetPlayerPawn(World, 0), Args.Num() > 1 && Args[1] == TEXT("zelf"));
			}
			else if (Args[0] == TEXT("row"))
			{
				It->RowStroke();
			}
			else if (Args[0] == TEXT("overgeven"))
			{
				It->HandOver();
			}
			else if (Args[0] == TEXT("grip"))
			{
				It->TryGrip();
			}
			return;
		}
		UE_LOG(LogExoworld, Warning, TEXT("ew.Ferry: geen veer in deze wereld"));
	}));

#undef LOCTEXT_NAMESPACE
