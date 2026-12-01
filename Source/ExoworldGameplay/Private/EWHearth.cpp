#include "EWHearth.h"

#include "AbilitySystemComponent.h"
#include "Animation/AnimSequenceBase.h"
#include "EWAttributeSet.h"
#include "EWCharacter.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSubtitleSubsystem.h"
#include "EWTimeWeatherSubsystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "UObject/ConstructorHelpers.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"

#define LOCTEXT_NAMESPACE "Exoworld"

AEWHearth::AEWHearth()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 10.f;               // alleen om de pot 's ochtends te vullen
	Tags.Add(TEXT("EW_Warmte"));

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	// warmen: voor de haardplaat, op heuphoogte
	WarmPoint = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Warmen"));
	WarmPoint->SetupAttachment(Root);
	WarmPoint->SetRelativeLocation(FVector(70.f, -35.f, 90.f));
	WarmPoint->InteractionType = EWTags::Interaction_Use;
	WarmPoint->ObjectName = LOCTEXT("HearthName", "Haard");
	WarmPoint->ActionText = LOCTEXT("HearthWarm", "Warmen");
	WarmPoint->InteractionRange = 200.f;
	WarmPoint->bApproachFromAnySide = true;

	// de ketel hangt aan de haal in de schouw (props_1535.py SM_Prop_Schouw)
	PotPoint = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Pot"));
	PotPoint->SetupAttachment(Root);
	PotPoint->SetRelativeLocation(FVector(40.f, 35.f, 55.f));
	PotPoint->InteractionType = EWTags::Interaction_Use;
	PotPoint->ObjectName = LOCTEXT("PotName", "Ketel");
	PotPoint->InteractionRange = 200.f;
	PotPoint->bApproachFromAnySide = true;

	// stoofpot: platte cilinder in de ketel (SM_Prop_Schouw: ketel om (41, 0) cm, bodem 56 cm, vol tot 70 cm)
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cyl(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Leem(TEXT("/Game/Exoworld/Era1500/Materials/MI_Leem.MI_Leem"));
	Stew = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Stoofpot"));
	Stew->SetupAttachment(Root);
	Stew->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Stew->SetCastShadow(false);
	if (Cyl.Succeeded())
	{
		Stew->SetStaticMesh(Cyl.Object);
	}
	if (Leem.Succeeded())
	{
		Stew->SetMaterial(0, Leem.Object);
	}

	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Cold(TEXT("/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_gebaar_koud_00.AS_KM_gebaar_koud_00"));
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Eat(TEXT("/Game/Exoworld/Shared/Animations/Kimodo/AS_KM_eten_00.AS_KM_eten_00"));
	if (Cold.Succeeded())
	{
		WarmPoint->RightHand.Animation = Cold.Object;
		WarmPoint->RightHand.ContactTime = 1.0f;
		WarmPoint->RightHand.EndTime = 4.0f;
	}
	if (Eat.Succeeded())
	{
		PotPoint->LeftHand.Animation = Eat.Object;
		PotPoint->LeftHand.ContactTime = 1.2f;
		PotPoint->LeftHand.EndTime = 4.0f;
		PotPoint->RightHand = PotPoint->LeftHand;
	}
}

void AEWHearth::BeginPlay()
{
	Super::BeginPlay();
	Left = Portions;
	if (const UEWTimeWeatherSubsystem* TW = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr)
	{
		FilledDay = TW->GetDayOfYear();
	}
	WarmPoint->OnInteracted.AddUniqueDynamic(this, &AEWHearth::HandleWarm);
	PotPoint->OnInteracted.AddUniqueDynamic(this, &AEWHearth::HandleEat);
	UpdatePrompts();
}

void AEWHearth::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	// 's ochtends kookt de huisvrouw een nieuwe pot (na 6 uur, eens per dag)
	const UEWTimeWeatherSubsystem* TW = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	if (TW && TW->GetDayOfYear() != FilledDay && TW->GetTimeOfDay() >= 6.f)
	{
		FilledDay = TW->GetDayOfYear();
		Left = Portions;
		UpdatePrompts();
	}
}

void AEWHearth::UpdatePrompts()
{
	// pot leger: het oppervlak zakt van 70 naar 58 cm, de schijf wordt mee smaller (de ketel loopt naar onderen in)
	const float F = Portions > 0 ? float(Left) / Portions : 0.f;
	const float Z = 58.f + 12.f * F;
	const float R = FMath::Lerp(11.4f, 13.0f, FMath::Clamp((Z - 56.f) / 8.f, 0.f, 1.f));   // binnen de 12-hoek van de ketel
	Stew->SetVisibility(Left > 0);
	Stew->SetRelativeLocation(FVector(41.f, 0.f, Z - 1.f));
	Stew->SetRelativeScale3D(FVector(R / 50.f, R / 50.f, 0.02f));
	PotPoint->ActionText = Left > 0 ? LOCTEXT("PotEat", "Eten uit de pot") : LOCTEXT("PotEmpty", "Pot is leeg");
}

bool AEWHearth::TakePortion(const AActor* Who)
{
	if (Left <= 0)
	{
		return false;
	}
	--Left;
	UpdatePrompts();
	UE_LOG(LogExoworld, Display, TEXT("[EW] haard %s: %s eet uit de pot (nog %d)"), *GetActorNameOrLabel(),
		Who ? *Who->GetName() : TEXT("-"), Left);
	return true;
}

AEWHearth* AEWHearth::FindNear(const UWorld* World, const FVector& At, float MaxDist)
{
	AEWHearth* Best = nullptr;
	double BestD = FMath::Square((double)MaxDist);
	for (TActorIterator<AEWHearth> It(World); It; ++It)
	{
		const double D = FVector::DistSquared(It->GetActorLocation(), At);
		if (D < BestD)
		{
			Best = *It;
			BestD = D;
		}
	}
	return Best;
}

void AEWHearth::Say(const FText& Line) const
{
	if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
	{
		Subtitles->ShowLine(FText::GetEmpty(), Line);
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] haard %s: %s"), *GetActorNameOrLabel(), *Line.ToString());
}

static void EWAddToAttribute(AActor* Who, const FGameplayAttribute& Attr, float Delta)
{
	const AEWCharacter* C = Cast<AEWCharacter>(Who);
	UAbilitySystemComponent* ASC = C ? C->GetAbilitySystemComponent() : nullptr;
	if (ASC && Attr.IsValid())
	{
		const float Now = ASC->GetNumericAttributeBase(Attr);
		ASC->SetNumericAttributeBase(Attr, FMath::Max(0.f, Now + Delta));
	}
}

void AEWHearth::HandleWarm(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	EWAddToAttribute(InteractingActor, UEWAttributeSet::GetColdAttribute(), -50.f);
	Say(LOCTEXT("HearthWarmLine", "Je warmt je handen bij het vuur."));
}

void AEWHearth::HandleEat(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	if (!TakePortion(InteractingActor))
	{
		Say(LOCTEXT("PotEmptyLine", "De pot is leeg. Morgenvroeg wordt er weer gekookt."));
		return;
	}
	EWAddToAttribute(InteractingActor, UEWAttributeSet::GetHungerAttribute(), -40.f);
	Say(FText::Format(LOCTEXT("PotEatLine", "Je eet een kom stoofpot. Er zit nog voor {0} in de pot."), FText::AsNumber(Left)));
}

// ew.Haard eet|warm: de dichtstbijzijnde haard (binnen 10 m van de speler) gebruiken - om te testen
static FAutoConsoleCommandWithWorldAndArgs GEWHaardCommand(
	TEXT("ew.Haard"),
	TEXT("ew.Haard eet|warm|kijk - eet uit de pot / warm je bij de dichtstbijzijnde haard (zoals met E); kijk = camera boven de ketel."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* P = PC ? PC->GetPawn() : nullptr;
		AEWHearth* H = P ? AEWHearth::FindNear(World, P->GetActorLocation(), 1000.f) : nullptr;
		if (!H)
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] ew.Haard: geen haard binnen 10 m"));
			return;
		}
		if (Args.Num() > 0 && Args[0].Equals(TEXT("kijk"), ESearchCase::IgnoreCase))
		{
			// camera schuin boven de ketel (41 cm de kamer in, 70 cm hoog)
			const FTransform T = H->GetActorTransform();
			const FVector Pot = T.TransformPosition(FVector(41.f, 0.f, 70.f));
			const FVector Cam = T.TransformPosition(FVector(110.f, 0.f, 135.f));
			const FRotator R = (Pot - Cam).Rotation();
			PC->ConsoleCommand(FString::Printf(TEXT("ew.Cam %.0f %.0f %.0f %.0f %.0f 50"), Cam.X, Cam.Y, Cam.Z, R.Pitch, R.Yaw));
			return;
		}
		H->Use(Args.Num() > 0 && Args[0].Equals(TEXT("eet"), ESearchCase::IgnoreCase), P);
	}));

#undef LOCTEXT_NAMESPACE
