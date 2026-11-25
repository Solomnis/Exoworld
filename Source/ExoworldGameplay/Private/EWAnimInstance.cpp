#include "EWAnimInstance.h"

#include "AbilitySystemComponent.h"
#include "AbilitySystemInterface.h"
#include "Animation/AnimNodeBase.h"
#include "Animation/AnimSequence.h"
#include "Animation/AttributesRuntime.h"
#include "EWCharacter.h"
#include "BoneContainer.h"
#include "BonePose.h"
#include "TwoBoneIK.h"
#include "EWAttributeSet.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"

static TAutoConsoleVariable<bool> CVarEWNPCSensors(TEXT("ew.NPCSensors"), false,
	TEXT("Omgevingssensoren van de AnimInstance (duwen, hand tegen de muur, schouderbotsing) ook voor NPC's (1) of alleen voor de speler (0)."));

namespace
{
	/** Aandeel van elk bot in de draaiing; samen 1, van onder naar boven (ouder vóór kind). */
	struct FEWBodyBone
	{
		const TCHAR* Name;
		float YawShare;
		float PitchShare;
		float BreathShare;
		float LeanShare;
	};

	constexpr FEWBodyBone BodyBones[] = {
		{ TEXT("spine_02"), 0.00f, 0.00f, 0.00f, 0.25f },
		{ TEXT("spine_03"), 0.10f, 0.00f, 0.35f, 0.30f },
		{ TEXT("spine_04"), 0.15f, 0.10f, 0.40f, 0.30f },
		{ TEXT("spine_05"), 0.15f, 0.15f, 0.25f, 0.15f },
		{ TEXT("neck_01"),  0.20f, 0.25f, 0.00f, 0.00f },
		{ TEXT("neck_02"),  0.15f, 0.20f, 0.00f, 0.00f },
		{ TEXT("head"),     0.25f, 0.30f, 0.00f, 0.00f },
	};
}

// --- Gamethread ---

FAnimInstanceProxy* UEWAnimInstance::CreateAnimInstanceProxy()
{
	return new FEWAnimInstanceProxy(this);
}

void UEWAnimInstance::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete static_cast<FEWAnimInstanceProxy*>(InProxy);
}

void UEWAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);

	const APawn* Pawn = TryGetPawnOwner();
	if (!Pawn)
	{
		return;
	}

	// kijkrichting van de camera t.o.v. het lichaam
	const FRotator Aim = Pawn->GetBaseAimRotation();
	const FRotator Body = Pawn->GetActorRotation();
	float TargetYaw = FMath::FindDeltaAngleDegrees(Body.Yaw, Aim.Yaw);
	float TargetPitch = FRotator::NormalizeAxis(Aim.Pitch);
	if (!bEnableLook || FMath::Abs(TargetYaw) > LookAwayAngle)
	{
		TargetYaw = 0.f;
		TargetPitch = 0.f;
	}
	// in volle vaart kijk je vooral vooruit
	const float SpeedWeight = FMath::GetMappedRangeValueClamped(FVector2D(500.f, 700.f), FVector2D(1.f, 0.35f), Pawn->GetVelocity().Size2D());
	TargetYaw = FMath::Clamp(TargetYaw, -LookYawLimit, LookYawLimit) * SpeedWeight;
	TargetPitch = FMath::Clamp(TargetPitch, -LookPitchLimit, LookPitchLimit) * SpeedWeight;
	BodyLayer.LookYaw = FMath::FInterpTo(BodyLayer.LookYaw, TargetYaw, DeltaSeconds, LookInterpSpeed);
	BodyLayer.LookPitch = FMath::FInterpTo(BodyLayer.LookPitch, TargetPitch, DeltaSeconds, LookInterpSpeed);

	// vermoeidheid uit het uithoudingsvermogen (GAS)
	float StaminaFraction = 1.f;
	if (const IAbilitySystemInterface* AbilityOwner = Cast<IAbilitySystemInterface>(Pawn))
	{
		if (const UAbilitySystemComponent* ASC = AbilityOwner->GetAbilitySystemComponent())
		{
			bool bFound = false;
			const float Max = ASC->GetGameplayAttributeValue(UEWAttributeSet::GetMaxStaminaAttribute(), bFound);
			const float Current = ASC->GetGameplayAttributeValue(UEWAttributeSet::GetStaminaAttribute(), bFound);
			StaminaFraction = bFound && Max > 0.f ? Current / Max : 1.f;
		}
	}
	Fatigue = FMath::FInterpTo(Fatigue, 1.f - StaminaFraction, DeltaSeconds, FatigueInterpSpeed);

	// ademhaling: sneller en dieper naarmate je moeier bent
	const float BreathsPerMinute = FMath::Lerp(RestBreathsPerMinute, ExhaustedBreathsPerMinute, Fatigue);
	BreathPhase = FMath::Fmod(BreathPhase + DeltaSeconds * BreathsPerMinute / 60.f * UE_TWO_PI, UE_TWO_PI);
	const float BreathAngle = FMath::Lerp(RestBreathAngle, ExhaustedBreathAngle, Fatigue);
	BodyLayer.BreathPitch = bEnableBreathing ? BreathAngle * FMath::Sin(BreathPhase) : 0.f;
	// pas echt voorover hangen als je behoorlijk moe bent
	BodyLayer.FatigueLean = bEnableBreathing ? ExhaustedLean * FMath::Square(FMath::Clamp((Fatigue - 0.3f) / 0.7f, 0.f, 1.f)) : 0.f;

	// omgevingssensoren (6 traces per frame) alleen voor de speler; NPC's delen deze AnimBP (review 2026-11-06, top-2)
	if (Pawn->IsPlayerControlled() || CVarEWNPCSensors.GetValueOnGameThread())
	{
		UpdatePushing(Pawn, DeltaSeconds);
		UpdateWallTouch(Pawn, DeltaSeconds);
		UpdateShoulderBump(Pawn, DeltaSeconds);
	}
	else
	{
		PushAlpha = 0.f;
		WallTouchAlpha = 0.f;
		bShoulderContact[0] = bShoulderContact[1] = false;
		BumpYawTarget = BumpLeanTarget = 0.f;
		BodyLayer.BumpYaw = BodyLayer.BumpLean = 0.f;
	}

	// een interactie gaat voor, dan duwen (twee handen), anders eventueel de hand tegen de muur
	const bool bInteraction = HandIKAlpha > KINDA_SMALL_NUMBER;
	const bool bPushing = !bInteraction && PushAlpha > KINDA_SMALL_NUMBER;
	const FVector PushRight = FVector::CrossProduct(FVector::UpVector, -PushNormal).GetSafeNormal();
	const FVector HandWorld = bInteraction ? HandIKWorldTarget : (bPushing ? PushPoint + PushRight * PushHandSpacing : WallTouchTarget);
	BodyLayer.bHandIKRight = bInteraction ? bHandIKRight : (bPushing ? true : bWallTouchRight);
	BodyLayer.HandIKAlpha = bInteraction ? HandIKAlpha : (bPushing ? PushAlpha : WallTouchAlpha);
	BodyLayer.bHandIKFullReach = !bInteraction || bHandIKHold;
	BodyLayer.bHandHoldUpright = bInteraction && bHandIKHold;
	for (int32 Side = 0; Side < 2; ++Side)
	{
		HandGrip[Side] = FMath::FInterpTo(HandGrip[Side], HandGripTarget[Side], DeltaSeconds, 8.f);
		BodyLayer.GripCurl[Side] = HandGrip[Side];
	}
	BodyLayer.bReachWithBody = (bInteraction && bHandIKReachWithBody) || bPushing;
	BodyLayer.MaxReachLean = MaxReachLean;
	BodyLayer.PalmSurfaceNormal = FVector::ZeroVector;
	BodyLayer.SecondHandAlpha = bPushing ? PushAlpha : 0.f;

	BodyLayer.ActorRotation = Pawn->GetActorQuat();
	if (const USkeletalMeshComponent* Mesh = GetSkelMeshComponent())
	{
		const FTransform& ToWorld = Mesh->GetComponentTransform();
		BodyLayer.ComponentRotation = Mesh->GetComponentQuat();
		BodyLayer.HandTargetComponent = ToWorld.InverseTransformPosition(HandWorld);
		if (!bInteraction)
		{
			BodyLayer.PalmSurfaceNormal = ToWorld.InverseTransformVectorNoScale(bPushing ? PushNormal : WallTouchNormal);
		}
		// tweede hand (links) alleen bij duwen
		BodyLayer.SecondHandTargetComponent = ToWorld.InverseTransformPosition(PushPoint - PushRight * PushHandSpacing);
	}

	// zwemmen: benen uit de zwemanimatie (zie FEWAnimInstanceProxy::ApplySwimLegs), zacht in- en uitvloeien
	const AEWCharacter* Swimmer = Cast<AEWCharacter>(Pawn);
	const UAnimSequenceBase* SwimAnim = Swimmer ? Swimmer->GetCurrentSwimAnimation() : nullptr;
	SwimLegAlpha = FMath::FInterpTo(SwimLegAlpha, SwimAnim ? 1.f : 0.f, DeltaSeconds, 4.f);
	if (SwimAnim)
	{
		LastSwimAnim = SwimAnim;
	}
	// één ritme: de benen lezen dezelfde tijd als de armen (de montage); alleen bij uitvloeien/onbekend de eigen klok
	const float ArmTime = Swimmer ? Swimmer->GetSwimAnimationTime() : -1.f;
	SwimClock = ArmTime >= 0.f ? ArmTime : SwimClock + DeltaSeconds;
	BodyLayer.SwimLegAnimation = SwimLegAlpha > 0.01f ? LastSwimAnim.Get() : nullptr;
	BodyLayer.SwimTime = SwimClock;
	BodyLayer.SwimLegAlpha = SwimLegAlpha;
}

void UEWAnimInstance::UpdatePushing(const APawn* Pawn, float DeltaSeconds)
{
	const ACharacter* Character = Cast<ACharacter>(Pawn);
	const UWorld* World = GetWorld();
	float TargetAlpha = 0.f;

	const bool bAllowed = bEnablePushing && Character && World && Character->GetCharacterMovement()->IsMovingOnGround()
		&& HandIKAlpha <= KINDA_SMALL_NUMBER;
	if (bAllowed)
	{
		// iets los en verschuifbaars vlak voor je, op heuphoogte (ook lage kisten en tonnen)
		const float Radius = Character->GetCapsuleComponent()->GetScaledCapsuleRadius();
		const FVector Hip = Pawn->GetActorLocation() - FVector(0.f, 0.f, 35.f);
		const FVector Forward = Pawn->GetActorForwardVector();
		FCollisionQueryParams Params(SCENE_QUERY_STAT(EWPush), false, Pawn);
		FHitResult Hit;
		if (World->LineTraceSingleByChannel(Hit, Hip, Hip + Forward * (Radius + PushReach), ECC_Visibility, Params)
			&& Hit.GetComponent() && Hit.GetComponent()->IsSimulatingPhysics() && FMath::Abs(Hit.ImpactNormal.Z) < 0.5f)
		{
			// je moet er wel op af lopen (of er al tegenaan duwen)
			const FVector Normal = Hit.ImpactNormal.GetSafeNormal2D();
			const bool bIntent = FVector::DotProduct(Character->GetCharacterMovement()->GetCurrentAcceleration(), -Normal) > 1.f
				|| FVector::DotProduct(Pawn->GetVelocity(), -Normal) > 20.f;
			if (bIntent)
			{
				TargetAlpha = 1.f;
				PushNormal = Normal;
				// handen bovenaan de voorkant, maar niet hoger dan borsthoogte
				const float TopZ = Hit.GetComponent()->Bounds.GetBox().Max.Z;
				const float HandZ = FMath::Min(TopZ - 6.f, Pawn->GetActorLocation().Z + 35.f);
				PushPoint = FVector(Hit.ImpactPoint.X, Hit.ImpactPoint.Y, HandZ) + Normal * 2.f;
			}
		}
	}
	PushAlpha = FMath::FInterpTo(PushAlpha, TargetAlpha, DeltaSeconds, PushInterpSpeed);

	// debug: wijzen de handpalmen naar het voorwerp? (1 = recht ertegen, -1 = rug van de hand)
	static const IConsoleVariable* Debug = IConsoleManager::Get().FindConsoleVariable(TEXT("ew.InteractDebug"));
	const USkeletalMeshComponent* Mesh = GetSkelMeshComponent();
	if (Debug && Debug->GetInt() > 0 && Mesh && PushAlpha > 0.9f && World && World->GetTimeSeconds() - LastPalmLogTime > 0.5f)
	{
		LastPalmLogTime = World->GetTimeSeconds();
		float Dots[2];
		float CurlDots[2];
		for (int32 Index = 0; Index < 2; ++Index)
		{
			const TCHAR* Side = Index == 0 ? TEXT("l") : TEXT("r");
			const FVector Hand = Mesh->GetSocketLocation(*FString::Printf(TEXT("hand_%s"), Side));
			const FVector Finger = Mesh->GetSocketLocation(*FString::Printf(TEXT("middle_01_%s"), Side)) - Hand;
			const FVector Across = Mesh->GetSocketLocation(*FString::Printf(TEXT("index_01_%s"), Side))
				- Mesh->GetSocketLocation(*FString::Printf(TEXT("pinky_01_%s"), Side));
			Dots[Index] = FVector::DotProduct(FEWAnimInstanceProxy::PalmDirection(Finger, Across, Index == 1), -PushNormal);
			// onafhankelijke controle: vingers krullen naar de palmkant (vingertop t.o.v. de rechte lijn van de vinger)
			const FVector Base = Mesh->GetSocketLocation(*FString::Printf(TEXT("middle_01_%s"), Side));
			const FVector Tip = Mesh->GetSocketLocation(*FString::Printf(TEXT("middle_03_%s"), Side));
			const FVector Dir = Finger.GetSafeNormal();
			const FVector Curl = ((Tip - Base) - Dir * FVector::DotProduct(Tip - Base, Dir)).GetSafeNormal();
			CurlDots[Index] = FVector::DotProduct(Curl, -PushNormal);
		}
		UE_LOG(LogExoworld, Display, TEXT("Duwen: handpalm naar het voorwerp links %.2f, rechts %.2f; vingerkromming naar het voorwerp links %.2f, rechts %.2f (positief = palm ertegen)"),
			Dots[0], Dots[1], CurlDots[0], CurlDots[1]);
	}
}

void UEWAnimInstance::UpdateWallTouch(const APawn* Pawn, float DeltaSeconds)
{
	const ACharacter* Character = Cast<ACharacter>(Pawn);
	const UWorld* World = GetWorld();
	float TargetAlpha = 0.f;

	const FVector Velocity = Pawn->GetVelocity();
	const bool bAllowed = bEnableWallTouch && Character && World && Character->GetCharacterMovement()->IsMovingOnGround()
		&& Velocity.Size2D() < WallTouchMaxSpeed && HandIKAlpha <= KINDA_SMALL_NUMBER;
	if (bAllowed)
	{
		const float Radius = Character->GetCapsuleComponent()->GetScaledCapsuleRadius();
		const FVector Chest = Pawn->GetActorLocation() + FVector(0.f, 0.f, 45.f);
		const FVector Forward = Pawn->GetActorForwardVector();
		FCollisionQueryParams Params(SCENE_QUERY_STAT(EWWallTouch), false, Pawn);

		// recht vooruit en schuin links/rechts; de dichtstbijzijnde verticale muur telt
		float BestDistance = TNumericLimits<float>::Max();
		FHitResult Best;
		for (const float Yaw : { 0.f, -40.f, 40.f })
		{
			const FVector Dir = Forward.RotateAngleAxis(Yaw, FVector::UpVector);
			FHitResult Hit;
			if (World->LineTraceSingleByChannel(Hit, Chest, Chest + Dir * (Radius + WallTouchReach), ECC_Visibility, Params)
				&& FMath::Abs(Hit.ImpactNormal.Z) < 0.3f && Hit.Distance < BestDistance)
			{
				BestDistance = Hit.Distance;
				Best = Hit;
			}
		}

		if (Best.bBlockingHit)
		{
			// alleen als je op de muur afloopt, of er heel dicht bij staat
			const FVector WallNormal = Best.ImpactNormal.GetSafeNormal2D();
			const float Approach = FVector::DotProduct(Velocity, -WallNormal);
			const float Closeness = FMath::GetMappedRangeValueClamped(FVector2D(Radius + 10.f, Radius + WallTouchReach), FVector2D(1.f, 0.f), BestDistance);
			const float Intent = FMath::Max(FMath::GetMappedRangeValueClamped(FVector2D(20.f, 120.f), FVector2D(0.f, 1.f), Approach),
				BestDistance < Radius + 20.f ? 1.f : 0.f);
			TargetAlpha = Closeness * Intent;

			// hand aan de kant van het raakpunt, op schouderhoogte, net vóór het oppervlak
			const FVector ToHit = Best.ImpactPoint - Pawn->GetActorLocation();
			bWallTouchRight = FVector::DotProduct(ToHit, Pawn->GetActorRightVector()) >= 0.f;
			const FVector Side = Pawn->GetActorRightVector() * (bWallTouchRight ? 18.f : -18.f);
			WallTouchTarget = Best.ImpactPoint + Side + FVector(0.f, 0.f, 15.f);
			WallTouchNormal = WallNormal;
		}
	}

	WallTouchAlpha = FMath::FInterpTo(WallTouchAlpha, TargetAlpha, DeltaSeconds, WallTouchInterpSpeed);
}

void UEWAnimInstance::UpdateShoulderBump(const APawn* Pawn, float DeltaSeconds)
{
	const ACharacter* Character = Cast<ACharacter>(Pawn);
	const UWorld* World = GetWorld();
	const float Speed = Pawn->GetVelocity().Size2D();
	const bool bAllowed = bEnableShoulderBump && Character && World && Character->GetCharacterMovement()->IsMovingOnGround()
		&& Speed > BumpMinSpeed && HandIKAlpha <= KINDA_SMALL_NUMBER;

	if (bAllowed)
	{
		const float Radius = Character->GetCapsuleComponent()->GetScaledCapsuleRadius();
		const FVector Shoulder = Pawn->GetActorLocation() + FVector(0.f, 0.f, 55.f);
		const FVector Forward = Pawn->GetActorForwardVector();
		const FVector Right = Pawn->GetActorRightVector();
		FCollisionObjectQueryParams Objects;
		Objects.AddObjectTypesToQuery(ECC_WorldStatic);
		Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
		Objects.AddObjectTypesToQuery(ECC_Pawn);
		Objects.AddObjectTypesToQuery(ECC_PhysicsBody);
		FCollisionQueryParams Params(SCENE_QUERY_STAT(EWShoulderBump), false, Pawn);

		for (int32 Index = 0; Index < 2; ++Index)
		{
			// schuin naar voren langs de schouder: daar stoot je als eerste
			const float Side = Index == 0 ? -1.f : 1.f;
			const FVector Dir = (Right * Side + Forward * 0.45f).GetSafeNormal();
			FHitResult Hit;
			const bool bHit = World->LineTraceSingleByObjectType(Hit, Shoulder, Shoulder + Dir * (Radius + BumpReach), Objects, Params)
				&& FMath::Abs(Hit.ImpactNormal.Z) < 0.5f;

			// alleen bij het begin van het contact, niet steeds opnieuw als je langs een muur blijft schuren
			if (bHit && !bShoulderContact[Index])
			{
				const float Strength = FMath::GetMappedRangeValueClamped(FVector2D(BumpMinSpeed, 700.f), FVector2D(0.35f, 1.f), Speed);
				// van het geraakte ding af draaien: links geraakt -> romp naar rechts
				BumpYawTarget = -Side * BumpMaxYaw * Strength;
				BumpLeanTarget = BumpMaxLean * Strength;
				static const IConsoleVariable* Debug = IConsoleManager::Get().FindConsoleVariable(TEXT("ew.InteractDebug"));
				if (Debug && Debug->GetInt() > 0)
				{
					UE_LOG(LogExoworld, Display, TEXT("Schouder-botsing %s tegen %s bij %.0f cm/s (draai %.0f graden)"),
						Index == 0 ? TEXT("links") : TEXT("rechts"), *GetNameSafe(Hit.GetActor()), Speed, BumpYawTarget);
				}
			}
			bShoulderContact[Index] = bHit;
		}
	}
	else
	{
		bShoulderContact[0] = bShoulderContact[1] = false;
	}

	// snel erin, rustig weer recht
	const float Decay = FMath::Exp(-BumpRecovery * DeltaSeconds);
	BumpYawTarget *= Decay;
	BumpLeanTarget *= Decay;
	BodyLayer.BumpYaw = FMath::FInterpTo(BodyLayer.BumpYaw, BumpYawTarget, DeltaSeconds, 18.f);
	BodyLayer.BumpLean = FMath::FInterpTo(BodyLayer.BumpLean, BumpLeanTarget, DeltaSeconds, 18.f);
}

void UEWAnimInstance::SetHandIK(bool bRightHand, FVector WorldTarget, float Alpha, bool bReachWithBody)
{
	bHandIKRight = bRightHand;
	bHandIKReachWithBody = bReachWithBody;
	HandIKWorldTarget = WorldTarget;
	HandIKAlpha = FMath::Clamp(Alpha, 0.f, 1.f);
	bHandIKHold = false;
}

void FEWAnimInstanceProxy::PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(InAnimInstance, DeltaSeconds);
	State = CastChecked<UEWAnimInstance>(InAnimInstance)->BodyLayer;
}

// --- Animatiethread ---

bool FEWAnimInstanceProxy::Evaluate_WithRoot(FPoseContext& Output, FAnimNode_Base* InRootNode)
{
	EvaluateAnimationNode_WithRoot(Output, InRootNode);
	// alleen op de hoofdgraph, niet op gelinkte lagen
	if (InRootNode == GetRootNode())
	{
		ApplyBodyLayer(Output);
		ApplyHandIK(Output);
		for (int32 Side = 0; Side < 2; ++Side)
		{
			if (State.GripCurl[Side] > KINDA_SMALL_NUMBER)
			{
				ApplyGrip(Output, Side == 1, State.GripCurl[Side]);
			}
		}
		ApplySwimLegs(Output);
	}
	return true;
}

static TAutoConsoleVariable<float> CVarEWSwimLean(TEXT("ew.SwimLean"), 15.f,
	TEXT("Zwemmen: extra voorover kantelen van het lichaam rond het bekken (graden). De zwemanimatie hangt zelf ~45 graden voorover; A/B 2026-11-21 van opzij: 0 = bovenlijf tot het middel boven water, 30 = voeten boven water, 45 = hoofd onder; 15 gekozen."));
static TAutoConsoleVariable<float> CVarEWSwimLift(TEXT("ew.SwimLift"), -30.f,
	TEXT("Zwemmen: het zichtbare lichaam zoveel cm hoger (negatief = lager) dan de animatie, zonder de capsule te verplaatsen (een lagere capsule raakte de bodem van de gracht). -30: hoofd net boven water."));
static TAutoConsoleVariable<bool> CVarEWSwimFullBody(TEXT("ew.SwimFullBody"), true,
	TEXT("Zwemmen: het hele lichaam volgt de zwemanimatie (1) of alleen de benen (0, zoals tot 2026-11-21)."));

void FEWAnimInstanceProxy::ApplySwimLegs(FPoseContext& Output) const
{
	const UAnimSequence* Seq = Cast<UAnimSequence>(State.SwimLegAnimation);
	if (!Seq || State.SwimLegAlpha <= 0.f)
	{
		return;
	}
	// de zwemanimatie zelf (met eigen klok) uitlezen en alleen de beenbotten (lokaal) overnemen
	FCompactPose SwimPose;
	SwimPose.SetBoneContainer(&Output.Pose.GetBoneContainer());
	SwimPose.ResetToRefPose();
	FBlendedCurve Curve;
	Curve.InitFrom(Output.Curve);
	UE::Anim::FStackAttributeContainer Attributes;
	FAnimationPoseData PoseData(SwimPose, Curve, Attributes);
	const double Time = FMath::Fmod(State.SwimTime, FMath::Max(Seq->GetPlayLength(), 0.01f));
	Seq->GetAnimationPose(PoseData, FAnimExtractContext(Time, false));

	const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
	// hele lichaam (2026-11-21): de GASP-graph liet het bekken en de rug rechtop staan (watertrappelen i.p.v. zwemmen) en
	// de armen kwamen nauwelijks door; nu volgt alles behalve de root de zwemanimatie (rotaties + bekkenpositie)
	if (CVarEWSwimFullBody.GetValueOnAnyThread())
	{
		const int32 PelvisMesh = Bones.GetPoseBoneIndexForBoneName(TEXT("pelvis"));
		for (FCompactPoseBoneIndex Index(1); Index < Output.Pose.GetNumBones(); ++Index)
		{
			FTransform& Out = Output.Pose[Index];
			Out.SetRotation(FQuat::Slerp(Out.GetRotation(), SwimPose[Index].GetRotation(), State.SwimLegAlpha));
			if (Bones.MakeMeshPoseIndex(Index).GetInt() == PelvisMesh)
			{
				Out.SetTranslation(FMath::Lerp(Out.GetTranslation(), SwimPose[Index].GetTranslation(), State.SwimLegAlpha));
				// in de animatie hangt het lichaam maar ~45 graden voorover (bekken -> hoofd); echt zwemmen ligt bijna plat.
				// Extra kanteling rond het bekken (componentruimte, mannequin kijkt naar +Y: om -X kantelt +Z naar +Y)
				Out.AddToTranslation(FVector(0.f, 0.f, CVarEWSwimLift.GetValueOnAnyThread() * State.SwimLegAlpha));
				const float Lean = CVarEWSwimLean.GetValueOnAnyThread() * State.SwimLegAlpha;
				Out.SetRotation(FQuat(FVector::XAxisVector, FMath::DegreesToRadians(-Lean)) * Out.GetRotation());
			}
		}
		return;
	}
	static const FName LegBones[] = { TEXT("thigh_l"), TEXT("calf_l"), TEXT("foot_l"), TEXT("ball_l"),
		TEXT("thigh_r"), TEXT("calf_r"), TEXT("foot_r"), TEXT("ball_r") };
	for (const FName& Name : LegBones)
	{
		const int32 MeshIndex = Bones.GetPoseBoneIndexForBoneName(Name);
		if (MeshIndex == INDEX_NONE)
		{
			continue;
		}
		const FCompactPoseBoneIndex Index = Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(MeshIndex));
		if (!Index.IsValid())
		{
			continue;
		}
		FTransform& Out = Output.Pose[Index];
		Out.SetRotation(FQuat::Slerp(Out.GetRotation(), SwimPose[Index].GetRotation(), State.SwimLegAlpha));
	}
}

void FEWAnimInstanceProxy::ApplyBodyLayer(FPoseContext& Output) const
{
	const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
	FCSPose<FCompactPose> CSPose;
	CSPose.InitPose(Output.Pose);

	// draaiingen zijn bedoeld t.o.v. het lichaam (actor): yaw om omhoog, pitch om de rechter-as
	const FQuat ActorToComponent = State.ComponentRotation.Inverse() * State.ActorRotation;
	const float ReachLean = State.bReachWithBody ? ComputeReachLean(Bones, CSPose, ActorToComponent) * State.HandIKAlpha : 0.f;
	const float Lean = FMath::Max(State.FatigueLean, ReachLean);
	for (const FEWBodyBone& Bone : BodyBones)
	{
		FBoneReference Reference(Bone.Name);
		Reference.Initialize(Bones);
		if (!Reference.IsValidToEvaluate(Bones))
		{
			continue;
		}

		// botsing: de romp draait weg (niet het hoofd, dat blijft kijken) en buigt iets achterover
		const float BumpYawShare = Bone.LeanShare;
		const float Pitch = State.LookPitch * Bone.PitchShare + State.BreathPitch * Bone.BreathShare - Lean * Bone.LeanShare
			+ State.BumpLean * Bone.LeanShare;
		const float Yaw = State.LookYaw * Bone.YawShare + State.BumpYaw * BumpYawShare;
		if (FMath::IsNearlyZero(Pitch, 1e-3f) && FMath::IsNearlyZero(Yaw, 1e-3f))
		{
			continue;
		}

		// delta in lichaamsruimte -> componentruimte
		const FQuat DeltaActor = FRotator(Pitch, Yaw, 0.f).Quaternion();
		const FQuat DeltaComponent = ActorToComponent * DeltaActor * ActorToComponent.Inverse();

		const FCompactPoseBoneIndex Index = Reference.GetCompactPoseIndex(Bones);
		FTransform Transform = CSPose.GetComponentSpaceTransform(Index);
		Transform.SetRotation((DeltaComponent * Transform.GetRotation()).GetNormalized());

		TArray<FBoneTransform> Changed;
		Changed.Emplace(Index, Transform);
		CSPose.SafeSetCSBoneTransforms(Changed);
	}

	FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CSPose), Output.Pose);
}

FVector FEWAnimInstanceProxy::PalmDirection(const FVector& Finger, const FVector& Across, bool bRight)
{
	// Finger: pols -> middelvinger, Across: pink -> wijsvinger
	return (FVector::CrossProduct(Finger, Across) * (bRight ? 1.f : -1.f)).GetSafeNormal();
}

float FEWAnimInstanceProxy::ComputeReachLean(const FBoneContainer& Bones, FCSPose<FCompactPose>& CSPose, const FQuat& ActorToComponent) const
{
	const TCHAR* Side = State.bHandIKRight ? TEXT("r") : TEXT("l");
	FBoneReference Pivot(TEXT("spine_02"));
	FBoneReference Upper(*FString::Printf(TEXT("upperarm_%s"), Side));
	FBoneReference Lower(*FString::Printf(TEXT("lowerarm_%s"), Side));
	FBoneReference Hand(*FString::Printf(TEXT("hand_%s"), Side));
	Pivot.Initialize(Bones);
	Upper.Initialize(Bones);
	Lower.Initialize(Bones);
	Hand.Initialize(Bones);
	if (!Pivot.IsValidToEvaluate(Bones) || !Upper.IsValidToEvaluate(Bones) || !Lower.IsValidToEvaluate(Bones) || !Hand.IsValidToEvaluate(Bones))
	{
		return 0.f;
	}

	const FVector PivotLocation = CSPose.GetComponentSpaceTransform(Pivot.GetCompactPoseIndex(Bones)).GetLocation();
	const FVector Shoulder = CSPose.GetComponentSpaceTransform(Upper.GetCompactPoseIndex(Bones)).GetLocation();
	const FVector Elbow = CSPose.GetComponentSpaceTransform(Lower.GetCompactPoseIndex(Bones)).GetLocation();
	const FVector Wrist = CSPose.GetComponentSpaceTransform(Hand.GetCompactPoseIndex(Bones)).GetLocation();
	// niet helemaal gestrekt: een gestrekte arm ziet er stijf uit en de rug buigt niet precies om spine_02
	const float Reach = 0.9f * (FVector::Dist(Shoulder, Elbow) + FVector::Dist(Elbow, Wrist));
	const FVector Target = State.HandTargetComponent;

	// voorover buigen helpt alleen bij iets onder de schouder
	if (Target.Z >= Shoulder.Z || FVector::Dist(Shoulder, Target) <= Reach)
	{
		return 0.f;
	}

	// in stapjes voorover tot de schouder dichtbij genoeg is
	constexpr float Step = 2.5f;
	for (float Angle = Step; Angle <= State.MaxReachLean; Angle += Step)
	{
		const FQuat Delta = ActorToComponent * FRotator(-Angle, 0.f, 0.f).Quaternion() * ActorToComponent.Inverse();
		const FVector Leaned = PivotLocation + Delta.RotateVector(Shoulder - PivotLocation);
		if (FVector::Dist(Leaned, Target) <= Reach)
		{
			return Angle;
		}
	}
	return State.MaxReachLean;
}

void FEWAnimInstanceProxy::ApplyHandIK(FPoseContext& Output) const
{
	ApplyHandIKFor(Output, State.bHandIKRight, State.HandTargetComponent, State.HandIKAlpha, State.PalmSurfaceNormal);
	// bij duwen ook de andere hand
	if (State.SecondHandAlpha > KINDA_SMALL_NUMBER)
	{
		ApplyHandIKFor(Output, !State.bHandIKRight, State.SecondHandTargetComponent, State.SecondHandAlpha, State.PalmSurfaceNormal);
	}
}

void FEWAnimInstanceProxy::ApplyHandIKFor(FPoseContext& Output, bool bRight, const FVector& TargetComponent, float IKAlpha, const FVector& PalmNormal) const
{
	if (IKAlpha <= KINDA_SMALL_NUMBER)
	{
		return;
	}

	const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
	const TCHAR* Side = bRight ? TEXT("r") : TEXT("l");
	FBoneReference Upper(*FString::Printf(TEXT("upperarm_%s"), Side));
	FBoneReference Lower(*FString::Printf(TEXT("lowerarm_%s"), Side));
	FBoneReference Hand(*FString::Printf(TEXT("hand_%s"), Side));
	Upper.Initialize(Bones);
	Lower.Initialize(Bones);
	Hand.Initialize(Bones);
	if (!Upper.IsValidToEvaluate(Bones) || !Lower.IsValidToEvaluate(Bones) || !Hand.IsValidToEvaluate(Bones))
	{
		return;
	}

	FCSPose<FCompactPose> CSPose;
	CSPose.InitPose(Output.Pose);
	const FCompactPoseBoneIndex UpperIndex = Upper.GetCompactPoseIndex(Bones);
	const FCompactPoseBoneIndex LowerIndex = Lower.GetCompactPoseIndex(Bones);
	const FCompactPoseBoneIndex HandIndex = Hand.GetCompactPoseIndex(Bones);

	const FTransform UpperAnim = CSPose.GetComponentSpaceTransform(UpperIndex);
	const FTransform LowerAnim = CSPose.GetComponentSpaceTransform(LowerIndex);
	const FTransform HandAnim = CSPose.GetComponentSpaceTransform(HandIndex);

	// elleboog-richting: naar buiten, omlaag en iets naar achteren t.o.v. het lichaam (stabieler dan de animatie)
	const FQuat ActorToComponent = State.ComponentRotation.Inverse() * State.ActorRotation;
	const float Outward = bRight ? 1.f : -1.f;
	const FVector BendBody = FVector(-0.3f, 0.5f * Outward, -0.8f).GetSafeNormal();
	const FVector JointTarget = LowerAnim.GetLocation() + ActorToComponent.RotateVector(BendBody) * 40.f;

	const bool bPalmOnSurface = !PalmNormal.IsNearlyZero();
	const FVector SurfaceNormal = PalmNormal.GetSafeNormal();
	const FVector Up = FVector::UpVector; // de mesh staat rechtop: componentruimte-Z is omhoog

	// polsdoel: bij een knop/klink een handbreedte terug langs de onderarm; tegen een muur iets onder de
	// handpalm (vingers wijzen omhoog) en een vinger dik van het oppervlak af
	const FVector Forearm = (HandAnim.GetLocation() - LowerAnim.GetLocation()).GetSafeNormal();
	const FVector WristTarget = bPalmOnSurface
		? TargetComponent + SurfaceNormal * 3.f - Up * 8.f
		: TargetComponent - Forearm * 9.f;

	FTransform UpperIK = UpperAnim;
	FTransform LowerIK = LowerAnim;
	FTransform HandIK = HandAnim;
	AnimationCore::SolveTwoBoneIK(UpperIK, LowerIK, HandIK, JointTarget, WristTarget, false, 1.0, 1.0);

	// de hand draait mee met de onderarm (anders blijft hij in de hangende stand en klapt hij dubbel)
	const FQuat ForearmDelta = LowerIK.GetRotation() * LowerAnim.GetRotation().Inverse();
	HandIK.SetRotation((ForearmDelta * HandAnim.GetRotation()).GetNormalized());

	// rechtop vasthouden (fakkel, 2026-11-25): pols draaien tot pink -> wijsvinger omhoog wijst; anders ligt het "gat" van
	// de vuist horizontaal (onderarm naar voren) en kan er geen rechtopstaande steel door
	if (State.bHandHoldUpright && !bPalmOnSurface)
	{
		FBoneReference IndexRef(*FString::Printf(TEXT("index_01_%s"), Side));
		FBoneReference PinkyRef(*FString::Printf(TEXT("pinky_01_%s"), Side));
		IndexRef.Initialize(Bones);
		PinkyRef.Initialize(Bones);
		if (IndexRef.IsValidToEvaluate(Bones) && PinkyRef.IsValidToEvaluate(Bones))
		{
			const FVector AcrossCS = CSPose.GetComponentSpaceTransform(IndexRef.GetCompactPoseIndex(Bones)).GetLocation()
				- CSPose.GetComponentSpaceTransform(PinkyRef.GetCompactPoseIndex(Bones)).GetLocation();
			const FVector AcrossLocal = HandAnim.GetRotation().Inverse().RotateVector(AcrossCS).GetSafeNormal();
			const FVector AcrossNow = HandIK.GetRotation().RotateVector(AcrossLocal);
			const FQuat Roll = FQuat::FindBetweenNormals(AcrossNow, Up);
			HandIK.SetRotation((Roll * HandIK.GetRotation()).GetNormalized());
		}
	}

	if (bPalmOnSurface)
	{
		AlignPalmToSurface(Bones, CSPose, HandIndex, HandAnim, ActorToComponent, SurfaceNormal, bRight, HandIK);
	}

	// ver van de animatie-hand alleen een beetje bijtrekken, anders wordt de arm onnatuurlijk verdraaid
	const float Distance = FVector::Dist(HandAnim.GetLocation(), WristTarget);
	const float Alpha = (State.bHandIKFullReach || State.bReachWithBody) ? IKAlpha
		: IKAlpha * FMath::GetMappedRangeValueClamped(FVector2D(25.f, 55.f), FVector2D(1.f, 0.35f), Distance);

	// zacht mengen tussen animatie en IK
	UpperIK.BlendWith(UpperAnim, 1.f - Alpha);
	LowerIK.BlendWith(LowerAnim, 1.f - Alpha);
	HandIK.BlendWith(HandAnim, 1.f - Alpha);

	TArray<FBoneTransform> Changed;
	Changed.Emplace(UpperIndex, UpperIK);
	Changed.Emplace(LowerIndex, LowerIK);
	Changed.Emplace(HandIndex, HandIK);
	CSPose.SafeSetCSBoneTransforms(Changed);
	FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CSPose), Output.Pose);
}

void FEWAnimInstanceProxy::AlignPalmToSurface(const FBoneContainer& Bones, FCSPose<FCompactPose>& CSPose, FCompactPoseBoneIndex HandIndex,
	const FTransform& HandAnim, const FQuat& ActorToComponent, const FVector& SurfaceNormal, bool bRight, FTransform& InOutHand) const
{
	// vingerrichting en handbreedte uit de vingerbotten van de animatie, in de ruimte van de hand
	const TCHAR* Side = bRight ? TEXT("r") : TEXT("l");
	FBoneReference Middle(*FString::Printf(TEXT("middle_01_%s"), Side));
	FBoneReference Index(*FString::Printf(TEXT("index_01_%s"), Side));
	FBoneReference Pinky(*FString::Printf(TEXT("pinky_01_%s"), Side));
	Middle.Initialize(Bones);
	Index.Initialize(Bones);
	Pinky.Initialize(Bones);
	if (!Middle.IsValidToEvaluate(Bones) || !Index.IsValidToEvaluate(Bones) || !Pinky.IsValidToEvaluate(Bones))
	{
		return;
	}
	const FVector MiddleLocal = HandAnim.InverseTransformPosition(CSPose.GetComponentSpaceTransform(Middle.GetCompactPoseIndex(Bones)).GetLocation());
	const FVector IndexLocal = HandAnim.InverseTransformPosition(CSPose.GetComponentSpaceTransform(Index.GetCompactPoseIndex(Bones)).GetLocation());
	const FVector PinkyLocal = HandAnim.InverseTransformPosition(CSPose.GetComponentSpaceTransform(Pinky.GetCompactPoseIndex(Bones)).GetLocation());
	const FVector FingerLocal = MiddleLocal.GetSafeNormal();
	const FVector AcrossLocal = (IndexLocal - PinkyLocal).GetSafeNormal();

	// welke kant is de handpalm? Anatomisch vast, onafhankelijk van de houding: rechterhand plat met de vingers
	// vooruit (+X) heeft de duim/wijsvinger links (-Y), en X x -Y = -Z = omlaag = de palm. Links andersom.
	// (Eerder werd het uit de houding geraden, "de palm wijst naar het been"; tijdens het lopen klopte dat niet
	// en duwde hij met de rug van zijn handen.)
	const FVector PalmLocal = FEWAnimInstanceProxy::PalmDirection(FingerLocal, AcrossLocal, bRight);

	// 1) palm plat tegen het oppervlak
	const FQuat ToSurface = FQuat::FindBetweenNormals(InOutHand.TransformVectorNoScale(PalmLocal), -SurfaceNormal);
	InOutHand.SetRotation((ToSurface * InOutHand.GetRotation()).GetNormalized());

	// 2) draaien om de normaal tot de vingers schuin omhoog langs het oppervlak wijzen
	const FVector Up = FVector::UpVector;
	const FVector WantedFingers = (Up - SurfaceNormal * FVector::DotProduct(Up, SurfaceNormal)).GetSafeNormal();
	const FVector Fingers = InOutHand.TransformVectorNoScale(FingerLocal);
	const FVector FingersInPlane = (Fingers - SurfaceNormal * FVector::DotProduct(Fingers, SurfaceNormal)).GetSafeNormal();
	if (!WantedFingers.IsNearlyZero() && !FingersInPlane.IsNearlyZero())
	{
		const FQuat Twist = FQuat::FindBetweenNormals(FingersInPlane, WantedFingers);
		InOutHand.SetRotation((Twist * InOutHand.GetRotation()).GetNormalized());
	}
}

void FEWAnimInstanceProxy::ApplyGrip(FPoseContext& Output, bool bRight, float Curl) const
{
	// Grip (fakkel, 2026-11-25: de vingers stonden open naast de steel). Per vinger drie kootjes; elk kootje draait met al
	// zijn kinderen naar de handpalm, rond de as loodrecht op het kootje en de palmrichting (PalmDirection), dus zonder te
	// hoeven weten hoe de botten van dit skelet lokaal liggen. Hoeken (graden) bij Curl = 1 voor een steel van ~3,5 cm.
	const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
	const TCHAR* Side = bRight ? TEXT("r") : TEXT("l");
	auto Index = [&](const TCHAR* Name) -> FCompactPoseBoneIndex
	{
		FBoneReference Ref(*FString::Printf(TEXT("%s_%s"), Name, Side));
		Ref.Initialize(Bones);
		return Ref.IsValidToEvaluate(Bones) ? Ref.GetCompactPoseIndex(Bones) : FCompactPoseBoneIndex(INDEX_NONE);
	};
	const FCompactPoseBoneIndex Hand = Index(TEXT("hand")), Middle1 = Index(TEXT("middle_01")), Index1 = Index(TEXT("index_01")),
		Pinky1 = Index(TEXT("pinky_01"));
	if (Hand == INDEX_NONE || Middle1 == INDEX_NONE || Index1 == INDEX_NONE || Pinky1 == INDEX_NONE)
	{
		return;
	}
	FCSPose<FCompactPose> CSPose;
	CSPose.InitPose(Output.Pose);
	const FVector HandLoc = CSPose.GetComponentSpaceTransform(Hand).GetLocation();
	const FVector Palm = FEWAnimInstanceProxy::PalmDirection(CSPose.GetComponentSpaceTransform(Middle1).GetLocation() - HandLoc,
		CSPose.GetComponentSpaceTransform(Index1).GetLocation() - CSPose.GetComponentSpaceTransform(Pinky1).GetLocation(), bRight);

	struct FFinger { const TCHAR* Name; float Angles[3]; };
	static const FFinger Fingers[] = {
		{ TEXT("index"), { 55.f, 70.f, 45.f } },
		{ TEXT("middle"), { 60.f, 75.f, 45.f } },
		{ TEXT("ring"), { 62.f, 75.f, 45.f } },
		{ TEXT("pinky"), { 65.f, 75.f, 45.f } },
		{ TEXT("thumb"), { 15.f, 30.f, 30.f } },
	};
	TArray<FBoneTransform> Changed;
	for (const FFinger& F : Fingers)
	{
		FCompactPoseBoneIndex Seg[3];
		FTransform T[3];
		bool bOk = true;
		for (int32 k = 0; k < 3; ++k)
		{
			Seg[k] = Index(*FString::Printf(TEXT("%s_0%d"), F.Name, k + 1));
			bOk &= Seg[k] != INDEX_NONE;
			if (bOk)
			{
				T[k] = CSPose.GetComponentSpaceTransform(Seg[k]);
			}
		}
		if (!bOk)
		{
			continue;
		}
		for (int32 s = 0; s < 3; ++s)
		{
			const FVector Joint = T[s].GetLocation();
			const FVector Dir = s < 2 ? T[s + 1].GetLocation() - Joint : Joint - T[s - 1].GetLocation();
			const FVector Axis = FVector::CrossProduct(Dir.GetSafeNormal(), Palm).GetSafeNormal();
			if (Axis.IsNearlyZero())
			{
				continue;
			}
			const FQuat R(Axis, FMath::DegreesToRadians(F.Angles[s] * Curl));
			for (int32 k = s; k < 3; ++k)
			{
				T[k].SetLocation(Joint + R.RotateVector(T[k].GetLocation() - Joint));
				T[k].SetRotation((R * T[k].GetRotation()).GetNormalized());
			}
		}
		for (int32 k = 0; k < 3; ++k)
		{
			Changed.Emplace(Seg[k], T[k]);
		}
	}
	if (Changed.Num() == 0)
	{
		return;
	}
	Changed.Sort(FCompareBoneTransformIndex());
	CSPose.SafeSetCSBoneTransforms(Changed);
	FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CSPose), Output.Pose);
}
