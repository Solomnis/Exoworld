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
	ApplyShape();
}

int32 AEWSeat::GetNumSlots() const
{
	return FMath::Max(1, FMath::FloorToInt32((Length - 2.f * EndMargin) / 60.f) + 1);
}

float AEWSeat::SlotY(int32 Slot) const
{
	const int32 Num = GetNumSlots();
	const float HalfRange = FMath::Max(Length * 0.5f - EndMargin, 0.f);
	return Num > 1 ? FMath::Lerp(-HalfRange, HalfRange, static_cast<float>(Slot) / (Num - 1)) : 0.f;
}

int32 AEWSeat::NearestFreeSlot(const FVector& From) const
{
	const float Y = GetActorTransform().InverseTransformPosition(From).Y;
	int32 Best = INDEX_NONE;
	float BestDist = TNumericLimits<float>::Max();
	for (int32 i = 0; i < GetNumSlots(); ++i)
	{
		if (Sitters.IsValidIndex(i) && Sitters[i].IsValid())
		{
			continue;
		}
		const float Dist = FMath::Abs(SlotY(i) - Y);
		if (Dist < BestDist)
		{
			Best = i;
			BestDist = Dist;
		}
	}
	return Best;
}

bool AEWSeat::HasFreeSlot() const
{
	return NearestFreeSlot(GetActorLocation()) != INDEX_NONE;
}

FVector AEWSeat::GetApproachPoint(const FVector& From) const
{
	const int32 Slot = NearestFreeSlot(From);
	return GetActorTransform().TransformPosition(FVector(ApproachOffset.X, ApproachOffset.Y + (Slot != INDEX_NONE ? SlotY(Slot) : 0.f), 0.f));
}

void AEWSeat::ApplyShape()
{
	if (BenchMesh)
	{
		// echt model: de plank-component toont het, de pootblokken verdwijnen
		Plank->SetStaticMesh(BenchMesh);
		Plank->EmptyOverrideMaterials();
		Plank->SetRelativeLocation(FVector::ZeroVector);
		Plank->SetRelativeScale3D(FVector::OneVector);
		for (UStaticMeshComponent* Leg : { LegLeft.Get(), LegRight.Get() })
		{
			Leg->SetVisibility(false);
			Leg->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		}
		Interactable->SetRelativeLocation(FVector(0.f, 0.f, SeatHeight));
		return;
	}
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
	ApplyShape();
	Sitters.SetNum(GetNumSlots());
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWSeat::HandleInteracted);
}

void AEWSeat::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	TrySit(InteractingActor);
}

bool AEWSeat::TrySit(AActor* Who)
{
	UEWSitComponent* Sit = Who ? Who->FindComponentByClass<UEWSitComponent>() : nullptr;
	const int32 Slot = Who ? NearestFreeSlot(Who->GetActorLocation()) : INDEX_NONE;
	if (!Sit || Slot == INDEX_NONE)
	{
		return false;
	}
	Sitters.SetNum(GetNumSlots());

	// de vrije zitplek die het dichtst bij hem is; het bekken komt midden op het zitvlak
	const FVector SeatLocation = GetActorTransform().TransformPosition(FVector(0.f, SlotY(Slot), SeatHeight));
	const FTransform SeatPoint(FRotator(0.f, GetActorRotation().Yaw, 0.f), SeatLocation);
	if (!Sit->SitOn(SeatPoint, this))
	{
		return false;
	}
	Sitters[Slot] = Sit;
	Interactable->bEnabled = NearestFreeSlot(GetActorLocation()) != INDEX_NONE;   // vol = niet meer aan te wijzen
	SetFootTracesBlocked(false);
	Sit->OnLeftSeat.AddUObject(this, &AEWSeat::HandleLeftSeat, Slot);
	return true;
}

void AEWSeat::HandleLeftSeat(AActor* LeftSeat, int32 Slot)
{
	if (LeftSeat != this || !Sitters.IsValidIndex(Slot))
	{
		return;
	}
	// hij kan later een andere stoel kiezen; deze hoeft niet meer te luisteren
	if (UEWSitComponent* Sit = Sitters[Slot].Get())
	{
		Sit->OnLeftSeat.RemoveAll(this);
	}
	Sitters[Slot].Reset();
	Interactable->bEnabled = true;
	const bool bEmpty = !Sitters.ContainsByPredicate([](const TWeakObjectPtr<UEWSitComponent>& S) { return S.IsValid(); });
	if (bEmpty)
	{
		SetFootTracesBlocked(true);
	}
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
