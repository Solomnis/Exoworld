#include "EWDoor.h"

#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSaveSubsystem.h"
#include "Engine/StaticMesh.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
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

	AutoTrigger = CreateDefaultSubobject<UBoxComponent>(TEXT("AutoTrigger"));
	AutoTrigger->SetupAttachment(Root);
	AutoTrigger->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	AutoTrigger->SetCanEverAffectNavigation(false);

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

	if (PanelMesh)
	{
		// bouwset-deurblad: oorsprong = midden onderaan de opening; scharnier op HingeY, blad terug naar de oorsprong
		Panel->SetStaticMesh(PanelMesh);
		Panel->EmptyOverrideMaterials();
		Panel->SetCanEverAffectNavigation(false);           // NPC's lopen via NavLinks; de deur gaat voor hen open
		Panel->SetRelativeScale3D(PanelScale);
		Hinge->SetRelativeLocation(FVector(0.f, HingeY, 0.f));
		Panel->SetRelativeLocation(FVector(0.f, -HingeY, 0.f));
		const float Sign = HingeY >= 0.f ? 1.f : -1.f;
		Handle->SetRelativeLocation(FVector(0.f, -2.f * HingeY + Sign * 10.f, 100.f));
		Interactable->SetRelativeLocation(FVector(0.f, 0.f, 105.f));
		Interactable->HandSurfaceOffset = 4.f;
		AutoTrigger->SetBoxExtent(FVector(TriggerDepth, FMath::Abs(HingeY) + TriggerExtraWidth, 100.f));
		AutoTrigger->SetRelativeLocation(FVector(0.f, 0.f, 100.f));
		if (bAutoOpenForNPCs)
		{
			AutoTrigger->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
			AutoTrigger->SetCollisionResponseToAllChannels(ECR_Ignore);
			AutoTrigger->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
			AutoTrigger->SetGenerateOverlapEvents(true);
		}
		return;
	}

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
	// World Partition kan dezelfde deur opnieuw laten beginnen; wie er nu bij staat, meldt zich daarna weer via de trigger
	NPCsNear = 0;
	Super::BeginPlay();
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWDoor::HandleInteracted);
	if (bAutoOpenForNPCs)
	{
		AutoTrigger->OnComponentBeginOverlap.AddUniqueDynamic(this, &AEWDoor::HandleTriggerBegin);
		AutoTrigger->OnComponentEndOverlap.AddUniqueDynamic(this, &AEWDoor::HandleTriggerEnd);
	}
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
	// door een NPC geopend: weer dicht, tenzij er zo een NPC bij staat (HandleTriggerBegin zet CloseDelay dan op 0)
	if (bOpenedByNPC && IsOpen())
	{
		CloseDelay = 1.5f;
		SetActorTickEnabled(true);
	}
}

void AEWDoor::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	SetOpen(!IsOpen(), InteractingActor);
	bOpenedByNPC = false;                                     // de speler beslist; NPC's sluiten hem dan niet vanzelf
}

void AEWDoor::SetOpen(bool bOpen, const AActor* Who)
{
	if (!bOpen)
	{
		TargetYaw = 0.f;
	}
	else
	{
		// van Who af draaien: staat hij aan de +X-kant, dan draait het blad naar -X. Het blad loopt vanaf het scharnier
		// naar +Y (kubus) of naar -HingeY (bouwset); bij -Y draait dezelfde kant de andere kant op.
		const float PanelDir = (PanelMesh && HingeY > 0.f) ? -1.f : 1.f;
		const FVector Local = GetActorTransform().InverseTransformPosition(Who ? Who->GetActorLocation() : GetActorLocation() + GetActorForwardVector());
		const bool bFromOutside = bInwardOnly || Local.X >= 0.f;
		TargetYaw = (bFromOutside ? OpenAngle : -OpenAngle) * PanelDir;
	}
	UpdatePrompt();
	UpdateApproach();
	SetActorTickEnabled(true);
}

void AEWDoor::HandleTriggerBegin(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 BodyIndex, bool bFromSweep, const FHitResult& Sweep)
{
	const APawn* P = Cast<APawn>(Other);
	if (!P || P->IsPlayerControlled() || OtherComp != P->GetRootComponent())
	{
		return;
	}
	++NPCsNear;
	CloseDelay = 0.f;
	if (!IsOpen())
	{
		SetOpen(true, P);
		bOpenedByNPC = true;
	}
}

void AEWDoor::HandleTriggerEnd(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 BodyIndex)
{
	const APawn* P = Cast<APawn>(Other);
	if (!P || P->IsPlayerControlled() || OtherComp != P->GetRootComponent())
	{
		return;
	}
	NPCsNear = FMath::Max(0, NPCsNear - 1);
	if (NPCsNear == 0 && bOpenedByNPC)
	{
		CloseDelay = 1.5f;                                    // even wachten, dan dicht (Tick)
		SetActorTickEnabled(true);
	}
}

void AEWDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (CloseDelay > 0.f)
	{
		CloseDelay -= DeltaSeconds;
		if (CloseDelay <= 0.f && NPCsNear == 0 && bOpenedByNPC)
		{
			bOpenedByNPC = false;
			TargetYaw = 0.f;
			UpdatePrompt();
			UpdateApproach();
		}
	}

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
		if (bRetryWhenBlocked)
		{
			return;                                           // Tick blijft aan: verder zodra het lichaam weg is
		}
		TargetYaw = Hinge->GetRelativeRotation().Yaw;
		UpdatePrompt();
		UpdateApproach();
		SetActorTickEnabled(false);
		return;
	}

	Hinge->SetRelativeRotation(FRotator(0.f, Yaw, 0.f));
	if (FMath::IsNearlyEqual(Yaw, TargetYaw) && CloseDelay <= 0.f)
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

FString AEWDoor::GetDebugText() const
{
	return FString::Printf(TEXT("%s (stand %.0f van %.0f), voor NPC's %d, NPC's erbij %d, door NPC geopend %d, op %s, yaw %.0f"), IsOpen() ? TEXT("open") : TEXT("dicht"),
		Hinge->GetRelativeRotation().Yaw, TargetYaw,
		bAutoOpenForNPCs, NPCsNear, bOpenedByNPC, *GetActorLocation().ToCompactString(), GetActorRotation().Yaw);
}

void AEWDoor::UpdatePrompt()
{
	Interactable->ActionText = IsOpen() ? LOCTEXT("DoorClose", "Sluiten") : LOCTEXT("DoorOpen", "Openen");
}

static FAutoConsoleCommandWithWorldAndArgs GEWDoorInfoCommand(
	TEXT("ew.DeurInfo"),
	TEXT("ew.DeurInfo - logt de dichtstbijzijnde deur bij de speler en of hij open of dicht is (voor tests)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		if (!Pawn)
		{
			return;
		}
		const AEWDoor* Best = nullptr;
		for (TActorIterator<AEWDoor> It(World); It; ++It)
		{
			if (!Best || It->GetSquaredDistanceTo(Pawn) < Best->GetSquaredDistanceTo(Pawn))
			{
				Best = *It;
			}
		}
		if (Best)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] deur %s op %.0f cm: %s"), *Best->GetName(), Best->GetDistanceTo(Pawn),
				*Best->GetDebugText());
		}
	}));

#undef LOCTEXT_NAMESPACE
