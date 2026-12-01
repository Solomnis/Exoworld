#include "EWSwitch.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSaveSubsystem.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "Exoworld"

AEWSwitch::AEWSwitch()
{
	PrimaryActorTick.bCanEverTick = false;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Wood(TEXT("/Game/Exoworld/Shared/Debug/Materials/M_Debug_Wood.M_Debug_Wood"));

	// de actor-oorsprong staat op de grond; de knop zit aan de +X-kant van een houten paal van 1,5 m
	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Post = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Post"));
	Post->SetupAttachment(Root);
	Post->SetStaticMesh(Cube.Object);
	Post->SetMaterial(0, Wood.Object);

	Button = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Button"));
	Button->SetupAttachment(Root);
	Button->SetStaticMesh(Cube.Object);
	Button->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Bulb = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Bulb"));
	Bulb->SetupAttachment(Root);
	Bulb->SetStaticMesh(Sphere.Object);
	Bulb->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Light"));
	Light->SetupAttachment(Bulb);
	Light->SetAttenuationRadius(800.f);
	Light->SetLightColor(FLinearColor(1.f, 0.78f, 0.5f));

	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interactable"));
	Interactable->SetupAttachment(Root);
	Interactable->InteractionType = EWTags::Interaction_Use;
	Interactable->ObjectName = LOCTEXT("SwitchName", "Lamp");
	Interactable->HandTarget = Button;
	Interactable->bTwoSided = false;
	Interactable->StandDistance = 45.f;
	Interactable->HandSurfaceOffset = 3.f;
}

void AEWSwitch::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	// maten in cm; de engine-meshes zijn 100 cm en gecentreerd
	Post->SetRelativeLocation(FVector(0.f, 0.f, 75.f));
	Post->SetRelativeScale3D(FVector(0.15f, 0.15f, 1.5f));
	Button->SetRelativeLocation(FVector(9.5f, 0.f, 120.f));
	Button->SetRelativeScale3D(FVector(0.04f, 0.08f, 0.08f));
	Bulb->SetRelativeLocation(FVector(0.f, 0.f, 160.f));
	Bulb->SetRelativeScale3D(FVector(0.18f));
	Interactable->SetRelativeLocation(FVector(10.f, 0.f, 120.f));
	ApplyState();
}

void AEWSwitch::BeginPlay()
{
	Super::BeginPlay();
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWSwitch::HandleInteracted);
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->RegisterSaveable(this);
	}
	ApplyState();
}

void AEWSwitch::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->UnregisterSaveable(this, EndPlayReason);
	}
	Super::EndPlay(EndPlayReason);
}

void AEWSwitch::OnStateLoaded()
{
	ApplyState();
}

void AEWSwitch::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	bOn = !bOn;
	ApplyState();
}

void AEWSwitch::ApplyState()
{
	Light->SetIntensity(bOn ? LightIntensity : 0.f);
	Light->SetVisibility(bOn);
	Interactable->ActionText = bOn ? LOCTEXT("SwitchOff", "Uitzetten") : LOCTEXT("SwitchOn", "Aanzetten");
}

#undef LOCTEXT_NAMESPACE
