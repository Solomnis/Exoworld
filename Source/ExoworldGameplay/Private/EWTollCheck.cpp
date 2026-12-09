#include "EWTollCheck.h"

#include "Components/BoxComponent.h"
#include "EWFeelingsComponent.h"
#include "EWSaveSubsystem.h"
#include "EWSubtitleSubsystem.h"
#include "EWTalkComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"

#define LOCTEXT_NAMESPACE "Exoworld"

AEWTollCheck::AEWTollCheck()
{
	PrimaryActorTick.bCanEverTick = false;
	Zone = CreateDefaultSubobject<UBoxComponent>(TEXT("Zone"));
	SetRootComponent(Zone);
	Zone->SetBoxExtent(FVector(150.f, 170.f, 150.f));
	Zone->SetCollisionProfileName(TEXT("Trigger"));
	Zone->SetGenerateOverlapEvents(true);
	Guard = LOCTEXT("TollGuard", "Poortwachter Dijkpoort");
}

void AEWTollCheck::BeginPlay()
{
	Super::BeginPlay();
	Zone->OnComponentBeginOverlap.AddUniqueDynamic(this, &AEWTollCheck::HandleOverlap);
}

void AEWTollCheck::HandleOverlap(UPrimitiveComponent* OverlappedComp, AActor* Other, UPrimitiveComponent* OtherComp,
	int32 BodyIndex, bool bFromSweep, const FHitResult& Sweep)
{
	ACharacter* Player = Cast<ACharacter>(Other);
	UWorld* World = GetWorld();
	if (!Player || !World || !Player->IsPlayerControlled())
	{
		return;
	}
	const UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this);
	if (Save && MayPass(Save->GetFact(Fact)))
	{
		return;                                        // betaald of uitstel
	}
	// staat de wacht er? (anders glipt de speler erdoor)
	APawn* GuardPawn = nullptr;
	double BestD = FMath::Square((double)GuardRange);
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		const UEWFeelingsComponent* F = It->FindComponentByClass<UEWFeelingsComponent>();
		const double D = FVector::DistSquared(It->GetActorLocation(), GetActorLocation());
		if (F && D < BestD && F->SpeakerName.EqualTo(Guard))
		{
			GuardPawn = *It;
			BestD = D;
		}
	}
	if (!GuardPawn)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] tol %s: geen wacht in de buurt, de speler glipt erdoor"), *GetActorNameOrLabel());
		return;
	}
	// terug naar buiten (veldkant = +X), stilzetten
	const FVector Out = GetActorForwardVector();
	const FVector To = Player->GetActorLocation() + Out * PushBack;
	Player->TeleportTo(To, Out.Rotation() + FRotator(0.f, 180.f, 0.f));
	if (UCharacterMovementComponent* Move = Player->GetCharacterMovement())
	{
		Move->StopMovementImmediately();
	}
	if (UEWTalkComponent* Talk = GuardPawn->FindComponentByClass<UEWTalkComponent>())
	{
		Talk->FaceFor(Player, 4.f);
	}
	const double Now = World->GetTimeSeconds();
	if (Now - LastShout > 3.0)
	{
		LastShout = Now;
		static const FText Lines[] = {
			LOCTEXT("Toll1", "Halt! Eerst het weggeld bij de tolgaarder, dan moogt gij erdoor."),
			LOCTEXT("Toll2", "Hela! Niet zonder te betalen. De tolgaarder zit daar aan zijn tafel."),
			LOCTEXT("Toll3", "Terug, vriend. Een duit voor de stad, eerder komt gij er niet in."),
		};
		if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
		{
			Subtitles->ShowLine(Guard, Lines[FMath::RandRange(0, UE_ARRAY_COUNT(Lines) - 1)], 0.f, true);
		}
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] tol %s: niet betaald, de wacht stuurt de speler terug"), *GetActorNameOrLabel());
}

#undef LOCTEXT_NAMESPACE
