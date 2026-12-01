#include "EWLadder.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWLadderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "Exoworld"

namespace
{
	constexpr float RailThickness = 6.f;
	constexpr float RungThickness = 4.f;
}

AEWLadder::AEWLadder()
{
	PrimaryActorTick.bCanEverTick = false;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Wood(TEXT("/Game/Exoworld/Shared/Debug/Materials/M_Debug_Wood.M_Debug_Wood"));

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	auto Setup = [&](UStaticMeshComponent* Part)
	{
		Part->SetupAttachment(Root);
		Part->SetStaticMesh(Cube.Object);
		Part->SetMaterial(0, Wood.Object);
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	};
	RailLeft = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RailLeft"));
	RailRight = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RailRight"));
	Rungs = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Rungs"));
	Setup(RailLeft);
	Setup(RailRight);
	Setup(Rungs);

	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interactable"));
	Interactable->SetupAttachment(Root);
	Interactable->InteractionType = EWTags::Interaction_Ladder;
	Interactable->ActionText = LOCTEXT("LadderAction", "Klimmen");
	Interactable->ObjectName = LOCTEXT("LadderName", "Ladder");
}

void AEWLadder::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	// de engine-kubus is 100 cm en gecentreerd
	const float RailY = Width * 0.5f + RailThickness * 0.5f;
	RailLeft->SetRelativeLocation(FVector(0.f, -RailY, Height * 0.5f));
	RailRight->SetRelativeLocation(FVector(0.f, RailY, Height * 0.5f));
	for (UStaticMeshComponent* Rail : { RailLeft.Get(), RailRight.Get() })
	{
		Rail->SetRelativeScale3D(FVector(RailThickness, RailThickness, Height) / 100.f);
	}

	Rungs->ClearInstances();
	for (float Z = FirstRungHeight; Z < Height - 5.f; Z += RungSpacing)
	{
		Rungs->AddInstance(FTransform(FRotator::ZeroRotator, FVector(0.f, 0.f, Z), FVector(RungThickness, Width, RungThickness) / 100.f));
	}
	Interactable->SetRelativeLocation(FVector(10.f, 0.f, 110.f));
}

void AEWLadder::BeginPlay()
{
	Super::BeginPlay();
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWLadder::HandleInteracted);
}

void AEWLadder::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	if (UEWLadderComponent* Climber = InteractingActor ? InteractingActor->FindComponentByClass<UEWLadderComponent>() : nullptr)
	{
		Climber->Mount(this);
	}
}

void AEWLadder::SetInUse(bool bInUse)
{
	Interactable->bEnabled = !bInUse;
}

#undef LOCTEXT_NAMESPACE
