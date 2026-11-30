#include "EWFaceAnimInstance.h"

#include "Animation/AnimNodeBase.h"

FEWFaceAnimInstanceProxy::FEWFaceAnimInstanceProxy(UAnimInstance* InAnimInstance)
	: FAnimInstanceProxy(InAnimInstance)
{
	CopyPose.bUseAttachedParent = true;
	CopyPose.bCopyCurves = true;
}

void FEWFaceAnimInstanceProxy::Initialize(UAnimInstance* InAnimInstance)
{
	FAnimInstanceProxy::Initialize(InAnimInstance);
	FAnimationInitializeContext Context(this);
	CopyPose.Initialize_AnyThread(Context);
}

void FEWFaceAnimInstanceProxy::PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(InAnimInstance, DeltaSeconds);
	// game thread: pose van het lichaam en de stuurwaarden ophalen (een losse node krijgt dit niet vanzelf)
	CopyPose.PreUpdate(InAnimInstance);
	Controls = CastChecked<UEWFaceAnimInstance>(InAnimInstance)->Controls;
}

void FEWFaceAnimInstanceProxy::UpdateAnimationNode(const FAnimationUpdateContext& InContext)
{
	CopyPose.Update_AnyThread(InContext);
}

bool FEWFaceAnimInstanceProxy::Evaluate(FPoseContext& Output)
{
	CopyPose.Evaluate_AnyThread(Output);
	for (const TPair<FName, float>& Control : Controls)
	{
		Output.Curve.Set(Control.Key, Control.Value);
	}
	return true;
}

void UEWFaceAnimInstance::SetControl(FName Name, float Value)
{
	check(IsInGameThread());
	if (Value <= UE_KINDA_SMALL_NUMBER)
	{
		Controls.Remove(Name);
	}
	else
	{
		Controls.Add(Name, FMath::Min(Value, 1.f));
	}
}

FAnimInstanceProxy* UEWFaceAnimInstance::CreateAnimInstanceProxy()
{
	return new FEWFaceAnimInstanceProxy(this);
}

void UEWFaceAnimInstance::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete static_cast<FEWFaceAnimInstanceProxy*>(InProxy);
}
