#include "EWHeldPropComponent.h"

#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"

namespace
{
	/** Greep van een hand uit de botten (werkt voor links en rechts, UE-mannequin en MetaHuman, zonder de botassen te kennen). */
	struct FGrip
	{
		FVector Point = FVector::ZeroVector;   // midden van de vuist
		FVector Fingers = FVector::ForwardVector;   // pols -> knokkels
		FVector Thumb = FVector::UpVector;     // pink -> wijsvinger: de as van een steel in de vuist (duimkant)
		FVector Palm = FVector::RightVector;   // uit de handpalm
		bool bValid = false;
	};

	FGrip MakeGrip(const USkeletalMeshComponent* Mesh, FName HandBone)
	{
		FGrip Grip;
		const FString Name = HandBone.ToString();
		const FString Side = Name.EndsWith(TEXT("_l")) ? TEXT("_l") : TEXT("_r");
		const auto Bone = [Mesh, &Side](const TCHAR* Base) { return FName(*(FString(Base) + Side)); };
		const FName Index = Bone(TEXT("index_01")), Pinky = Bone(TEXT("pinky_01")), Middle = Bone(TEXT("middle_01")), ThumbTip = Bone(TEXT("thumb_03"));
		if (Mesh->GetBoneIndex(HandBone) == INDEX_NONE || Mesh->GetBoneIndex(Index) == INDEX_NONE ||
			Mesh->GetBoneIndex(Pinky) == INDEX_NONE || Mesh->GetBoneIndex(Middle) == INDEX_NONE)
		{
			return Grip;
		}
		const FVector Hand = Mesh->GetSocketLocation(HandBone);
		const FVector Knuckle = Mesh->GetSocketLocation(Middle);
		Grip.Fingers = (Knuckle - Hand).GetSafeNormal();
		Grip.Thumb = (Mesh->GetSocketLocation(Index) - Mesh->GetSocketLocation(Pinky)).GetSafeNormal();
		Grip.Palm = FVector::CrossProduct(Grip.Fingers, Grip.Thumb).GetSafeNormal();
		// de duim ligt aan de palmkant: daarmee is de richting van de palm voor links en rechts goed
		if (Mesh->GetBoneIndex(ThumbTip) != INDEX_NONE && FVector::DotProduct(Grip.Palm, Mesh->GetSocketLocation(ThumbTip) - Hand) < 0.f)
		{
			Grip.Palm = -Grip.Palm;
		}
		Grip.Point = FMath::Lerp(Hand, Knuckle, 0.85f) + Grip.Palm * 3.5f;
		Grip.bValid = !Grip.Fingers.IsNearlyZero() && !Grip.Thumb.IsNearlyZero();
		return Grip;
	}
}

UEWHeldPropComponent::UEWHeldPropComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork;      // na de animatie (ook na het retargeten naar het MetaHuman-lichaam)
	SetMobility(EComponentMobility::Movable);
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetGenerateOverlapEvents(false);
	SetCanEverAffectNavigation(false);
	SetUsingAbsoluteLocation(true);
	SetUsingAbsoluteRotation(true);
	SetVisibility(false);
}

USkeletalMeshComponent* UEWHeldPropComponent::FindBody(FName Socket) const
{
	const AActor* Owner = GetOwner();
	if (!Owner)
	{
		return nullptr;
	}
	TArray<AActor*> Attached;
	Owner->GetAttachedActors(Attached, true, true);
	for (const AActor* Actor : Attached)
	{
		TInlineComponentArray<USkeletalMeshComponent*> Meshes(Actor);
		for (USkeletalMeshComponent* Mesh : Meshes)
		{
			if (Mesh->GetFName() == TEXT("Body") && Mesh->GetBoneIndex(Socket) != INDEX_NONE)
			{
				return Mesh;
			}
		}
	}
	const ACharacter* Character = Cast<ACharacter>(Owner);
	return Character ? Character->GetMesh() : nullptr;
}

void UEWHeldPropComponent::Hold(UStaticMesh* Mesh, FName Socket, FName AimSocket, const FTransform& Offset)
{
	USkeletalMeshComponent* NewBody = FindBody(Socket);
	if (!Mesh || !NewBody)
	{
		Release();
		return;
	}
	if (Body.IsValid() && Body.Get() != NewBody)
	{
		RemoveTickPrerequisiteComponent(Body.Get());
	}
	Body = NewBody;
	HoldSocket = Socket;
	AimAt = AimSocket;
	GripOffset = Offset.GetLocation();
	SetStaticMesh(Mesh);
	AddTickPrerequisiteComponent(NewBody);
	SetComponentTickEnabled(true);
	bHolding = true;
	SetVisibility(true);
}

void UEWHeldPropComponent::Release()
{
	if (Body.IsValid())
	{
		RemoveTickPrerequisiteComponent(Body.Get());
	}
	SetComponentTickEnabled(false);
	SetVisibility(false);
	bHolding = false;
}

void UEWHeldPropComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	// Het zichtbare MetaHuman-lichaam wordt soms pas na het eerste Hold() vastgemaakt (begin van het spel: de eerste
	// bezigheid start vóór het uiterlijk er is). Dan hing het voorwerp aan het onzichtbare stuurskelet en zweefde het
	// naast de hand (speltest 2026-12-04: broodje naast elke bewoner). Zolang dat zo is: opnieuw zoeken.
	if (bHolding && Body.IsValid())
	{
		if (const ACharacter* Character = Cast<ACharacter>(GetOwner()); Character && Body.Get() == Character->GetMesh())
		{
			if (USkeletalMeshComponent* Better = FindBody(HoldSocket); Better && Better != Body.Get())
			{
				RemoveTickPrerequisiteComponent(Body.Get());
				Body = Better;
				AddTickPrerequisiteComponent(Better);
			}
		}
	}
	const USkeletalMeshComponent* Mesh = Body.Get();
	if (!bHolding || !Mesh)
	{
		return;
	}
	const FGrip Hand = MakeGrip(Mesh, HoldSocket);
	if (!Hand.bValid)
	{
		return;
	}
	// model: +Z = steel (duimkant), +X = van de handrug af
	FVector Axis = Hand.Thumb;
	FGrip Low = Hand;
	if (!AimAt.IsNone())
	{
		// steel door twee handen: van de onderste hand naar de andere. Het blad of de kop (schop, schoffel, bezem) zit
		// altijd aan de onderste hand; wisselen de handen van hoogte (Kimodo, metselaar 2026-11-23: de schop klapte naar
		// achteren), dan wisselt ook de hand waar het voorwerp aan hangt. Marge, zodat een bijna vlakke steel niet springt.
		const FGrip Other = MakeGrip(Mesh, AimAt);
		if (Other.bValid && !(Other.Point - Hand.Point).IsNearlyZero(1.f))
		{
			const FVector Up = (Other.Point - Hand.Point).GetSafeNormal();
			if (!bSwapHands && Up.Z < -0.15f)
			{
				bSwapHands = true;
			}
			else if (bSwapHands && Up.Z > 0.15f)
			{
				bSwapHands = false;
			}
			Axis = bSwapHands ? -Up : Up;
			if (bSwapHands)
			{
				Low = Other;
			}
		}
	}
	const FQuat Rot = FRotationMatrix::MakeFromZX(Axis, -Low.Palm).ToQuat();
	SetWorldLocationAndRotation(Low.Point + Rot.RotateVector(GripOffset), Rot);
}
