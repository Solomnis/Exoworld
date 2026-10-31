#include "EWSeat.h"

#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSitComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "Exoworld"

namespace
{
	constexpr float PlankThickness = 6.f;
	constexpr float LegThickness = 8.f;
	/** Zo ver van het uiteinde van de bank blijft de zitplek (half lichaam). */
	constexpr float EndMargin = 30.f;
}

AEWSeat::AEWSeat()
{
	PrimaryActorTick.bCanEverTick = false;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Wood(TEXT("/Game/Exoworld/Shared/Debug/Materials/M_Debug_Wood.M_Debug_Wood"));

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	auto MakePart = [&](const TCHAR* Name)
	{
		UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Part->SetupAttachment(Root);
		Part->SetStaticMesh(Cube.Object);
		Part->SetMaterial(0, Wood.Object);
		return Part;
	};
	Plank = MakePart(TEXT("Plank"));
	LegLeft = MakePart(TEXT("LegLeft"));
	LegRight = MakePart(TEXT("LegRight"));

	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interactable"));
	Interactable->SetupAttachment(Root);
	Interactable->InteractionType = EWTags::Interaction_Sit;
	Interactable->ActionText = LOCTEXT("SitAction", "Zitten");
	Interactable->ObjectName = LOCTEXT("BenchName", "Bank");
}

void AEWSeat::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	// de engine-kubus is 100 cm en gecentreerd
	Plank->SetRelativeLocation(FVector(0.f, 0.f, SeatHeight - PlankThickness * 0.5f));
	Plank->SetRelativeScale3D(FVector(SeatDepth, Length, PlankThickness) / 100.f);
	const float LegHeight = SeatHeight - PlankThickness;
	const float LegY = Length * 0.5f - 15.f;
	for (UStaticMeshComponent* Leg : { LegLeft.Get(), LegRight.Get() })
	{
		Leg->SetRelativeScale3D(FVector(SeatDepth - 6.f, LegThickness, LegHeight) / 100.f);
	}
	LegLeft->SetRelativeLocation(FVector(0.f, -LegY, LegHeight * 0.5f));
	LegRight->SetRelativeLocation(FVector(0.f, LegY, LegHeight * 0.5f));
	Interactable->SetRelativeLocation(FVector(0.f, 0.f, SeatHeight));
}

void AEWSeat::BeginPlay()
{
	Super::BeginPlay();
	Interactable->OnInteracted.AddDynamic(this, &AEWSeat::HandleInteracted);
}

void AEWSeat::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	UEWSitComponent* Sit = InteractingActor ? InteractingActor->FindComponentByClass<UEWSitComponent>() : nullptr;
	if (!Sit)
	{
		return;
	}

	// de plek langs de bank die het dichtst bij de speler is, vooraan op het zitvlak
	const float HalfRange = FMath::Max(Length * 0.5f - EndMargin, 0.f);
	const float Along = FMath::Clamp(GetActorTransform().InverseTransformPosition(InteractingActor->GetActorLocation()).Y, -HalfRange, HalfRange);
	const FVector SeatLocation = GetActorTransform().TransformPosition(FVector(0.f, Along, SeatHeight));
	const FTransform SeatPoint(FRotator(0.f, GetActorRotation().Yaw, 0.f), SeatLocation);

	if (Sit->SitOn(SeatPoint, this))
	{
		// bezet tot de speler weer opstaat (één persoon per bank, voorlopig)
		Interactable->bEnabled = false;
		SetFootTracesBlocked(false);
		Sitter = Sit;
		Sit->OnLeftSeat.AddUObject(this, &AEWSeat::HandleLeftSeat);
	}
}

void AEWSeat::HandleLeftSeat(AActor* LeftSeat)
{
	if (LeftSeat != this)
	{
		return;
	}
	Interactable->bEnabled = true;
	SetFootTracesBlocked(true);
	// de speler kan later een andere stoel kiezen; deze hoeft niet meer te luisteren
	if (UEWSitComponent* Sit = Sitter.Get())
	{
		Sit->OnLeftSeat.RemoveAll(this);
	}
	Sitter.Reset();
}

void AEWSeat::SetFootTracesBlocked(bool bBlocked)
{
	// de voet-IK van de AnimBP (Foot Placement) zoekt de grond met Visibility-traces; zonder dit zet hij tijdens
	// het gaan zitten en opstaan een voet óp de bank alsof het een traptree is
	const ECollisionResponse Response = bBlocked ? ECR_Block : ECR_Ignore;
	for (UStaticMeshComponent* Part : { Plank.Get(), LegLeft.Get(), LegRight.Get() })
	{
		Part->SetCollisionResponseToChannel(ECC_Visibility, Response);
	}
}

#undef LOCTEXT_NAMESPACE
