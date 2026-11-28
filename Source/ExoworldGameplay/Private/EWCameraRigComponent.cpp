#include "EWCameraRigComponent.h"

#include "Camera/CameraComponent.h"
#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "EWLockOnTargetComponent.h"
#include "EWTraversalComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/SpringArmComponent.h"

namespace
{
	/** Draait Current met hoogstens MaxStep graden richting Target (kortste weg). */
	float TurnTowards(float Current, float Target, float MaxStep)
	{
		const float Delta = FMath::FindDeltaAngleDegrees(Current, Target);
		return Current + FMath::Clamp(Delta, -MaxStep, MaxStep);
	}
}

UEWCameraRigComponent::UEWCameraRigComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// na de beweging, zodat de camera de positie van deze frame volgt
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UEWCameraRigComponent::BeginPlay()
{
	Super::BeginPlay();

	OwnerCharacter = Cast<ACharacter>(GetOwner());
	SpringArm = GetOwner()->FindComponentByClass<USpringArmComponent>();
	Camera = GetOwner()->FindComponentByClass<UCameraComponent>();
	Traversal = GetOwner()->FindComponentByClass<UEWTraversalComponent>();

	if (SpringArm)
	{
		SpringArm->TargetArmLength = ExploreArmLength;
		SpringArm->SocketOffset = ShoulderOffset;
		SpringArm->bDoCollisionTest = true;
		SpringArm->ProbeSize = 12.f;
		SpringArm->ProbeChannel = ECC_Camera;
		// een beetje naijlen maakt de camera minder "vastgeschroefd"
		SpringArm->bEnableCameraLag = true;
		SpringArm->CameraLagSpeed = NormalLagSpeed;
		SpringArm->CameraLagMaxDistance = NormalLagMaxDistance;
	}
	if (Camera)
	{
		Camera->SetFieldOfView(BaseFOV);
	}
}

void UEWCameraRigComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!OwnerCharacter || !SpringArm)
	{
		return;
	}

	TimeSinceLookInput += DeltaTime;
	TimeSinceTargetSwitch += DeltaTime;
	UpdateTraversalMode(DeltaTime);

	if (IsLockedOn() || LockedTarget.IsStale())
	{
		UpdateLockOn(DeltaTime);
	}
	else if (!bInTraversalMode)
	{
		UpdateAutoCenter(DeltaTime);
	}
	UpdateFraming(DeltaTime);
}

bool UEWCameraRigComponent::HandleLookInput(float Yaw, float Pitch)
{
	if (!FMath::IsNearlyZero(Yaw) || !FMath::IsNearlyZero(Pitch))
	{
		TimeSinceLookInput = 0.f;
	}

	if (!IsLockedOn())
	{
		return false;
	}

	// tijdens lock-on draait de speler de camera niet zelf; een flinke zijwaartse beweging wisselt van doelwit
	if (TimeSinceTargetSwitch >= SwitchTargetCooldown && FMath::Abs(Yaw) >= SwitchTargetThreshold)
	{
		if (UEWLockOnTargetComponent* Next = FindBestTarget(FMath::Sign(Yaw)))
		{
			LockedTarget = Next;
			TimeWithoutSight = 0.f;
			TimeSinceTargetSwitch = 0.f;
		}
	}
	return true;
}

void UEWCameraRigComponent::SwapShoulder()
{
	ShoulderSide = -ShoulderSide;
}

void UEWCameraRigComponent::ToggleLockOn()
{
	if (IsLockedOn())
	{
		ClearLockOn();
		return;
	}

	if (UEWLockOnTargetComponent* Target = FindBestTarget(0.f))
	{
		LockedTarget = Target;
		TimeWithoutSight = 0.f;
		TimeSinceTargetSwitch = 0.f;
		SetStrafing(true);
	}
}

void UEWCameraRigComponent::ClearLockOn()
{
	if (LockedTarget.IsValid() || LockedTarget.IsStale())
	{
		LockedTarget.Reset();
		SetStrafing(false);
		// na de lock-on niet meteen gaan centreren
		TimeSinceLookInput = 0.f;
	}
}

USceneComponent* UEWCameraRigComponent::GetLockedTarget() const
{
	return LockedTarget.Get();
}

UEWLockOnTargetComponent* UEWCameraRigComponent::FindBestTarget(float PreferredSide) const
{
	const AController* Controller = OwnerCharacter ? OwnerCharacter->GetController() : nullptr;
	if (!Controller || !Camera)
	{
		return nullptr;
	}

	TArray<UEWLockOnTargetComponent*> Targets;
	UEWLockOnTargetComponent::GetTargetsInWorld(GetWorld(), Targets);

	const FVector ViewLocation = Camera->GetComponentLocation();
	const FVector ViewForward = Controller->GetControlRotation().Vector();
	const FVector PlayerLocation = OwnerCharacter->GetActorLocation();

	// bij wisselen: zoek vanaf de richting van het huidige doelwit, anders vanaf het kijkcentrum
	const float ReferenceYaw = LockedTarget.IsValid()
		? (LockedTarget->GetComponentLocation() - ViewLocation).Rotation().Yaw
		: Controller->GetControlRotation().Yaw;

	UEWLockOnTargetComponent* Best = nullptr;
	float BestScore = TNumericLimits<float>::Max();

	for (UEWLockOnTargetComponent* Target : Targets)
	{
		if (Target->GetOwner() == OwnerCharacter || Target == LockedTarget.Get())
		{
			continue;
		}

		const FVector TargetLocation = Target->GetComponentLocation();
		const float Distance = FVector::Dist(PlayerLocation, TargetLocation);
		if (Distance > LockOnRange)
		{
			continue;
		}

		const FVector ToTarget = (TargetLocation - ViewLocation).GetSafeNormal();
		float Score;
		if (PreferredSide == 0.f)
		{
			const float Angle = FMath::RadiansToDegrees(FMath::Acos(FVector::DotProduct(ViewForward, ToTarget)));
			if (Angle > LockOnMaxAngle)
			{
				continue;
			}
			// vooral de hoek telt; afstand breekt gelijkspel
			Score = Angle + 15.f * Distance / LockOnRange;
		}
		else
		{
			const float YawDelta = FMath::FindDeltaAngleDegrees(ReferenceYaw, ToTarget.Rotation().Yaw);
			if (FMath::Sign(YawDelta) != PreferredSide)
			{
				continue;
			}
			Score = FMath::Abs(YawDelta);
		}

		if (Score < BestScore && HasLineOfSight(Target))
		{
			BestScore = Score;
			Best = Target;
		}
	}
	return Best;
}

bool UEWCameraRigComponent::HasLineOfSight(const UEWLockOnTargetComponent* Target) const
{
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWLockOnSight), false, OwnerCharacter);
	Params.AddIgnoredActor(Target->GetOwner());
	FHitResult Hit;
	return !GetWorld()->LineTraceSingleByChannel(Hit, Camera->GetComponentLocation(), Target->GetComponentLocation(), ECC_Visibility, Params);
}

void UEWCameraRigComponent::SetStrafing(bool bStrafe)
{
	UCharacterMovementComponent* Movement = OwnerCharacter ? OwnerCharacter->GetCharacterMovement() : nullptr;
	if (!Movement)
	{
		return;
	}

	if (bStrafe)
	{
		bSavedOrientToMovement = Movement->bOrientRotationToMovement;
		bSavedUseControllerDesiredRotation = Movement->bUseControllerDesiredRotation;
		Movement->bOrientRotationToMovement = false;
		Movement->bUseControllerDesiredRotation = true;
	}
	else
	{
		Movement->bOrientRotationToMovement = bSavedOrientToMovement;
		Movement->bUseControllerDesiredRotation = bSavedUseControllerDesiredRotation;
	}
}

void UEWCameraRigComponent::UpdateLockOn(float DeltaTime)
{
	UEWLockOnTargetComponent* Target = LockedTarget.Get();
	AController* Controller = OwnerCharacter->GetController();
	if (!Target || !Target->bCanBeTargeted || !Controller || !Camera)
	{
		ClearLockOn();
		return;
	}

	const FVector TargetLocation = Target->GetComponentLocation();
	if (FVector::Dist(OwnerCharacter->GetActorLocation(), TargetLocation) > LockOnRange * LockOnBreakRangeScale)
	{
		ClearLockOn();
		return;
	}

	TimeWithoutSight = HasLineOfSight(Target) ? 0.f : TimeWithoutSight + DeltaTime;
	if (TimeWithoutSight > LockOnLostSightTime)
	{
		ClearLockOn();
		return;
	}

	FRotator Desired = (TargetLocation - Camera->GetComponentLocation()).Rotation();
	Desired.Pitch = FMath::Clamp(Desired.Pitch + LockOnPitchOffset, -45.f, 30.f);
	Desired.Roll = 0.f;
	Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), Desired, DeltaTime, LockOnRotationSpeed));
}

void UEWCameraRigComponent::UpdateAutoCenter(float DeltaTime)
{
	AController* Controller = OwnerCharacter->GetController();
	if (!Controller || AutoCenterDelay <= 0.f || TimeSinceLookInput < AutoCenterDelay)
	{
		return;
	}

	const FVector Velocity = OwnerCharacter->GetVelocity();
	if (Velocity.Size2D() < AutoCenterMinSpeed)
	{
		return;
	}

	FRotator Control = Controller->GetControlRotation();
	const float MoveYaw = Velocity.Rotation().Yaw;
	// loopt de speler naar de camera toe, dan niet 180 graden omdraaien
	if (FMath::Abs(FMath::FindDeltaAngleDegrees(Control.Yaw, MoveYaw)) > 120.f)
	{
		return;
	}

	// zacht beginnen: in de eerste seconde na de wachttijd loopt de snelheid op
	const float Ease = FMath::Clamp(TimeSinceLookInput - AutoCenterDelay, 0.f, 1.f);
	const float Step = AutoCenterRate * Ease * DeltaTime;
	Control.Yaw = TurnTowards(Control.Yaw, MoveYaw, Step);
	Control.Pitch = TurnTowards(FRotator::NormalizeAxis(Control.Pitch), AutoCenterPitch, Step * 0.5f);
	Controller->SetControlRotation(Control);
}

void UEWCameraRigComponent::UpdateFraming(float DeltaTime)
{
	const bool bSprintFraming = bSprinting && !IsLockedOn() && OwnerCharacter->GetVelocity().Size2D() > AutoCenterMinSpeed;

	// binnen? (dak binnen 6 m boven het hoofd; 4x per seconde)
	IndoorCheck -= DeltaTime;
	if (IndoorCheck <= 0.f)
	{
		IndoorCheck = 0.25f;
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(EWCamIndoor), false, OwnerCharacter);
		const FVector Head = OwnerCharacter->GetActorLocation() + FVector(0.f, 0.f, 70.f);
		bIndoor = GetWorld()->LineTraceSingleByChannel(Hit, Head, Head + FVector(0.f, 0.f, 600.f), ECC_Camera, Q);
	}
	float TargetArm = IsLockedOn() ? LockOnArmLength : (bSprintFraming ? SprintArmLength : ExploreArmLength);
	if (bIndoor)
	{
		TargetArm = FMath::Min(TargetArm, IndoorArmLength);
	}
	SpringArm->TargetArmLength = FMath::FInterpTo(SpringArm->TargetArmLength, TargetArm, DeltaTime, BlendSpeed);

	CurrentShoulderSide = FMath::FInterpTo(CurrentShoulderSide, ShoulderSide, DeltaTime, ShoulderSwapSpeed);
	if (CurrentShoulderZ < 0.f)
	{
		CurrentShoulderZ = ShoulderOffset.Z;
	}
	CurrentShoulderZ = FMath::FInterpTo(CurrentShoulderZ, bIndoor ? IndoorShoulderZ : ShoulderOffset.Z, DeltaTime, BlendSpeed);
	SpringArm->SocketOffset = FVector(ShoulderOffset.X, ShoulderOffset.Y * CurrentShoulderSide, CurrentShoulderZ);

	// camera vlak tegen het hoofd (smalle gang, balk): speler verbergen i.p.v. een zwart lichaam voor de lens
	if (Camera)
	{
		const float D = FVector::Dist(Camera->GetComponentLocation(), OwnerCharacter->GetActorLocation() + FVector(0.f, 0.f, 60.f));
		SetOwnerHidden(D < HideOwnerDistance);
	}

	if (Camera)
	{
		Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, bSprintFraming ? SprintFOV : BaseFOV, DeltaTime, BlendSpeed));
	}
}

void UEWCameraRigComponent::SetOwnerHidden(bool bHide)
{
	if (bHide == bOwnerHidden || !OwnerCharacter)
	{
		return;
	}
	bOwnerHidden = bHide;
	OwnerCharacter->SetActorHiddenInGame(bHide);
	TArray<AActor*> Attached;
	OwnerCharacter->GetAttachedActors(Attached, true, true);
	for (AActor* A : Attached)
	{
		A->SetActorHiddenInGame(bHide);
	}
}

void UEWCameraRigComponent::UpdateTraversalMode(float DeltaTime)
{
	const bool bTraversing = Traversal && Traversal->IsTraversing();
	// na afloop de grens langzaam terug, zodat de camera niet alsnog in één keer bijtrekt
	if (!bTraversing && SpringArm->CameraLagMaxDistance > NormalLagMaxDistance)
	{
		SpringArm->CameraLagMaxDistance = FMath::FInterpConstantTo(SpringArm->CameraLagMaxDistance, NormalLagMaxDistance, DeltaTime, 150.f);
	}
	if (bTraversing == bInTraversalMode)
	{
		return;
	}
	bInTraversalMode = bTraversing;

	// tijdens parkour: zachter volgen zonder harde grens (anders springt de camera bij snelle root motion)
	// en geen botsing met het obstakel waar je overheen gaat
	SpringArm->CameraLagSpeed = bTraversing ? TraversalLagSpeed : NormalLagSpeed;
	if (bTraversing)
	{
		SpringArm->CameraLagMaxDistance = TraversalLagMaxDistance;
	}
	SpringArm->bDoCollisionTest = !bTraversing;
	if (bTraversing)
	{
		TimeSinceLookInput = 0.f;
	}
}
