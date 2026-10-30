#include "EWPickup.h"

#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"
#include "EWSaveSubsystem.h"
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
	// iets ruimer bereik: je bukt naar iets op de grond
	Interactable->InteractionRange = 250.f;
}

void AEWPickup::BeginPlay()
{
	Super::BeginPlay();
	Interactable->OnInteracted.AddDynamic(this, &AEWPickup::HandleInteracted);
	if (Item)
	{
		Interactable->ObjectName = Item->DisplayName;
	}
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->RegisterSaveable(this);
	}
}

void AEWPickup::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->UnregisterSaveable(this, EndPlayReason);
	}
	Super::EndPlay(EndPlayReason);
}

void AEWPickup::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	UEWInventoryComponent* Inventory = InteractingActor ? InteractingActor->FindComponentByClass<UEWInventoryComponent>() : nullptr;
	if (!Inventory || !Item)
	{
		return;
	}

	const int32 Left = Inventory->AddItem(Item, Count);
	UE_LOG(LogExoworld, Log, TEXT("%s pakt %d x %s op%s"), *GetNameSafe(InteractingActor), Count - Left,
		*Item->DisplayName.ToString(), Left > 0 ? *FString::Printf(TEXT(", %d past niet"), Left) : TEXT(""));

	if (Left == 0)
	{
		Interactable->bEnabled = false;
		if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
		{
			Saves->MarkActorRemoved(this);
		}
		Destroy();
	}
	else
	{
		Count = Left;
	}
}

#undef LOCTEXT_NAMESPACE
