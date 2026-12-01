#include "EWTurnBar.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSaveSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "TimerManager.h"

#define LOCTEXT_NAMESPACE "Exoworld"

namespace EWTurnBar
{
	/** Na de laatste lopende NPC nog zo lang open (s). */
	constexpr double HoldSeconds = 2.0;
	/** Langzamer dan dit (cm/s) = staat stil, bv. een wachter bij de boom. */
	constexpr float WalkSpeed = 20.f;
}

AEWTurnBar::AEWTurnBar()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Pivot = CreateDefaultSubobject<USceneComponent>(TEXT("Pivot"));
	Pivot->SetupAttachment(Root);

	Bar = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Bar"));
	Bar->SetupAttachment(Pivot);
	Bar->SetCollisionProfileName(TEXT("BlockAll"));
	Bar->SetCanEverAffectNavigation(false);                // NPC's lopen door: de boom gaat voor hen open

	// Bij de draaipaal, bereikbaar vanaf de weg en de berm; geen eigen handanimatie. Net boven de paal: die is een losse
	// mesh met botsing tot 125 cm en hield op 115 cm de zichtlijn tegen, dus E deed niets (2026-12-01).
	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interactable"));
	Interactable->SetupAttachment(Root);
	Interactable->SetRelativeLocation(FVector(0.f, 0.f, 140.f));
	Interactable->InteractionType = EWTags::Interaction_Door;
	Interactable->ObjectName = LOCTEXT("TurnBarName", "Slagboom");
	Interactable->bApproachFromAnySide = true;
}

void AEWTurnBar::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Bar->SetStaticMesh(BarMesh);
	ApplyState();
}

void AEWTurnBar::BeginPlay()
{
	Super::BeginPlay();
	// Unique: World Partition kan dezelfde actor uitladen en later opnieuw laten beginnen
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWTurnBar::HandleInteracted);
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->RegisterSaveable(this);
	}
	ApplyState();
}

void AEWTurnBar::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Bij uitladen (World Partition) blijft de actor nog even bestaan, maar zonder wereld: een doorlopende timer liet het
	// spel crashen als je de boom sloot en ver weg ging (2026-12-01).
	if (const UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(SenseTimer);
	}
	SetActorTickEnabled(false);
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->UnregisterSaveable(this, EndPlayReason);
	}
	Super::EndPlay(EndPlayReason);
}

void AEWTurnBar::OnStateLoaded()
{
	// meteen in de bewaarde stand, zonder animatie
	bLetThrough = false;
	LastNPCTime = -100.0;
	Pivot->SetRelativeRotation(FRotator(0.f, bClosed ? ClosedYaw : 0.f, 0.f));
	ApplyState();
}

void AEWTurnBar::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	SetClosed(!bClosed);
}

void AEWTurnBar::SetClosed(bool bInClosed)
{
	bClosed = bInClosed;
	bLetThrough = false;
	ApplyState();
	SetActorTickEnabled(true);
	UE_LOG(LogExoworld, Display, TEXT("[EW] %s: %s"), *GetName(), bClosed ? TEXT("dicht") : TEXT("open"));
}

float AEWTurnBar::GetBarYaw() const
{
	return Pivot->GetRelativeRotation().Yaw;
}

void AEWTurnBar::ApplyState()
{
	Interactable->ActionText = bClosed ? LOCTEXT("TurnBarOpen", "Openen") : LOCTEXT("TurnBarClose", "Sluiten");
	// terwijl een NPC erdoor gaat, kan niemand klem lopen tegen de draaiende boom
	Bar->SetCollisionResponseToChannel(ECC_Pawn, bLetThrough ? ECR_Ignore : ECR_Block);

	UWorld* World = GetWorld();
	if (!World || !World->IsGameWorld())
	{
		return;
	}
	if (!bClosed)
	{
		World->GetTimerManager().ClearTimer(SenseTimer);
	}
	else if (!World->GetTimerManager().IsTimerActive(SenseTimer))
	{
		World->GetTimerManager().SetTimer(SenseTimer, this, &AEWTurnBar::SenseNPCs, 0.25f, true);
	}
}

void AEWTurnBar::SenseNPCs()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	const FTransform& T = GetActorTransform();
	TArray<FOverlapResult> Hits;
	World->OverlapMultiByObjectType(Hits, T.TransformPosition(SenseCenter), T.GetRotation(),
		FCollisionObjectQueryParams(ECC_Pawn), FCollisionShape::MakeBox(SenseExtent));
	const bool bWalking = Hits.ContainsByPredicate([](const FOverlapResult& Hit)
	{
		const APawn* Pawn = Cast<APawn>(Hit.GetActor());
		return Pawn && !Pawn->IsPlayerControlled() && Pawn->GetVelocity().SizeSquared2D() > FMath::Square(EWTurnBar::WalkSpeed);
	});
	const double Now = World->GetTimeSeconds();
	if (bWalking)
	{
		LastNPCTime = Now;
	}
	const bool bWant = Now - LastNPCTime < EWTurnBar::HoldSeconds;
	if (bWant != bLetThrough)
	{
		bLetThrough = bWant;
		ApplyState();
		SetActorTickEnabled(true);
		UE_LOG(LogExoworld, Display, TEXT("[EW] %s: %s"), *GetName(), bWant ? TEXT("open voor een NPC") : TEXT("weer dicht"));
	}
}

void AEWTurnBar::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const float Target = bClosed && !bLetThrough ? ClosedYaw : 0.f;
	const float Current = Pivot->GetRelativeRotation().Yaw;
	const float Yaw = FMath::FInterpConstantTo(Current, Target, DeltaSeconds, FMath::Abs(ClosedYaw) / TurnTime);

	// staat er iemand in de weg, dan wacht de boom (elk frame opnieuw proberen); bij doorlaten telt dat niet
	if (!bLetThrough && Bar->GetStaticMesh())
	{
		const FTransform PivotWorld = FTransform(FRotator(0.f, Yaw, 0.f), Pivot->GetRelativeLocation()) * GetActorTransform();
		const FTransform BarWorld = Bar->GetRelativeTransform() * PivotWorld;
		TArray<FOverlapResult> Overlaps;
		const FComponentQueryParams Params(SCENE_QUERY_STAT(EWTurnBarSwing), this);
		GetWorld()->ComponentOverlapMulti(Overlaps, Bar, BarWorld.GetLocation(), BarWorld.GetRotation(), Params,
			FCollisionObjectQueryParams(ECC_Pawn));
		const bool bBlocked = Overlaps.ContainsByPredicate([](const FOverlapResult& Overlap)
		{
			const APawn* Pawn = Cast<APawn>(Overlap.GetActor());
			return Pawn && Overlap.GetComponent() == Pawn->GetRootComponent();
		});
		if (bBlocked)
		{
			return;
		}
	}

	Pivot->SetRelativeRotation(FRotator(0.f, Yaw, 0.f));
	if (FMath::IsNearlyEqual(Yaw, Target, 0.01f))
	{
		SetActorTickEnabled(false);
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWTurnBarCommand(
	TEXT("ew.Slagboom"),
	TEXT("ew.Slagboom [open|dicht] - zet alle slagboomen open of dicht (voor tests); zonder argument: log de stand."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World)
		{
			return;
		}
		int32 Count = 0;
		for (TActorIterator<AEWTurnBar> It(World); It; ++It, ++Count)
		{
			if (Args.Num())
			{
				It->SetClosed(Args[0] == TEXT("dicht"));
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] slagboom %s op %s: %s, hoek %.0f"), *It->GetName(),
				*It->GetActorLocation().ToCompactString(), It->IsClosed() ? TEXT("dicht") : TEXT("open"), It->GetBarYaw());
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] slagboomen: %d"), Count);
	}));

#undef LOCTEXT_NAMESPACE
