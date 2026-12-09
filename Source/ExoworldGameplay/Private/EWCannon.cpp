#include "EWCannon.h"

#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EWFeelingsComponent.h"
#include "EWGameplayTags.h"
#include "EWCharacter.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"
#include "EWInteractableComponent.h"
#include "EWSubtitleSubsystem.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"

#define LOCTEXT_NAMESPACE "Exoworld"

namespace EWCannonAssets
{
	static const TCHAR* Sound = TEXT("/Game/Exoworld/Shared/Audio/SW_Kanonschot.SW_Kanonschot");
	static const TCHAR* Smoke = TEXT("/Game/Exoworld/Shared/Materials/M_EW_Kruitrook.M_EW_Kruitrook");
	static const TCHAR* Sphere = TEXT("/Engine/BasicShapes/Sphere.Sphere");
}

AEWCannon::AEWCannon()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;          // alleen tikken zolang er rook/flits/laden is

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interactable"));
	Interactable->SetupAttachment(Root);
	Interactable->InteractionType = EWTags::Interaction_Use;
	Interactable->ObjectName = LOCTEXT("CannonName", "Bus");
	Interactable->InteractionRange = 230.f;
	Interactable->bApproachFromAnySide = true;

	Flash = CreateDefaultSubobject<UPointLightComponent>(TEXT("Flash"));
	Flash->SetupAttachment(Root);
	Flash->SetIntensity(0.f);
	Flash->SetAttenuationRadius(2500.f);
	Flash->SetLightColor(FLinearColor(1.f, 0.72f, 0.38f));
	Flash->SetCastShadows(false);
	Flash->SetVisibility(false);
}

void AEWCannon::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Interactable->SetRelativeLocation(UseOffset);
	Flash->SetRelativeLocation(MuzzleOffset + FVector(60.f, 0.f, 0.f));
}

void AEWCannon::BeginPlay()
{
	Super::BeginPlay();
	// 2026-12-09 (route HQ01): niet synchroon laden in BeginPlay. Elk kanon op de muur deed LoadObject bij het binnenstromen
	// van de stad = FlushAsyncLoading = hapering bij de poort (en de rook zat niet eens in de build). Nu asynchroon.
	TArray<FSoftObjectPath> Paths = { FSoftObjectPath(EWCannonAssets::Sound), FSoftObjectPath(EWCannonAssets::Smoke) };
	UAssetManager::GetStreamableManager().RequestAsyncLoad(Paths, FStreamableDelegate::CreateWeakLambda(this, [this]()
	{
		ShotSound = FindObject<USoundBase>(nullptr, EWCannonAssets::Sound);
		SmokeMaterial = FindObject<UMaterialInterface>(nullptr, EWCannonAssets::Smoke);
	}));
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWCannon::HandleInteracted);
	UpdatePrompt();
}

void AEWCannon::UpdatePrompt()
{
	Interactable->bEnabled = bLoaded || LoadLeft <= 0.f;
	Interactable->ActionText = bLoaded ? LOCTEXT("CannonFire", "Bus afvuren") : LOCTEXT("CannonLoad", "Bus laden");
}

void AEWCannon::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	if (bLoaded)
	{
		Fire(InteractingActor);
	}
	else if (LoadLeft <= 0.f)
	{
		// laden kost een kogel en een kruitzak uit de inventaris (2026-11-28; ze liggen in de kelder van het bolwerk)
		const AEWCharacter* Loader = Cast<AEWCharacter>(InteractingActor);
		UEWInventoryComponent* Inv = Loader ? Loader->GetInventory() : nullptr;
		UEWItemDefinition* Ball = LoadObject<UEWItemDefinition>(nullptr, TEXT("/Game/Exoworld/Shared/Data/Items/DA_Item_Kogel.DA_Item_Kogel"));
		UEWItemDefinition* Powder = LoadObject<UEWItemDefinition>(nullptr, TEXT("/Game/Exoworld/Shared/Data/Items/DA_Item_Kruit.DA_Item_Kruit"));
		if (!Inv || !Ball || !Powder || Inv->CountItem(Ball) < 1 || Inv->CountItem(Powder) < 1)
		{
			if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
			{
				Subtitles->ShowLine(FText::GetEmpty(), LOCTEXT("CannonNeed", "Om te laden heb je een kogel en een zak kruit nodig. Die liggen in de kelder van het bolwerk."));
			}
			return;
		}
		Inv->RemoveItem(Ball, 1);
		Inv->RemoveItem(Powder, 1);
		LoadLeft = LoadTime;
		Interactable->bEnabled = false;
		SetActorTickEnabled(true);
		UE_LOG(LogExoworld, Display, TEXT("[EW] kanon %s: laden (%.0f s)"), *GetActorNameOrLabel(), LoadTime);
	}
}

void AEWCannon::Fire(AActor* Shooter)
{
	if (!bLoaded)
	{
		return;
	}
	bLoaded = false;
	const FTransform T = GetActorTransform();
	const FVector Muzzle = T.TransformPosition(MuzzleOffset);
	const FVector Fwd = T.GetUnitAxis(EAxis::X);

	if (ShotSound)
	{
		UGameplayStatics::PlaySoundAtLocation(this, ShotSound, Muzzle, 1.f, FMath::FRandRange(0.94f, 1.04f));
	}
	Flash->SetVisibility(true);
	Flash->SetIntensity(400000.f);
	FlashLeft = 0.12f;

	// kruitrook: een dikke wolk uit de monding en wat rook bij het zundgat
	UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, EWCannonAssets::Sphere);
	if (Sphere && SmokeMaterial)
	{
		for (int32 i = 0; i < 14; ++i)
		{
			const bool bTouch = i >= 12;                           // zundgat (achteraan de loop)
			UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(this);
			M->SetStaticMesh(Sphere);
			M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			M->SetCastShadow(false);
			M->SetMobility(EComponentMobility::Movable);
			M->SetupAttachment(GetRootComponent());
			M->RegisterComponent();
			M->SetUsingAbsoluteLocation(true);
			M->SetUsingAbsoluteRotation(true);
			M->SetUsingAbsoluteScale(true);
			UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(SmokeMaterial, M);
			M->SetMaterial(0, MID);
			FPuff P;
			P.Mesh = M;
			const FVector Jit = FMath::VRand() * FVector(60.f, 120.f, 80.f);
			if (bTouch)
			{
				M->SetWorldLocation(T.TransformPosition(FVector(-60.f, 0.f, MuzzleOffset.Z + 15.f)));
				P.Velocity = FVector(0.f, 0.f, 60.f) + Jit * 0.3f;
				P.Size0 = 0.1f; P.Size1 = 0.9f; P.Life = 3.f; P.Opacity0 = 0.45f;
			}
			else
			{
				M->SetWorldLocation(Muzzle + Fwd * FMath::FRandRange(0.f, 80.f));
				P.Velocity = Fwd * FMath::FRandRange(250.f, 1400.f) + Jit + FVector(0.f, 0.f, 40.f);
				P.Size0 = FMath::FRandRange(0.4f, 0.8f); P.Size1 = FMath::FRandRange(3.f, 5.5f);
				P.Life = FMath::FRandRange(5.f, 8.f); P.Opacity0 = FMath::FRandRange(0.45f, 0.7f);
			}
			M->SetWorldScale3D(FVector(P.Size0));
			MID->SetScalarParameterValue(TEXT("Opacity"), P.Opacity0);
			Puffs.Add(P);
		}
	}
	SetActorTickEnabled(true);
	UpdatePrompt();
	ShoutNearby(Shooter);
	UE_LOG(LogExoworld, Display, TEXT("[EW] kanon %s: vuur! (geluid %s, rook %s)"), *GetActorNameOrLabel(),
		ShotSound ? TEXT("ja") : TEXT("nee"), SmokeMaterial ? TEXT("ja") : TEXT("nee"));
}

void AEWCannon::ShoutNearby(AActor* Shooter)
{
	// de dichtstbijzijnde NPC (<= 40 m) schrikt en roept iets
	UWorld* World = GetWorld();
	const UEWFeelingsComponent* Best = nullptr;
	double BestD = 4000.0 * 4000.0;
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		if (*It == Shooter)
		{
			continue;
		}
		const UEWFeelingsComponent* F = It->FindComponentByClass<UEWFeelingsComponent>();
		const double D = FVector::DistSquared(It->GetActorLocation(), GetActorLocation());
		if (F && !F->SpeakerName.IsEmpty() && D < BestD)
		{
			Best = F;
			BestD = D;
		}
	}
	if (Best)
	{
		static const FText Lines[] = {
			LOCTEXT("CannonShout1", "Wie schiet daar met de bus?!"),
			LOCTEXT("CannonShout2", "Ben je gek geworden? Dat kruit kost de stad geld!"),
			LOCTEXT("CannonShout3", "Heilige Maria, mijn oren!"),
		};
		if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
		{
			Subtitles->ShowLine(Best->SpeakerName, Lines[FMath::RandRange(0, UE_ARRAY_COUNT(Lines) - 1)]);
		}
	}
}

void AEWCannon::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (FlashLeft > 0.f)
	{
		FlashLeft -= DeltaSeconds;
		Flash->SetIntensity(FlashLeft > 0.f ? 400000.f * FlashLeft / 0.12f : 0.f);
		Flash->SetVisibility(FlashLeft > 0.f);
	}
	if (LoadLeft > 0.f)
	{
		LoadLeft -= DeltaSeconds;
		if (LoadLeft <= 0.f)
		{
			bLoaded = true;
			UpdatePrompt();
			UE_LOG(LogExoworld, Display, TEXT("[EW] kanon %s: geladen"), *GetActorNameOrLabel());
		}
	}
	for (int32 i = Puffs.Num() - 1; i >= 0; --i)
	{
		FPuff& P = Puffs[i];
		UStaticMeshComponent* M = P.Mesh.Get();
		P.Age += DeltaSeconds;
		if (!M || P.Age >= P.Life)
		{
			if (M)
			{
				M->DestroyComponent();
			}
			Puffs.RemoveAtSwap(i);
			continue;
		}
		const float A = P.Age / P.Life;
		P.Velocity *= FMath::Exp(-2.2f * DeltaSeconds);                 // luchtweerstand
		P.Velocity.Z += 25.f * DeltaSeconds;                            // warme rook stijgt
		M->SetWorldLocation(M->GetComponentLocation() + P.Velocity * DeltaSeconds);
		M->SetWorldScale3D(FVector(FMath::Lerp(P.Size0, P.Size1, 1.f - FMath::Square(1.f - A))));
		if (UMaterialInstanceDynamic* MID = Cast<UMaterialInstanceDynamic>(M->GetMaterial(0)))
		{
			MID->SetScalarParameterValue(TEXT("Opacity"), P.Opacity0 * FMath::Square(1.f - A));
		}
	}
	if (FlashLeft <= 0.f && LoadLeft <= 0.f && Puffs.Num() == 0)
	{
		SetActorTickEnabled(false);
	}
}

// ew.Kanon [n]: vuur de dichtstbijzijnde bus af (of laad hem, als hij leeg is) - om te testen
static FAutoConsoleCommandWithWorldAndArgs GEWKanonCommand(
	TEXT("ew.Kanon"),
	TEXT("ew.Kanon - vuur de bus het dichtst bij de speler af (als hij geladen is)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		const FVector From = PC && PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : FVector::ZeroVector;
		AEWCannon* Best = nullptr;
		double BestD = TNumericLimits<double>::Max();
		for (TActorIterator<AEWCannon> It(World); It; ++It)
		{
			const double D = FVector::DistSquared(It->GetActorLocation(), From);
			if (D < BestD)
			{
				Best = *It;
				BestD = D;
			}
		}
		if (Best)
		{
			Best->Fire(PC ? PC->GetPawn() : nullptr);
		}
		else
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] ew.Kanon: geen bus in deze wereld"));
		}
	}));

#undef LOCTEXT_NAMESPACE
