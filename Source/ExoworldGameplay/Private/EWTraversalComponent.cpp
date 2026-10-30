#include "EWTraversalComponent.h"

#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "DrawDebugHelpers.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "AnimNotifyState_MotionWarping.h"
#include "MotionWarpingComponent.h"
#include "RootMotionModifier.h"
#include "TimerManager.h"

namespace
{
	// namen van de warp-doelen in de montages van het Game Animation Sample
	const FName FrontLedgeTarget(TEXT("FrontLedge"));
	const FName BackLedgeTarget(TEXT("BackLedge"));
	const FName BackFloorTarget(TEXT("BackFloor"));
}

UEWTraversalComponent::UEWTraversalComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

ACharacter* UEWTraversalComponent::GetCharacter() const
{
	return Cast<ACharacter>(GetOwner());
}

bool UEWTraversalComponent::CheckTraversal(FEWTraversalCheck& Out) const
{
	Out = FEWTraversalCheck();
	const ACharacter* Character = GetCharacter();
	const UWorld* World = GetWorld();
	if (!Character || !World || !Character->GetCharacterMovement()->IsMovingOnGround())
	{
		return false;
	}

	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const float Radius = Capsule->GetScaledCapsuleRadius();
	const float HalfHeight = Capsule->GetScaledCapsuleHalfHeight();
	const FVector Location = Character->GetActorLocation();
	const float FeetZ = Location.Z - HalfHeight;
	const FVector Forward = Character->GetActorForwardVector();
	const float Speed = Character->GetVelocity().Size2D();
	const float Reach = BaseReach + Speed * 0.25f;

	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWTraversal), false, Character);

	// 1) voorkant: een smalle capsule van knie- tot hoofdhoogte vooruit
	const FCollisionShape Probe = FCollisionShape::MakeCapsule(Radius * 0.6f, 55.f);
	const FVector ProbeCenter(Location.X, Location.Y, FeetZ + 30.f + 55.f);
	FHitResult FrontHit;
	if (!World->SweepSingleByChannel(FrontHit, ProbeCenter, ProbeCenter + Forward * Reach, FQuat::Identity, ECC_Visibility, Probe, Params)
		|| FMath::Abs(FrontHit.ImpactNormal.Z) > 0.5f)
	{
		return false;
	}
	const FVector Normal = FrontHit.ImpactNormal.GetSafeNormal2D();
	if (FVector::DotProduct(Normal, -Forward) < 0.5f)
	{
		return false;
	}

	// 2) bovenkant: van boven omlaag net achter de voorkant
	const FVector FacePoint = FrontHit.ImpactPoint - Normal * 3.f;
	FHitResult TopHit;
	const FVector TopStart(FacePoint.X, FacePoint.Y, FeetZ + MaxHighMantleHeight + 30.f);
	const FVector TopEnd(FacePoint.X, FacePoint.Y, FeetZ + MinHeight - 10.f);
	if (!World->LineTraceSingleByChannel(TopHit, TopStart, TopEnd, ECC_Visibility, Params) || TopHit.bStartPenetrating
		|| TopHit.ImpactNormal.Z < 0.7f)
	{
		return false;
	}
	const float TopZ = TopHit.ImpactPoint.Z;
	Out.Height = TopZ - FeetZ;
	if (Out.Height < MinHeight || Out.Height > MaxHighMantleHeight)
	{
		return false;
	}
	Out.FrontNormal = Normal;
	Out.FrontLedge = FVector(FrontHit.ImpactPoint.X, FrontHit.ImpactPoint.Y, TopZ);
	Out.Obstacle = FrontHit.GetComponent();

	// 3) diepte: over de bovenkant schuiven tot het oppervlak ophoudt
	constexpr float Step = 10.f;
	constexpr float MaxScan = 150.f;
	Out.Depth = MaxScan;
	for (float D = Step; D <= MaxScan; D += Step)
	{
		const FVector P = Out.FrontLedge - Normal * D;
		FHitResult Hit;
		const bool bOnTop = World->LineTraceSingleByChannel(Hit, P + FVector(0.f, 0.f, 30.f), P - FVector(0.f, 0.f, 30.f), ECC_Visibility, Params)
			&& FMath::Abs(Hit.ImpactPoint.Z - TopZ) < 15.f;
		if (!bOnTop)
		{
			Out.Depth = D - Step;
			Out.bHasBackLedge = true;
			Out.BackLedge = Out.FrontLedge - Normal * Out.Depth;

			// grond achter het obstakel
			const FVector Beyond = Out.FrontLedge - Normal * (D + Radius);
			FHitResult FloorHit;
			if (World->LineTraceSingleByChannel(FloorHit, Beyond + FVector(0.f, 0.f, 20.f), FVector(Beyond.X, Beyond.Y, FeetZ - 60.f), ECC_Visibility, Params)
				&& FloorHit.ImpactNormal.Z > 0.7f && FloorHit.ImpactPoint.Z < TopZ - 40.f)
			{
				Out.bHasBackFloor = true;
				Out.BackFloor = FloorHit.ImpactPoint;
			}
			break;
		}
	}

	// 4) past de capsule bovenop? (nodig voor een mantle)
	const FVector StandOnTop = Out.FrontLedge - Normal * (Radius + 10.f) + FVector(0.f, 0.f, HalfHeight + 2.f);
	const bool bRoomOnTop = !World->OverlapAnyTestByChannel(StandOnTop, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(Radius, HalfHeight), Params);

	// 5) soort beweging
	const bool bThin = Out.bHasBackLedge && Out.Depth <= MaxVaultDepth && Out.bHasBackFloor;
	if (Out.Height > MaxMantleHeight)
	{
		Out.Type = bRoomOnTop ? EEWTraversalType::HighMantle : EEWTraversalType::None;
	}
	else if (bThin)
	{
		Out.Type = Speed >= RunSpeed && Out.Height <= MaxHurdleHeight ? EEWTraversalType::Hurdle : EEWTraversalType::Vault;
	}
	else
	{
		Out.Type = bRoomOnTop ? EEWTraversalType::Mantle : EEWTraversalType::None;
	}

	if (bDrawDebug)
	{
		DrawDebugSphere(World, Out.FrontLedge, 8.f, 8, FColor::Green, false, 3.f);
		if (Out.bHasBackLedge) { DrawDebugSphere(World, Out.BackLedge, 8.f, 8, FColor::Yellow, false, 3.f); }
		if (Out.bHasBackFloor) { DrawDebugSphere(World, Out.BackFloor, 8.f, 8, FColor::Blue, false, 3.f); }
	}
	return Out.Type != EEWTraversalType::None && PickMontage(Out.Type, Speed) != nullptr;
}

UAnimMontage* UEWTraversalComponent::PickMontage(EEWTraversalType Type, float Speed) const
{
	const FEWTraversalMontageSet* Set = nullptr;
	switch (Type)
	{
	case EEWTraversalType::Hurdle: Set = &Hurdle; break;
	case EEWTraversalType::Vault: Set = &Vault; break;
	case EEWTraversalType::Mantle: Set = &Mantle; break;
	case EEWTraversalType::HighMantle: Set = &HighMantle; break;
	default: return nullptr;
	}
	// passend bij het tempo; ontbreekt die, dan de dichtstbijzijnde die er wel is
	UAnimMontage* const ByPace[] = { Set->Stand, Set->Walk, Set->Run };
	const int32 Wanted = Speed < 50.f ? 0 : (Speed < RunSpeed ? 1 : 2);
	for (const int32 Offset : { 0, -1, 1, -2, 2 })
	{
		const int32 Index = Wanted + Offset;
		if (Index >= 0 && Index < 3 && ByPace[Index])
		{
			return ByPace[Index];
		}
	}
	return nullptr;
}

bool UEWTraversalComponent::TryTraversal()
{
	if (IsTraversing())
	{
		return true;
	}

	FEWTraversalCheck Check;
	if (!CheckTraversal(Check))
	{
		return false;
	}

	ACharacter* Character = GetCharacter();
	UAnimInstance* Anim = Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	UMotionWarpingComponent* Warping = Character->FindComponentByClass<UMotionWarpingComponent>();
	UAnimMontage* Montage = PickMontage(Check.Type, Character->GetVelocity().Size2D());
	if (!Anim || !Warping || !Montage)
	{
		return false;
	}

	// gezicht naar het obstakel; warp-doelen op de echte randen
	const FRotator Facing(0.f, (-Check.FrontNormal).Rotation().Yaw, 0.f);
	Character->SetActorRotation(Facing);
	Warping->AddOrUpdateWarpTargetFromLocationAndRotation(FrontLedgeTarget, Check.FrontLedge, Facing);
	if (Check.bHasBackLedge)
	{
		Warping->AddOrUpdateWarpTargetFromLocationAndRotation(BackLedgeTarget, Check.BackLedge, Facing);
	}
	else
	{
		Warping->RemoveWarpTarget(BackLedgeTarget);
	}
	if (Check.bHasBackFloor)
	{
		Warping->AddOrUpdateWarpTargetFromLocationAndRotation(BackFloorTarget, Check.BackFloor, Facing);
	}
	else
	{
		Warping->RemoveWarpTarget(BackFloorTarget);
	}

	// root motion bepaalt de baan: eerst alle vaart weg, anders schiet de capsule het obstakel in
	// voordat de montage het overneemt
	UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
	Movement->StopMovementImmediately();
	Movement->SetMovementMode(MOVE_Flying);

	// pas als het lichaam er echt overheen gaat, mag de capsule door het obstakel
	IgnoredObstacle = Check.Obstacle;
	GetWorld()->GetTimerManager().SetTimer(IgnoreTimer, FTimerDelegate::CreateWeakLambda(this, [this]
	{
		ACharacter* Owner = GetCharacter();
		if (UPrimitiveComponent* Obstacle = IgnoredObstacle.Get(); Owner && Obstacle && IsTraversing())
		{
			Owner->GetCapsuleComponent()->IgnoreComponentWhenMoving(Obstacle, true);
		}
	}), IgnoreCollisionDelay, false);

	const float DistanceToLedge = FVector::Dist2D(Character->GetActorLocation(), Check.FrontLedge);
	const float StartTime = FindStartTime(Montage, DistanceToLedge);
	if (Anim->Montage_Play(Montage, 1.f, EMontagePlayReturnType::MontageLength, StartTime) <= 0.f)
	{
		OnMontageEnded(Montage, true);
		return false;
	}
	ActiveMontage = Montage;
	FOnMontageEnded Ended = FOnMontageEnded::CreateUObject(this, &UEWTraversalComponent::OnMontageEnded);
	Anim->Montage_SetEndDelegate(Ended, Montage);
	return true;
}

void UEWTraversalComponent::OnMontageEnded(UAnimMontage* Montage, bool bInterrupted)
{
	ActiveMontage = nullptr;
	GetWorld()->GetTimerManager().ClearTimer(IgnoreTimer);
	if (ACharacter* Character = GetCharacter())
	{
		// laten vallen: staat hij op de grond, dan landt hij direct
		Character->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
		if (UPrimitiveComponent* Obstacle = IgnoredObstacle.Get())
		{
			Character->GetCapsuleComponent()->IgnoreComponentWhenMoving(Obstacle, false);
		}
	}
	IgnoredObstacle.Reset();
}

float UEWTraversalComponent::FindStartTime(const UAnimMontage* Montage, float DistanceToLedge)
{
	// het warpvenster dat naar de voorrand gaat
	float WindowStart = -1.f;
	float WindowEnd = -1.f;
	for (const FAnimNotifyEvent& Notify : Montage->Notifies)
	{
		const UAnimNotifyState_MotionWarping* Warp = Cast<UAnimNotifyState_MotionWarping>(Notify.NotifyStateClass);
		const URootMotionModifier_Warp* Modifier = Warp ? Cast<URootMotionModifier_Warp>(Warp->RootMotionModifier) : nullptr;
		if (Modifier && Modifier->WarpTargetName == FrontLedgeTarget)
		{
			WindowStart = Notify.GetTriggerTime();
			WindowEnd = Notify.GetEndTriggerTime();
			break;
		}
	}
	if (WindowEnd <= 0.f)
	{
		return 0.f;
	}

	// zoek tussen 0 en het begin van het venster het moment waarop de resterende horizontale root motion
	// tot het einde van het venster het best overeenkomt met de echte afstand
	const FAnimExtractContext Context;
	float BestTime = 0.f;
	float BestError = TNumericLimits<float>::Max();
	constexpr float Step = 1.f / 60.f;
	for (float Time = 0.f; Time <= WindowStart; Time += Step)
	{
		const float Remaining = Montage->ExtractRootMotionFromTrackRange(Time, WindowEnd, Context).GetTranslation().Size2D();
		const float Error = FMath::Abs(Remaining - DistanceToLedge);
		if (Error < BestError)
		{
			BestError = Error;
			BestTime = Time;
		}
	}
	return BestTime;
}
