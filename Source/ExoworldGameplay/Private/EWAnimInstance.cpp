#include "EWAnimInstance.h"

#include "AbilitySystemComponent.h"
#include "AbilitySystemInterface.h"
#include "Animation/AnimNodeBase.h"
#include "BoneContainer.h"
#include "BonePose.h"
#include "EWAttributeSet.h"
#include "GameFramework/Pawn.h"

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

	BodyLayer.ActorRotation = Pawn->GetActorQuat();
	if (const USkeletalMeshComponent* Mesh = GetSkelMeshComponent())
	{
		BodyLayer.ComponentRotation = Mesh->GetComponentQuat();
	}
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
	}
	return true;
}

void FEWAnimInstanceProxy::ApplyBodyLayer(FPoseContext& Output) const
{
	const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
	FCSPose<FCompactPose> CSPose;
	CSPose.InitPose(Output.Pose);

	// draaiingen zijn bedoeld t.o.v. het lichaam (actor): yaw om omhoog, pitch om de rechter-as
	const FQuat ActorToComponent = State.ComponentRotation.Inverse() * State.ActorRotation;
	for (const FEWBodyBone& Bone : BodyBones)
	{
		FBoneReference Reference(Bone.Name);
		Reference.Initialize(Bones);
		if (!Reference.IsValidToEvaluate(Bones))
		{
			continue;
		}

		const float Pitch = State.LookPitch * Bone.PitchShare + State.BreathPitch * Bone.BreathShare - State.FatigueLean * Bone.LeanShare;
		const float Yaw = State.LookYaw * Bone.YawShare;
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
