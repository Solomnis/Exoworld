#include "EWDoor.h"

#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSaveSubsystem.h"
#include "Engine/StaticMesh.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "Exoworld"

AEWDoor::AEWDoor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Hinge"));
	Hinge->SetupAttachment(Root);

	Panel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Panel"));
	Panel->SetupAttachment(Hinge);
	Panel->SetCollisionProfileName(TEXT("BlockAll"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded())
	{
		Panel->SetStaticMesh(Cube.Object);
	}
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Wood(TEXT("/Game/Exoworld/Shared/Debug/Materials/M_Debug_Wood.M_Debug_Wood"));
	if (Wood.Succeeded())
	{
		Panel->SetMaterial(0, Wood.Object);
	}

	Handle = CreateDefaultSubobject<USceneComponent>(TEXT("Handle"));
	Handle->SetupAttachment(Hinge);

	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interactable"));
	Interactable->SetupAttachment(Root);
	Interactable->InteractionType = EWTags::Interaction_Door;
	Interactable->ObjectName = LOCTEXT("DoorName", "Deur");
	Interactable->ActionText = LOCTEXT("DoorOpen", "Openen");
	Interactable->HandTarget = Handle;
	Interactable->bTwoSided = true;
	Interactable->StandDistance = 45.f;
}

void AEWDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	// engine-kubus is 100 cm en gecentreerd: schalen en zo verschuiven dat de rand op het scharnier ligt
	Panel->SetRelativeScale3D(DoorSize / 100.f);
	Panel->SetRelativeLocation(FVector(0.f, DoorSize.Y * 0.5f, DoorSize.Z * 0.5f));
	// interactiepunt midden op de deur, op handhoogte; de klink 10 cm van de vrije rand
	Interactable->SetRelativeLocation(FVector(0.f, DoorSize.Y * 0.5f, 105.f));
	Handle->SetRelativeLocation(FVector(0.f, DoorSize.Y - 10.f, 100.f));
	Interactable->HandSurfaceOffset = DoorSize.X * 0.5f + 1.f;
}

void AEWDoor::BeginPlay()
{
	Super::BeginPlay();
	Interactable->OnInteracted.AddDynamic(this, &AEWDoor::HandleInteracted);
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->RegisterSaveable(this);
	}
}

void AEWDoor::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->UnregisterSaveable(this, EndPlayReason);
	}
	Super::EndPlay(EndPlayReason);
}

void AEWDoor::OnStateLoaded()
{
	// meteen in de bewaarde stand, zonder animatie
	Hinge->SetRelativeRotation(FRotator(0.f, TargetYaw, 0.f));
	UpdatePrompt();
	UpdateApproach();
}

void AEWDoor::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	if (IsOpen())
	{
		TargetYaw = 0.f;
	}
	else
	{
		// van de speler af draaien: staat hij aan de +X-kant, dan draait het blad naar -X
		const FVector Local = GetActorTransform().InverseTransformPosition(InteractingActor ? InteractingActor->GetActorLocation() : FVector::ZeroVector);
		TargetYaw = Local.X >= 0.f ? OpenAngle : -OpenAngle;
	}
	UpdatePrompt();
	UpdateApproach();
	SetActorTickEnabled(true);
}

void AEWDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const float Speed = OpenAngle / OpenTime;
	const float Yaw = FMath::FInterpConstantTo(Hinge->GetRelativeRotation().Yaw, TargetYaw, DeltaSeconds, Speed);

	// komt het deurblad in de nieuwe stand tegen iemands lichaam aan, dan blijft de deur staan waar hij is.
	// Alleen de capsule telt: de hand die de deur duwt raakt het blad juist expres.
	const FTransform HingeWorld = FTransform(FRotator(0.f, Yaw, 0.f), Hinge->GetRelativeLocation()) * GetRootComponent()->GetComponentTransform();
	const FTransform PanelWorld = Panel->GetRelativeTransform() * HingeWorld;
	TArray<FOverlapResult> Overlaps;
	FComponentQueryParams Params(SCENE_QUERY_STAT(EWDoorSwing), this);
	GetWorld()->ComponentOverlapMulti(Overlaps, Panel, PanelWorld.GetLocation(), PanelWorld.GetRotation(), Params, FCollisionObjectQueryParams(ECC_Pawn));
	const bool bBlockedByBody = Overlaps.ContainsByPredicate([](const FOverlapResult& Overlap)
	{
		const APawn* Pawn = Cast<APawn>(Overlap.GetActor());
		return Pawn && Overlap.GetComponent() == Pawn->GetRootComponent();
	});
	if (bBlockedByBody)
	{
		TargetYaw = Hinge->GetRelativeRotation().Yaw;
		UpdatePrompt();
		UpdateApproach();
		SetActorTickEnabled(false);
		return;
	}

	Hinge->SetRelativeRotation(FRotator(0.f, Yaw, 0.f));
	if (FMath::IsNearlyEqual(Yaw, TargetYaw))
	{
		SetActorTickEnabled(false);
	}
}

void AEWDoor::UpdateApproach()
{
	// Bij een open deur beweegt de klink bij het sluiten langs de as van het scharnier: bij positieve hoek naar
	// +X (lokaal), bij negatieve naar -X. De speler staat aan de andere kant en duwt hem dus van zich af.
	Interactable->bTwoSided = !IsOpen();
	const float HandleYaw = IsOpen() && TargetYaw > 0.f ? 180.f : 0.f;
	Handle->SetRelativeRotation(FRotator(0.f, HandleYaw, 0.f));
}

void AEWDoor::UpdatePrompt()
{
	Interactable->ActionText = IsOpen() ? LOCTEXT("DoorClose", "Sluiten") : LOCTEXT("DoorOpen", "Openen");
}

#undef LOCTEXT_NAMESPACE
