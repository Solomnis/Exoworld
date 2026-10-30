#include "EWPickup.h"

#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "Engine/StaticMesh.h"
#include "ExoworldCore.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "Exoworld"

AEWPickup::AEWPickup()
{
	PrimaryActorTick.bCanEverTick = false;

	// standaard een kistje van 30 cm; de echte mesh kies je per voorwerp
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded())
	{
		Mesh->SetStaticMesh(Cube.Object);
	}
	Mesh->SetRelativeScale3D(FVector(0.3f));
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));

	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interactable"));
	Interactable->SetupAttachment(Mesh);
	Interactable->InteractionType = EWTags::Interaction_Pickup;
	Interactable->ActionText = LOCTEXT("PickupAction", "Oppakken");
	Interactable->ObjectName = LOCTEXT("PickupName", "Kistje");
	// iets ruimer bereik: je bukt naar iets op de grond
	Interactable->InteractionRange = 250.f;
}

void AEWPickup::BeginPlay()
{
	Super::BeginPlay();
	Interactable->OnInteracted.AddDynamic(this, &AEWPickup::HandleInteracted);
}

void AEWPickup::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	UE_LOG(LogExoworld, Log, TEXT("%s pakt %s op (%s)"), *GetNameSafe(InteractingActor), *GetName(), *ItemId.ToString());
	Interactable->bEnabled = false;
	Destroy();
}

#undef LOCTEXT_NAMESPACE
