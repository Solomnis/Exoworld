#include "EWClimbComponent.h"

#include "ExoworldCore.h"
#include "Engine/OverlapResult.h"

#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
	const FName ClimbSlot(TEXT("DefaultSlot"));
	constexpr float ShimmyProbe = 80.f;
}

UEWClimbComponent::UEWClimbComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UEWClimbComponent::BeginPlay()
{
	Super::BeginPlay();
	if (const ACharacter* Character = GetCharacter())
	{
		SavedRadius = Character->GetCapsuleComponent()->GetUnscaledCapsuleRadius();
	}
}

ACharacter* UEWClimbComponent::GetCharacter() const
{
	return Cast<ACharacter>(GetOwner());
}

bool UEWClimbComponent::FindLedge(const FVector& Center, float FeetZ, const FVector& Forward, float MinHeight, float MaxHeight, FLedge& Out) const
{
	const UWorld* World = GetWorld();
	const ACharacter* Character = GetCharacter();
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWClimb), false, Character);

	// 1) muur: horizontale traces van laag naar hoog over de hoogte waarop de richel mag zitten
	// (een sweep zou eerst de bovenrand raken, met een schuine normaal)
	FHitResult WallHit;
	bool bWall = false;
	for (float Height = MinHeight - 20.f; Height <= MaxHeight && !bWall; Height += 15.f)
	{
		const FVector Start(Center.X, Center.Y, FeetZ + Height);
		bWall = World->LineTraceSingleByChannel(WallHit, Start, Start + Forward * 70.f, ECC_Visibility, Params)
			&& FMath::Abs(WallHit.ImpactNormal.Z) < 0.3f;
	}
	if (!bWall)
	{
		return false;
	}
	const FVector Normal = WallHit.ImpactNormal.GetSafeNormal2D();
	if (FVector::DotProduct(Normal, -Forward) < 0.5f)
	{
		return false;
	}

	// 2) bovenkant net achter de muurkant
	const FVector Inside = WallHit.ImpactPoint - Normal * 4.f;
	FHitResult TopHit;
	if (!World->LineTraceSingleByChannel(TopHit, FVector(Inside.X, Inside.Y, FeetZ + MaxHeight + 25.f), FVector(Inside.X, Inside.Y, FeetZ + MinHeight - 5.f), ECC_Visibility, Params)
		|| TopHit.bStartPenetrating || TopHit.ImpactNormal.Z < 0.7f)
	{
		return false;
	}
	const float Height = TopHit.ImpactPoint.Z - FeetZ;
	if (Height < MinHeight || Height > MaxHeight)
	{
		return false;
	}

	Out.Top = FVector(WallHit.ImpactPoint.X, WallHit.ImpactPoint.Y, TopHit.ImpactPoint.Z);
	Out.Normal = Normal;
	Out.Component = WallHit.GetComponent();
	return true;
}

void UEWClimbComponent::HangTransform(const FLedge& InLedge, FVector& OutLocation, FRotator& OutRotation) const
{
	const ACharacter* Character = GetCharacter();
	const float HalfHeight = Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	// voeten zo laag dat de handen net onder de bovenkant grijpen; capsule een centimeter van de muur
	const float FeetZ = InLedge.Top.Z - GripBelowTop - HandHeight;
	const FVector XY = InLedge.Top + InLedge.Normal * (HangCapsuleRadius + 1.f);
	OutLocation = FVector(XY.X, XY.Y, FeetZ + HalfHeight);
	OutRotation = FRotator(0.f, (-InLedge.Normal).Rotation().Yaw, 0.f);
}

bool UEWClimbComponent::GrabLedgeAndClimbUp()
{
	if (!TryGrabLedge(false))
	{
		return false;
	}
	bClimbUpWhenHanging = true;
	return true;
}

bool UEWClimbComponent::TryGrabLedge(bool bFromJump)
{
	ACharacter* Character = GetCharacter();
	if (!Character || IsClimbing() || !HangIdle || GetWorld()->GetTimeSeconds() < GrabCooldownUntil)
	{
		return false;
	}

	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const FVector Center = Character->GetActorLocation();
	const float FeetZ = Center.Z - Capsule->GetScaledCapsuleHalfHeight();
	FLedge Found;
	const bool bFound = bFromJump
		? FindLedge(Center, FeetZ, Character->GetActorForwardVector(), MinJumpGrabHeight, MaxJumpGrabHeight, Found)
		: FindLedge(Center, FeetZ, Character->GetActorForwardVector(), MinFallGrabHeight, MaxFallGrabHeight, Found);
	if (!bFound)
	{
		return false;
	}

	Ledge = Found;
	UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
	Movement->StopMovementImmediately();
	Movement->SetMovementMode(MOVE_Flying);
	Character->GetCapsuleComponent()->SetCapsuleRadius(HangCapsuleRadius, false);

	GrabStart = Character->GetActorLocation();
	GrabStartRotation = Character->GetActorRotation();
	HangTransform(Ledge, GrabEnd, GrabEndRotation);
	GrabElapsed = 0.f;
	State = EEWClimbState::Grabbing;
	PlayHangIdle();
	return true;
}

void UEWClimbComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	ACharacter* Character = GetCharacter();
	if (!Character)
	{
		return;
	}

	switch (State)
	{
	case EEWClimbState::None:
		// vallend langs een richel: vanzelf grijpen
		if (Character->GetCharacterMovement()->IsFalling() && Character->GetVelocity().Z < 0.f)
		{
			TryGrabLedge(false);
		}
		break;

	case EEWClimbState::Grabbing:
	{
		GrabElapsed += DeltaTime;
		const float Alpha = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(GrabElapsed / GrabDuration, 0.f, 1.f));
		Character->SetActorLocationAndRotation(FMath::Lerp(GrabStart, GrabEnd, Alpha), FMath::Lerp(GrabStartRotation, GrabEndRotation, Alpha));
		if (Alpha >= 1.f)
		{
			State = EEWClimbState::Hanging;
			// van een ladder af: meteen door naar boven
			if (bClimbUpWhenHanging)
			{
				bClimbUpWhenHanging = false;
				TryClimbUp();
			}
		}
		break;
	}

	case EEWClimbState::Hanging:
		Character->GetCharacterMovement()->StopMovementImmediately();
		break;

	default:
		break;
	}
}

void UEWClimbComponent::HandleMoveInput(float Right, float Forward)
{
	LastMoveInputTime = GetWorld()->GetTimeSeconds();
	LastMoveRight = Right;
	if (State != EEWClimbState::Hanging)
	{
		return;
	}
	if (Forward > 0.6f && FMath::Abs(Right) < 0.5f)
	{
		TryClimbUp();
	}
	else if (FMath::Abs(Right) > 0.5f)
	{
		StartShimmy(FMath::Sign(Right));
	}
}

void UEWClimbComponent::StartShimmy(float Direction)
{
	ACharacter* Character = GetCharacter();
	UAnimSequenceBase* Animation = Direction > 0.f ? ShimmyRight : ShimmyLeft;
	if (!Animation)
	{
		return;
	}

	// loopt de richel daar door?
	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const FVector Probe = Character->GetActorLocation() + Character->GetActorRightVector() * Direction * ShimmyProbe;
	const float FeetZ = Character->GetActorLocation().Z - Capsule->GetScaledCapsuleHalfHeight();
	const float TopHeight = Ledge.Top.Z - FeetZ;
	FLedge Next;
	if (!FindLedge(Probe, FeetZ, -Ledge.Normal, TopHeight - 25.f, TopHeight + 25.f, Next))
	{
		return;
	}

	ShimmyDirection = Direction;
	State = EEWClimbState::Shimmying;
	if (UAnimMontage* Montage = Play(Animation, 1, 0.15f))
	{
		FOnMontageEnded Ended = FOnMontageEnded::CreateUObject(this, &UEWClimbComponent::OnShimmyEnded);
		Character->GetMesh()->GetAnimInstance()->Montage_SetEndDelegate(Ended, Montage);
	}
	else
	{
		State = EEWClimbState::Hanging;
	}
}

void UEWClimbComponent::OnShimmyEnded(UAnimMontage* Montage, bool bInterrupted)
{
	if (State != EEWClimbState::Shimmying)
	{
		return;
	}
	ACharacter* Character = GetCharacter();

	// opnieuw op de richel uitlijnen waar we nu zijn
	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const float FeetZ = Character->GetActorLocation().Z - Capsule->GetScaledCapsuleHalfHeight();
	const float TopHeight = Ledge.Top.Z - FeetZ;
	FLedge Here;
	if (FindLedge(Character->GetActorLocation(), FeetZ, -Ledge.Normal, TopHeight - 25.f, TopHeight + 25.f, Here))
	{
		Ledge = Here;
		FVector Location;
		FRotator Rotation;
		HangTransform(Ledge, Location, Rotation);
		Character->SetActorLocationAndRotation(Location, Rotation);
	}

	State = EEWClimbState::Hanging;
	// knop nog ingedrukt in dezelfde richting? dan meteen verder schuiven
	const bool bStillHeld = GetWorld()->GetTimeSeconds() - LastMoveInputTime < 0.15f && FMath::Sign(LastMoveRight) == ShimmyDirection;
	if (!bInterrupted && bStillHeld)
	{
		StartShimmy(ShimmyDirection);
	}
	if (State == EEWClimbState::Hanging)
	{
		PlayHangIdle();
	}
}

void UEWClimbComponent::TryClimbUp()
{
	ACharacter* Character = GetCharacter();
	if (State != EEWClimbState::Hanging || !ClimbUp)
	{
		UE_LOG(LogExoworld, Log, TEXT("Optrekken kan niet: toestand %d"), static_cast<int32>(State));
		return;
	}

	// past de staande capsule bovenop?
	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const float HalfHeight = Capsule->GetScaledCapsuleHalfHeight();
	const FVector StandOnTop = Ledge.Top - Ledge.Normal * (SavedRadius + 15.f) + FVector(0.f, 0.f, HalfHeight + 2.f);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWClimbRoom), false, Character);
	TArray<FOverlapResult> Blocking;
	if (GetWorld()->OverlapMultiByChannel(Blocking, StandOnTop, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(SavedRadius, HalfHeight), Params)
		|| Blocking.Num() > 0)
	{
		UE_LOG(LogExoworld, Log, TEXT("Optrekken kan niet: bovenop staat %s in de weg (plek %s)"),
			Blocking.Num() > 0 ? *GetNameSafe(Blocking[0].GetActor()) : TEXT("iets"), *StandOnTop.ToCompactString());
		return;
	}

	State = EEWClimbState::ClimbingUp;
	if (UPrimitiveComponent* Wall = Ledge.Component.Get())
	{
		Character->GetCapsuleComponent()->IgnoreComponentWhenMoving(Wall, true);
	}
	if (UAnimMontage* Montage = Play(ClimbUp, 1, 0.15f))
	{
		FOnMontageEnded Ended = FOnMontageEnded::CreateUObject(this, &UEWClimbComponent::OnClimbUpEnded);
		Character->GetMesh()->GetAnimInstance()->Montage_SetEndDelegate(Ended, Montage);
	}
	else
	{
		OnClimbUpEnded(nullptr, true);
	}
}

void UEWClimbComponent::OnClimbUpEnded(UAnimMontage* Montage, bool bInterrupted)
{
	Release(true);
}

void UEWClimbComponent::Drop()
{
	if (!IsClimbing() || State == EEWClimbState::ClimbingUp)
	{
		return;
	}
	if (const ACharacter* Character = GetCharacter())
	{
		if (UAnimInstance* Anim = Character->GetMesh()->GetAnimInstance())
		{
			Anim->StopSlotAnimation(0.2f, ClimbSlot);
		}
	}
	Release(false);
}

void UEWClimbComponent::Release(bool bLanded)
{
	ACharacter* Character = GetCharacter();
	State = EEWClimbState::None;
	// even niet opnieuw grijpen, anders pak je dezelfde richel meteen weer
	GrabCooldownUntil = GetWorld()->GetTimeSeconds() + 0.6f;
	if (!Character)
	{
		return;
	}
	Character->GetCapsuleComponent()->SetCapsuleRadius(SavedRadius, true);
	if (UPrimitiveComponent* Wall = Ledge.Component.Get())
	{
		Character->GetCapsuleComponent()->IgnoreComponentWhenMoving(Wall, false);
	}
	Character->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
}

UAnimMontage* UEWClimbComponent::Play(UAnimSequenceBase* Animation, int32 LoopCount, float BlendIn)
{
	const ACharacter* Character = GetCharacter();
	UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	return Anim && Animation ? Anim->PlaySlotAnimationAsDynamicMontage(Animation, ClimbSlot, BlendIn, 0.2f, 1.f, LoopCount) : nullptr;
}

void UEWClimbComponent::PlayHangIdle()
{
	Play(HangIdle, 1000, 0.2f);
}
