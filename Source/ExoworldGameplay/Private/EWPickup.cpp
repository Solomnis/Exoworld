#include "EWPickup.h"

#include "Animation/AnimSequenceBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"
#include "EWSaveSubsystem.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "ExoworldCore.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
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
	Interactable->bApproachFromAnySide = true;
	Interactable->bReachWithBody = true;
	Interactable->HandSurfaceOffset = 0.f;

	// standaard-animaties (Game Animation Sample / FreeAnimationLibrary); per voorwerp aan te passen.
	// Bukken: hurken tot het bekken laag is (0,6 s), even pakken, en dan opstaan (weer rechtop na 0,6 s).
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Crouch(TEXT("/Game/Characters/UEFN_Mannequin/Animations/Crouch/M_Neutral_Transition_Stand_to_Crouch.M_Neutral_Transition_Stand_to_Crouch"));
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Stand(TEXT("/Game/Characters/UEFN_Mannequin/Animations/Crouch/M_Neutral_Transition_Crouch_to_Stand.M_Neutral_Transition_Crouch_to_Stand"));
	GroundAnimation.Animation = Crouch.Object;
	GroundAnimation.EndTime = 0.95f;
	GroundAnimation.FollowUp = Stand.Object;
	GroundAnimation.FollowUpEndTime = 0.9f;
	GroundAnimation.ContactTime = 0.75f;

	// reiken: dezelfde animaties als de schakelaar (contactmomenten gemeten met measure_contact_times.py)
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> PushRight(TEXT("/Game/FreeAnimationLibrary/Animations/Interaction/anim_PushButton_R.anim_PushButton_R"));
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> PressLeft(TEXT("/Game/FreeAnimationLibrary/Animations/Interaction/anim_PressButton_L.anim_PressButton_L"));
	ReachRight.Animation = PushRight.Object;
	ReachRight.ContactTime = 1.35f;
	ReachLeft.Animation = PressLeft.Object;
	ReachLeft.ContactTime = 1.21f;
}

void AEWPickup::BeginPlay()
{
	Super::BeginPlay();
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWPickup::HandleInteracted);
	if (Item)
	{
		Interactable->ObjectName = Item->DisplayName;
	}
	SetupInteractionAnimation();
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
		TakeIntoHand(InteractingActor);
	}
	else
	{
		Count = Left;
	}
}

AEWPickup* AEWPickup::SpawnDropped(UWorld* World, UEWItemDefinition* InItem, int32 InCount, const FVector& FloorPoint, float Yaw)
{
	if (!World || !InItem || InCount <= 0)
	{
		return nullptr;
	}
	// de kubus is 100 cm en gecentreerd: de onderkant op de vloer
	const FVector Scale = InItem->WorldScale;
	const FTransform Transform(FRotator(0.f, Yaw, 0.f), FloorPoint + FVector(0.f, 0.f, 50.f * Scale.Z), FVector::OneVector);
	AEWPickup* Pickup = World->SpawnActorDeferred<AEWPickup>(AEWPickup::StaticClass(), Transform);
	if (!Pickup)
	{
		return nullptr;
	}
	Pickup->Item = InItem;
	Pickup->Count = InCount;
	Pickup->bShapeFromItem = true;
	Pickup->ApplyItemShape();
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(World))
	{
		Saves->RegisterDynamic(Pickup);
	}
	Pickup->FinishSpawning(Transform);
	return Pickup;
}

void AEWPickup::OnStateLoaded()
{
	ApplyItemShape();
}

void AEWPickup::ApplyItemShape()
{
	if (!bShapeFromItem || !Item)
	{
		return;
	}
	if (UStaticMesh* Shape = Item->WorldMesh.LoadSynchronous())
	{
		Mesh->SetStaticMesh(Shape);
	}
	Mesh->SetRelativeScale3D(Item->WorldScale);
}

void AEWPickup::SetupInteractionAnimation()
{
	// hand naar het midden van de bovenkant
	const FBoxSphereBounds Bounds = Mesh->Bounds;
	const FVector Top = Bounds.Origin + FVector(0.f, 0.f, Bounds.BoxExtent.Z);
	Interactable->SetWorldLocation(Top);

	// hoogte van de onderkant boven de vloer eronder
	float Height = 0.f;
	const FVector Bottom = Bounds.Origin - FVector(0.f, 0.f, Bounds.BoxExtent.Z);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWPickupFloor), false, this);
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByChannel(Hit, Bottom + FVector(0.f, 0.f, 1.f), Bottom - FVector(0.f, 0.f, 500.f), ECC_Visibility, Params))
	{
		Height = Bottom.Z - Hit.ImpactPoint.Z;
	}

	if (Height < GroundHeight && GroundAnimation.Animation)
	{
		Interactable->LeftHand = GroundAnimation;
		Interactable->RightHand = GroundAnimation;
		Interactable->StandDistance = 45.f;
	}
	else
	{
		Interactable->LeftHand = ReachLeft;
		Interactable->RightHand = ReachRight;
		Interactable->StandDistance = 45.f;
	}
}

void AEWPickup::TakeIntoHand(AActor* InteractingActor)
{
	const ACharacter* Character = Cast<ACharacter>(InteractingActor);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body || HoldInHandTime <= 0.f)
	{
		Destroy();
		return;
	}

	// de hand die het voorwerp pakte is de dichtstbijzijnde
	const FVector Here = Mesh->Bounds.Origin;
	const FName Hand = FVector::DistSquared(Body->GetSocketLocation(TEXT("hand_r")), Here) <= FVector::DistSquared(Body->GetSocketLocation(TEXT("hand_l")), Here)
		? FName(TEXT("hand_r")) : FName(TEXT("hand_l"));
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	AttachToComponent(Body, FAttachmentTransformRules::KeepWorldTransform, Hand);
	SetLifeSpan(HoldInHandTime);
}

static FAutoConsoleCommandWithWorld GEWListPickupsCommand(
	TEXT("ew.ListPickups"),
	TEXT("ew.ListPickups - toont alle voorwerpen in de wereld (gespawnd = neergelegd, wordt opgeslagen)."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		const UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(World);
		int32 Num = 0;
		for (TActorIterator<AEWPickup> It(World); It; ++It)
		{
			++Num;
			const FBox Box = It->GetComponentsBoundingBox();
			UE_LOG(LogExoworld, Display, TEXT("Voorwerp %s: %d x %s, onderkant %s, grootte %s%s"), *It->GetName(), It->Count,
				*GetNameSafe(It->Item), *FVector(Box.GetCenter().X, Box.GetCenter().Y, Box.Min.Z).ToCompactString(),
				*Box.GetSize().ToCompactString(), Saves && Saves->IsDynamic(*It) ? TEXT(" (gespawnd)") : TEXT(""));
		}
		UE_LOG(LogExoworld, Display, TEXT("%d voorwerpen"), Num);
	}));

#undef LOCTEXT_NAMESPACE
